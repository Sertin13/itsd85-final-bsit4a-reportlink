from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.auth.tokens import create_access_token
from app.config import Settings
from app.main import create_app
from app.models import Location, Report, ReportHistory, User

TEST_SECRET = "synthetic-report-test-signing-key-at-least-64-bytes-long"


def _settings(test_database):
    database, _ = test_database
    return Settings(
        _env_file=None,
        app_env="test",
        database_url=database._settings.database_url,
        auth_jwt_secret=TEST_SECRET,
    )


def _user(test_database, *, role="student", email="student@example.com"):
    database, _ = test_database
    with database.transaction() as session:
        user = User(
            name="Synthetic User", email=email, password_hash="synthetic-test-hash", role=role
        )
        session.add(user)
        session.flush()
        return user.id


def _location(test_database, *, building="North Hall", room="101"):
    database, _ = test_database
    with database.transaction() as session:
        location = Location(building=building, room=room)
        session.add(location)
        session.flush()
        return location.id


def _headers(user_id):
    token = create_access_token(
        user_id, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    return {"Authorization": f"Bearer {token}"}


def _create_report(test_database, *, user_id, location_id, status="pending", title="Broken fan"):
    database, _ = test_database
    with database.transaction() as session:
        report = Report(
            user_id=user_id,
            location_id=location_id,
            title=title,
            description="The ceiling fan is not working.",
            status=status,
        )
        session.add(report)
        session.flush()
        session.add(
            ReportHistory(
                report_id=report.id,
                changed_by=user_id,
                previous_status=None,
                status=status,
            )
        )
        session.flush()
        return report.id


def _count(test_database, model):
    database, _ = test_database
    with database.session() as session:
        return session.scalar(select(func.count()).select_from(model))


def test_create_report_assigns_authenticated_owner_pending_status_and_initial_history(
    test_database,
):
    student_id = _user(test_database)
    location_id = _location(test_database)
    client = TestClient(create_app(_settings(test_database)))

    response = client.post(
        "/api/v1/reports",
        headers=_headers(student_id),
        json={
            "title": "  Broken classroom fan  ",
            "description": "  The ceiling fan is not working.  ",
            "location_id": location_id,
            "category": "appliance",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["user_id"] == student_id
    assert body["location_id"] == location_id
    assert body["category"] == "appliance"
    assert body["title"] == "Broken classroom fan"
    assert body["description"] == "The ceiling fan is not working."
    assert body["status"] == "pending"
    assert body["created_at"] and body["updated_at"]
    assert response.headers["location"] == f"/api/v1/reports/{body['id']}"
    assert _count(test_database, Report) == 1
    assert _count(test_database, ReportHistory) == 1
    database, _ = test_database
    with database.session() as session:
        history = session.scalar(select(ReportHistory))
        assert history.report_id == body["id"]
        assert history.changed_by == student_id
        assert history.previous_status is None
        assert history.status == "pending"


def test_report_creation_requires_authentication_and_denies_admin_under_proposed_policy(
    test_database,
):
    _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    location_id = _location(test_database)
    client = TestClient(create_app(_settings(test_database)))
    payload = {
        "title": "Broken classroom fan",
        "description": "The ceiling fan is not working.",
        "location_id": location_id,
        "category": "facility",
    }

    missing = client.post("/api/v1/reports", json=payload)
    invalid = client.post(
        "/api/v1/reports", headers={"Authorization": "Bearer invalid"}, json=payload
    )
    admin = client.post("/api/v1/reports", headers=_headers(admin_id), json=payload)

    assert missing.status_code == invalid.status_code == 401
    assert admin.status_code == 403
    assert admin.json()["error"]["code"] == "FORBIDDEN"
    assert _count(test_database, Report) == _count(test_database, ReportHistory) == 0


def test_report_creation_rejects_invalid_fields_and_unknown_fields(test_database):
    student_id = _user(test_database)
    location_id = _location(test_database)
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(student_id)
    valid = {
        "title": "Broken classroom fan",
        "description": "The ceiling fan is not working.",
        "location_id": location_id,
        "category": "facility",
    }
    cases = [
        ({**valid, "title": "  "}, "empty title"),
        ({**valid, "title": "Tiny"}, "short title"),
        ({**valid, "title": "T" * 151}, "long title"),
        ({**valid, "description": "short"}, "short description"),
        ({**valid, "description": "D" * 2001}, "long description"),
        ({**valid, "location_id": 0}, "invalid location id"),
        ({**valid, "location_id": 999999}, "unknown location"),
        ({**valid, "user_id": 999999}, "ownership mass assignment"),
        ({**valid, "status": "resolved"}, "status mass assignment"),
        ({**valid, "created_at": "2020-01-01T00:00:00Z"}, "timestamp mass assignment"),
    ]

    for payload, label in cases:
        response = client.post("/api/v1/reports", headers=headers, json=payload)
        assert response.status_code == 400, label
        assert response.json()["error"]["code"] == "VALIDATION_ERROR", label
        assert "password_hash" not in response.text, label

    missing_field = client.post(
        "/api/v1/reports",
        headers=headers,
        json={"title": "Broken classroom fan", "location_id": location_id},
    )
    assert missing_field.status_code == 400
    assert _count(test_database, Report) == _count(test_database, ReportHistory) == 0

    missing_detection_log = client.post(
        "/api/v1/reports",
        headers=headers,
        json={**valid, "detection_log_id": 10},
    )
    assert missing_detection_log.status_code == 404
    assert _count(test_database, Report) == _count(test_database, ReportHistory) == 0


def test_report_list_scopes_students_and_supports_documented_filters_and_pagination(
    test_database,
):
    student_id = _user(test_database)
    other_id = _user(test_database, email="other@example.com")
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    first_location = _location(test_database)
    second_location = _location(test_database, building="South Hall", room="202")
    _create_report(
        test_database,
        user_id=student_id,
        location_id=first_location,
        title="Broken classroom fan",
    )
    _create_report(
        test_database,
        user_id=student_id,
        location_id=second_location,
        title="Leaking sink",
        status="in_progress",
    )
    _create_report(
        test_database,
        user_id=other_id,
        location_id=first_location,
        title="Other student's report",
    )
    client = TestClient(create_app(_settings(test_database)))

    own = client.get("/api/v1/reports", headers=_headers(student_id), params={"page_size": 1})
    filtered = client.get(
        "/api/v1/reports",
        headers=_headers(student_id),
        params={"status": "in_progress", "location_id": second_location, "search": "sink"},
    )
    admin = client.get("/api/v1/reports", headers=_headers(admin_id), params={"page_size": 100})

    assert own.status_code == 200
    assert own.json()["total"] == 2
    assert len(own.json()["items"]) == 1
    assert own.json()["page"] == 1 and own.json()["page_size"] == 1
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["title"] == "Leaking sink"
    assert admin.status_code == 200 and admin.json()["total"] == 3
    assert all("password_hash" not in item for item in admin.json()["items"])


def test_student_search_filters_and_pagination_never_reveal_other_report_counts(test_database):
    student_id = _user(test_database)
    other_id = _user(test_database, email="other@example.com")
    location_id = _location(test_database)
    _create_report(
        test_database,
        user_id=other_id,
        location_id=location_id,
        title="Private laboratory water leak",
        status="resolved",
    )
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(student_id)

    responses = (
        client.get(
            "/api/v1/reports",
            headers=headers,
            params={"search": "private laboratory"},
        ),
        client.get(
            "/api/v1/reports",
            headers=headers,
            params={"status": "resolved", "location_id": location_id},
        ),
        client.get(
            "/api/v1/reports",
            headers=headers,
            params={"page": 2, "page_size": 1, "sort_by": "title"},
        ),
    )

    assert all(response.status_code == 200 for response in responses)
    assert all(response.json()["total"] == 0 for response in responses)
    assert all(response.json()["items"] == [] for response in responses)
    assert all(response.json()["total_pages"] == 0 for response in responses)


def test_report_search_treats_sql_like_input_as_literal(test_database):
    student_id = _user(test_database)
    location_id = _location(test_database)
    _create_report(
        test_database,
        user_id=student_id,
        location_id=location_id,
        title="Broken fan ' OR 1=1 --",
    )
    _create_report(
        test_database,
        user_id=student_id,
        location_id=location_id,
        title="Unrelated light",
    )
    client = TestClient(create_app(_settings(test_database)))

    response = client.get(
        "/api/v1/reports",
        headers=_headers(student_id),
        params={"search": "' OR 1=1 --"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["title"] == "Broken fan ' OR 1=1 --"


def test_report_list_rejects_invalid_query_values(test_database):
    student_id = _user(test_database)
    client = TestClient(create_app(_settings(test_database)))

    for params in (
        {"page": 0},
        {"page_size": 101},
        {"status": "archived"},
        {"location_id": 0},
        {"search": "s" * 2001},
        {"sort_by": "password_hash"},
        {"sort_order": "sideways"},
    ):
        response = client.get("/api/v1/reports", headers=_headers(student_id), params=params)
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_page_beyond_available_results_returns_empty_without_large_offset_failure(test_database):
    student_id = _user(test_database)
    client = TestClient(create_app(_settings(test_database)))
    page = 10**50

    response = client.get(
        "/api/v1/reports",
        headers=_headers(student_id),
        params={"page": page, "page_size": 100},
    )

    assert response.status_code == 200
    assert response.json() == {
        "items": [],
        "page": page,
        "page_size": 100,
        "total": 0,
        "total_pages": 0,
    }


def test_report_detail_is_owner_or_admin_only_and_hides_other_users_report(test_database):
    student_id = _user(test_database)
    other_id = _user(test_database, email="other@example.com")
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    location_id = _location(test_database)
    report_id = _create_report(test_database, user_id=student_id, location_id=location_id)
    client = TestClient(create_app(_settings(test_database)))

    owner = client.get(f"/api/v1/reports/{report_id}", headers=_headers(student_id))
    other = client.get(f"/api/v1/reports/{report_id}", headers=_headers(other_id))
    admin = client.get(f"/api/v1/reports/{report_id}", headers=_headers(admin_id))
    missing = client.get("/api/v1/reports/999999", headers=_headers(student_id))
    invalid = client.get("/api/v1/reports/0", headers=_headers(student_id))

    assert owner.status_code == admin.status_code == 200
    assert owner.json()["id"] == report_id
    assert set(owner.json()) == {
        "id",
        "user_id",
        "location_id",
        "category",
        "title",
        "description",
        "status",
        "created_at",
        "updated_at",
    }
    assert other.status_code == missing.status_code == 404
    assert invalid.status_code == 400
    assert "password_hash" not in owner.text


def test_student_can_update_only_own_pending_report_and_cannot_mass_assign(test_database):
    student_id = _user(test_database)
    other_id = _user(test_database, email="other@example.com")
    location_id = _location(test_database)
    other_location = _location(test_database, building="South Hall", room="202")
    report_id = _create_report(test_database, user_id=student_id, location_id=location_id)
    client = TestClient(create_app(_settings(test_database)))
    database, _ = test_database
    with database.session() as session:
        initial_updated_at = session.get(Report, report_id).updated_at

    updated = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(student_id),
        json={"title": "Defective ceiling fan", "location_id": other_location},
    )
    cross_user = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(other_id),
        json={"title": "Unauthorized change"},
    )
    forged_owner = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(student_id),
        json={"user_id": other_id},
    )
    forbidden_status = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(student_id),
        json={"status": "resolved"},
    )
    empty_patch = client.patch(
        f"/api/v1/reports/{report_id}", headers=_headers(student_id), json={}
    )

    assert updated.status_code == 200
    assert updated.json()["title"] == "Defective ceiling fan"
    assert updated.json()["location_id"] == other_location
    assert (
        datetime.fromisoformat(updated.json()["updated_at"].replace("Z", "+00:00"))
        > initial_updated_at
    )
    assert cross_user.status_code == 404
    assert (
        forged_owner.status_code == forbidden_status.status_code == empty_patch.status_code == 400
    )
    database, _ = test_database
    with database.session() as session:
        report = session.get(Report, report_id)
        assert report.user_id == student_id
        assert report.status == "pending"


def test_student_cannot_edit_non_pending_report_but_admin_can_edit_without_status_change(
    test_database,
):
    student_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    location_id = _location(test_database)
    report_id = _create_report(
        test_database, user_id=student_id, location_id=location_id, status="resolved"
    )
    client = TestClient(create_app(_settings(test_database)))

    student = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(student_id),
        json={"description": "Still a valid facility concern."},
    )
    admin = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(admin_id),
        json={"description": "Administrator correction to the report."},
    )

    assert student.status_code == 409
    assert admin.status_code == 200
    assert admin.json()["status"] == "resolved"
    assert admin.json()["description"] == "Administrator correction to the report."


def test_update_rejects_invalid_location_and_invalid_report_fields(test_database):
    student_id = _user(test_database)
    location_id = _location(test_database)
    report_id = _create_report(test_database, user_id=student_id, location_id=location_id)
    client = TestClient(create_app(_settings(test_database)))

    invalid_location = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(student_id),
        json={"location_id": 999999},
    )
    invalid_title = client.patch(
        f"/api/v1/reports/{report_id}",
        headers=_headers(student_id),
        json={"title": "   "},
    )
    invalid_updates = [
        {"title": None},
        {"description": None},
        {"location_id": None},
        {"user_id": 999999},
        {"status": "resolved"},
        {"created_at": "2020-01-01T00:00:00Z"},
        {"updated_at": "2020-01-01T00:00:00Z"},
        {"detection_logs": []},
    ]
    invalid_responses = [
        client.patch(
            f"/api/v1/reports/{report_id}",
            headers=_headers(student_id),
            json=payload,
        )
        for payload in invalid_updates
    ]

    assert invalid_location.status_code == invalid_title.status_code == 400
    assert all(response.status_code == 400 for response in invalid_responses)
    assert _count(test_database, ReportHistory) == 1
    database, _ = test_database
    with database.session() as session:
        report = session.get(Report, report_id)
        assert report.title == "Broken fan"
        assert report.location_id == location_id
        assert report.status == "pending"


def test_report_and_initial_history_roll_back_together_on_history_insert_failure(test_database):
    student_id = _user(test_database)
    location_id = _location(test_database)
    database, engine = test_database
    with engine.begin() as connection:
        connection.exec_driver_sql("DROP TRIGGER IF EXISTS reject_report_history ON report_history")
        connection.exec_driver_sql(
            """
            CREATE OR REPLACE FUNCTION reject_report_history_insert() RETURNS trigger AS $$
            BEGIN
                RAISE EXCEPTION 'synthetic history failure';
            END;
            $$ LANGUAGE plpgsql
            """
        )
        connection.exec_driver_sql(
            "CREATE TRIGGER reject_report_history BEFORE INSERT ON report_history "
            "FOR EACH ROW EXECUTE FUNCTION reject_report_history_insert()"
        )
    try:
        client = TestClient(create_app(_settings(test_database)))
        response = client.post(
            "/api/v1/reports",
            headers=_headers(student_id),
            json={
                "title": "Broken classroom fan",
                "description": "The ceiling fan is not working.",
                "location_id": location_id,
                "category": "facility",
            },
        )

        assert response.status_code == 503
        assert response.json()["error"]["code"] == "HTTP_ERROR"
        assert "synthetic history failure" not in response.text
        assert _count(test_database, Report) == _count(test_database, ReportHistory) == 0
    finally:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "DROP TRIGGER IF EXISTS reject_report_history ON report_history"
            )
            connection.exec_driver_sql("DROP FUNCTION IF EXISTS reject_report_history_insert()")
