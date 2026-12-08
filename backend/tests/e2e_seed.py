import json
import os
import re
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.auth.passwords import hash_password
from app.config import Settings
from app.models import DetectionLog, Location, Report, ReportHistory, User
from tests.database_guard import (
    UnsafeTestDatabaseError,
    validate_test_database_configuration,
    verify_database_identity,
)

DEFAULT_TITLE = "Checkpoint 17 synthetic fan issue"
DEFAULT_DESCRIPTION = "Synthetic integration test report for a classroom fan."


def seed_synthetic_accounts(
    *,
    password: str | None = None,
    suffix: str | None = None,
    report_title: str | None = None,
    report_description: str | None = None,
) -> dict[str, int]:
    """Seed only synthetic E2E rows after proving the disposable database identity."""
    if os.getenv("REPORTLINK_E2E_SEED_ENABLED") != "true":
        raise UnsafeTestDatabaseError("synthetic E2E seeding is disabled")

    settings = Settings()
    if settings.app_env != "test":
        raise UnsafeTestDatabaseError("synthetic E2E seeding requires APP_ENV=test")

    test_url = (
        settings.test_database_url.get_secret_value()
        if settings.test_database_url is not None
        else None
    )
    default_url = settings.database_url.get_secret_value() if settings.database_url else None
    safe_url = validate_test_database_configuration(test_url, default_url)

    password = password or os.getenv("REPORTLINK_E2E_PASSWORD", "")
    suffix = suffix or os.getenv("REPORTLINK_E2E_SUFFIX", "")
    report_title = report_title or os.getenv("REPORTLINK_E2E_REPORT_TITLE", DEFAULT_TITLE)
    report_description = report_description or DEFAULT_DESCRIPTION
    if len(password) < 16 or not re.fullmatch(r"[a-f0-9]{8}", suffix):
        raise UnsafeTestDatabaseError("synthetic E2E fixture inputs are invalid")

    engine = create_engine(
        safe_url,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    try:
        verify_database_identity(engine)
        try:
            with engine.connect() as connection:
                revision = connection.execute(
                    text("SELECT version_num FROM alembic_version")
                ).scalar_one_or_none()
        except Exception as exc:
            raise UnsafeTestDatabaseError(
                "disposable test database migrations are not applied"
            ) from exc
        heads = set(ScriptDirectory.from_config(Config(str(Path("alembic.ini")))).get_heads())
        if revision not in heads:
            raise UnsafeTestDatabaseError("disposable test database is not at the migration head")

        with Session(engine) as session, session.begin():
            student = User(
                name="Synthetic Checkpoint Student",
                email=f"cp19-student-{suffix}@example.com",
                password_hash=hash_password(password),
                role="student",
            )
            other_student = User(
                name="Synthetic Other Student",
                email=f"cp19-other-{suffix}@example.com",
                password_hash=hash_password(password),
                role="student",
            )
            admin = User(
                name="Synthetic Checkpoint Administrator",
                email=f"cp19-admin-{suffix}@example.com",
                password_hash=hash_password(password),
                role="admin",
            )
            empty_student = User(
                name="Synthetic Empty Student",
                email=f"cp19-empty-{suffix}@example.com",
                password_hash=hash_password(password),
                role="student",
            )
            location = Location(
                building=f"Checkpoint 19 Synthetic Building {suffix}",
                room=f"Checkpoint 19 {suffix}",
            )
            session.add_all([student, other_student, admin, empty_student, location])
            session.flush()

            private_report = Report(
                user_id=other_student.id,
                location_id=location.id,
                title="Checkpoint 19 private synthetic report",
                description="Synthetic private description for access-control verification.",
                status="pending",
            )
            candidate_report = Report(
                user_id=other_student.id,
                location_id=location.id,
                title=report_title,
                description=report_description,
                status="pending",
            )
            session.add_all([private_report, candidate_report])
            session.flush()

            session.add_all(
                [
                    ReportHistory(
                        report_id=private_report.id,
                        changed_by=other_student.id,
                        previous_status=None,
                        status="pending",
                    ),
                    ReportHistory(
                        report_id=candidate_report.id,
                        changed_by=other_student.id,
                        previous_status=None,
                        status="pending",
                    ),
                    DetectionLog(
                        user_id=student.id,
                        report_id=None,
                        input_reference="Checkpoint 17 synthetic reference",
                        output=[],
                        score=None,
                        version="synthetic-test-v1",
                        threshold=0.70,
                        outcome="no_match",
                        processing_ms=1.0,
                    ),
                ]
            )
            fixture = {
                "private_report_id": private_report.id,
                "location_id": location.id,
            }
        return fixture
    finally:
        engine.dispose()


if __name__ == "__main__":
    print(json.dumps(seed_synthetic_accounts(), sort_keys=True))
