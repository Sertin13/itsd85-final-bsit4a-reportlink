import httpx
from fastapi.testclient import TestClient
from sqlalchemy import event, func, select
from sqlalchemy.exc import SQLAlchemyError

from app.auth.tokens import create_access_token
from app.config import Settings
from app.main import create_app
from app.models import DetectionLog, Location, Report, ReportHistory, User

TEST_SECRET = "synthetic-report-test-signing-key-at-least-64-bytes-long"


def _setup(test_database):
    database, _ = test_database
    with database.transaction() as session:
        student = User(
            name="Synthetic Student", email="student-nlp@example.com", password_hash="synthetic"
        )
        other = User(
            name="Synthetic Other", email="other-nlp@example.com", password_hash="synthetic"
        )
        admin = User(
            name="Synthetic Admin",
            email="admin-nlp@example.com",
            password_hash="synthetic",
            role="admin",
        )
        location = Location(building="Synthetic Hall", room="NLP-1")
        session.add_all([student, other, admin, location])
        session.flush()
        matching = Report(
            user_id=other.id,
            location_id=location.id,
            title="Broken synthetic classroom fan",
            description="The synthetic ceiling fan does not rotate.",
            status="pending",
        )
        resolved = Report(
            user_id=other.id,
            location_id=location.id,
            title="Resolved synthetic fan report",
            description="A different synthetic fan issue was resolved.",
            status="resolved",
        )
        other_location = Location(building="Synthetic Hall", room="NLP-2")
        session.add_all([matching, resolved, other_location])
        session.flush()
        wrong_location = Report(
            user_id=other.id,
            location_id=other_location.id,
            title="Broken fan in another synthetic room",
            description="This report must not be sent to NLP.",
            status="pending",
        )
        session.add(wrong_location)
        session.flush()
        ids = (
            student.id,
            other.id,
            admin.id,
            location.id,
            matching.id,
            resolved.id,
            wrong_location.id,
        )
    return database, ids


def _app(database, handler):
    settings = Settings(
        _env_file=None,
        app_env="test",
        database_url=database._settings.database_url,
        auth_jwt_secret=TEST_SECRET,
        nlp_service_url="http://private-nlp:8080",
        nlp_similarity_threshold=0.70,
        nlp_processing_enabled=True,
        nlp_service_timeout_seconds=0.5,
    )
    application = create_app(settings)
    application.state.nlp_http_client = httpx.Client(transport=httpx.MockTransport(handler))
    return application


def _headers(user_id):
    token = create_access_token(
        user_id, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    return {"Authorization": f"Bearer {token}"}


def _count(database, model):
    with database.session() as session:
        return session.scalar(select(func.count()).select_from(model))


def test_duplicate_check_sends_only_same_location_unresolved_candidates_and_sanitizes_response(
    test_database,
):
    database, ids = _setup(test_database)
    student_id, _, _, location_id, matching_id, _, _ = ids
    sent = {}

    def handler(request):
        sent.update(request.read() and __import__("json").loads(request.content))
        return httpx.Response(
            200,
            json={"candidates": [{"report_id": matching_id, "similarity": 0.91}]},
        )

    with TestClient(_app(database, handler)) as client:
        response = client.post(
            "/api/v1/reports/duplicate-check",
            headers=_headers(student_id),
            json={
                "title": "Broken synthetic classroom fan",
                "description": "The synthetic classroom fan does not rotate.",
                "location_id": location_id,
            },
        )

    assert response.status_code == 200
    candidate = response.json()["candidates"][0]
    assert candidate == {
        "report_id": matching_id,
        "title": "Potentially similar report",
        "status": "pending",
        "similarity": 0.91,
    }
    assert sent["location_id"] == location_id
    assert sent["query"]["title"] == "Broken synthetic classroom fan"
    assert sent["query"]["description"] == "The synthetic classroom fan does not rotate."
    assert [item["report_id"] for item in sent["candidates"]] == [matching_id]
    assert "student_id" not in sent and "user_id" not in sent
    assert _count(database, DetectionLog) == 1
    with database.session() as session:
        log = session.scalar(select(DetectionLog))
        assert log.user_id == student_id
        assert log.report_id is None
        assert log.output == [{"report_id": matching_id, "similarity": 0.91}]
        assert "synthetic classroom fan" not in log.input_reference
        assert "description" not in str(log.output)


def test_duplicate_check_includes_similarity_at_configured_threshold_boundary(test_database):
    database, ids = _setup(test_database)
    student_id, _, _, location_id, matching_id, _, _ = ids

    def handler(_request):
        return httpx.Response(
            200, json={"candidates": [{"report_id": matching_id, "similarity": 0.70}]}
        )

    with TestClient(_app(database, handler)) as client:
        response = client.post(
            "/api/v1/reports/duplicate-check",
            headers=_headers(student_id),
            json={
                "title": "Synthetic threshold test",
                "description": "Synthetic threshold description.",
                "location_id": location_id,
            },
        )

    assert response.status_code == 200
    assert response.json()["available"] is True
    assert response.json()["candidates"][0]["similarity"] == 0.70


def test_duplicate_check_requires_authentication_and_admin_can_read_logs(test_database):
    database, ids = _setup(test_database)
    student_id, _, admin_id, location_id, matching_id, _, _ = ids

    def handler(_request):
        return httpx.Response(
            200, json={"candidates": [{"report_id": matching_id, "similarity": 0.8}]}
        )

    with TestClient(_app(database, handler)) as client:
        missing = client.post(
            "/api/v1/reports/duplicate-check",
            json={
                "title": "Test title",
                "description": "Synthetic text.",
                "location_id": location_id,
            },
        )
        client.post(
            "/api/v1/reports/duplicate-check",
            headers=_headers(student_id),
            json={
                "title": "Test title",
                "description": "Synthetic text.",
                "location_id": location_id,
            },
        )
        student_read = client.get("/api/v1/detection-logs", headers=_headers(student_id))
        admin_read = client.get("/api/v1/detection-logs", headers=_headers(admin_id))

    assert missing.status_code == 401
    assert student_read.status_code == 403
    assert admin_read.status_code == 200
    assert admin_read.json()["total"] == 1


def test_nlp_timeout_falls_back_and_report_creation_continues(test_database):
    database, ids = _setup(test_database)
    student_id, _, _, location_id, _, _, _ = ids

    def handler(_request):
        raise httpx.ReadTimeout("synthetic timeout")

    with TestClient(_app(database, handler)) as client:
        checked = client.post(
            "/api/v1/reports/duplicate-check",
            headers=_headers(student_id),
            json={
                "title": "Synthetic new issue",
                "description": "A synthetic report body.",
                "location_id": location_id,
            },
        )
        log_id = checked.json()["detection_log_id"]
        submitted = client.post(
            "/api/v1/reports",
            headers=_headers(student_id),
            json={
                "title": "Synthetic new issue",
                "description": "A synthetic report body.",
                "location_id": location_id,
                "category": "facility",
                "detection_log_id": log_id,
            },
        )

    assert checked.status_code == 200
    assert checked.json()["available"] is False
    assert submitted.status_code == 201
    assert _count(database, Report) == 4
    assert _count(database, ReportHistory) == 1
    with database.session() as session:
        log = session.get(DetectionLog, log_id)
        assert log.outcome == "timeout"
        assert log.report_id == submitted.json()["id"]


def test_malformed_nlp_response_is_safely_logged_and_report_can_be_submitted(test_database):
    database, ids = _setup(test_database)
    student_id, _, _, location_id, _, _, _ = ids

    def handler(_request):
        return httpx.Response(200, json={"candidates": [{"report_id": 999999, "similarity": 0.9}]})

    with TestClient(_app(database, handler)) as client:
        checked = client.post(
            "/api/v1/reports/duplicate-check",
            headers=_headers(student_id),
            json={
                "title": "Synthetic issue",
                "description": "Synthetic body content.",
                "location_id": location_id,
            },
        )
        submitted = client.post(
            "/api/v1/reports",
            headers=_headers(student_id),
            json={
                "title": "Synthetic issue",
                "description": "Synthetic body content.",
                "location_id": location_id,
                "category": "facility",
                "detection_log_id": checked.json()["detection_log_id"],
            },
        )

    assert checked.status_code == 200
    assert checked.json()["available"] is False
    assert submitted.status_code == 201
    with database.session() as session:
        log = session.scalar(select(DetectionLog))
        assert log.outcome == "invalid_response"
        assert log.report_id == submitted.json()["id"]


def test_detection_log_from_another_user_cannot_be_associated_and_report_rolls_back(test_database):
    database, ids = _setup(test_database)
    student_id, other_id, _, location_id, _, _, _ = ids
    with database.transaction() as session:
        log = DetectionLog(
            user_id=other_id,
            input_reference="synthetic-ref",
            output=[],
            version="tfidf-cosine-v1",
            threshold=0.70,
            outcome="unavailable",
        )
        session.add(log)
        session.flush()
        log_id = log.id

    with TestClient(
        _app(database, lambda _request: httpx.Response(200, json={"candidates": []}))
    ) as client:
        response = client.post(
            "/api/v1/reports",
            headers=_headers(student_id),
            json={
                "title": "Synthetic attempted report",
                "description": "This report must roll back.",
                "location_id": location_id,
                "category": "facility",
                "detection_log_id": log_id,
            },
        )

    assert response.status_code == 404
    assert _count(database, Report) == 3
    assert _count(database, ReportHistory) == 0


def test_report_history_failure_rolls_back_report_and_detection_log_association(test_database):
    database, ids = _setup(test_database)
    student_id, _, _, location_id, _, _, _ = ids
    with database.transaction() as session:
        log = DetectionLog(
            user_id=student_id,
            input_reference="synthetic-rollback-ref",
            output=[],
            version="tfidf-cosine-v1",
            threshold=0.70,
            outcome="unavailable",
        )
        session.add(log)
        session.flush()
        log_id = log.id

    def fail_history_insert(_mapper, _connection, _history):
        raise SQLAlchemyError("synthetic history failure")

    event.listen(ReportHistory, "before_insert", fail_history_insert)
    try:
        with TestClient(
            _app(database, lambda _request: httpx.Response(200, json={"candidates": []}))
        ) as client:
            response = client.post(
                "/api/v1/reports",
                headers=_headers(student_id),
                json={
                    "title": "Synthetic transactional report",
                    "description": "Synthetic transaction test body.",
                    "location_id": location_id,
                    "category": "facility",
                    "detection_log_id": log_id,
                },
            )
    finally:
        event.remove(ReportHistory, "before_insert", fail_history_insert)

    assert response.status_code == 503
    assert _count(database, Report) == 3
    assert _count(database, ReportHistory) == 0
    with database.session() as session:
        assert session.get(DetectionLog, log_id).report_id is None


def test_disabled_nlp_does_not_call_service_or_create_linkable_detection_log(test_database):
    database, ids = _setup(test_database)
    student_id, _, _, location_id, _, _, _ = ids
    settings = Settings(
        _env_file=None,
        app_env="test",
        database_url=database._settings.database_url,
        auth_jwt_secret=TEST_SECRET,
        nlp_processing_enabled=False,
    )
    app = create_app(settings)
    app.state.nlp_http_client = httpx.Client(
        transport=httpx.MockTransport(lambda _request: (_ for _ in ()).throw(AssertionError()))
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/reports/duplicate-check",
            headers=_headers(student_id),
            json={
                "title": "Synthetic issue",
                "description": "Synthetic report body.",
                "location_id": location_id,
            },
        )

    assert response.status_code == 200
    assert response.json() == {
        "available": False,
        "detection_log_id": None,
        "message": "Duplicate checking is unavailable.",
        "candidates": [],
    }
    assert _count(database, DetectionLog) == 0
