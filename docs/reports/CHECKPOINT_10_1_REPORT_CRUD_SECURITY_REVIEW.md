# Checkpoint 10.1 — Report CRUD Security Review

**Date:** 2026-12-07
**Scope:** Review and verification of the authorized Task 006 report API subset. Task 007 and later feature work were not started.

## Executive summary

The Task 006 subset implements authenticated report listing, creation, retrieval, and content/location updates. Database-level query scoping keeps student listings and item access within the authenticated owner; administrators can list/read/edit all records. Creation derives owner and initial status from the verified identity and writes initial history in the same transaction. The review found and corrected contract defects in runtime/static OpenAPI validation descriptions and schemas, and an overflow path for extremely large page numbers. The final verification evidence is recorded below. Formal Task 006 acceptance and the policy decisions identified below remain pending; implementation behavior does not imply instructor approval.

## Reviewed sources

- `AGENTS.md`
- `backend/app/api/reports.py`
- `backend/app/schemas/reports.py`
- `backend/app/main.py`
- `backend/app/models/entities.py`
- `backend/app/auth/dependencies.py`
- `backend/tests/test_reports_api.py`
- `backend/tests/test_main.py`
- `backend/tests/conftest.py`
- `docs/api/API_CONTRACT.md`
- `docs/api/openapi.yaml`
- `docs/architecture/ROLE_PERMISSION_MATRIX.md`
- `docs/architecture/DATABASE_DESIGN.md`
- `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`
- `docs/planning/DEVELOPMENT_ROADMAP.md`
- `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`
- `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`
- `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`
- `docs/progress/TASK_006_PROGRESS.md`
- `docs/reports/CHECKPOINT_10_TASK_006_REPORT_CRUD_IMPLEMENTATION_REPORT.md`

## Scope and authorization findings

The implemented operations are `GET /api/v1/reports`, `POST /api/v1/reports`, `GET /api/v1/reports/{id}`, and `PATCH /api/v1/reports/{id}`. There is no report deletion, status transition, history read, location CRUD, NLP operation, or frontend implementation in this change. The implementation retains the provisional student-only creation restriction and documents it as unapproved. A non-null detection-log association is unavailable pending its dependent workflow.

## Authorization and privacy boundaries

- All report routes require verified authentication. The dependency obtains the current user's ID and role through the existing database-backed authentication path; client-supplied role or owner values are not accepted.
- Student list filtering is applied to SQL count and item queries (`backend/app/api/reports.py:72-98`), so totals and pages share the same owner and filter conditions.
- Item lookup places `Report.user_id == current_user.id` in the SQL predicate for students and returns 404 for absent or inaccessible rows (`backend/app/api/reports.py:30-45`). This conceals cross-user record existence.
- Students may update only their own pending reports; non-pending updates return 409. Updates use a row lock. Administrators can read and edit report content/location without changing status (`backend/app/api/reports.py:194-232`).
- Creation requires the provisional student role. It assigns owner and `pending` status server-side; untrusted ownership/status fields are rejected by the schema (`backend/app/api/reports.py:111-165`, `backend/app/schemas/reports.py:25-31`). The policy is implemented provisionally, not formally approved.
- `ReportRead` exposes only report identifiers, owner/location identifiers, user-entered content, status, and timestamps; internal detection metadata and credentials are not serialized (`backend/app/schemas/reports.py:60-78`).

## Request validation, response shape, and query behavior

Create input requires title (5–150 characters), description (10–2000), and a positive location ID. Text is trimmed, extra keys are forbidden, and omitted/null detection-log ID is accepted while a non-null value is rejected with HTTP 400 until that workflow exists. Update permits only title, description, and location ID. Empty updates and explicitly supplied nulls are rejected; owner, status, timestamps, and detection metadata are not editable. Location existence is checked before create/update.

Pagination uses `page >= 1`, `1 <= page_size <= 100`; search is capped at 2000 characters; status, location ID, sort field, and sort order are validated. SQLAlchemy expressions bind search and filter values. Sort fields/directions use Literal allowlists, and report ID is used as a deterministic tie-breaker. Count and result queries share filters. Pages beyond the last page return an empty item list. A 10**50 page regression case had exposed PostgreSQL integer-offset overflow and a misleading 503; the handler now skips the page query once `page > total_pages`, returning the valid empty page.

Existing indexes include report owner, creation timestamp, and `(location_id, status)` in `backend/app/models/entities.py`. No additional index or migration was justified by this bounded implementation; query performance needs measured evidence before adding speculative indexes.

## Transaction, history, and location integrity

Creation checks the location, inserts the report, flushes for its identifier, inserts the initial null-to-pending history row, and commits once (`backend/app/api/reports.py:137-163`). Failure rolls back; the test suite forces history insertion failure and verifies that the report is not left behind. Update locks the row, validates any replacement location, commits, refreshes, and rolls back expected HTTP failures. Database failures are rolled back and mapped to a generic 503 without returning SQL details. Request-scoped database dependencies close sessions after route execution.

Location references are checked on create/update and remain protected by database foreign keys. No location deletion behavior or endpoint was added.

## Defects found and corrected

| Finding | Correction | Regression/evidence |
|---|---|---|
| FastAPI's generated report schemas advertised automatic 422 validation responses although the app maps request validation to the common HTTP 400 JSON envelope. | Runtime OpenAPI generation removes implicit 422 only for the four implemented report routes and declares their applicable responses. | `backend/tests/test_main.py::test_documentation_routes_and_openapi_are_available` checks paths, methods, operation IDs, response sets, auth, and no 422. |
| `ReportUpdate` runtime JSON schema represented editable fields as nullable and allowed an empty object, despite runtime validation rejecting both. | Schema callback removes nullable branches and declares `minProperties: 1`. | Runtime OpenAPI regression assertions and explicit null/empty update tests. |
| Static OpenAPI report create referenced an unrelated request schema, had contradictory detection-log semantics and mismatched response codes; update included unsupported 403 and search omitted its maximum. | Static draft now references `ReportCreate`, preserves the deferred duplicate-check schema, matches supported response semantics, and documents `maxLength: 2000`; report DELETE is labeled proposed/deferred. | Static specification manually compared with route/schema behavior and `docs/api/API_CONTRACT.md`. |
| Huge page numbers overflowed PostgreSQL offset handling and became 503 responses. | Out-of-range pages skip the page query. | `test_report_list_extremely_large_page_returns_empty_page` in `backend/tests/test_reports_api.py`. |

## Verification results

- Focused report/OpenAPI tests: **13 passed**, one third-party Starlette/AnyIO deprecation warning.
- Complete backend suite: **67 passed**, one same third-party deprecation warning. The suite covers this implemented scope and existing backend functionality; it is not the full 116-case planned system inventory.
- Ruff lint: passed. Ruff formatting check: passed for 32 files.
- `pip check`: no broken requirements. Required imports (FastAPI, SQLAlchemy, psycopg, Pydantic, JWT, Argon2, Pytest) passed.
- PostgreSQL integration tests use the isolated loopback disposable test database (`127.0.0.1:55433`, database/user `reportlink_test`) validated by `backend/tests/conftest.py`; the development DB on port 55432 is not used for destructive test setup. No production database was accessed.
- Alembic current revision: `01ad7aa7c2a5 (head)`. `alembic check`: no new upgrade operations detected; no schema change was needed.
- Local runtime verification: four report routes present with expected methods/status descriptions, operation IDs, bearer security, bounded search and corrected update schema. `/api/health` returned 200; unauthenticated report list returned 401. The local process was stopped after the check.
- Docker backend rebuild succeeded. A temporary container on the existing isolated ReportLink database network reported health 200, unauthenticated list 401, and the same runtime OpenAPI contract. The temporary container was stopped and removed; unrelated Docker resources were left intact.
- Static YAML parser verification was unavailable because PyYAML is not installed. No package was installed; the draft was manually reviewed for route/schema/status consistency. Runtime OpenAPI was machine-checked.
- Final inventory check: 36 technical requirement IDs, 18 documented API operations, 10 proposed UI screens, and 116 planned test cases. All 35 README Markdown links are local and resolve (0 broken). Executed tests do not claim completion of the 116-case inventory.
- Privacy scan of the reviewed candidate files found no absolute user-profile path, private-key block, or common API-key/token pattern. Local environment files, private references, backups, cache and temporary artifacts are ignored and untracked; no candidate path in those categories is staged. The test fixture contains synthetic credential-shaped values only; no actual credentials were identified. No application dependency or database migration was added.

## Requirements traceability and acceptance

The crosswalk records API-03–API-06 and applicable AUTH/STATUS checks as executed for the subset, with human acceptance pending. API-07 report deletion remains deferred. Other report status/history, NLP, frontend, and planned system tests remain unimplemented. Traceability counts and row inventory were retained; executed cases were not marked as formal acceptance.

Task 006 technical implementation evidence: route/schema behavior, integration tests, API contract consistency, and isolated runtime checks recorded. **Formal Task 006 acceptance remains pending.** Administrator creation policy, deletion actor/retention behavior, and detection-log retention/detachment must be decided before implementing dependent behavior. Do not infer approval from the current provisional behavior.

## Task 007 preview (not implemented)

The roadmap identifies Task 007 as Location CRUD and not started (`docs/planning/DEVELOPMENT_ROADMAP.md`, Task 007 row). The API design requires authenticated paginated/searchable listing and detail reads, administrator-only create/update/delete, building/room fields, conflict response for duplicate building-room pairs, and HTTP 409 when a referenced location cannot be deleted (`docs/api/API_CONTRACT.md`, Section 6). The database design uses a unique building/room pair and a restrictive report-to-location foreign key (`docs/architecture/DATABASE_DESIGN.md`, Location and relationship sections); the role matrix assigns location writes to administrators. The existing FK restriction must be preserved; cascading report deletion is not appropriate. Before Task 007, review/authorize the documented location policy and normalization/case-sensitivity behavior, then add location-specific PostgreSQL integration tests for student/admin permissions, validation, duplicate pairs, listing/filtering, update constraints, and referenced-location deletion. Report deletion/retention and NLP policies are not prerequisites for location CRUD.

## Remaining decisions and recommended continuation

1. Obtain formal human review/acceptance of Task 006 implementation evidence.
2. Resolve administrator report creation policy before changing the provisional denial.
3. Resolve report deletion actor, hard/soft-delete and related history/detection-log retention behavior before implementing DELETE.
4. Resolve the detection-log association lifecycle with the NLP/logging tasks before accepting non-null links.
5. Continue with Task 007 only after the project owner authorizes that task and its documented location rules are reviewed; no Task 007 code was started here.
