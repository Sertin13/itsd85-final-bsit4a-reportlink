# Checkpoint 07.3 — Backend Foundation Review and Implementation Baseline

**Date:** 2026-12-06
**Scope:** Task 004.1 backend foundation review, focused corrections, executable verification, and local implementation baseline.
**Formal acceptance:** Technical evidence prepared; human Task 004.1 acceptance remains pending.
**Academic status:** The owner reports instructor proposal approval; no written decision record was supplied for independent verification. Tasks 001–003 remain in progress and are not marked accepted.

## 1. Executive summary

Reviewed the actual Task 004.1 source, config, tests, API contract, Dockerfile, and progress/acceptance records. Settings validation, request validation, standardized errors, HTTP exception status/header behavior, health state, app routes and OpenAPI generation are covered. No database, authentication, report-management, NLP, frontend, or Task 004.2 functionality is present.

One confirmed security defect was corrected. Starlette's built-in server-error middleware sends the generic 500 response and then re-raises the original exception so the ASGI server can log its traceback and exception text. The new ASGI error boundary catches unhandled HTTP exceptions inside that outer middleware, returns the same generic error envelope, and logs only a generic message. A regression test first reproduced the exception escaping TestClient, then passed after the fix while checking the response and captured logs.

The foundation suite now has 14 tests. All pass with one third-party deprecation warning. Ruff, imports, `pip check`, host loopback routes, OpenAPI generation, Docker image build, and loopback container routes passed. No dependency upgrade or warning suppression was made. The 116 planned system tests remain unexecuted.

## 2. Source files reviewed

- `AGENTS.md`, `README.md`, Task 004.1 report and Task 004 progress.
- `backend/app/main.py`, `backend/app/config.py`, `backend/.env.example`, `backend/pyproject.toml`.
- `backend/tests/test_config.py`, `backend/tests/test_main.py`.
- `backend/requirements.txt`, `backend/requirements-dev.txt`, `backend/Dockerfile`, `backend/.dockerignore`.
- `docs/api/API_CONTRACT.md`, `docs/api/openapi.yaml`.
- `docs/architecture/DATABASE_DESIGN.md`, `docs/diagrams/DATABASE_ERD.mmd` for Task 004.2 prerequisites only.
- `docs/planning/DEVELOPMENT_ROADMAP.md`, gate checklist, Task 001–003 acceptance checklist, requirements matrix, and environment readiness record.

## 3. Review findings and corrections

### Confirmed defect

`backend/app/main.py` previously registered an `Exception` handler with Starlette's outer `ServerErrorMiddleware`. Starlette deliberately re-raises exceptions after sending the handled response so the server can log them. A production ASGI server could therefore log a traceback and sensitive exception string even though the client received sanitized JSON.

Added `SanitizedUnhandledErrorMiddleware`. It catches unhandled HTTP exceptions before they reach the outer server-error middleware, emits a generic `INTERNAL_ERROR` JSON response when the response has not started, closes an interrupted response body if needed, and logs no exception object or text. A regression test uses default `TestClient` behavior (which raises if the exception escapes), asserts the generic 500 response, and asserts the synthetic private exception string and traceback are absent from the response and captured application logs.

### Additional coverage strengthening

- Empty `APP_NAME` is rejected by Pydantic settings validation.
- HTTP 401 `WWW-Authenticate` and HTTP 429 `Retry-After` headers survive generic error conversion.
- OpenAPI metadata uses configured title/version, and a clean app instance exposes exactly the health route. Synthetic test routes do not pollute the production app schema.
- Existing checks cover defaults, environment override and invalid values, `.env` loading, debug disabled across development/test/production, health 503, docs/ReDoc/OpenAPI, request-validation 400 with submitted value redacted, HTTP 401/403/404/422/429, and sanitized 500 response/log behavior.

No unrelated refactoring or dependency change was made.

## 4. Deprecation warning

The warning is emitted from installed third-party `starlette/testclient.py:37`, which references `anyio.abc.BlockingPortal`. Installed versions: FastAPI 0.115.12, Starlette 0.46.2, HTTPX 0.28.1, AnyIO 4.16.0. It occurs when TestClient is imported/used during test execution, not during observed Uvicorn runtime requests. It does not affect current test or request correctness. Project code does not use the deprecated alias. No warning suppression or blind dependency upgrade was applied; review upstream compatibility when the planned pins are deliberately refreshed.

## 5. Exact verification results

Using the existing ignored `.venv` with Python 3.11.9; no packages were installed during this checkpoint.

| Command/check | Result |
|---|---|
| `python -m pytest -q` from `backend/` | **14 passed**, one Starlette deprecation warning. |
| `python -m ruff check .` from `backend/` | **Passed.** |
| `python -m ruff format --check .` from `backend/` | **Passed.** |
| `python -m pip check` | **No broken requirements found.** |
| Required import check | **Passed** for FastAPI, Uvicorn, SQLAlchemy, Alembic, Psycopg, pydantic-settings, pytest, pytest-cov and HTTPX. |
| Host loopback Uvicorn | `/api/docs`, `/api/redoc`, `/api/openapi.json` returned HTTP 200; OpenAPI 3.1.0 listed only `/api/health`; health returned HTTP 503 JSON with `database: not_configured`. Spawned Uvicorn session stopped afterward. |
| Docker | Rebuilt `reportlink-backend:dev` successfully after the source change. A uniquely named temporary container bound only to `127.0.0.1` returned docs/ReDoc/OpenAPI 200 and health 503; only that temporary container was removed. |
| Whitespace | `git diff --check` passed; no staged content existed before the authorized commit sequence. Git emitted only line-ending normalization notices for edited Markdown files. |
| Inventories | 36 requirement IDs, 18 API operations, 10 proposed screens and 116 planned test IDs remain present; planned system tests were not run. |

The 14 executed tests verify Task 004.1 foundation behavior only.

## 6. Task 004.1 technical acceptance assessment

| Criterion | Assessment | Evidence / boundary |
|---|---|---|
| Environment-driven config with safe defaults and validation | **Implemented and verified** | Defaults, override, invalid environment, empty name, and `.env` tests pass. |
| FastAPI app initialization and configurable metadata | **Implemented and verified** | App factory; generated OpenAPI metadata assertions. |
| Standard JSON error structure and request-input HTTP 400 | **Implemented and verified** | Exact 400 envelope and submitted-value redaction assertion. |
| HTTP exception status/message handling and header preservation | **Implemented and verified** | 401/403/404/422/429 assertions; WWW-Authenticate and Retry-After preserved. |
| Sanitized HTTP 500 and exception containment | **Implemented and verified** | Regression test confirms exception does not escape and synthetic detail/traceback are absent from response/captured app logs. |
| Docs/ReDoc/OpenAPI route availability and scope | **Implemented and verified** | Unit and host/Docker checks; only health route is present. |
| Health/readiness while DB is absent | **Implemented and verified for scaffold state** | Correct 503 `not_configured`. **Not full B8 compliance:** no commit identifier is reported and no live DB probe is implemented. |
| Ruff/Pytest configuration and focused tests | **Implemented and verified** | Ruff checks pass; 14 tests pass. |
| Non-secret environment example and ignore boundaries | **Implemented and verified** | `.env.example` has non-secret defaults; ignored `.env`, virtualenv, secrets, references and backup patterns verified. |
| Docker build/runtime check | **Implemented and verified** | Existing Dockerfile builds/runs locally; this is not Compose or deployment verification. |
| Human review/acceptance | **Pending human review** | No human Task 004.1 acceptance is fabricated or inferred. |

**Technical readiness: PASS for scoped Task 004.1 foundation. Formal task acceptance: PENDING human review.** B8's eventual commit-version and database-connectivity health contract, business endpoints and all 116 planned system cases remain open.

## 7. Security and privacy checks

- Focused scan of changed source/config/docs found no actual credentials/secrets or absolute machine paths. Two OpenAPI sample values (`example-password` and `REDACTED_EXAMPLE_TOKEN`) are explicit example/placeholders.
- `.venv/`, `.env`, `.env.*` other than `.env.example`, key files, secrets, database/backup files and `docs/references/` remain ignored. Backup ZIP rules are narrow. No private reference, backup, credential or environment secret is in the reviewed change set.
- Synthetic requests only. Validation responses omit submitted values; HTTP and unexpected error responses omit private details; debug tracebacks remain disabled. No production data, paid service, external infrastructure, or public runtime was used.
- The Docker image remains local; nothing was pushed to GitHub.

## 8. Task 004.2 prerequisites (not started)

The roadmap groups application scaffolding, persistence, migrations and seed data under Task 004. Current work intentionally created no database objects or containers.

- **Entities in the proposed ERD:** `Users`, `Locations`, `Reports`, `ReportHistory`, `DetectionLogs`.
- **Database configuration:** server-side `DATABASE_URL` from ignored local `.env`/runtime environment; validate missing/invalid configuration; SQLAlchemy engine/session lifecycle and transaction boundaries; never expose the URL in logs or client responses.
- **SQLAlchemy:** use existing declared SQLAlchemy 2.0.40 and Psycopg 3.2.9 pins; model metadata/base and explicit constraints/relationships. No new dependency currently identified.
- **Alembic:** configure metadata import and environment settings; create an initial PostgreSQL migration; verify upgrade/downgrade on an isolated disposable test database. Do not connect to production.
- **Integrity proposals to carry into design review:** PK/FK and NOT NULL constraints; unique normalized email; unique `(building, room)`; role and report/history status checks; score/threshold range and nonnegative processing time; nullable-only fields; UTC timestamps; report/history transaction requirements; foreign-key delete actions. Treat these as proposed design to verify, not already-approved schema.
- **Database-specific decisions:** confirm nullability/defaults; case normalization/uniqueness semantics; user/location deletion actions; report-history cascade; detection-log `SET NULL`; status checks and previous-status consistency; indexes based on planned queries; JSONB and numeric types; migration ownership. Numeric retention duration and administrator creation policy need not be implemented as schema behavior until accepted for dependent features.
- **Isolated tests:** PostgreSQL-specific disposable test database/schema, synthetic fixtures, create/drop lifecycle, migrations from empty to head, constraints and rollback. SQLite alone would not verify PostgreSQL JSONB, `TIMESTAMPTZ`, or constraint semantics. No database container was started in this checkpoint.
- **Expected deliverables:** database settings/session module; SQLAlchemy models for approved entities; Alembic configuration and initial migration; isolated database test fixtures; focused model/constraint/migration tests; updated traceability, progress and report evidence. Do not add report/auth/NLP feature logic simply because its proposed data entity exists.

## 9. Remaining blockers and next action

- Task 004.1 human acceptance remains pending; technical foundation checks pass.
- Tasks 001–003 remain review milestones in progress and unaccepted. The project owner reports proposal approval; written evidence is not present for independent verification.
- Task 004.2 is not started. Before it, review the proposed schema against the authoritative proposal/guideline and settle only schema-level decisions needed for models/migrations. Do not add business rules whose approval belongs to later tasks.
- Recommended next action: obtain human review of this Task 004.1 evidence; then authorize a separate Task 004.2 database implementation checkpoint after confirming database-specific decisions and the isolated test-database approach.

The local implementation commit for this checkpoint contains the reviewed change set; its full hash is provided in the final checkpoint response rather than embedded in this self-referential report.
