from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, inspect, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.config import Settings
from app.main import create_app
from app.models import DetectionLog, Location, Report, ReportHistory, User
from app.seed import seed_locations


def test_postgres_persists_entities_and_enforces_relationship_constraints(test_database):
    database, engine = test_database
    with database.transaction() as session:
        user = User(
            name="Synthetic Student",
            email="STUDENT@example.test",
            password_hash="synthetic-not-a-usable-credential",
            role="student",
        )
        location = Location(building="North Hall", room="A-101")
        session.add_all([user, location])
        session.flush()
        report = Report(
            user_id=user.id,
            location_id=location.id,
            title="Synthetic issue",
            description="Synthetic text",
        )
        session.add(report)
        session.flush()
        session.add(
            ReportHistory(
                report_id=report.id, changed_by=user.id, previous_status=None, status="pending"
            )
        )
        session.add(
            DetectionLog(
                user_id=user.id,
                report_id=report.id,
                input_reference="opaque-test-reference",
                output=[{"candidate_id": 1, "score": 0.5}],
                score=0.5,
                version="synthetic-v1",
                threshold=0.7,
                outcome="completed",
                processing_ms=2.5,
            )
        )

    with database.session() as session:
        assert session.scalar(select(Report).where(Report.title == "Synthetic issue")) is not None
        assert (
            session.scalar(select(ReportHistory).where(ReportHistory.status == "pending"))
            is not None
        )
        detection = session.scalar(
            select(DetectionLog).where(DetectionLog.version == "synthetic-v1")
        )
        assert detection.output == [{"candidate_id": 1, "score": 0.5}]

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(Location.__table__.insert().values(building="North Hall", room="A-101"))


def test_postgres_enforces_normalized_email_uniqueness_and_foreign_keys(test_database):
    database, engine = test_database
    with database.transaction() as session:
        session.add(User(name="Synthetic", email="Person@example.test", password_hash="synthetic"))

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(
            User.__table__.insert().values(
                name="Duplicate",
                email=" PERSON@EXAMPLE.TEST ",
                password_hash="synthetic",
                role="student",
            )
        )

    with pytest.raises(IntegrityError), database.transaction() as session:
        session.add(
            Report(
                user_id=999999,
                location_id=999999,
                title="Invalid references",
                description="synthetic",
            )
        )


def test_postgres_rejects_untrimmed_location_values_that_bypass_orm(test_database):
    database, engine = test_database
    with database.transaction() as session:
        session.add(Location(building="North Hall", room="A-101"))

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(
            Location.__table__.insert().values(building=" North Hall ", room="A-101")
        )


def test_postgres_applies_restrict_cascade_and_set_null_actions(test_database):
    database, engine = test_database
    with database.transaction() as session:
        user = User(
            name="Synthetic Admin",
            email="admin@example.test",
            password_hash="synthetic",
            role="admin",
        )
        location = Location(building="South Hall", room="B-202")
        session.add_all([user, location])
        session.flush()
        report = Report(
            user_id=user.id, location_id=location.id, title="Delete test", description="Synthetic"
        )
        session.add(report)
        session.flush()
        history = ReportHistory(
            report_id=report.id, changed_by=user.id, previous_status=None, status="pending"
        )
        detection = DetectionLog(
            user_id=user.id,
            report_id=report.id,
            input_reference="delete-test-reference",
            output=[],
            score=None,
            version="synthetic-v1",
            threshold=0.6,
            outcome="completed",
        )
        session.add_all([history, detection])
        session.flush()
        report_id = report.id
        location_id = location.id
        user_id = user.id
        detection_id = detection.id

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(Location.__table__.delete().where(Location.id == location_id))

    with engine.begin() as connection:
        connection.execute(Report.__table__.delete().where(Report.id == report_id))

    with database.session() as session:
        assert (
            session.scalar(select(ReportHistory).where(ReportHistory.report_id == report_id))
            is None
        )
        retained_log = session.get(DetectionLog, detection_id)
        assert retained_log is not None
        assert retained_log.report_id is None

    with engine.begin() as connection:
        connection.execute(Location.__table__.delete().where(Location.id == location_id))

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(User.__table__.delete().where(User.id == user_id))


def test_orm_deletes_preserve_database_restrict_cascade_and_set_null_actions(test_database):
    database, _ = test_database
    with database.transaction() as session:
        user = User(name="Synthetic", email="orm@example.test", password_hash="synthetic")
        location = Location(building="ORM Hall", room="1")
        session.add_all([user, location])
        session.flush()
        report = Report(
            user_id=user.id, location_id=location.id, title="ORM delete", description="synthetic"
        )
        session.add(report)
        session.flush()
        session.add_all(
            [
                ReportHistory(
                    report_id=report.id,
                    changed_by=user.id,
                    previous_status=None,
                    status="pending",
                ),
                DetectionLog(
                    user_id=user.id,
                    report_id=report.id,
                    input_reference="orm-delete-reference",
                    output=[],
                    score=None,
                    version="synthetic-v1",
                    threshold=0.6,
                    outcome="completed",
                ),
            ]
        )
        session.flush()
        user_id, location_id, report_id = user.id, location.id, report.id

    with pytest.raises(IntegrityError), database.transaction() as session:
        user = session.scalar(
            select(User).where(User.id == user_id).options(selectinload(User.reports))
        )
        session.delete(user)

    with pytest.raises(IntegrityError), database.transaction() as session:
        location = session.scalar(
            select(Location)
            .where(Location.id == location_id)
            .options(selectinload(Location.reports))
        )
        session.delete(location)

    with database.transaction() as session:
        report = session.scalar(
            select(Report)
            .where(Report.id == report_id)
            .options(selectinload(Report.history), selectinload(Report.detection_logs))
        )
        session.delete(report)

    with database.session() as session:
        assert (
            session.scalar(select(ReportHistory).where(ReportHistory.report_id == report_id))
            is None
        )
        log = session.scalar(
            select(DetectionLog).where(DetectionLog.input_reference == "orm-delete-reference")
        )
        assert log is not None and log.report_id is None


def test_timestamp_defaults_are_timezone_aware_and_orm_updates_refresh_updated_at(test_database):
    database, _ = test_database
    original = datetime(2000, 1, 1, tzinfo=UTC)
    with database.transaction() as session:
        location = Location(building="Time Hall", room="1")
        session.add(location)
        session.flush()
        location_id = location.id
        assert location.created_at.tzinfo is not None
        assert location.updated_at.tzinfo is not None
        session.execute(
            update(Location).where(Location.id == location_id).values(updated_at=original)
        )

    with database.transaction() as session:
        location = session.get(Location, location_id)
        location.room = "2"

    with database.session() as session:
        updated = session.get(Location, location_id)
        assert updated.updated_at.tzinfo is not None
        assert updated.updated_at > original


def test_database_transaction_rolls_back_and_closes_session(test_database):
    database, _ = test_database
    opened_session = None
    opened_connection = None
    with pytest.raises(RuntimeError, match="synthetic failure"):
        with database.transaction() as session:
            opened_session = session
            opened_connection = session.connection()
            session.add(Location(building="Rollback Hall", room="R-1"))
            raise RuntimeError("synthetic failure")

    assert opened_session is not None and opened_connection is not None
    assert opened_connection.closed
    assert not opened_session.in_transaction()

    with database.session() as session:
        assert (
            session.scalar(
                select(Location).where(Location.building == "Rollback Hall", Location.room == "R-1")
            )
            is None
        )


def test_postgres_schema_contains_expected_indexes(test_database):
    _, engine = test_database
    inspector = inspect(engine)

    assert "uq_users_email_normalized" in {item["name"] for item in inspector.get_indexes("users")}
    assert "ix_reports_location_status" in {
        item["name"] for item in inspector.get_indexes("reports")
    }
    assert "ix_report_history_report_timestamp" in {
        item["name"] for item in inspector.get_indexes("report_history")
    }


def test_postgres_rejects_invalid_roles_statuses_and_score_ranges(test_database):
    database, _ = test_database
    with pytest.raises(IntegrityError), database.transaction() as session:
        session.add(
            User(
                name="Bad role",
                email="bad-role@example.test",
                password_hash="synthetic",
                role="owner",
            )
        )

    with database.transaction() as session:
        user = User(name="Synthetic", email="valid@example.test", password_hash="synthetic")
        location = Location(building="Hall", room="1")
        session.add_all([user, location])
        session.flush()
        user_id, location_id = user.id, location.id

    with pytest.raises(IntegrityError), database.transaction() as session:
        session.add(
            Report(
                user_id=user_id,
                location_id=location_id,
                title="Bad status",
                description="x",
                status="closed",
            )
        )

    with pytest.raises(IntegrityError), database.transaction() as session:
        session.add(
            DetectionLog(
                user_id=user_id,
                input_reference="synthetic",
                output=[],
                score=1.5,
                version="test",
                threshold=0.5,
                outcome="completed",
            )
        )


def test_health_endpoint_reports_database_readiness_without_connection_details(test_database):
    _, engine = test_database
    url = Settings().test_database_url.get_secret_value()
    application = create_app(Settings(_env_file=None, database_url=url, app_version="test-version"))
    with TestClient(application) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "version": "test-version",
        "database": "connected",
    }
    assert "password" not in response.text.lower()


def test_readiness_probe_applies_a_local_statement_timeout(test_database):
    database, _ = test_database
    engine = database.engine
    statements = []

    def record_statement(connection, cursor, statement, parameters, context, executemany):
        statements.append(statement.lower())

    event.listen(engine, "before_cursor_execute", record_statement)
    try:
        assert database.check_ready() == "connected"
    finally:
        event.remove(engine, "before_cursor_execute", record_statement)

    assert any("set local statement_timeout = 2000" in statement for statement in statements)
    assert any("select 1" in statement for statement in statements)


def test_synthetic_location_seed_is_idempotent_and_refuses_production(test_database):
    settings = Settings(
        _env_file=None,
        app_env="test",
        database_url=Settings().test_database_url,
    )
    assert seed_locations(settings) == 2
    assert seed_locations(settings) == 0
    with pytest.raises(RuntimeError, match="disabled in production"):
        seed_locations(
            Settings(
                _env_file=None,
                app_env="production",
                auth_jwt_secret="synthetic-production-config-test-secret",
            )
        )


def test_synthetic_seed_failure_rolls_back_all_insertions(test_database, monkeypatch):
    from app import seed

    database, _ = test_database
    settings = Settings(
        _env_file=None,
        app_env="test",
        database_url=Settings().test_database_url,
    )
    monkeypatch.setattr(
        seed,
        "SAMPLE_LOCATIONS",
        (("Rollback Seed Hall", "1"), ("Rollback Seed Hall", "1")),
    )

    with pytest.raises(IntegrityError):
        seed.seed_locations(settings)

    with database.session() as session:
        assert (
            session.scalar(select(Location).where(Location.building == "Rollback Seed Hall"))
            is None
        )
