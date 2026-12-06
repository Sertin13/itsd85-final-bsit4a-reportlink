# Task 004.2 Database Foundation Implementation Plan

**Goal:** Add an isolated PostgreSQL-backed SQLAlchemy/Alembic foundation with verified schema integrity, transactions, readiness and synthetic tests, without implementing application business endpoints.

**Architecture:** Keep persistence in focused backend modules (`database.py`, `models.py`, seed module). Use lazy SQLAlchemy engine creation from a secret URL, session/context-manager cleanup, PostgreSQL migrations, and independent loopback-only development and disposable test containers.

**Tech Stack:** Existing SQLAlchemy 2.0.40, Alembic 1.15.2, Psycopg 3.2.9, PostgreSQL Docker image, Pytest.

**Spec:** `docs/architecture/DATABASE_DESIGN.md`, `docs/diagrams/DATABASE_ERD.mmd`, `docs/planning/DEVELOPMENT_ROADMAP.md`, and Checkpoint 08 request.

## Global Constraints

- Preserve Task 004.1 behavior and its 14 tests.
- Use synthetic data only; no production database or unrelated Docker resources.
- Do not implement auth/report/NLP/frontend endpoints.
- Keep credentials in ignored local configuration; never print URL/password values.
- No Git staging, commit, or push.

## Review Focus

- Foreign-key delete actions must be enforced by PostgreSQL and not bypassed by ORM cascades.
- Normalized email uniqueness must survive case and surrounding-space variation.
- Transactions must commit on success, rollback on failure, and always close sessions.
- Health must distinguish absent configuration, unreachable DB, and ready DB without leaking connection details.
- Alembic downgrade/re-upgrade must target only the disposable test database.

---

### Task 1: Model and session contracts

**Files:** `backend/app/database.py`, `backend/app/models.py`, focused database tests.

- Write tests for model constraints/relationships and session transaction/cleanup behavior; observe expected failures.
- Implement Settings database URL, lazy engine/session creation, transaction scope, five mapped entities, indexes, checks and foreign-key actions.
- Run focused tests against isolated PostgreSQL.

### Task 2: Docker environments and migrations

**Files:** `backend/compose.database.yaml`, `backend/alembic.ini`, `backend/migrations/`, `backend/db/`.

- Configure separate loopback-only development and ephemeral test PostgreSQL services.
- Keep Compose credentials in ignored `backend/.env`.
- Configure Alembic and write the initial migration; verify upgrade, downgrade to base and re-upgrade only on the ephemeral test service.
- Inspect live PostgreSQL schema and constraints.

### Task 3: Seed, readiness and integration tests

**Files:** `backend/app/seed.py`, health route/tests, database integration tests.

- Add idempotent synthetic location seed data and prevent execution in production mode.
- Add DB readiness probe and complete B8 health fields using the runtime version as the commit identifier until Git SHA injection is implemented.
- Test CRUD-level persistence, constraints, cascades/restrict/set-null, transaction rollback, seed idempotency and health states using the disposable test database.

### Task 4: Documentation and full verification

**Files:** database design, roadmap, Task 004 progress, requirements traceability, Checkpoint 08 report.

- Record finalized schema decisions and observed evidence, distinguishing implementation from formal review.
- Run full Pytest, Ruff, imports, pip check, Alembic lifecycle, PostgreSQL inspection, runtime, Docker and privacy/whitespace checks.
- At Checkpoint 08, leave changes unstaged and uncommitted. Checkpoint 08.1 subsequently authorizes one local commit after review and staged verification; pushing remains prohibited.
