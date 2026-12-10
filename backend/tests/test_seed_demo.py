from collections import Counter
from datetime import UTC, datetime, timedelta

import pytest
from pydantic import SecretStr
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.passwords import hash_password, verify_password
from app.config import Settings
from app.models import DetectionLog, Location, Report, ReportHistory, User
from app.seed_demo import (
    DEMO_ACCOUNTS,
    DEMO_LOCATIONS,
    EXPECTED_REPORT_COUNT,
    EXPECTED_STATUS_COUNTS,
    SeedSafetyError,
    _apply_seed,
    build_report_specs,
    parse_password_map,
    validate_seed_configuration,
)


def demo_settings(**overrides) -> Settings:
    values = {
        "app_env": "development",
        "database_url": SecretStr(
            "postgresql+psycopg://reportlink_demo_app:local-test-password@postgres:5432/reportlink_demo"
        ),
        "nlp_processing_enabled": False,
    }
    values.update(overrides)
    if isinstance(values["database_url"], str):
        values["database_url"] = SecretStr(values["database_url"])
    return Settings.model_construct(**values)


def password_map(excluding=()) -> dict[str, str]:
    excluded = set(excluding)
    return {
        account.email: f"Synthetic-Local-Password-{index:02d}-Only"
        for index, account in enumerate(DEMO_ACCOUNTS)
        if account.email not in excluded
    }


def settings_with_nlp_enabled() -> Settings:
    return demo_settings().model_copy(update={"nlp_processing_enabled": True})


def test_seed_requires_explicit_local_demo_authorization():
    settings = demo_settings()

    with pytest.raises(SeedSafetyError):
        validate_seed_configuration(settings, seed_enabled=False)

    assert validate_seed_configuration(settings, seed_enabled=True).host == "postgres"


@pytest.mark.parametrize(
    "settings,seed_enabled",
    [
        (demo_settings(app_env="test"), True),
        (demo_settings(app_env="production"), True),
        (settings_with_nlp_enabled(), True),
        (
            demo_settings(
                database_url="postgresql+psycopg://reportlink_demo_app:local-test-password@example.com:5432/reportlink_demo"
            ),
            True,
        ),
        (
            demo_settings(
                database_url="postgresql+psycopg://reportlink_demo_app:local-test-password@postgres:5432/postgres"
            ),
            True,
        ),
        (
            demo_settings(
                database_url="postgresql+psycopg://other_role:local-test-password@postgres:5432/reportlink_demo"
            ),
            True,
        ),
        (
            demo_settings(
                database_url="postgresql+psycopg://reportlink_demo_app:local-test-password@postgres:55433/reportlink_demo"
            ),
            True,
        ),
    ],
)
def test_seed_refuses_unsafe_environment_or_database(settings, seed_enabled):
    with pytest.raises(SeedSafetyError):
        validate_seed_configuration(settings, seed_enabled=seed_enabled)


def test_password_map_is_validated_without_echoing_values():
    emails = {account.email for account in DEMO_ACCOUNTS}
    parsed = parse_password_map(
        '{"student@example.com":"Synthetic-Only-Password-Long-Enough"}', allowed_emails=emails
    )
    assert parsed == {"student@example.com": "Synthetic-Only-Password-Long-Enough"}

    with pytest.raises(SeedSafetyError) as error:
        parse_password_map('{"student@example.com":"short"}', allowed_emails=emails)
    assert "short" not in str(error.value)

    with pytest.raises(SeedSafetyError):
        parse_password_map(
            '{"outside@example.com":"Synthetic-Only-Password-Long-Enough"}',
            allowed_emails=emails,
        )


def test_verify_only_checks_target_without_passwords_or_writes(monkeypatch):
    from app import seed_demo

    class Connection:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    class Engine:
        disposed = False

        def connect(self):
            return Connection()

        def dispose(self):
            self.disposed = True

    engine = Engine()
    checks = []
    monkeypatch.setattr(seed_demo, "_migration_head", lambda: "a4c9d2e7f130")
    monkeypatch.setattr(seed_demo, "create_engine", lambda *_args, **_kwargs: engine)
    monkeypatch.setattr(
        seed_demo,
        "_verify_connection",
        lambda *_args, **_kwargs: checks.append("verified"),
    )
    monkeypatch.setattr(
        seed_demo,
        "_apply_seed",
        lambda *_args, **_kwargs: pytest.fail("verify-only must not write"),
    )

    result = seed_demo.seed_demo(demo_settings(), seed_enabled=True, verify_only=True)

    assert result is None
    assert checks == ["verified"]
    assert engine.disposed is True


def test_report_catalog_has_required_grouping_and_status_distribution():
    specs = build_report_specs(datetime(2026, 12, 10, 12, tzinfo=UTC))
    assert len(specs) == EXPECTED_REPORT_COUNT == 100
    assert {
        status: sum(item.status == status for item in specs) for status in EXPECTED_STATUS_COUNTS
    } == {
        "pending": 40,
        "in_progress": 35,
        "resolved": 25,
    }
    assert {item.category for item in specs} == {
        "appliance",
        "electrical",
        "plumbing",
        "furniture",
        "facility",
        "connectivity",
        "sanitation",
        "others",
    }
    assert Counter(item.category for item in specs) == {
        "appliance": 13,
        "electrical": 13,
        "plumbing": 13,
        "furniture": 12,
        "facility": 12,
        "connectivity": 12,
        "sanitation": 12,
        "others": 13,
    }
    assert len(DEMO_LOCATIONS) >= 16
    same_numbered_rooms = [item for item in DEMO_LOCATIONS if item.room == "Room 1"]
    assert len({item.building for item in same_numbered_rooms}) >= 2
    first_six = specs[:6]
    assert [(item.location, item.category) for item in first_six] == [
        (("IT Building", "Room 3"), "appliance"),
        (("IT Building", "Room 3"), "appliance"),
        (("IT Building", "Room 3"), "appliance"),
        (("IT Building", "Room 3"), "electrical"),
        (("IT Building", "Room 3"), "electrical"),
        (("IT Building", "Room 3"), "furniture"),
    ]
    assert len({item.owner_email for item in first_six}) == 6


def test_seed_is_idempotent_preserves_accounts_and_creates_valid_history(test_database):
    database, engine = test_database
    existing_admin_hash = hash_password("Existing-Admin-Password-Remains-Unchanged")
    existing_student_hash = hash_password("Existing-Student-Password-Remains-Unchanged")
    with Session(engine) as session, session.begin():
        session.add_all(
            [
                User(
                    name="Pre-existing administrator",
                    email="admin@example.com",
                    password_hash=existing_admin_hash,
                    role="admin",
                ),
                User(
                    name="Pre-existing student",
                    email="student@example.com",
                    password_hash=existing_student_hash,
                    role="student",
                ),
            ]
        )

    passwords = password_map(excluding={"admin@example.com", "student@example.com"})
    now = datetime(2026, 12, 10, 12, tzinfo=UTC)
    with Session(engine) as session, session.begin():
        first = _apply_seed(session, passwords, seeded_at=now)
    assert first.accounts_created == 9
    assert first.accounts_existing == 2
    assert first.locations_created == len(DEMO_LOCATIONS)
    assert first.reports_created == EXPECTED_REPORT_COUNT

    with Session(engine) as session, session.begin():
        second = _apply_seed(session, passwords, seeded_at=now + timedelta(days=1))
    assert second.accounts_created == 0
    assert second.locations_created == 0
    assert second.reports_created == 0
    assert second.accounts_existing == len(DEMO_ACCOUNTS)

    with Session(engine) as session:
        users = {user.email: user for user in session.scalars(select(User))}
        assert len(users) == 11
        assert sum(user.role == "admin" for user in users.values()) == 1
        assert sum(user.role == "student" for user in users.values()) == 10
        assert users["admin@example.com"].name == "Pre-existing administrator"
        assert users["admin@example.com"].password_hash == existing_admin_hash
        assert verify_password(
            "Synthetic-Local-Password-02-Only", users["student.b@example.com"].password_hash
        )
        assert users["student@example.com"].name == "Pre-existing student"
        assert users["student@example.com"].password_hash == existing_student_hash

        reports = list(session.scalars(select(Report).where(Report.title.like("[DEMO-SEED-%"))))
        assert len(reports) == 100
        assert {
            status: sum(report.status == status for report in reports)
            for status in EXPECTED_STATUS_COUNTS
        } == {
            "pending": 40,
            "in_progress": 35,
            "resolved": 25,
        }
        assert len({report.user_id for report in reports}) > 1
        assert session.scalar(select(func.count()).select_from(DetectionLog)) == 0

        by_key = {
            (location.building, location.room): location.id
            for location in session.scalars(select(Location))
        }
        it_room_3_id = by_key[("IT Building", "Room 3")]
        grouped = session.execute(
            select(Report.category, func.count())
            .where(Report.location_id == it_room_3_id, Report.title.like("[DEMO-SEED-%"))
            .group_by(Report.category)
        ).all()
        assert dict(grouped) == {"appliance": 3, "electrical": 2, "furniture": 1}

        for report in reports:
            history = list(
                session.scalars(
                    select(ReportHistory)
                    .where(ReportHistory.report_id == report.id)
                    .order_by(ReportHistory.timestamp, ReportHistory.id)
                )
            )
            statuses = [entry.status for entry in history]
            expected = {
                "pending": ["pending"],
                "in_progress": ["pending", "in_progress"],
                "resolved": ["pending", "in_progress", "resolved"],
            }[report.status]
            assert statuses == expected
            assert history[0].previous_status is None
            assert [entry.timestamp for entry in history] == sorted(
                entry.timestamp for entry in history
            )
            assert report.created_at == history[0].timestamp
            assert report.updated_at == history[-1].timestamp


def test_seed_rejects_mismatched_existing_marker_without_partial_writes(test_database):
    database, engine = test_database
    now = datetime(2026, 12, 10, 12, tzinfo=UTC)
    specs = build_report_specs(now)
    with Session(engine) as session, session.begin():
        student = User(
            name="Conflict Owner",
            email=specs[0].owner_email,
            password_hash=hash_password("Existing-Seed-Password-Is-Preserved"),
            role="student",
        )
        location = Location(building=specs[0].location[0], room=specs[0].location[1])
        session.add_all([student, location])
        session.flush()
        session.add(
            Report(
                user_id=student.id,
                location_id=location.id,
                title=specs[0].title,
                description="Different pre-existing content",
                category=specs[0].category,
                status=specs[0].status,
                created_at=now,
                updated_at=now,
            )
        )

    with pytest.raises(SeedSafetyError):
        with Session(engine) as session, session.begin():
            _apply_seed(session, password_map(), seeded_at=now)

    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(Report)) == 1
        assert session.scalar(select(func.count()).select_from(ReportHistory)) == 0
        assert session.scalar(select(func.count()).select_from(Location)) == 1


def test_seed_transaction_rolls_back_all_inserted_records(test_database, monkeypatch):
    from app import seed_demo

    _, engine = test_database

    def fail_after_entities(*_args, **_kwargs):
        raise RuntimeError("injected rollback test")

    monkeypatch.setattr(seed_demo, "_insert_reports_and_history", fail_after_entities)
    with pytest.raises(RuntimeError, match="injected rollback test"):
        with Session(engine) as session, session.begin():
            _apply_seed(session, password_map(), seeded_at=datetime(2026, 12, 10, 12, tzinfo=UTC))

    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(User)) == 0
        assert session.scalar(select(func.count()).select_from(Location)) == 0
        assert session.scalar(select(func.count()).select_from(Report)) == 0
