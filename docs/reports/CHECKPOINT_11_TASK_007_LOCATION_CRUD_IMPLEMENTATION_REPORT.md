# Checkpoint 11 — Task 007 Location CRUD Implementation Report

**Task status:** Technical implementation and verification complete; formal human acceptance remains pending. No instructor approval or acceptance is inferred.

## 1. Verified scope

The authoritative Task 007 scope is the five documented operations in Section 6 of `docs/api/API_CONTRACT.md`: list locations, administrator create, authenticated detail read, administrator patch, and administrator delete. Location fields are limited to `building` and `room`; no additional entity fields, location history, report CRUD, report status/history, NLP, or frontend behavior was added.

The existing `Location` model defines `VARCHAR(150)` building and `VARCHAR(100)` room, trim checks, and the case-sensitive unique pair `uq_locations_building_room` (`backend/app/models/entities.py:59-75`). `Report.location_id` has `ON DELETE RESTRICT` (`backend/app/models/entities.py:86-92`). The endpoint paths and roles also match the role matrix and the existing static OpenAPI operation inventory.

## 2. Implemented endpoint inventory

| Method and path | Authorization | Behavior and responses |
|---|---|---|
| `GET /api/v1/locations` | Authenticated student or administrator | Paginated list with bounded search and allowlisted sorting; HTTP 200. Invalid query values: 400; missing/invalid auth: 401. |
| `POST /api/v1/locations` | Administrator | Create normalized location; HTTP 201 with `Location` header. Invalid input: 400; duplicate pair: 409; student: 403; unauthenticated: 401. |
| `GET /api/v1/locations/{id}` | Authenticated student or administrator | Location detail: 200; invalid/out-of-range ID: 400; nonexistent location: 404; unauthenticated: 401. |
| `PATCH /api/v1/locations/{id}` | Administrator | Update only building/room: 200; invalid fields/ID: 400; missing location: 404; duplicate pair: 409; student: 403; unauthenticated: 401. |
| `DELETE /api/v1/locations/{id}` | Administrator | Delete unreferenced location: 204; invalid ID: 400; missing location: 404; report reference: 409; student: 403; unauthenticated: 401. |

Implementation is in `backend/app/api/locations.py`; request/response models are in `backend/app/schemas/locations.py`; router registration and report/location runtime OpenAPI handling are in `backend/app/main.py:13-15, 134-160`.

## 3. Validation, normalization, and listing

`LocationCreate` requires building and room, trims both, enforces length limits of 150 and 100, and rejects blank values and unexpected keys. `LocationUpdate` permits only those two fields, requires at least one supplied field, rejects explicit null and blank values, and publishes a JSON schema with `minProperties: 1` and non-null property schemas. The response model includes only `id`, `building`, `room`, `created_at`, and `updated_at`.

The list query supports the contract's `page`, `page_size`, `search`, `sort_by`, and `sort_order`. Page size is 1–100; search is limited to 200 characters and matches building or room. Sort fields are `building`, `room`, `created_at`, and `updated_at`; direction is `asc` or `desc`. The ID tie-breaker makes ordering deterministic. A page beyond the last result skips the offset query and returns an empty item list; an extremely large page was tested. SQLAlchemy expression values are bound parameters.

Whitespace normalization is trim-only, matching the existing model and schema. Uniqueness remains case-sensitive: duplicate values after trimming conflict, while a different case is allowed as documented in `DATABASE_DESIGN.md`. The route prechecks duplicate pairs for a clear 409 and also maps a concurrent PostgreSQL unique violation on `uq_locations_building_room` to 409.

## 4. Authorization and database integrity

Every operation reuses the Task 005 dependencies. `get_current_user` validates the access token and reads the current ID and role from the database; admin write authorization does not trust a request field or client role claim. Tests verify unauthenticated reads/writes return 401, students may list/read, student create/update/delete return 403, and administrators can create/update/delete within the documented constraints.

Update changes only location labels and does not replace the location row or its ID. Existing reports remain linked to the same ID and therefore display the current label; no historical label snapshot or location-history policy is invented. Deleting a referenced location is checked at the service layer and returns 409. PostgreSQL's existing restrictive foreign key remains the final concurrency guard: an integration regression inserts a synthetic report after the service reference check and confirms the FK violation maps to 409. No reports or report-history rows are cascaded or deleted.

Create/update database uniqueness violations are rolled back and translated to a generic 409. Delete-time FK violations are rolled back and translated to 409. Other database failures return a sanitized 503; raw SQL exception details are not exposed. Request-scoped sessions continue to close through existing dependency cleanup.

## 5. Database and migration status

No new table, index, constraint, or migration was required. Existing migration history remains initial revision `b3da3d075c7c` followed by `01ad7aa7c2a5`. Verification against the ReportLink development database reported `01ad7aa7c2a5 (head)` and `alembic check` reported “No new upgrade operations detected.” Existing report/location data was not changed in the persistent development database.

## 6. Automated verification

- Focused location integration and OpenAPI tests: **18 passed** (17 location PostgreSQL API cases plus one runtime OpenAPI contract test), one third-party Starlette/AnyIO deprecation warning.
- Complete implemented backend suite: **85 passed, 0 failed, 0 skipped**, one third-party Starlette/AnyIO deprecation warning.
- Ruff: `ruff check backend` passed; `ruff format --check backend` passed (35 files already formatted).
- Dependencies: `python -m pip check` reported no broken requirements.
- Integration tests use the configured disposable loopback PostgreSQL database only after checking scheme, loopback host, port 55433, database name, and test username in `backend/tests/conftest.py`. All runtime-created records used synthetic data and were removed from the disposable database after verification.
- Existing report/auth/health regressions are included in the complete suite. No report deletion or other later-task endpoint was implemented.

The 116 planned test cases remain a system inventory, not executed coverage. The frontend does not exist, so UI-TEST-12 and UI-TEST-13 remain planned.

## 7. Runtime, Docker, and OpenAPI

- Local Uvicorn was bound to `127.0.0.1`. Health returned 200 with the disposable database connected. Runtime checks exercised student list/detail, student write denial, admin create/update/unreferenced delete, trimmed duplicate 409, referenced delete 409, and report preservation. Runtime OpenAPI exposed all five location operations with authentication and no automatic 422 request-validation response. The server was stopped after checks.
- Docker image `reportlink-backend:checkpoint11` built successfully from the existing Dockerfile. A temporary backend container used only the `reportlink-db_default` network and the disposable test database via its internal service address. Health/database readiness, route inventory, student reads/write denial, administrator create/update/delete, referenced delete conflict, report preservation, and OpenAPI were verified. Only that temporary container was stopped/removed; existing database and unrelated containers were left running.
- The static `docs/api/openapi.yaml` operation schemas, request bodies, bounds and responses were manually compared with runtime OpenAPI and `API_CONTRACT.md`. PyYAML was unavailable in the existing environment, so an independent YAML parser was not run. No package was installed.

## 8. Security and privacy verification

- Location responses expose only ID, building, room, and timestamps; role checks are server-side and use the existing database-derived principal.
- Synthetic student/administrator accounts and facility records were used only in the disposable test database. No production resource was accessed; the persistent development database was not mutated.
- Runtime credentials and bearer tokens were held only in local process/container environments and were not printed or added to files. The test suite uses a synthetic test-only signing value; it is not a deployable credential.
- High-signal credential scans found no private-key block, common cloud/API key, GitHub token, or API secret pattern in the reviewed files. No absolute user-profile path was found.
- `backend/.env`, `backend/.env.docker`, `docs/references/`, backups, `.venv/`, and caches remain excluded/ignored. The tracked `.env.example` is the placeholder template. No dependency manifest or lockfile changed.
- The temporary runtime test data was removed from the database whose identity was checked as `127.0.0.1:55433/reportlink_test`; only the temporary Checkpoint 11 backend container was stopped/removed. Existing Docker database containers, volumes, and unrelated containers were not removed.

## 9. Documentation and traceability

Updated `README.md`, `docs/api/API_CONTRACT.md`, `docs/api/openapi.yaml`, `docs/planning/DEVELOPMENT_ROADMAP.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`, and `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`. Added this report and `docs/progress/TASK_007_PROGRESS.md`. The crosswalk updates API-11–API-15, AUTH-12–AUTH-14, and service-level DB-03 evidence; it does not mark UI test cases or the 116-test inventory as complete.

The documented inventory remains 36 technical requirements, 18 proposed API operations, 10 proposed UI screens, and 116 planned test cases. All 39 README links resolve; zero local links are broken.

## 10. Task 007 technical acceptance matrix

| Criterion | Evidence | Status |
|---|---|---|
| Five documented location operations | Runtime OpenAPI and local/Docker smoke checks | Verified |
| Authenticated read and administrator-only writes | Synthetic PostgreSQL integration tests and runtime checks | Verified |
| Input bounds, trim normalization, case-sensitive uniqueness | Schema tests, duplicate and case-sensitive integration tests, existing DB checks | Verified |
| Create/update duplicate conflict, including concurrent creation | Concurrent integration test returns one 201 and one 409 | Verified |
| Delete unreferenced location; protect referenced report | 204/409 tests; preserved report/history; simulated insert race through FK | Verified |
| Schema and migrations unchanged | Alembic head and no-drift check | Verified |
| Runtime OpenAPI matches implemented contract without validation 422 | Runtime assertions; static YAML manually reviewed | Verified with parser limitation |
| Formal Task 007 acceptance | Human review record not supplied | Pending |

## 11. Remaining limitations and next task

Formal Task 007 acceptance remains pending. Task 006 formal acceptance and its administrator report-creation/report-deletion policy decisions also remain pending and are not presented as approved. No hosting, CI/CD, frontend, NLP, or production resources were changed. No files were staged, committed, or pushed. Existing untracked Task 005 planning/specification work under `docs/superpowers/` was preserved.

The next roadmap task is **Task 008 — Report status and history**. It was not started as part of this checkpoint.
