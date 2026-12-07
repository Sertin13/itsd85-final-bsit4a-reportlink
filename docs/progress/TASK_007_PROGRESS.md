# Task 007 Progress — Location CRUD

**Status:** Task 007 implementation and technical verification complete; formal human acceptance remains pending.

## Implemented scope

- `GET /api/v1/locations`: authenticated list with page, page size, building/room search, allowlisted sorting, deterministic ID tie-break, and empty results for out-of-range pages.
- `POST /api/v1/locations`: administrator-only create, trimmed building/room, 201 response and `Location` header; duplicate normalized pairs return 409.
- `GET /api/v1/locations/{id}`: authenticated student or administrator detail read; invalid IDs return 400 and missing rows return 404.
- `PATCH /api/v1/locations/{id}`: administrator-only non-empty update of building and/or room; null, blank, unsupported, and server-managed fields are rejected; duplicates return 409.
- `DELETE /api/v1/locations/{id}`: administrator-only deletion of unreferenced locations with 204; referenced locations return 409 and reports/history are preserved.

Building and room values are trimmed and limited to 150 and 100 characters. The existing case-sensitive `(building, room)` unique constraint and database trim checks remain authoritative. There is no schema change or migration. Updating a location preserves its ID and existing report references; report history does not snapshot old location labels. PostgreSQL referential integrity handles a report insertion racing with a location deletion.

## Verification evidence

- `backend/tests/test_locations_api.py`: **17 synthetic PostgreSQL integration tests**, including authentication, student/admin roles, validation, normalization, uniqueness, concurrent duplicate creation, list/search/sort/pagination, updates, referenced deletion, report/history preservation, and a deterministic FK race regression.
- Runtime OpenAPI contract assertions are in `backend/tests/test_main.py::test_location_openapi_matches_location_routes_and_validation_contract`.
- Full backend suite: **85 passed**, one existing third-party Starlette/AnyIO deprecation warning; no skipped tests.
- Ruff lint and format checks passed; `pip check` found no broken requirements.
- Alembic current revision remains `01ad7aa7c2a5 (head)`; `alembic check` reported no new upgrade operations.
- Loopback runtime and rebuilt Docker image verified health, all five location operations, student reads, student write denial, admin create/update/delete, duplicate conflict, referenced-location 409, preserved report linkage, and runtime OpenAPI without request-validation 422 responses.
- Local and Docker runtime data used only synthetic records in the explicitly verified disposable test database and was cleaned up. The persistent development database was not modified.
- Static OpenAPI YAML was structurally reviewed; independent parsing was unavailable because PyYAML is not installed. No dependency was installed.

## Acceptance and next task

Task 007 technical evidence is documented in [Checkpoint 11](../reports/CHECKPOINT_11_TASK_007_LOCATION_CRUD_IMPLEMENTATION_REPORT.md). Formal Task 007 acceptance remains pending. The 116-case system inventory is not complete; UI tests remain unexecuted because no frontend exists. Task 006 formal acceptance and report deletion policy remain separate pending items and were not altered here.

The next roadmap task is **Task 008 — Report status and history**. It was not started in this checkpoint.

## Checkpoint 11.1 security review

Static source review of authorization, validation, query construction, pagination, uniqueness, transactions, restrictive references, and history behavior found no confirmed defect requiring correction. The repository-local Python 3.11 environment was restored. Fresh verification: 18 focused tests and 85 total tests passed; Ruff lint/format, pip check, Alembic current/drift, loopback health/OpenAPI, Docker build/runtime, and privacy checks passed. Formal Task 007 acceptance remains pending. Details are in [Checkpoint 11.1](../reports/CHECKPOINT_11_1_LOCATION_CRUD_SECURITY_REVIEW.md).
