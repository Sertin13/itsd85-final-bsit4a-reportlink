# ReportLink Database Design

Status: Logical design implemented as the initial Task 004.2 database baseline; formal human acceptance remains pending.
Database: PostgreSQL.
ORM: SQLAlchemy.
Migration tool: Alembic.

## 1. Users

| Field | Type | Constraint |
|---|---|---|
| id | BIGINT | Primary key, identity |
| name | VARCHAR(150) | Not null |
| email | VARCHAR(254) | Unique, not null |
| password_hash | TEXT | Not null |
| role | VARCHAR(20) | Not null; CHECK in (`student`, `admin`) |
| created_at | TIMESTAMPTZ | Not null |
| updated_at | TIMESTAMPTZ | Not null |

## 2. Locations

| Field | Type | Constraint |
|---|---|---|
| id | BIGINT | Primary key, identity |
| building | VARCHAR(150) | Not null |
| room | VARCHAR(100) | Not null |
| created_at | TIMESTAMPTZ | Not null |
| updated_at | TIMESTAMPTZ | Not null |

Building and room are trimmed at the ORM boundary, must be unique as a combination,
and have database CHECK constraints rejecting leading or trailing whitespace from
direct SQL or other writers. Comparison remains case-sensitive.

## 3. Reports

| Field | Type | Constraint |
|---|---|---|
| id | BIGINT | Primary key, identity |
| user_id | BIGINT | Foreign key to Users |
| location_id | BIGINT | Foreign key to Locations |
| title | VARCHAR(150) | Not null |
| description | TEXT | Not null |
| status | VARCHAR(20) | Not null, DEFAULT `pending`; CHECK in (`pending`, `in_progress`, `resolved`) |
| created_at | TIMESTAMPTZ | Not null |
| updated_at | TIMESTAMPTZ | Not null |

Allowed statuses:
- pending
- in_progress
- resolved

Students can edit or delete only their own pending reports.

Administrators manage all reports.

Referenced locations cannot be deleted.

## 4. ReportHistory

| Field | Type | Constraint |
|---|---|---|
| id | BIGINT | Primary key, identity |
| report_id | BIGINT | Foreign key to Reports |
| changed_by | BIGINT | Foreign key to Users |
| previous_status | VARCHAR(20) | Nullable; null only for initial history row; otherwise CHECK in supported statuses |
| status | VARCHAR(20) | Not null; CHECK in supported statuses |
| timestamp | TIMESTAMPTZ | Not null |

History records are created when a report is submitted
or its status changes.

## 5. DetectionLogs

| Field | Type | Constraint |
|---|---|---|
| id | BIGINT | Primary key, identity |
| user_id | BIGINT | Foreign key to Users |
| report_id | BIGINT | Nullable foreign key to Reports |
| input_reference | VARCHAR(64) | Not null |
| output | JSONB | Not null |
| score | DOUBLE PRECISION | Nullable; CHECK null or between 0 and 1 |
| version | VARCHAR(50) | Not null |
| threshold | DOUBLE PRECISION | Not null; CHECK between 0 and 1 |
| outcome | VARCHAR(30) | Not null |
| processing_ms | DOUBLE PRECISION | Nullable; CHECK null or >= 0 |
| timestamp | TIMESTAMPTZ | Not null |

Output contains candidate IDs and similarity scores.
`input_reference` must be an opaque random reference or a keyed HMAC; avoid a plain unsalted digest of predictable report text because it can be guessed offline. Do not persist submitted report text in the detection log.

Do not store passwords, tokens or unnecessary personal data.

The report_id can remain null when a report has not
yet been submitted.

## 6. Relationships

- Users.id -> Reports.user_id (1:N)
- Locations.id -> Reports.location_id (1:N)
- Reports.id -> ReportHistory.report_id (1:N)
- Users.id -> ReportHistory.changed_by (1:N)
- Users.id -> DetectionLogs.user_id (1:N)
- Reports.id -> DetectionLogs.report_id (1:N, optional)

## 7. Proposed Referential Actions

- Reports.user_id: RESTRICT
- Reports.location_id: RESTRICT
- ReportHistory.report_id: CASCADE
- ReportHistory.changed_by: RESTRICT
- DetectionLogs.user_id: RESTRICT
- DetectionLogs.report_id: SET NULL

Report deletion removes its status history.

Detection logs remain after report deletion with `report_id` set to
null, subject to the proposed evaluation-period retention policy
in section 12.

## 8. Proposed Indexes

- Users.email (unique)
- Locations.building and room (composite unique)
- Reports.user_id
- Reports.location_id and status
- Reports.created_at
- ReportHistory.report_id and timestamp
- DetectionLogs.user_id
- DetectionLogs.report_id
- DetectionLogs.timestamp

## 9. Integrity, Ownership and Index Review

Implemented constraints in the Task 004.2 baseline:
- Make all required foreign keys explicitly `NOT NULL`; retain nullable `ReportHistory.previous_status`, `DetectionLogs.report_id`, `score`, and `processing_ms` as shown.
- Add CHECK constraints for the enumerated user roles and report/history statuses, and numeric ranges/nonnegative duration shown above. A database CHECK cannot enforce the multi-row status transition graph; enforce that graph transactionally in the service.
- Preserve unique normalized user email and unique `(building, room)`. Specify whether case/whitespace normalization is lower-case plus trim before relying on the email unique constraint; collation behavior is deployment-specific.
- Normalize building and room by trimming surrounding whitespace while preserving case; PostgreSQL CHECK constraints enforce this invariant independently of the ORM. Revision `01ad7aa7c2a5` adds `ck_locations_building_trimmed` and `ck_locations_room_trimmed`.
- Keep creation/update timestamps `TIMESTAMPTZ NOT NULL` in UTC. Application code sets `updated_at` on ORM updates; no database trigger is designed.
- Ownership is taken from authenticated identity, never request-supplied `user_id`. User/report and actor/history references are restrictive. History deletion follows report deletion. Detection logs may be detached from a deleted report while their unapproved retention period remains in effect.

Recommended indexes already listed below match common ownership/filter/join queries. PostgreSQL does not automatically index the referencing side of foreign keys; the listed report/history/log indexes should be retained and checked against actual query patterns. The `(location_id,status)` index does not replace `user_id` or `created_at` indexes for distinct filters. Avoid adding indexes until migrations/query plans justify their write/storage cost.

- Normalize email addresses before storage.
- Hash passwords using Argon2id with parameters benchmarked on target hardware; the proposal must select and record the library and work factor.
- Enforce role, status, numeric-range and foreign-key constraints.
- Validate all inputs in FastAPI.
- Use parameterized SQLAlchemy queries.
- Store timestamps in UTC.
- Use environment variables for database credentials.
- Perform schema changes through Alembic.
- Use synthetic data for development seeds.
- Test foreign keys and deletion restrictions.

## 10. Requirements Mapping

- B2: Two CRUD resources and five related entities.
- B3: Secure password storage.
- B4: Role-based access control.
- D1: Relational database and constraints.
- D2: Migrations and seed data.
- D3: Environment-based credentials.
- D4: Tested database backup and restore.
- T4: Technology integration traceability.

## 11. Verification Status

The five entity tables are implemented in SQLAlchemy. Initial Alembic revision `b3da3d075c7c` creates them; follow-up revision `01ad7aa7c2a5` adds database-enforced location trimming checks. Development PostgreSQL schema inspection confirmed the expected five application tables, foreign keys, indexes, identity primary keys, timestamp defaults and referential actions. The isolated disposable PostgreSQL database passed upgrade from the initial revision, upgrade to head, repeated upgrade, downgrade one revision, re-upgrade and `alembic check`. Synthetic location seeding is idempotent and refuses production mode. PostgreSQL integrity tests cover normalized email uniqueness, location uniqueness and trim checks, foreign keys, status/role/range checks, transaction rollback, timestamp update behavior and ORM/database deletion actions. See `docs/reports/CHECKPOINT_08_1_DATABASE_FOUNDATION_REVIEW.md` for current evidence and remaining acceptance limits.

The database layer does not implement report-management or authentication services. Initial history-row semantics, status transitions, retention/deletion, and opaque `input_reference` generation remain application-level or later-stage work. `threshold` is required by the proposed schema. Formal human acceptance remains pending.

Instructor approval and final retention rules remain pending.

## 12. Proposed Detection Log Retention Policy

This is a technical proposal, not an approved institutional retention
rule. Retain only the minimum linkable detection metadata needed for
the project evaluation, UAT, defense and verification through posting
of final grades. Delete or irreversibly anonymize linkable detection
logs within 30 calendar days after final grades are posted. Backups
containing deleted logs must expire or be purged within 30 calendar
days after primary deletion.

An extension requires written instructor/institution approval with a
stated purpose and end date. Preserve only non-identifying aggregate
evaluation results after deletion. Development and test fixtures must
be synthetic; any real evaluation data requires approved consent and
privacy handling. The policy does not define retention for submitted
facility reports or user accounts.

`LOG-04` in `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md` is the
planned verification case. No retention or deletion job has been
implemented or tested.

## 13. Owner-directed concern category revision (proposed)

This revision adds a required `reports.category` value for new report creation:
`appliance`, `electrical`, `plumbing`, `furniture`, `facility`,
`connectivity`, `sanitation`, or `others`. A check constraint restricts the
stable values and `ix_reports_location_category` supports administrator
location/category grouping. The migration backfills historical rows as
`uncategorized`, preserving IDs, ownership, statuses, timestamps, history and
detection-log associations. `uncategorized` is retained as a legacy filter and
display value and cannot be selected for new report creation.

This is owner-directed scope and was not in the current approved proposal
requirements inventory. It remains proposed pending instructor/owner review
and formal acceptance. Downgrade drops category data assigned after upgrade
and is therefore data-destructive; use it only on a disposable database or
after an approved backup/recovery plan.
