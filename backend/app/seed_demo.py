"""Explicit, transactional seed data for the isolated local ReportLink demo."""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import sys
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TextIO

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.passwords import hash_password
from app.config import Settings
from app.models import Location, Report, ReportHistory, User

EXPECTED_DATABASE = "reportlink_demo"
EXPECTED_ROLE = "reportlink_demo_app"
EXPECTED_HOST = "postgres"
EXPECTED_PORT = 5432
SEED_ENABLE_VARIABLE = "REPORTLINK_DEMO_SEED_ENABLED"
PASSWORD_MAP_VARIABLE = "REPORTLINK_DEMO_SEED_PASSWORDS_JSON"
REPORT_MARKER = "[DEMO-SEED-{sequence:03d}]"
EXPECTED_REPORT_COUNT = 100
EXPECTED_STATUS_COUNTS = {"pending": 40, "in_progress": 35, "resolved": 25}
ADVISORY_LOCK_KEY = 7_281_904_611_527


class SeedSafetyError(RuntimeError):
    """A safe, non-sensitive reason the demo seeder refused to write."""


@dataclass(frozen=True)
class AccountSpec:
    email: str
    name: str
    role: str


@dataclass(frozen=True)
class LocationSpec:
    building: str
    room: str


@dataclass(frozen=True)
class ReportSpec:
    sequence: int
    owner_email: str
    location: tuple[str, str]
    category: str
    title: str
    description: str
    status: str
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class SeedResult:
    accounts_created: int
    accounts_existing: int
    locations_created: int
    locations_existing: int
    reports_created: int
    reports_existing: int


DEMO_ACCOUNTS = (
    AccountSpec("admin@example.com", "Morgan Administrator", "admin"),
    AccountSpec("student@example.com", "Avery Santos", "student"),
    AccountSpec("student.b@example.com", "Jordan Reyes", "student"),
    AccountSpec("student.c@example.com", "Taylor Cruz", "student"),
    AccountSpec("student.d@example.com", "Riley Garcia", "student"),
    AccountSpec("student.e@example.com", "Casey Flores", "student"),
    AccountSpec("student.f@example.com", "Jamie Lim", "student"),
    AccountSpec("student.g@example.com", "Drew Navarro", "student"),
    AccountSpec("student.h@example.com", "Alex Mendoza", "student"),
    AccountSpec("student.i@example.com", "Sam Rivera", "student"),
    AccountSpec("student.j@example.com", "Quinn Bautista", "student"),
)
STUDENT_EMAILS = tuple(account.email for account in DEMO_ACCOUNTS if account.role == "student")

DEMO_LOCATIONS = (
    LocationSpec("IT Building", "Room 1"),
    LocationSpec("IT Building", "Room 2"),
    LocationSpec("IT Building", "Room 3"),
    LocationSpec("IT Building", "Room 4"),
    LocationSpec("IT Building", "Computer Laboratory 1"),
    LocationSpec("IT Building", "Computer Laboratory 2"),
    LocationSpec("Main Building", "Room 101"),
    LocationSpec("Main Building", "Room 102"),
    LocationSpec("Main Building", "Room 103"),
    LocationSpec("Main Building", "Faculty Office"),
    LocationSpec("Library", "Reading Area"),
    LocationSpec("Library", "Computer Area"),
    LocationSpec("Science Building", "Laboratory 1"),
    LocationSpec("Science Building", "Laboratory 2"),
    LocationSpec("Student Center", "Comfort Room"),
    LocationSpec("Student Center", "Common Area"),
    # Repeated room numbers in separate buildings prove grouping uses location identity.
    LocationSpec("Main Building", "Room 1"),
    LocationSpec("Science Building", "Room 3"),
    LocationSpec("Library", "Room 1"),
)

_TEMPLATES: dict[str, tuple[tuple[str, str], ...]] = {
    "appliance": (
        (
            "Broken air conditioner",
            "The room air conditioner is not cooling the space during class.",
        ),
        ("Malfunctioning electric fan", "The fan stops intermittently and makes an unusual noise."),
        ("Defective projector", "The projector powers off before the end of a presentation."),
        ("Faulty wall clock", "The wall clock has stopped and no longer shows the correct time."),
        (
            "Water dispenser not cooling",
            "The shared water dispenser does not cool water consistently.",
        ),
        ("Printer feed problem", "The shared printer repeatedly jams while feeding paper."),
        (
            "Laboratory exhaust fan failure",
            "The exhaust fan does not start when its switch is used.",
        ),
        (
            "Refrigerator door seal issue",
            "The refrigerator door does not close firmly and loses cooling.",
        ),
        ("Presentation screen motor issue", "The motorized screen does not retract after use."),
        ("Speaker system cuts out", "The room speaker system loses sound during normal use."),
    ),
    "electrical": (
        (
            "Flickering classroom light",
            "One ceiling light flickers repeatedly during normal operation.",
        ),
        (
            "Damaged electrical outlet",
            "The outlet cover is cracked and the outlet should be inspected.",
        ),
        ("Ceiling light not working", "A ceiling light does not turn on with the room switch."),
        ("Loose switch plate", "The wall switch plate moves when the switch is used."),
        ("Laboratory outlet has no power", "The outlet near the workbench does not provide power."),
        (
            "Hallway light intermittently dims",
            "The hallway light dims and brightens without interaction.",
        ),
        ("Exposed cable cover", "A cable cover near the wall has come loose and needs attention."),
        (
            "Projector outlet is intermittent",
            "Power to the projector outlet disconnects during use.",
        ),
        ("Emergency light indicator is off", "The emergency light indicator does not illuminate."),
        (
            "Room switch is unresponsive",
            "The switch does not consistently control the assigned lights.",
        ),
    ),
    "plumbing": (
        ("Leaking faucet", "The faucet continues to drip after it has been turned off."),
        ("Clogged drainage", "Water drains slowly from the floor drain after cleaning."),
        ("Low water pressure", "Water pressure at the sink is much lower than usual."),
        (
            "Toilet flush handle is loose",
            "The flush handle moves freely and does not flush reliably.",
        ),
        ("Pipe joint is damp", "A pipe joint below the sink appears damp after use."),
        ("Sink drain is blocked", "Water remains in the basin because the sink drains slowly."),
        ("Comfort room flush is weak", "The flush does not clear the bowl consistently."),
        ("Outdoor tap keeps running", "The outdoor tap continues to run after being closed."),
        (
            "Water pooling near the sink",
            "A small amount of water collects below the sink after use.",
        ),
        ("Drain cover is loose", "The drain cover shifts when the floor is cleaned."),
    ),
    "furniture": (
        (
            "Broken student chair",
            "The chair has a loose leg and should be repaired before further use.",
        ),
        ("Damaged classroom table", "The tabletop is unstable when students write on it."),
        ("Cabinet hinge is detached", "One cabinet door does not remain attached at its hinge."),
        ("Desk drawer is stuck", "The drawer cannot be opened or closed without force."),
        ("Library chair has a loose back", "The backrest moves when the chair is used."),
        ("Meeting table has an uneven leg", "The table rocks on the floor during normal use."),
        ("Bench slat is cracked", "A slat on the common-area bench is cracked."),
        (
            "Laboratory stool is unstable",
            "The stool wobbles on a level floor and needs inspection.",
        ),
        (
            "Office chair height control fails",
            "The chair height control no longer holds its setting.",
        ),
        (
            "Bookshelf shelf support is loose",
            "A shelf support has shifted and the shelf is uneven.",
        ),
    ),
    "facility": (
        ("Broken door lock", "The door lock does not latch reliably when the door is closed."),
        ("Damaged ceiling panel", "A ceiling panel is visibly damaged and should be inspected."),
        ("Window latch will not secure", "The window latch does not hold the window closed."),
        ("Door closer is too loose", "The door does not close fully without manual assistance."),
        ("Ceiling paint is peeling", "Paint is peeling from a small section of the ceiling."),
        ("Wall panel is coming loose", "A wall panel has separated slightly along one edge."),
        ("Stair handrail is loose", "The stair handrail moves when lightly held."),
        ("Floor tile is raised", "One floor tile is raised above the surrounding floor."),
        ("Classroom whiteboard is unstable", "The wall-mounted whiteboard shifts during use."),
        ("Door handle is loose", "The handle moves independently of the door latch."),
    ),
    "connectivity": (
        (
            "Unstable Wi-Fi connection",
            "The connection drops repeatedly during ordinary campus use.",
        ),
        ("Weak wireless coverage", "Wireless coverage is weak in the back section of the room."),
        (
            "Computer lab network port is inactive",
            "The network port does not establish a wired connection.",
        ),
        (
            "Library access point is intermittent",
            "The wireless connection near the study area is intermittent.",
        ),
        (
            "Network connection is unusually slow",
            "Loading course materials takes much longer than usual.",
        ),
        (
            "Wi-Fi drops during class",
            "Several connection drops occurred during the scheduled class.",
        ),
        (
            "Computer cannot reach campus network",
            "The workstation does not connect to the campus network.",
        ),
        ("Common-area signal is weak", "The wireless signal is weak in the shared seating area."),
        ("Network port cover is damaged", "The cover around the network port is cracked."),
        (
            "Wireless login page does not load",
            "The campus wireless sign-in page does not appear reliably.",
        ),
    ),
    "sanitation": (
        ("Uncollected garbage", "Waste has remained in the area after the last collection period."),
        ("Dirty comfort room", "The comfort room needs cleaning and restocking of supplies."),
        ("Overflowing waste bin", "The waste bin is full and needs to be emptied."),
        (
            "Recycling bin needs collection",
            "The recycling bin is full and cannot accept more items.",
        ),
        ("Water on comfort room floor", "Water remains on the floor after the area was used."),
        ("Common table needs cleaning", "The shared table has not been cleaned after use."),
        ("Odor near waste area", "An unpleasant odor is present near the waste collection area."),
        ("Handwashing supplies are empty", "The handwashing area needs soap and paper supplies."),
        ("Library bin is overflowing", "The waste bin beside the reading area is full."),
        ("Outdoor walkway litter", "Litter has accumulated along the covered walkway."),
    ),
    "others": (
        ("Notice board glass is loose", "The notice board cover moves when it is opened."),
        ("Room number sign is missing", "The room identification sign is no longer present."),
        (
            "Water fountain button is stuck",
            "The fountain button does not return after being pressed.",
        ),
        ("Queue barrier is damaged", "The queue barrier does not remain upright."),
        (
            "Laboratory cabinet label is missing",
            "The cabinet no longer has its identification label.",
        ),
        (
            "Common-area wall clock is missing",
            "The wall clock is not present at its usual location.",
        ),
        ("Waste area cover is damaged", "The cover at the waste area does not stay in place."),
        ("Signage needs replacement", "The direction sign is faded and difficult to read."),
        ("Shared dispenser button sticks", "The dispenser button sticks during ordinary use."),
        ("Room curtain hook is detached", "A curtain hook has come away from the track."),
    ),
}

_CATEGORY_COUNTS = (
    ("appliance", 13),
    ("electrical", 13),
    ("plumbing", 13),
    ("furniture", 12),
    ("facility", 12),
    ("connectivity", 12),
    ("sanitation", 12),
    ("others", 13),
)
_INITIAL_ROOM_3 = (
    (
        "appliance",
        "Broken air conditioner",
        "The IT Building Room 3 air conditioner is not cooling the classroom.",
    ),
    (
        "appliance",
        "Malfunctioning electric fan",
        "The IT Building Room 3 fan stops intermittently and makes an unusual noise.",
    ),
    (
        "appliance",
        "Defective projector",
        "The IT Building Room 3 projector powers off during presentations.",
    ),
    (
        "electrical",
        "Flickering classroom light",
        "An IT Building Room 3 ceiling light flickers repeatedly.",
    ),
    (
        "electrical",
        "Damaged electrical outlet",
        "An IT Building Room 3 outlet cover is cracked and needs inspection.",
    ),
    (
        "furniture",
        "Broken student chair",
        "An IT Building Room 3 chair has a loose leg and needs repair.",
    ),
)


def build_report_specs(seeded_at: datetime | None = None) -> tuple[ReportSpec, ...]:
    """Create deterministic synthetic report shapes with recent, valid timelines."""
    anchor = seeded_at or datetime.now(UTC)
    if anchor.tzinfo is None:
        anchor = anchor.replace(tzinfo=UTC)
    else:
        anchor = anchor.astimezone(UTC)

    category_items: list[tuple[str, str, str]] = list(_INITIAL_ROOM_3)
    remaining_counts = dict(_CATEGORY_COUNTS)
    for category, _, _ in _INITIAL_ROOM_3:
        remaining_counts[category] -= 1
    for category, remaining in remaining_counts.items():
        templates = _TEMPLATES[category]
        for position in range(remaining):
            title, description = templates[position % len(templates)]
            category_items.append((category, title, description))
    if len(category_items) != EXPECTED_REPORT_COUNT:
        raise SeedSafetyError("Synthetic report catalog is inconsistent")

    other_locations = tuple(
        item for item in DEMO_LOCATIONS if (item.building, item.room) != ("IT Building", "Room 3")
    )
    specs: list[ReportSpec] = []
    for offset, (category, issue_title, description) in enumerate(category_items, start=1):
        if offset <= 40:
            status = "pending"
        elif offset <= 75:
            status = "in_progress"
        else:
            status = "resolved"
        owner = STUDENT_EMAILS[(offset - 1) % len(STUDENT_EMAILS)]
        selected_location = other_locations[(offset * 7) % len(other_locations)]
        location = (
            ("IT Building", "Room 3")
            if offset <= 6
            else (selected_location.building, selected_location.room)
        )
        if offset <= 6:
            owner = STUDENT_EMAILS[offset - 1]

        created_at = anchor - timedelta(
            days=5 + (offset * 7) % 25,
            hours=offset % 24,
            minutes=(offset * 13) % 60,
        )
        if status == "pending":
            updated_at = created_at
        elif status == "in_progress":
            updated_at = created_at + timedelta(hours=4, minutes=offset % 60)
        else:
            updated_at = created_at + timedelta(days=1, hours=3, minutes=offset % 60)
        marker = REPORT_MARKER.format(sequence=offset)
        title = f"{marker} {issue_title}"
        specs.append(
            ReportSpec(
                sequence=offset,
                owner_email=owner,
                location=location,
                category=category,
                title=title,
                description=description,
                status=status,
                created_at=created_at,
                updated_at=updated_at,
            )
        )
    return tuple(specs)


def validate_seed_configuration(settings: Settings, *, seed_enabled: bool | str) -> URL:
    """Require the exact isolated demo target before any connection or write."""
    if settings.app_env != "development":
        raise SeedSafetyError("Demo seeding is restricted to APP_ENV=development")
    if str(seed_enabled).strip().lower() != "true":
        raise SeedSafetyError("Explicit demo seeding authorization is required")
    if settings.nlp_processing_enabled:
        raise SeedSafetyError("Demo seeding is disabled while NLP processing is enabled")
    if settings.database_url is None:
        raise SeedSafetyError("The isolated demo database URL is required")
    try:
        url = make_url(settings.database_url.get_secret_value())
    except (SQLAlchemyError, ValueError, TypeError, AttributeError):
        raise SeedSafetyError("The configured demo database URL is invalid") from None
    if not (
        url.drivername == "postgresql+psycopg"
        and url.host == EXPECTED_HOST
        and url.port == EXPECTED_PORT
        and url.database == EXPECTED_DATABASE
        and url.username == EXPECTED_ROLE
        and bool(url.password)
        and not url.query
    ):
        raise SeedSafetyError("The configured database is not the approved local demo target")
    return url


def parse_password_map(raw: str | None, *, allowed_emails: set[str]) -> dict[str, str]:
    """Parse a private JSON password map without ever including values in errors."""
    if raw is None or not raw.strip():
        return {}
    try:
        values = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        raise SeedSafetyError("The demo password input is not valid JSON") from None
    if not isinstance(values, dict):
        raise SeedSafetyError("The demo password input must be an email-to-password object")
    result: dict[str, str] = {}
    for email, password in values.items():
        if not isinstance(email, str) or email not in allowed_emails:
            raise SeedSafetyError("The demo password input contains an unsupported account")
        if (
            not isinstance(password, str)
            or len(password) < 16
            or not password.strip()
            or any(ord(character) < 32 for character in password)
        ):
            raise SeedSafetyError("Each new demo account requires a strong local password")
        if password in result.values():
            raise SeedSafetyError("Each demo account must have a unique password")
        result[email] = password
    return result


def _migration_head() -> str:
    project_root = Path(__file__).resolve().parents[1]
    try:
        config = Config(str(project_root / "alembic.ini"))
        head = ScriptDirectory.from_config(config).get_current_head()
    except Exception:
        raise SeedSafetyError("The application migration head could not be verified") from None
    if not head:
        raise SeedSafetyError("The application migration head is unavailable")
    return head


def _verify_connection(connection, expected_head: str) -> None:
    try:
        row = (
            connection.execute(
                text(
                    """
                SELECT current_database() AS database_name,
                       current_user AS role_name,
                       inet_server_addr()::text AS server_address,
                       database.datistemplate AS is_template,
                       role.rolsuper AS is_superuser,
                       role.rolcreatedb AS can_create_databases,
                       role.rolcreaterole AS can_create_roles,
                       role.rolreplication AS can_replicate,
                       role.rolbypassrls AS can_bypass_rls,
                       has_database_privilege(current_user, current_database(), 'CONNECT')
                           AS can_connect,
                       has_schema_privilege(current_user, 'public', 'USAGE') AS schema_usage,
                       has_table_privilege(current_user, 'public.users', 'SELECT') AS users_read,
                       has_table_privilege(current_user, 'public.users', 'INSERT') AS users_insert,
                       has_table_privilege(current_user, 'public.locations', 'SELECT') AS locations_read,
                       has_table_privilege(current_user, 'public.locations', 'INSERT') AS locations_insert,
                       has_table_privilege(current_user, 'public.reports', 'SELECT') AS reports_read,
                       has_table_privilege(current_user, 'public.reports', 'INSERT') AS reports_insert,
                       has_table_privilege(current_user, 'public.report_history', 'SELECT') AS history_read,
                       has_table_privilege(current_user, 'public.report_history', 'INSERT') AS history_insert,
                       has_sequence_privilege(current_user, pg_get_serial_sequence('public.users','id'), 'USAGE') AS users_sequence,
                       has_sequence_privilege(current_user, pg_get_serial_sequence('public.locations','id'), 'USAGE') AS locations_sequence,
                       has_sequence_privilege(current_user, pg_get_serial_sequence('public.reports','id'), 'USAGE') AS reports_sequence,
                       has_sequence_privilege(current_user, pg_get_serial_sequence('public.report_history','id'), 'USAGE') AS history_sequence,
                       (SELECT version_num FROM public.alembic_version) AS revision
                FROM pg_roles AS role
                JOIN pg_database AS database ON database.datname = current_database()
                WHERE role.rolname = current_user
                """
                )
            )
            .mappings()
            .one_or_none()
        )
        if row is None:
            raise SeedSafetyError("The connected database identity could not be verified")
        try:
            address = ipaddress.ip_interface(row["server_address"]).ip
        except (ValueError, TypeError):
            raise SeedSafetyError("The database server is not on a private address") from None
        privileges = (
            "can_connect",
            "schema_usage",
            "users_read",
            "users_insert",
            "locations_read",
            "locations_insert",
            "reports_read",
            "reports_insert",
            "history_read",
            "history_insert",
            "users_sequence",
            "locations_sequence",
            "reports_sequence",
            "history_sequence",
        )
        if not (
            row["database_name"] == EXPECTED_DATABASE
            and row["role_name"] == EXPECTED_ROLE
            and address.is_private
            and not address.is_loopback
            and not row["is_template"]
            and not row["is_superuser"]
            and not row["can_create_databases"]
            and not row["can_create_roles"]
            and not row["can_replicate"]
            and not row["can_bypass_rls"]
            and all(row[privilege] for privilege in privileges)
            and row["revision"] == expected_head
        ):
            raise SeedSafetyError(
                "The connected database identity, privileges, or migration head is unsafe"
            )
    except SeedSafetyError:
        raise
    except Exception:
        raise SeedSafetyError(
            "Database safety verification failed; sensitive diagnostics are withheld"
        ) from None


def _status_history(spec: ReportSpec) -> tuple[tuple[str | None, str, datetime], ...]:
    if spec.status == "pending":
        return ((None, "pending", spec.created_at),)
    if spec.status == "in_progress":
        return (
            (None, "pending", spec.created_at),
            ("pending", "in_progress", spec.updated_at),
        )
    transition_at = spec.created_at + timedelta(hours=5, minutes=spec.sequence % 60)
    return (
        (None, "pending", spec.created_at),
        ("pending", "in_progress", transition_at),
        ("in_progress", "resolved", spec.updated_at),
    )


def _assert_existing_report_matches(
    session: Session,
    report: Report,
    spec: ReportSpec,
    user: User,
    admin: User,
    location: Location,
) -> None:
    history = list(
        session.scalars(
            select(ReportHistory)
            .where(ReportHistory.report_id == report.id)
            .order_by(ReportHistory.timestamp, ReportHistory.id)
        )
    )
    expected_history = tuple(
        (previous_status, status) for previous_status, status, _ in _status_history(spec)
    )
    if len(history) != len(expected_history):
        raise SeedSafetyError("A demo seed marker conflicts with existing report or history data")
    actual = tuple((entry.previous_status, entry.status) for entry in history)
    timestamps = tuple(entry.timestamp for entry in history)
    changed_by = tuple(entry.changed_by for entry in history)
    expected_changed_by = (user.id,) + (admin.id,) * (len(expected_history) - 1)
    exact_shape = (
        report.title == spec.title
        and report.description == spec.description
        and report.category == spec.category
        and report.status == spec.status
        and report.user_id == user.id
        and report.location_id == location.id
        and actual == expected_history
        and changed_by == expected_changed_by
        and timestamps == tuple(sorted(timestamps))
        and len(set(timestamps)) == len(timestamps)
        and report.created_at == timestamps[0]
        and report.updated_at == timestamps[-1]
    )
    if not exact_shape:
        raise SeedSafetyError("A demo seed marker conflicts with existing report or history data")


def _insert_reports_and_history(
    session: Session,
    specs: tuple[ReportSpec, ...],
    existing_markers: dict[str, Report],
    users: dict[str, User],
    locations: dict[tuple[str, str], Location],
) -> tuple[int, int]:
    created = 0
    existing = 0
    admin = users["admin@example.com"]
    for spec in specs:
        marker = REPORT_MARKER.format(sequence=spec.sequence)
        found = existing_markers.get(marker)
        user = users[spec.owner_email]
        location = locations[spec.location]
        if found is not None:
            _assert_existing_report_matches(session, found, spec, user, admin, location)
            existing += 1
            continue

        report = Report(
            user_id=user.id,
            location_id=location.id,
            title=spec.title,
            description=spec.description,
            category=spec.category,
            status=spec.status,
            created_at=spec.created_at,
            updated_at=spec.updated_at,
        )
        session.add(report)
        session.flush()
        for previous_status, status, timestamp in _status_history(spec):
            session.add(
                ReportHistory(
                    report_id=report.id,
                    changed_by=user.id if previous_status is None else admin.id,
                    previous_status=previous_status,
                    status=status,
                    timestamp=timestamp,
                )
            )
        created += 1
    session.flush()
    return created, existing


def _apply_seed(
    session: Session,
    passwords: dict[str, str],
    *,
    seeded_at: datetime | None = None,
) -> SeedResult:
    """Apply the records in the caller's transaction (used by guarded integration tests)."""
    specs = build_report_specs(seeded_at)
    allowed_emails = {account.email for account in DEMO_ACCOUNTS}
    if set(passwords) - allowed_emails:
        raise SeedSafetyError("The demo password input contains an unsupported account")

    account_by_email: dict[str, AccountSpec] = {account.email: account for account in DEMO_ACCOUNTS}
    existing_users = {
        user.email.strip().lower(): user
        for user in session.scalars(
            select(User).where(func.lower(func.btrim(User.email)).in_(allowed_emails))
        )
    }
    for email, user in existing_users.items():
        if user.role != account_by_email[email].role:
            raise SeedSafetyError("A pre-existing demo account has an unexpected role")
    missing_emails = allowed_emails - existing_users.keys()
    if missing_emails - passwords.keys():
        raise SeedSafetyError("Passwords are required for each new demo account")

    expected_locations = {(item.building, item.room): item for item in DEMO_LOCATIONS}
    existing_locations = {
        (location.building, location.room): location
        for location in session.scalars(select(Location))
        if (location.building, location.room) in expected_locations
    }
    existing_markers: dict[str, Report] = {}
    for report in session.scalars(select(Report).where(Report.title.like("[DEMO-SEED-%"))):
        marker = report.title.split("]", maxsplit=1)[0] + "]"
        if marker not in {REPORT_MARKER.format(sequence=item.sequence) for item in specs}:
            raise SeedSafetyError("An unrecognized demo seed marker already exists")
        if marker in existing_markers:
            raise SeedSafetyError("Duplicate demo seed markers already exist")
        existing_markers[marker] = report

    # Validate all existing seed records before adding any account, location, report, or history.
    if existing_markers:
        users_for_validation = dict(existing_users)
        for account in DEMO_ACCOUNTS:
            if account.email not in users_for_validation:
                raise SeedSafetyError("Seeded reports exist without their expected user accounts")
        admin = users_for_validation["admin@example.com"]
        locations_for_validation = dict(existing_locations)
        for spec in specs:
            marker = REPORT_MARKER.format(sequence=spec.sequence)
            report = existing_markers.get(marker)
            if report is None:
                continue
            location = locations_for_validation.get(spec.location)
            user = users_for_validation.get(spec.owner_email)
            if location is None or user is None:
                raise SeedSafetyError("Existing demo reports do not match seeded entities")
            _assert_existing_report_matches(session, report, spec, user, admin, location)

    for account in DEMO_ACCOUNTS:
        if account.email in existing_users:
            continue
        session.add(
            User(
                name=account.name,
                email=account.email,
                password_hash=hash_password(passwords[account.email]),
                role=account.role,
            )
        )
    session.flush()
    all_users = {
        user.email.strip().lower(): user
        for user in session.scalars(
            select(User).where(func.lower(func.btrim(User.email)).in_(allowed_emails))
        )
    }

    for key, location_spec in expected_locations.items():
        if key not in existing_locations:
            session.add(Location(building=location_spec.building, room=location_spec.room))
    session.flush()
    all_locations = {
        (location.building, location.room): location
        for location in session.scalars(select(Location))
        if (location.building, location.room) in expected_locations
    }

    created_reports, existing_reports = _insert_reports_and_history(
        session, specs, existing_markers, all_users, all_locations
    )
    return SeedResult(
        accounts_created=len(missing_emails),
        accounts_existing=len(existing_users),
        locations_created=len(expected_locations.keys() - existing_locations.keys()),
        locations_existing=len(existing_locations),
        reports_created=created_reports,
        reports_existing=existing_reports,
    )


def seed_demo(
    settings: Settings | None = None,
    *,
    seed_enabled: bool | str | None = None,
    passwords_json: str | None = None,
    passwords_stdin: TextIO | None = None,
    verify_only: bool = False,
) -> SeedResult | None:
    """Verify the isolated target, then seed it in a single transaction."""
    configured = settings or Settings()
    authorization = (
        os.environ.get(SEED_ENABLE_VARIABLE, "false") if seed_enabled is None else seed_enabled
    )
    url = validate_seed_configuration(configured, seed_enabled=authorization)
    passwords: dict[str, str] = {}
    if not verify_only:
        if passwords_stdin is not None:
            if passwords_json is not None:
                raise SeedSafetyError("Choose one private demo password input source")
            passwords_json = passwords_stdin.read()
        if passwords_json is None:
            passwords_json = os.environ.get(PASSWORD_MAP_VARIABLE)
        passwords = parse_password_map(
            passwords_json, allowed_emails={account.email for account in DEMO_ACCOUNTS}
        )
    head = _migration_head()
    engine = create_engine(
        url,
        pool_pre_ping=True,
        hide_parameters=True,
        echo=False,
        connect_args={"connect_timeout": 3},
    )
    try:
        try:
            with engine.connect() as connection:
                _verify_connection(connection, head)
            if verify_only:
                return None
            with Session(engine) as session, session.begin():
                session.execute(
                    text("SELECT pg_advisory_xact_lock(:lock_key)"), {"lock_key": ADVISORY_LOCK_KEY}
                )
                _verify_connection(session.connection(), head)
                result = _apply_seed(session, passwords)
        except SeedSafetyError:
            raise
        except (SQLAlchemyError, OSError, ValueError):
            raise SeedSafetyError(
                "Demo seeding failed; database diagnostics are withheld"
            ) from None
    finally:
        engine.dispose()
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seed the isolated ReportLink demo database.")
    parser.add_argument(
        "--passwords-stdin",
        action="store_true",
        help="read a private email-to-password JSON object from standard input",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="verify demo identity, privileges, migration head, and authorization without writes",
    )
    arguments = parser.parse_args(argv)
    try:
        result = seed_demo(
            passwords_stdin=sys.stdin if arguments.passwords_stdin else None,
            verify_only=arguments.verify_only,
        )
    except SeedSafetyError as exc:
        print(f"Demo seeding refused: {exc}", file=sys.stderr)
        return 2
    except Exception:
        print("Demo seeding failed; sensitive diagnostics are withheld.", file=sys.stderr)
        return 1
    if result is None:
        print(
            "Demo target, privileges, migration head, and explicit authorization verified; no writes made."
        )
        return 0
    print(
        "Demo seed complete: "
        f"accounts created={result.accounts_created}, existing={result.accounts_existing}; "
        f"locations created={result.locations_created}, existing={result.locations_existing}; "
        f"reports created={result.reports_created}, existing={result.reports_existing}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
