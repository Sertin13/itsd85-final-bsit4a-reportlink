# Checkpoint 11.1 — Location CRUD Security Review

**Review status:** Source review and verification complete. No confirmed defect requiring a code change was found. The repository-local Python 3.11 environment was restored from declared development requirements; the reviewed Task 007 implementation passed its regression, lint, migration, runtime, Docker, and privacy checks. Formal Task 007 human acceptance remains pending.

## 1. Scope and sources reviewed

This review covered the Task 007 implementation and the requirements in `AGENTS.md`, `docs/planning/DEVELOPMENT_ROADMAP.md`, `docs/progress/TASK_007_PROGRESS.md`, the Checkpoint 11 report, `docs/api/API_CONTRACT.md` Sections 6 and 12, `docs/api/openapi.yaml`, `docs/architecture/DATABASE_DESIGN.md`, `docs/diagrams/DATABASE_ERD.mmd`, `docs/architecture/ROLE_PERMISSION_MATRIX.md`, and `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`.

Reviewed implementation files include `backend/app/api/locations.py`, `backend/app/schemas/locations.py`, `backend/app/main.py`, `backend/app/auth/dependencies.py`, `backend/app/database.py`, `backend/app/models/entities.py`, both Alembic revisions (`b3da3d075c7c` and `01ad7aa7c2a5`), `backend/tests/test_locations_api.py`, and the location OpenAPI assertions in `backend/tests/test_main.py`. Git review included the complete Task 007 diff and untracked inventory. The unrelated pre-existing Task 005 plan/spec files under `docs/superpowers/` were preserved and excluded from the authorized Task 007 candidate set.

Task 007 remains the five documented list/create/detail/update/delete operations at `/api/v1/locations`; this review did not implement Task 008 or alter application source or dependencies.

## 2. Static security and correctness findings

| Area | Review finding |
|---|---|
| Authentication and roles | All five operations depend on the shared authentication layer. `get_current_user` validates the bearer token and loads the current user and role from the database. Write operations use `require_roles("admin")`; no client-supplied role or ownership field is accepted. |
| Input and mass assignment | Create and update schemas allow only `building` and `room`; extra fields are forbidden. Values are trimmed, blank/null update values are rejected, and the 150/100 character bounds match the model and contract. Response schemas expose only the documented location fields. |
| Query safety and listing | Search is built with SQLAlchemy expressions and bound parameters. Sort fields and direction are Literals, page size is bounded to 100, and a deterministic ID tie-breaker is applied. Very large pages are compared with `total_pages` before the offset expression is used. Search treats SQL LIKE wildcard characters as search syntax; this does not enable SQL injection. |
| Uniqueness and transactions | The case-sensitive `(building, room)` uniqueness constraint remains authoritative. Prechecks improve the common conflict response; concurrent unique violations are identified by PostgreSQL SQLSTATE and the named constraint, rolled back, and returned as 409. Other SQLAlchemy errors are rolled back and mapped to a generic 503 without exposing database exception text. |
| Deletion and references | The endpoint returns 404 for a missing row, 409 for a detected report reference, and keeps the restrictive `reports.location_id` FK as the final concurrent-insert guard. ORM relationships use passive delete behavior, so deleting a location does not null report references or cascade-delete reports/history. Successful deletion is declared 204 and the existing tests assert an empty response body. |
| History semantics | Updating a location preserves its ID and existing report references; reports resolve to the current building/room label. The design has no historical location-label snapshot, and no snapshot behavior was introduced. |
| Session lifecycle | Endpoints use the shared request-scoped database dependency; the shared session context closes sessions. Failure paths roll back before returning a sanitized response. |

No new migration is justified: the reviewed model and applied schema already provide the unique pair, trim constraints, and restrictive FK. The documented revisions remain `b3da3d075c7c` and `01ad7aa7c2a5`.

## 3. Regression coverage recorded previously

The Checkpoint 11 implementation report records 17 synthetic-PostgreSQL location integration tests plus one runtime OpenAPI test (18 focused tests), and a full backend run of 85 passed, 0 failed, 0 skipped. It also records Ruff lint/format, `pip check`, Alembic drift, local runtime, and Docker runtime success. These are historical Checkpoint 11 results; this review did not rerun them and does not represent them as new results.

The missing `backend/.venv` was recreated with Python 3.11.9 and `requirements-dev.txt`; dependency manifests were unchanged. Both the development and disposable PostgreSQL URLs passed strict host, port, database, username, and live-connection checks before tests ran. Fresh verification results:

- Focused Task 007 suite: `python -m pytest -q tests/test_locations_api.py tests/test_main.py::test_location_openapi_matches_location_routes_and_validation_contract` — **18 passed**, one existing Starlette/AnyIO deprecation warning.
- Full backend suite: `python -m pytest -q` — **85 passed, 0 failed, 0 skipped**, the same warning.
- `python -m pip check` — no broken requirements; required runtime and development imports passed.
- `ruff check .` — passed; `ruff format --check .` — 35 files already formatted.
- `alembic current` — `01ad7aa7c2a5 (head)`; `alembic check` — no new upgrade operations detected.
- Loopback Uvicorn — health/database connected, five location operation IDs present in runtime OpenAPI, no request-validation 422 advertised, unauthenticated list returns 401.
- Docker image `reportlink-backend:checkpoint12` built; a temporary container on the existing database network reported healthy/connected and exposed the five location operation IDs. The checkpoint-owned container was removed; existing database containers and data were left intact.

## 4. Current repository and security checks

- Branch is `main`; HEAD remains `b50a7005d95e8e47ee705b646148a671421705f3`; `origin` is the intended ReportLink GitHub URL.
- Staging was empty at review start and remains empty before the authorized Task 007 commit. `git diff --check` reports no whitespace errors (Git emitted only its existing LF-to-CRLF working-copy notices).
- Read-only `git ls-remote --heads origin` returned no branch refs. No push was performed.
- The reviewed candidate scan found zero high-signal private-key, GitHub-token, AWS-key, generic secret-assignment, or local-user-path matches. This scan did not read or print ignored environment-file contents.
- `backend/.env`, `backend/.env.docker`, `docs/references/`, virtual-environment paths, Python/test caches, and backup/temp examples are ignored. Actual ignored `.env`, `.env.docker`, `docs/references/`, pytest cache, and Ruff cache paths are not tracked. `.env.example` remains the intended placeholder template.
- README verification found 39 local links and zero broken links. Current documented inventories remain 36 technical requirements, 18 API operations, 10 proposed screens, and 116 planned test cases. The 116 planned cases are not represented as executed.
- No changes were made to dependencies, private references, backups, environment files, or the pre-existing Task 005 planning files.

## 5. OpenAPI and acceptance status

The current runtime OpenAPI check verified the five location operations and absence of request-validation 422 responses; the runtime test also asserted the detailed auth, request/response, and bounds contract. The static OpenAPI YAML was manually compared with the API contract; independent YAML parsing remains unavailable because PyYAML is not declared, and no unrelated package was installed. Formal Task 007 human acceptance remains pending; no acceptance or instructor approval is inferred here.

## 6. Task 008 scope and prerequisites

The roadmap identifies Task 008 as **Report status and history**. The planned operations are `PATCH /api/v1/reports/{id}/status` (API-08) and `GET /api/v1/reports/{id}/history` (API-09), described in `docs/api/API_CONTRACT.md` and `docs/architecture/REPORT_STATUS_RULES.md`. The documented statuses are `pending`, `in_progress`, and `resolved`; only administrators perform status changes; students may read their own history; administrators may review all reports. The documented transitions permit pending→in_progress, in_progress→pending/resolved, and resolved→in_progress; pending→resolved and resolved→pending return 422. A same-status request is a no-op and must not append history. Status and history writes must be atomic, and invalid input remains HTTP 400. These are documented design rules; their formal approval/acceptance state must be confirmed before representing them as approved.

Existing `Report` and `ReportHistory` models, status checks, restrictive user/report references, and history indexes provide the persistence foundation. Task 008 must still implement and test owner/admin history access, admin-only transitions, invalid transitions, atomic history writes/rollback, same-status no-op behavior, and concurrent status-update handling. The unrelated provisional administrator report-creation rule and report deletion/detection-log retention policy remain unresolved and must not be silently settled by Task 008. Task 006 and Task 007 formal acceptance records also remain pending.

## 7. Commit gate and resume instructions

The checkpoint authorizes one local commit if mandatory security and technical verification passes. Those checks have now passed. The reviewed Task 007 implementation and this report were staged only as an explicit allowlist, the complete staged inventory/content was reviewed, staged whitespace and privacy checks passed, and the authorized commit is recorded in the Checkpoint 12 final report. No Task 007 source correction was needed in this review.

The Task 007 commit contains only the reviewed implementation, tests, API/documentation, progress and reports; the unrelated `docs/superpowers/` plan/spec files and all ignored/private materials were excluded. The commit remains local; no push was performed.
