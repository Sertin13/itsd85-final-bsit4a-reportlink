# Checkpoint 08 — Task 004.2 Database Foundation

**Date:** 2026-12-06
**Baseline commit:** `6e95434586e28908896d5e6d5a3295b1ac573ac3`
**Scope:** Task 004.2 SQLAlchemy/PostgreSQL persistence foundation, migrations, synthetic seed data, readiness endpoint, and isolated verification.
**Human acceptance:** Pending; this report records technical evidence only.

## 1. Scope and acceptance basis

The owner explicitly authorized Task 004.2. The roadmap and prior Task 004 progress define database models, migrations and seed data as Task 004 work, while Checkpoint 07.3 confirms those items were not started. The repository does not provide a separate detailed Task 004.2 acceptance record. This checkpoint therefore treats the requested implementation list and the database design as the technical acceptance basis, and does not mark Task 004.1 or Tasks 001–003 accepted.

Planning inventories were rechecked: **36 technical requirements, 18 API operations, 10 proposed UI screens, and 116 planned test IDs**. These counts remain planning/traceability inventories; the 28 executed backend foundation tests do not mean all 116 application cases are complete.

Implemented scope is limited to database settings and lifecycle, five data models and relationships, schema integrity, Alembic setup and initial migration, synthetic location seed, database readiness/B8 response, and isolated tests. No authentication endpoints, report-management endpoints, NLP processing, frontend functionality, production connection, backup/restore operation, or next roadmap task was implemented.

## 2. PostgreSQL development and test environments

`backend/compose.database.yaml` defines two PostgreSQL 16 services:

- `reportlink-postgres-dev` is published only on `127.0.0.1:55432`, uses project volume `reportlink-postgres-dev-data`, and is healthy.
- `reportlink-postgres-test` is published only on `127.0.0.1:55433` and stores its data in container `tmpfs`, making its database disposable when that container is removed.

Both containers use the generated local-only settings in ignored `backend/.env`. That file is not tracked or included in this report. `backend/.env.example` contains placeholders only. No existing non-ReportLink container or database was accessed or changed. Compose service health checks reported both services healthy; PostgreSQL `pg_isready` and SQLAlchemy connections succeeded.

Recreate or start the isolated services with:

```powershell
docker compose --env-file backend/.env -p reportlink-db -f backend/compose.database.yaml up -d postgres-dev postgres-test
```

## 3. Implemented schema

| Table | Columns and relationships | Constraints and indexes |
|---|---|---|
| `users` | Identity `BIGINT` key; name, normalized email, password hash, role, created/updated timestamps | `role` is `student` or `admin`; unique functional index on `lower(btrim(email))`; role check; timestamp defaults |
| `locations` | Identity key; building, room, created/updated timestamps | Unique `(building, room)`; timestamps default to database `now()` |
| `reports` | Identity key; required user/location references; title, description, status, created/updated timestamps | User and location FKs `RESTRICT`; status check for `pending`, `in_progress`, `resolved`; indexes on user, `(location_id, status)`, and creation time |
| `report_history` | Identity key; report and actor references; nullable previous status, new status, timestamp | Report FK `CASCADE`; actor FK `RESTRICT`; status checks; `(report_id, timestamp)` index |
| `detection_logs` | Identity key; required user, optional report, opaque-reference slot, JSONB output, nullable score and duration, required version/threshold/outcome, timestamp | User FK `RESTRICT`; report FK `SET NULL`; score/threshold in `[0,1]`; duration nonnegative; indexes on user, report, and timestamp |

All required fields are `NOT NULL`; nullable fields follow the proposed database design. Timestamps use timezone-aware PostgreSQL types. Email input trims and lowercases in SQLAlchemy, with a functional unique index also protecting direct SQL inserts. Building and room values trim whitespace while preserving case. Database constraints and PostgreSQL tests verify the implemented integrity rules.

`updated_at` defaults to database `now()` and SQLAlchemy refreshes it on ORM updates; there is no database trigger. The database cannot enforce that a null `previous_status` occurs only on a report's first history row, and status transition rules remain service-level work for a later task. `input_reference` is only a schema field here; no reference-generation or NLP logging service was implemented. Detection-log retention remains unapproved and no cleanup job exists.

## 4. SQLAlchemy, migrations, seed, and readiness

- `backend/app/config.py` stores `DATABASE_URL` and `TEST_DATABASE_URL` as Pydantic `SecretStr` values.
- `backend/app/database.py` provides a lazy PostgreSQL/Psycopg engine, parameter hiding, pool pre-ping, two-second connection timeout, session context, commit/rollback transaction context, request-session dependency, readiness probe and engine disposal.
- `backend/app/models/entities.py` and `backend/app/models/__init__.py` define the declarative base, five mapped entities and relationships.
- `backend/alembic.ini`, `backend/migrations/env.py` and revision `b3da3d075c7c` create the schema. Alembic selects the isolated test database when `APP_ENV=test` and `TEST_DATABASE_URL` is set.
- `backend/app/seed.py` inserts two synthetic locations idempotently and refuses to run in production mode. It creates no accounts or credentials.
- `/api/health` executes `SELECT 1`: healthy/connected returns HTTP 200; missing configuration returns 503 with `not_configured`; a failed probe returns 503 with `unavailable`. Response content contains no connection details. The version is taken from configured `APP_VERSION`, which is `development` locally. Production injection of the deployed commit ID remains unverified.

## 5. Verification results

Commands were run from `backend/` using the existing ignored Python 3.11 virtual environment. No Python packages or dependency manifests were changed.

| Check | Result |
|---|---|
| Existing Task 004.1 tests re-executed as part of the full suite | 14 existing foundation tests included and passed |
| New Task 004.2 database foundation tests | 14 new tests included and passed |
| `python -m pytest -q` | **28 passed**, 1 existing third-party Starlette/AnyIO TestClient deprecation warning |
| `ruff check .` | Passed; all checks passed |
| `ruff format --check .` | Passed; all 19 checked Python files already formatted |
| `python -m pip check` | Passed; no broken requirements found |
| `alembic check` against development database | Passed; no new upgrade operations detected |
| Alembic disposable test database | Upgrade, repeat upgrade, downgrade to base, re-upgrade, and `current` all passed; revision `b3da3d075c7c (head)` |
| PostgreSQL schema inspection | Five application tables plus `alembic_version`; actual FK actions matched the design; expected indexes present |
| Synthetic seed | Development database: first run inserted 2 sample locations; repeat inserted 0. Production mode refusal verified in tests. |
| Health unit/integration behavior | Connected HTTP 200; unavailable HTTP 503; not-configured HTTP 503; test asserts the secret is absent from responses |
| Local runtime | Uvicorn bound to `127.0.0.1:8765`; `/api/health` returned healthy/connected and `/api/docs` returned HTTP 200; process stopped after verification |
| Docker | Both isolated PostgreSQL Compose services reported healthy on loopback-only host ports |
| Backend Docker image/runtime | `reportlink-backend:checkpoint08` built from `backend/Dockerfile`; an isolated container on the ReportLink Compose network connected to PostgreSQL, returned healthy/connected, served `/api/docs` with HTTP 200, and was stopped/removed after verification |
| README documentation links | 27 local links resolved; no broken links. Updated Markdown files had balanced fenced code blocks and no trailing whitespace. |

The database test fixture validates the test URL is exactly the isolated loopback `reportlink_test` database on port 55433 before dropping or recreating schema objects. It resets the Alembic version marker together with model tables to prevent a false “already migrated” state. No production or unrelated database was used.

The 28 executable tests are foundation tests, not completion of the broader 116-case planned system-test inventory. Some mapped DB cases remain partial: atomic report/history service operations, pre-submission detection-log lifecycle, future-version upgrade/data preservation, and backup/restore have not been tested. Case-level crosswalk status is updated in `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`.

## 6. Security and privacy

- Local PostgreSQL credentials were randomly generated and are stored only in ignored `backend/.env`; values are deliberately omitted.
- The temporary Docker runtime env file `backend/.env.docker` is also ignored and was not staged. `.gitignore` now additionally excludes `backup/`, `backups/`, and common `.old`, `.orig`, `.swp`, and editor backup files; example paths were verified ignored.
- Nine pre-existing backup artifacts were found; all nine matched Git ignore rules and were left untouched.
- Database URLs use `SecretStr`; SQLAlchemy hides statement parameters; engine and readiness errors do not return the connection URL or driver details.
- PostgreSQL is published only on host loopback. The test database uses disposable in-container storage.
- Synthetic-only test data uses `.test` email addresses and non-usable password-hash placeholders. Seed data consists only of sample locations.
- No private academic references, backups, environment files, production data, or real credentials were staged or committed. Git staging remained empty; no commit or push was made.
- A credential-pattern scan found two matches on the OpenAPI login/token example fields (`password` and `access_token`); they were reviewed as illustrative API examples, not live credentials. No private-key/cloud-token pattern or absolute machine path was found in public commit candidates. The private references directory has zero tracked files.

## 7. Files changed

**Backend implementation and tests:** `backend/app/config.py`, `backend/app/database.py`, `backend/app/main.py`, `backend/app/models/__init__.py`, `backend/app/models/entities.py`, `backend/app/seed.py`, `backend/.env.example`, `backend/compose.database.yaml`, `backend/alembic.ini`, `backend/migrations/env.py`, `backend/migrations/script.py.mako`, `backend/migrations/versions/b3da3d075c7c_initial_database_foundation.py`, `backend/tests/conftest.py`, `backend/tests/test_database_foundation.py`, `backend/tests/test_database_integration.py`.

**Documentation:** `.gitignore`, `README.md`, `docs/api/API_CONTRACT.md`, `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`, `docs/architecture/DATABASE_DESIGN.md`, `docs/diagrams/DATABASE_ERD.mmd`, `docs/planning/DEVELOPMENT_ROADMAP.md`, `docs/planning/PRE_IMPLEMENTATION_GATE_CHECKLIST.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`, `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`, `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md`, `docs/progress/TASK_004_PROGRESS.md`, and this report. The implementation plan is in `docs/superpowers/plans/2026-12-06-task-004-2-database-foundation.md`.

## 8. Remaining blockers and readiness

**Technical readiness:** The Task 004.2 database baseline and focused local verification are ready for human review. The initial migration is reproducible on the isolated PostgreSQL target and the current test suite passes.

**Acceptance and downstream gates remain open:**

- Formal human acceptance of Task 004.2 and Task 004.1 remains pending; Tasks 001–003 remain marked in progress.
- Instructor proposal approval is owner-reported; written approval evidence was not independently verified.
- Production commit-ID injection for B8 remains unverified.
- Authentication, report CRUD/history services, NLP processing, and frontend work are outside this checkpoint.
- Administrator report-creation policy, detection-log retention, privacy/evaluation approvals and real-data handling remain unresolved until the corresponding features/data collection.
- D4 backup/restore, hosting, public HTTPS and CI/CD remain later deployment work.

No later task was started. Preserve this local database baseline and obtain review/acceptance for Task 004.2 before proceeding to the next roadmap task.
