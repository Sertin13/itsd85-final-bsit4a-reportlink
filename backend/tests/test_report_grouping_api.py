from fastapi.testclient import TestClient
from sqlalchemy import select

from app.auth.tokens import create_access_token
from app.config import Settings
from app.main import create_app
from app.models import Location, Report, ReportHistory, User

TEST_SECRET = "synthetic-report-grouping-signing-key-at-least-64-bytes-long"


def _user(test_database, *, name, role="student", email=None):
    database, _ = test_database
    with database.transaction() as session:
        user = User(
            name=name,
            email=email or f"{name.lower().replace(' ', '.')}@example.com",
            password_hash="synthetic-test-hash",
            role=role,
        )
        session.add(user)
        session.flush()
        return user.id


def _location(test_database, *, building, room):
    database, _ = test_database
    with database.transaction() as session:
        location = Location(building=building, room=room)
        session.add(location)
        session.flush()
        return location.id


def _report(test_database, *, user_id, location_id, title, category, status="pending"):
    database, _ = test_database
    with database.transaction() as session:
        report = Report(
            user_id=user_id,
            location_id=location_id,
            title=title,
            description=f"Synthetic description for {title}.",
            category=category,
            status=status,
        )
        session.add(report)
        session.flush()
        report_id = report.id
        session.add(
            ReportHistory(
                report_id=report_id,
                changed_by=user_id,
                previous_status=None,
                status=status,
            )
        )
        return report_id


def _client(test_database):
    database, _ = test_database
    return TestClient(
        create_app(
            Settings(
                _env_file=None,
                app_env="test",
                database_url=database._settings.database_url,
                auth_jwt_secret=TEST_SECRET,
            )
        )
    )


def _headers(user_id):
    token = create_access_token(
        user_id, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    return {"Authorization": f"Bearer {token}"}


def test_report_create_requires_a_supported_category_and_returns_it(test_database):
    student_id = _user(test_database, name="Student One")
    location_id = _location(test_database, building="IT Building", room="Room 3")
    client = _client(test_database)
    headers = _headers(student_id)
    base = {
        "title": "Air conditioner broken",
        "description": "The air conditioner is no longer cooling.",
        "location_id": location_id,
    }

    missing = client.post("/api/v1/reports", headers=headers, json=base)
    created = client.post(
        "/api/v1/reports", headers=headers, json={**base, "category": "appliance"}
    )
    unsupported = client.post(
        "/api/v1/reports", headers=headers, json={**base, "category": "unrecognized"}
    )
    null_category = client.post("/api/v1/reports", headers=headers, json={**base, "category": None})

    assert missing.status_code == 400
    assert created.status_code == 201
    assert created.json()["category"] == "appliance"
    assert unsupported.status_code == null_category.status_code == 400


def test_location_groups_are_keyed_by_location_id_and_count_category_subgroups(test_database):
    student_a = _user(test_database, name="Student A")
    student_b = _user(test_database, name="Student B")
    student_c = _user(test_database, name="Student C")
    admin = _user(test_database, name="Campus Admin", role="admin")
    room_three_it = _location(test_database, building="IT Building", room="Room 3")
    room_four_it = _location(test_database, building="IT Building", room="Room 4")
    room_three_library = _location(test_database, building="Library", room="Room 3")

    _report(
        test_database,
        user_id=student_a,
        location_id=room_three_it,
        title="Broken air conditioner",
        category="appliance",
    )
    _report(
        test_database,
        user_id=student_b,
        location_id=room_three_it,
        title="Fan not working",
        category="appliance",
    )
    _report(
        test_database,
        user_id=student_c,
        location_id=room_three_it,
        title="Broken light",
        category="electrical",
    )
    _report(
        test_database,
        user_id=student_a,
        location_id=room_four_it,
        title="Leaking tap",
        category="plumbing",
    )
    _report(
        test_database,
        user_id=student_b,
        location_id=room_three_library,
        title="Damaged chair",
        category="furniture",
    )

    client = _client(test_database)
    response = client.get("/api/v1/reports/groups", headers=_headers(admin))

    assert response.status_code == 200
    body = response.json()
    groups = {group["location_id"]: group for group in body["items"]}
    assert set(groups) == {room_three_it, room_four_it, room_three_library}
    it_room_three = groups[room_three_it]
    assert it_room_three["building"] == "IT Building"
    assert it_room_three["room"] == "Room 3"
    assert it_room_three["report_count"] == 3
    assert {item["category"]: item["report_count"] for item in it_room_three["categories"]} == {
        "appliance": 2,
        "electrical": 1,
    }
    assert groups[room_four_it]["report_count"] == 1
    assert groups[room_three_library]["report_count"] == 1

    appliance_page = client.get(
        f"/api/v1/reports/groups/{room_three_it}/categories/appliance?page=1&page_size=1",
        headers=_headers(admin),
    )
    assert appliance_page.status_code == 200
    assert appliance_page.json()["total"] == 2
    assert appliance_page.json()["total_pages"] == 2
    assert appliance_page.json()["items"][0]["reporter_name"] in {"Student A", "Student B"}


def test_group_routes_are_admin_only_and_category_filters_stay_authorized(test_database):
    student = _user(test_database, name="Student Owner")
    admin = _user(test_database, name="Campus Admin", role="admin")
    location_id = _location(test_database, building="Science Hall", room="3")
    report_id = _report(
        test_database,
        user_id=student,
        location_id=location_id,
        title="Broken outlet",
        category="electrical",
    )
    client = _client(test_database)

    assert client.get("/api/v1/reports/groups").status_code == 401
    assert client.get("/api/v1/reports/groups", headers=_headers(student)).status_code == 403
    assert (
        client.get(
            f"/api/v1/reports/groups/{location_id}/categories/electrical",
            headers=_headers(student),
        ).status_code
        == 403
    )

    filtered = client.get("/api/v1/reports?category=electrical", headers=_headers(admin))
    detail = client.get(f"/api/v1/reports/{report_id}", headers=_headers(student))
    assert filtered.status_code == 200
    assert [item["id"] for item in filtered.json()["items"]] == [report_id]
    assert filtered.json()["items"][0]["category"] == "electrical"
    assert detail.status_code == 200
    assert detail.json()["category"] == "electrical"


def test_group_counts_and_pages_reflect_search_status_category_filters(test_database):
    student = _user(test_database, name="Student Owner")
    admin = _user(test_database, name="Campus Admin", role="admin")
    room_a = _location(test_database, building="Engineering", room="Room 1")
    room_b = _location(test_database, building="Engineering", room="Room 2")
    room_c = _location(test_database, building="Engineering", room="Room 3")
    _report(
        test_database,
        user_id=student,
        location_id=room_a,
        title="Desk damaged",
        category="furniture",
    )
    _report(
        test_database,
        user_id=student,
        location_id=room_b,
        title="Desk damaged again",
        category="furniture",
        status="resolved",
    )
    _report(
        test_database,
        user_id=student,
        location_id=room_c,
        title="Network outlet broken",
        category="connectivity",
    )
    client = _client(test_database)
    first_page = client.get(
        "/api/v1/reports/groups?search=desk&status=pending&category=furniture&page=1&page_size=1",
        headers=_headers(admin),
    )
    second_page = client.get(
        "/api/v1/reports/groups?search=desk&status=pending&category=furniture&page=2&page_size=1",
        headers=_headers(admin),
    )

    assert first_page.status_code == second_page.status_code == 200
    assert first_page.json()["total"] == 1
    assert first_page.json()["total_reports"] == 1
    assert len(first_page.json()["items"]) == 1
    assert first_page.json()["items"][0]["location_id"] == room_a
    assert first_page.json()["items"][0]["report_count"] == 1
    assert second_page.json()["items"] == []


def test_category_edit_keeps_ownership_history_and_other_reports_unchanged(test_database):
    student_a = _user(test_database, name="Student A")
    student_b = _user(test_database, name="Student B")
    admin = _user(test_database, name="Campus Admin", role="admin")
    location_id = _location(test_database, building="Arts", room="Room 10")
    first_id = _report(
        test_database,
        user_id=student_a,
        location_id=location_id,
        title="Broken desk",
        category="furniture",
    )
    second_id = _report(
        test_database,
        user_id=student_b,
        location_id=location_id,
        title="Light not working",
        category="electrical",
    )
    client = _client(test_database)
    forbidden = client.patch(
        f"/api/v1/reports/{second_id}",
        headers=_headers(student_a),
        json={"category": "appliance"},
    )
    updated = client.patch(
        f"/api/v1/reports/{first_id}",
        headers=_headers(student_a),
        json={"category": "appliance"},
    )
    bad_update = client.patch(
        f"/api/v1/reports/{first_id}",
        headers=_headers(student_a),
        json={"category": "uncategorized"},
    )
    status = client.patch(
        f"/api/v1/reports/{second_id}/status",
        headers=_headers(admin),
        json={"status": "in_progress"},
    )
    database, _ = test_database
    with database.session() as session:
        first = session.get(Report, first_id)
        second = session.get(Report, second_id)
        first_history = session.scalars(
            select(ReportHistory).where(ReportHistory.report_id == first_id)
        ).all()
        second_history = session.scalars(
            select(ReportHistory).where(ReportHistory.report_id == second_id)
        ).all()

    assert forbidden.status_code == 404
    assert updated.status_code == 200
    assert updated.json()["category"] == "appliance"
    assert bad_update.status_code == 400
    assert status.status_code == 200
    assert first.user_id == student_a and first.category == "appliance"
    assert second.user_id == student_b and second.category == "electrical"
    assert second.status == "in_progress"
    assert len(first_history) == 1
    assert [entry.status for entry in second_history] == ["pending", "in_progress"]


def test_students_cannot_see_legacy_uncategorized_reports_in_campus_groups(test_database):
    student = _user(test_database, name="Student Legacy")
    admin = _user(test_database, name="Campus Admin", role="admin")
    location_id = _location(test_database, building="Library", room="Reading Area")
    report_id = _report(
        test_database,
        user_id=student,
        location_id=location_id,
        title="Old report",
        category="uncategorized",
    )
    client = _client(test_database)
    group_response = client.get(
        "/api/v1/reports/groups?category=uncategorized", headers=_headers(admin)
    )
    student_list = client.get("/api/v1/reports", headers=_headers(student))

    assert group_response.status_code == 200
    group = group_response.json()["items"][0]
    assert group["location_id"] == location_id
    assert group["categories"] == [{"category": "uncategorized", "report_count": 1}]
    assert student_list.json()["items"][0]["id"] == report_id
    assert student_list.json()["items"][0]["category"] == "uncategorized"
