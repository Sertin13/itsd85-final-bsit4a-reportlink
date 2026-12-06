# ReportLink Database Design

Status: Proposed detailed design.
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

Building and room must be unique as a combination.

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

Recommended constraints (proposed, not implemented):
- Make all required foreign keys explicitly `NOT NULL`; retain nullable `ReportHistory.previous_status`, `DetectionLogs.report_id`, `score`, and `processing_ms` as shown.
- Add CHECK constraints for the enumerated user roles and report/history statuses, and numeric ranges/nonnegative duration shown above. A database CHECK cannot enforce the multi-row status transition graph; enforce that graph transactionally in the service.
- Preserve unique normalized user email and unique `(building, room)`. Specify whether case/whitespace normalization is lower-case plus trim before relying on the email unique constraint; collation behavior is deployment-specific.
- Keep creation/update timestamps `TIMESTAMPTZ NOT NULL` in UTC. Application code must set `updated_at` on every relevant update; no database trigger is currently designed.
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

This is a proposed logical database design. The table above now states required-nullability, defaults, key checks and referential behavior; no PostgreSQL schema exists to verify these definitions. `threshold` is treated as required for every completed detection log; if failed/unavailable attempts need logs without a threshold, revise it to nullable explicitly before implementation.

No PostgreSQL tables, migrations, seed data or database
tests have been implemented.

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
