from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy import text as sql_text

from app.auth.tokens import create_access_token
from app.config import Settings
from app.main import create_app
from app.models import Location, Report, ReportHistory, User

TEST_SECRET = "synthetic-status-test-signing-key-at-least-64-bytes-long"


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


def _report(test_database, *, owner_id, status="pending"):
    database, _ = test_database
    with database.transaction() as session:
        location = Location(building="North Hall", room="101")
        session.add(location)
        session.flush()
        report = Report(
            user_id=owner_id,
            location_id=location.id,
            title="Broken classroom fan",
            description="The ceiling fan is not working.",
            status=status,
        )
        session.add(report)
        session.flush()
        session.add(
            ReportHistory(
                report_id=report.id,
                changed_by=owner_id,
                previous_status=None,
                status=status,
            )
        )
        session.flush()
        return report.id


def _headers(user_id):
    token = create_access_token(
        user_id, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    return {"Authorization": f"Bearer {token}"}


def _count(test_database, model):
    database, _ = test_database
    with database.session() as session:
        return session.scalar(select(func.count()).select_from(model))


def _report_state(test_database, report_id):
    database, _ = test_database
    with database.session() as session:
        report = session.get(Report, report_id)
        return report.status, report.updated_at


def test_status_change_requires_authentication_and_administrator_role(test_database):
    owner_id = _user(test_database)
    report_id = _report(test_database, owner_id=owner_id)
    client = TestClient(create_app(_settings(test_database)))

    missing = client.patch(f"/api/v1/reports/{report_id}/status", json={"status": "in_progress"})
    invalid = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers={"Authorization": "Bearer invalid"},
        json={"status": "in_progress"},
    )
    student = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=_headers(owner_id),
        json={"status": "in_progress"},
    )

    assert missing.status_code == invalid.status_code == 401
    assert student.status_code == 403
    assert student.json()["error"]["code"] == "FORBIDDEN"
    assert _report_state(test_database, report_id)[0] == "pending"
    assert _count(test_database, ReportHistory) == 1


def test_admin_status_transition_updates_report_and_appends_history(test_database):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id)
    client = TestClient(create_app(_settings(test_database)))

    response = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=_headers(admin_id),
        json={"status": "in_progress"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
    assert _report_state(test_database, report_id)[0] == "in_progress"
    database, _ = test_database
    with database.session() as session:
        entries = session.scalars(
            select(ReportHistory)
            .where(ReportHistory.report_id == report_id)
            .order_by(ReportHistory.timestamp, ReportHistory.id)
        ).all()
    assert len(entries) == 2
    assert (entries[1].changed_by, entries[1].previous_status, entries[1].status) == (
        admin_id,
        "pending",
        "in_progress",
    )


@pytest.mark.parametrize(
    ("initial_status", "requested_status"),
    (
        ("pending", "in_progress"),
        ("in_progress", "pending"),
        ("in_progress", "resolved"),
        ("resolved", "in_progress"),
    ),
)
def test_each_documented_allowed_transition_appends_history(
    test_database, initial_status, requested_status
):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id, status=initial_status)
    client = TestClient(create_app(_settings(test_database)))

    response = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=_headers(admin_id),
        json={"status": requested_status},
    )

    assert response.status_code == 200
    assert response.json()["status"] == requested_status
    database, _ = test_database
    with database.session() as session:
        entries = session.scalars(
            select(ReportHistory)
            .where(ReportHistory.report_id == report_id)
            .order_by(ReportHistory.timestamp, ReportHistory.id)
        ).all()
    assert len(entries) == 2
    assert entries[1].previous_status == initial_status
    assert entries[1].status == requested_status


@pytest.mark.parametrize(
    ("initial_status", "requested_status"),
    (("pending", "resolved"), ("resolved", "pending")),
)
def test_invalid_status_transitions_return_422_without_history(
    test_database, initial_status, requested_status
):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id, status=initial_status)
    client = TestClient(create_app(_settings(test_database)))

    response = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=_headers(admin_id),
        json={"status": requested_status},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "BUSINESS_RULE_VIOLATION"
    assert _report_state(test_database, report_id)[0] == initial_status
    assert _count(test_database, ReportHistory) == 1


def test_invalid_status_value_and_protected_fields_return_400(test_database):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id)
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(admin_id)

    invalid_value = client.patch(
        f"/api/v1/reports/{report_id}/status", headers=headers, json={"status": "closed"}
    )
    extra_field = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=headers,
        json={"status": "in_progress", "changed_by": owner_id},
    )
    missing_field = client.patch(f"/api/v1/reports/{report_id}/status", headers=headers, json={})

    assert invalid_value.status_code == extra_field.status_code == missing_field.status_code == 400
    assert _report_state(test_database, report_id)[0] == "pending"
    assert _count(test_database, ReportHistory) == 1


def test_same_status_is_noop_without_duplicate_history(test_database):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id)
    before = _report_state(test_database, report_id)
    client = TestClient(create_app(_settings(test_database)))

    response = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=_headers(admin_id),
        json={"status": "pending"},
    )

    assert response.status_code == 200
    assert _report_state(test_database, report_id) == before
    assert _count(test_database, ReportHistory) == 1


def test_status_change_to_missing_report_returns_404(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    client = TestClient(create_app(_settings(test_database)))

    response = client.patch(
        "/api/v1/reports/999999/status",
        headers=_headers(admin_id),
        json={"status": "in_progress"},
    )

    assert response.status_code == 404


def test_history_is_visible_to_owner_and_admin_without_staff_identity(test_database):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id)
    database, _ = test_database
    with database.transaction() as session:
        session.add(
            ReportHistory(
                report_id=report_id,
                changed_by=admin_id,
                previous_status="pending",
                status="in_progress",
            )
        )
    client = TestClient(create_app(_settings(test_database)))

    owner = client.get(f"/api/v1/reports/{report_id}/history", headers=_headers(owner_id))
    admin = client.get(f"/api/v1/reports/{report_id}/history", headers=_headers(admin_id))

    assert owner.status_code == admin.status_code == 200
    for response in (owner, admin):
        entries = response.json()["items"]
        assert [entry["status"] for entry in entries] == ["pending", "in_progress"]
        assert entries[0]["previous_status"] is None
        assert entries[1]["previous_status"] == "pending"
        assert all(
            set(entry) == {"id", "report_id", "previous_status", "status", "timestamp"}
            for entry in entries
        )
        assert all(entry["report_id"] == report_id for entry in entries)


def test_history_hides_another_students_report_as_not_found(test_database):
    owner_id = _user(test_database)
    other_id = _user(test_database, email="other@example.com")
    report_id = _report(test_database, owner_id=owner_id)
    client = TestClient(create_app(_settings(test_database)))

    response = client.get(f"/api/v1/reports/{report_id}/history", headers=_headers(other_id))

    assert response.status_code == 404
    assert _count(test_database, ReportHistory) == 1


def test_history_requires_authentication_and_handles_missing_report(test_database):
    owner_id = _user(test_database)
    report_id = _report(test_database, owner_id=owner_id)
    client = TestClient(create_app(_settings(test_database)))

    missing_auth = client.get(f"/api/v1/reports/{report_id}/history")
    invalid_auth = client.get(
        f"/api/v1/reports/{report_id}/history",
        headers={"Authorization": "Bearer invalid"},
    )
    missing_report = client.get("/api/v1/reports/999999/history", headers=_headers(owner_id))

    assert missing_auth.status_code == invalid_auth.status_code == 401
    assert missing_report.status_code == 404


def test_status_and_history_openapi_match_contract():
    client = TestClient(create_app(Settings(_env_file=None, app_version="test-version")))

    openapi = client.get("/api/openapi.json").json()
    status = openapi["paths"]["/api/v1/reports/{id}/status"]["patch"]
    history = openapi["paths"]["/api/v1/reports/{id}/history"]["get"]

    assert status["operationId"] == "change_status"
    assert history["operationId"] == "report_history"
    assert set(status["responses"]) == {
        "200",
        "400",
        "401",
        "403",
        "404",
        "422",
        "500",
        "503",
    }
    assert set(history["responses"]) == {"200", "400", "401", "404", "500", "503"}
    assert "422" in status["responses"]
    assert "400" in status["responses"] and "403" in status["responses"]
    assert "404" in history["responses"] and "401" in history["responses"]
    assert status["security"] and history["security"]
    assert "422" not in history["responses"]
    body_schema = status["requestBody"]["content"]["application/json"]["schema"]
    assert body_schema["$ref"].endswith("/StatusChange")
    status_schema = openapi["components"]["schemas"]["StatusChange"]
    assert status_schema["properties"]["status"]["enum"] == [
        "pending",
        "in_progress",
        "resolved",
    ]
    assert status_schema["additionalProperties"] is False
    history_schema = openapi["components"]["schemas"]["History"]
    assert set(history_schema["properties"]) == {
        "id",
        "report_id",
        "previous_status",
        "status",
        "timestamp",
    }


def test_failed_history_insert_rolls_back_status_change(test_database):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id)
    database, engine = test_database
    with engine.begin() as connection:
        connection.execute(
            sql_text(
                """
                CREATE FUNCTION reject_status_history_insert() RETURNS trigger AS $$
                BEGIN
                    IF NEW.status = 'in_progress' THEN
                        RAISE EXCEPTION 'synthetic history write failure';
                    END IF;
                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql
                """
            )
        )
        connection.exec_driver_sql(
            """CREATE TRIGGER reject_status_history
            BEFORE INSERT ON report_history
            FOR EACH ROW EXECUTE FUNCTION reject_status_history_insert()"""
        )
    client = TestClient(create_app(_settings(test_database)))

    try:
        response = client.patch(
            f"/api/v1/reports/{report_id}/status",
            headers=_headers(admin_id),
            json={"status": "in_progress"},
        )
        assert response.status_code == 503
        assert "synthetic history write failure" not in response.text
        assert _report_state(test_database, report_id)[0] == "pending"
        assert _count(test_database, ReportHistory) == 1
    finally:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "DROP TRIGGER IF EXISTS reject_status_history ON report_history"
            )
            connection.exec_driver_sql("DROP FUNCTION IF EXISTS reject_status_history_insert()")


def test_concurrent_status_changes_serialize_and_revalidate_transition(test_database):
    owner_id = _user(test_database)
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    report_id = _report(test_database, owner_id=owner_id, status="in_progress")
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(admin_id)
    barrier = Barrier(2)

    def change(status):
        barrier.wait(timeout=5)
        return client.patch(
            f"/api/v1/reports/{report_id}/status", headers=headers, json={"status": status}
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(change, ("pending", "resolved")))

    assert sorted(response.status_code for response in responses) == [200, 422]
    database, _ = test_database
    with database.session() as session:
        report = session.get(Report, report_id)
        entries = session.scalars(
            select(ReportHistory)
            .where(ReportHistory.report_id == report_id)
            .order_by(ReportHistory.timestamp, ReportHistory.id)
        ).all()
    assert report.status in {"pending", "resolved"}
    assert len(entries) == 2
    assert entries[1].previous_status == "in_progress"
    assert entries[1].status == report.status
