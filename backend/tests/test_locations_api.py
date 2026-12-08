from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.auth.tokens import create_access_token
from app.config import Settings
from app.main import create_app
from app.models import Location, Report, ReportHistory, User

TEST_SECRET = "synthetic-location-test-signing-key-at-least-64-bytes-long"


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


def _report(test_database, *, user_id, location_id):
    database, _ = test_database
    with database.transaction() as session:
        report = Report(
            user_id=user_id,
            location_id=location_id,
            title="Broken classroom fan",
            description="The ceiling fan is not working.",
            status="pending",
        )
        session.add(report)
        session.flush()
        session.add(
            ReportHistory(
                report_id=report.id,
                changed_by=user_id,
                previous_status=None,
                status="pending",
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


def test_location_reads_require_authentication(test_database):
    location_id = _location(test_database)
    client = TestClient(create_app(_settings(test_database)))

    listing = client.get("/api/v1/locations")
    detail = client.get(f"/api/v1/locations/{location_id}")
    creation = client.post("/api/v1/locations", json={"building": "West Hall", "room": "303"})

    assert listing.status_code == detail.status_code == creation.status_code == 401
    assert listing.json()["error"]["code"] == "UNAUTHENTICATED"
    assert detail.json()["error"]["code"] == "UNAUTHENTICATED"
    assert creation.json()["error"]["code"] == "UNAUTHENTICATED"


def test_student_can_list_and_read_locations(test_database):
    student_id = _user(test_database)
    first_id = _location(test_database, building="North Hall", room="202")
    _location(test_database, building="South Hall", room="101")
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(student_id)

    listing = client.get(
        "/api/v1/locations",
        headers=headers,
        params={"search": "north", "sort_by": "building", "sort_order": "asc"},
    )
    detail = client.get(f"/api/v1/locations/{first_id}", headers=headers)

    assert listing.status_code == 200
    assert listing.json()["total"] == 1
    assert listing.json()["items"][0]["id"] == first_id
    assert detail.status_code == 200
    assert detail.json()["building"] == "North Hall"
    assert set(detail.json()) == {"id", "building", "room", "created_at", "updated_at"}


def test_location_search_treats_sql_like_input_as_literal(test_database):
    student_id = _user(test_database)
    _location(test_database, building="North ' OR 1=1 -- Hall", room="101")
    _location(test_database, building="South Hall", room="202")
    client = TestClient(create_app(_settings(test_database)))

    response = client.get(
        "/api/v1/locations",
        headers=_headers(student_id),
        params={"search": "' OR 1=1 --"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["building"] == "North ' OR 1=1 -- Hall"


def test_student_cannot_create_update_or_delete_locations(test_database):
    student_id = _user(test_database)
    location_id = _location(test_database)
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(student_id)

    created = client.post(
        "/api/v1/locations",
        headers=headers,
        json={"building": "West Hall", "room": "303"},
    )
    updated = client.patch(
        f"/api/v1/locations/{location_id}", headers=headers, json={"room": "304"}
    )
    deleted = client.delete(f"/api/v1/locations/{location_id}", headers=headers)

    assert created.status_code == updated.status_code == deleted.status_code == 403
    assert all(
        response.json()["error"]["code"] == "FORBIDDEN" for response in (created, updated, deleted)
    )
    assert _count(test_database, Location) == 1


def test_admin_creates_trimmed_location_and_receives_location_header(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    client = TestClient(create_app(_settings(test_database)))

    response = client.post(
        "/api/v1/locations",
        headers=_headers(admin_id),
        json={"building": "  North Hall  ", "room": "  Room 101  "},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["building"] == "North Hall"
    assert body["room"] == "Room 101"
    assert body["created_at"] and body["updated_at"]
    assert response.headers["location"] == f"/api/v1/locations/{body['id']}"


def test_admin_location_create_rejects_invalid_and_protected_fields(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(admin_id)
    valid = {"building": "North Hall", "room": "Room 101"}
    cases = (
        ({"building": "North Hall"}, "missing room"),
        ({"building": "   ", "room": "Room 101"}, "blank building"),
        ({"building": "North Hall", "room": "  "}, "blank room"),
        ({"building": "B" * 151, "room": "Room 101"}, "long building"),
        ({"building": "North Hall", "room": "R" * 101}, "long room"),
        ({"building": "North Hall", "room": "Room 101", "role": "admin"}, "role injection"),
        ({**valid, "id": 99}, "protected identifier"),
        ({**valid, "created_at": "2020-01-01T00:00:00Z"}, "protected timestamp"),
        ({**valid, "reports": []}, "relationship mass assignment"),
    )

    for payload, label in cases:
        response = client.post("/api/v1/locations", headers=headers, json=payload)
        assert response.status_code == 400, label
        assert response.json()["error"]["code"] == "VALIDATION_ERROR", label

    assert _count(test_database, Location) == 0


def test_duplicate_location_creation_after_trimming_returns_409(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(admin_id)
    first = client.post(
        "/api/v1/locations",
        headers=headers,
        json={"building": "North Hall", "room": "Room 101"},
    )
    duplicate = client.post(
        "/api/v1/locations",
        headers=headers,
        json={"building": "  North Hall ", "room": " Room 101  "},
    )

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "CONFLICT"
    assert _count(test_database, Location) == 1


def test_location_pair_comparison_remains_case_sensitive(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(admin_id)

    upper = client.post(
        "/api/v1/locations", headers=headers, json={"building": "North Hall", "room": "101"}
    )
    lower = client.post(
        "/api/v1/locations", headers=headers, json={"building": "north hall", "room": "101"}
    )

    assert upper.status_code == lower.status_code == 201
    assert _count(test_database, Location) == 2


def test_concurrent_duplicate_location_creation_has_one_winner(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(admin_id)
    payload = {"building": "North Hall", "room": "Room 101"}

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(
            executor.map(
                lambda _: client.post("/api/v1/locations", headers=headers, json=payload),
                range(2),
            )
        )

    assert sorted(response.status_code for response in responses) == [201, 409]
    assert _count(test_database, Location) == 1


def test_location_list_paginates_searches_sorts_and_handles_empty_large_page(test_database):
    student_id = _user(test_database)
    _location(test_database, building="South Hall", room="101")
    _location(test_database, building="North Hall", room="202")
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(student_id)

    page = client.get(
        "/api/v1/locations",
        headers=headers,
        params={"page": 1, "page_size": 1, "sort_by": "building", "sort_order": "asc"},
    )
    found = client.get("/api/v1/locations", headers=headers, params={"search": "202"})
    empty = client.get("/api/v1/locations", headers=headers, params={"search": "missing"})
    distant = client.get(
        "/api/v1/locations", headers=headers, params={"page": 10**50, "page_size": 100}
    )

    assert page.status_code == 200
    assert page.json()["total"] == 2 and page.json()["total_pages"] == 2
    assert len(page.json()["items"]) == 1 and page.json()["items"][0]["building"] == "North Hall"
    assert found.status_code == 200 and found.json()["total"] == 1
    assert empty.status_code == 200 and empty.json()["items"] == []
    assert distant.status_code == 200 and distant.json()["items"] == []


def test_location_list_rejects_invalid_parameters(test_database):
    student_id = _user(test_database)
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(student_id)

    for params in (
        {"page": 0},
        {"page_size": 101},
        {"search": "s" * 201},
        {"sort_by": "password_hash"},
        {"sort_order": "sideways"},
    ):
        response = client.get("/api/v1/locations", headers=headers, params=params)
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_location_detail_reports_invalid_and_missing_identifiers(test_database):
    student_id = _user(test_database)
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(student_id)

    invalid = client.get("/api/v1/locations/0", headers=headers)
    missing = client.get("/api/v1/locations/999999", headers=headers)

    assert invalid.status_code == 400
    assert missing.status_code == 404
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"
    assert missing.json()["error"]["code"] == "NOT_FOUND"

    too_large = client.get("/api/v1/locations/9223372036854775808", headers=headers)
    assert too_large.status_code == 400


def test_admin_location_update_trims_fields_and_preserves_referenced_report(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    student_id = _user(test_database)
    location_id = _location(test_database)
    report_id = _report(test_database, user_id=student_id, location_id=location_id)
    client = TestClient(create_app(_settings(test_database)))

    response = client.patch(
        f"/api/v1/locations/{location_id}",
        headers=_headers(admin_id),
        json={"building": "  East Hall  ", "room": "  404  "},
    )

    assert response.status_code == 200
    assert response.json()["id"] == location_id
    assert response.json()["building"] == "East Hall"
    assert response.json()["room"] == "404"
    database, _ = test_database
    with database.session() as session:
        report = session.get(Report, report_id)
        assert report.location_id == location_id
        assert report.location.building == "East Hall"


def test_location_update_rejects_empty_null_protected_unknown_and_missing(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    location_id = _location(test_database)
    client = TestClient(create_app(_settings(test_database)))
    headers = _headers(admin_id)
    invalid_payloads = ({}, {"building": None}, {"room": None}, {"id": 99}, {"reports": []})

    responses = [
        client.patch(f"/api/v1/locations/{location_id}", headers=headers, json=payload)
        for payload in invalid_payloads
    ]
    missing = client.patch("/api/v1/locations/999999", headers=headers, json={"room": "404"})
    invalid_length = client.patch(
        f"/api/v1/locations/{location_id}", headers=headers, json={"room": "R" * 101}
    )
    too_large = client.patch(
        "/api/v1/locations/9223372036854775808", headers=headers, json={"room": "404"}
    )

    assert all(response.status_code == 400 for response in responses)
    assert missing.status_code == 404
    assert invalid_length.status_code == 400
    assert too_large.status_code == 400
    assert _count(test_database, Location) == 1


def test_location_update_rejects_duplicate_pair_with_409(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    first_id = _location(test_database, building="North Hall", room="101")
    second_id = _location(test_database, building="South Hall", room="202")
    client = TestClient(create_app(_settings(test_database)))

    response = client.patch(
        f"/api/v1/locations/{second_id}",
        headers=_headers(admin_id),
        json={"building": "North Hall", "room": "101"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"
    database, _ = test_database
    with database.session() as session:
        assert session.get(Location, first_id).building == "North Hall"
        assert session.get(Location, second_id).building == "South Hall"


def test_admin_can_delete_unreferenced_location(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    location_id = _location(test_database)
    client = TestClient(create_app(_settings(test_database)))

    response = client.delete(f"/api/v1/locations/{location_id}", headers=_headers(admin_id))
    missing = client.get(f"/api/v1/locations/{location_id}", headers=_headers(admin_id))

    assert response.status_code == 204
    assert response.content == b""
    assert missing.status_code == 404


def test_referenced_location_delete_returns_409_and_preserves_report_and_history(test_database):
    admin_id = _user(test_database, role="admin", email="admin@example.com")
    student_id = _user(test_database)
    location_id = _location(test_database)
    report_id = _report(test_database, user_id=student_id, location_id=location_id)
    client = TestClient(create_app(_settings(test_database)))

    response = client.delete(f"/api/v1/locations/{location_id}", headers=_headers(admin_id))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"
    database, _ = test_database
    with database.session() as session:
        assert session.get(Location, location_id) is not None
        assert session.get(Report, report_id) is not None
        assert session.scalar(select(func.count()).select_from(ReportHistory)) == 1


def test_foreign_key_remains_final_guard_when_report_appears_after_reference_check(
    test_database,
):
    from sqlalchemy import event

    admin_id = _user(test_database, role="admin", email="admin@example.com")
    student_id = _user(test_database)
    location_id = _location(test_database)
    database, _ = test_database
    app = create_app(_settings(test_database))
    client = TestClient(app)
    api_engine = app.state.database.engine

    def add_concurrent_report(connection, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("DELETE FROM LOCATIONS"):
            with database.transaction() as session:
                session.add(
                    Report(
                        user_id=student_id,
                        location_id=location_id,
                        title="Concurrent synthetic report",
                        description="A report inserted after the preliminary reference check.",
                        status="pending",
                    )
                )

    event.listen(api_engine, "before_cursor_execute", add_concurrent_report)
    try:
        response = client.delete(f"/api/v1/locations/{location_id}", headers=_headers(admin_id))
    finally:
        event.remove(api_engine, "before_cursor_execute", add_concurrent_report)

    assert response.status_code == 409
    assert _count(test_database, Location) == _count(test_database, Report) == 1
