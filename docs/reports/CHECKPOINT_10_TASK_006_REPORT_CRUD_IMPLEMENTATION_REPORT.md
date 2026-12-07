# Checkpoint 10 — Task 006 Report CRUD Implementation Report

**Task status:** The scoped implementation and technical verification below are complete. Formal Task 006 acceptance is pending. This report does not represent proposed policy choices as instructor-approved.

## 1. Scope and decisions retained

Implemented the four report operations assigned to Task 006: list, create, read, and update. Report status/history endpoints remain Task 008; location endpoints remain Task 007. No NLP processing, frontend, authentication endpoints, schema change, or migration was added in this task.

The API contract's `DELETE /api/v1/reports/{id}` remains unimplemented because the actor rule, hard-delete semantics, ReportHistory cascade, and DetectionLogs retention/detachment decisions are unresolved. The static OpenAPI contract still lists it as a proposed operation and now labels it not implemented.

POST accepts an absent or null `detection_log_id`; a non-null identifier is rejected with HTTP 400 because this task has no verified detection-log ownership/input association workflow. Administrator creation is denied under the proposed student-only rule, but this remains provisional and unapproved. Existing administrator report management (list/read/edit) is implemented. No administrator-creation policy is represented as an accepted requirement.

## 2. Implemented behavior

| Operation | Behavior and safeguards |
|---|---|
| `GET /api/v1/reports` | Requires authentication. Students see their own reports; administrators see all. Supports status, location and text search filters; pagination; allowlisted sort fields/direction; stable ID tie-break. |
| `POST /api/v1/reports` | Student-only under the provisional proposal. Validates title, description and existing location; derives owner from verified authentication; assigns `pending`; creates initial `ReportHistory` in the same transaction; returns 201 and `Location`. No duplicate check is required to submit. |
| `GET /api/v1/reports/{id}` | Owner or administrator. A student cannot discover another user's report; missing/inaccessible reports return 404. |
| `PATCH /api/v1/reports/{id}` | Only title, description and location are editable. Students can edit their own pending report; administrators can edit existing reports. Status and owner cannot be mass-assigned. A non-pending student edit conflicts; location existence is validated. |

SQLAlchemy errors on report creation are rolled back and returned as sanitized service errors. A row lock is used during update to reduce races against the editability check. No delete route is registered.

## 3. Files changed or created

- `backend/app/api/reports.py` — report query and write routes.
- `backend/app/schemas/reports.py` — request/response schemas, validation and pagination shape.
- `backend/app/main.py` — includes the report router.
- `backend/tests/test_reports_api.py` — ten synthetic PostgreSQL report API tests.
- `backend/tests/test_main.py` — runtime route inventory expectation updated for the implemented subset.
- `docs/api/API_CONTRACT.md` — implementation status and explicit deferrals.
- `docs/api/openapi.yaml` — proposed DELETE marked as not implemented/deferred; full proposal inventory retained.
- `docs/architecture/ROLE_PERMISSION_MATRIX.md` — implementation evidence and provisional admin-create status.
- `docs/planning/DEVELOPMENT_ROADMAP.md` — Task 006 progress and open decisions.
- `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md` — API-03–API-07 evidence updated.
- `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md` — B1, B2, B4, B5 and B6 evidence updated.
- `docs/progress/TASK_006_PROGRESS.md` — task progress and acceptance status.
- `README.md` — current implementation and limitations documented.

Pre-existing untracked Task 005 planning/specification files under `docs/superpowers/` were preserved and not modified.

## 4. Database integration and migration state

Task 006 required no schema change. The existing five-table SQLAlchemy model remains:

- `users` owns `reports`, `report_history` entries and `detection_logs`.
- `locations` has many `reports`.
- `reports` belongs to one user and one location, has many `report_history` rows, and may have detection logs.
- `report_history.report_id` cascades on report deletion; `detection_logs.report_id` is nullable and uses `SET NULL`. These are existing schema actions only; the Task 006 HTTP DELETE operation remains deferred.

Existing primary/foreign keys, uniqueness (normalized user email and `(building, room)`), role/status/score/range checks, nullability, timestamp defaults, and indexes were unchanged. Report creation uses the existing `Reports` and `ReportHistory` tables in one transaction; the rollback integration test verifies that a forced history insert failure leaves neither row.

The existing development database reported Alembic revision `01ad7aa7c2a5 (head)`. `alembic check` returned “No new upgrade operations detected.” No migration was generated or applied in this task. All report integration tests ran against the isolated test database configured at loopback port 55433; tests use synthetic records and clean their schema fixture. No production database was accessed.

## 5. Verification results

| Check | Result |
|---|---|
| Focused report and OpenAPI tests | 11 passed (10 report tests plus the documentation/OpenAPI route test); one Starlette/AnyIO deprecation warning. |
| Full backend test suite | **65 passed**, 1 Starlette/AnyIO deprecation warning; 55 tests existed at the Task 005 baseline and 10 report API tests were added. |
| Ruff lint | `ruff check .` — passed. |
| Ruff format | `ruff format --check .` — passed. |
| Dependency consistency | `python -m pip check` — no broken requirements. |
| Local runtime | `/api/openapi.json` exposed all four implemented report operations; `/api/health` returned HTTP 200; unauthenticated report listing returned HTTP 401. The server bound only to loopback and was stopped after verification. |
| Static API contract | The proposed inventory retains 18 operations, with report DELETE explicitly marked unimplemented/deferred; live FastAPI OpenAPI was checked for the 4 implemented routes. A standalone YAML parser was unavailable in the existing environment (`PyYAML` is not installed), and no package was installed. |
| Docker build | `reportlink-backend:checkpoint10` built successfully from the existing backend Dockerfile. |
| Docker runtime | Container ran on the existing isolated ReportLink database network. Runtime OpenAPI exposed all four operations; health returned HTTP 200; unauthenticated report listing returned HTTP 401. The temporary container was stopped and removed. |
| Database changes | None. Existing database models and migrations were sufficient. Integration tests used the configured isolated disposable test database and synthetic data. |

The warning originates in installed Starlette's use of a deprecated AnyIO alias; it did not fail the suite. The planned 116-case inventory is not fully executed, and this report does not claim the Q1 coverage target or whole-system acceptance.

## 6. Security and privacy

- All new API paths require verified authentication as applicable; report ownership comes from the database-backed authenticated principal.
- Student list and item access are scoped to owner identity; update permissions are checked server-side.
- Request schemas reject unexpected fields and prevent client assignment of `user_id` or `status`.
- NLP is not called, candidate suggestions are not generated, and no report is rejected because it resembles another.
- Error responses do not include the synthetic database trigger exception used to verify transaction rollback.
- Development and test PostgreSQL remain on loopback/isolated Docker resources. No production resource was accessed.
- No credentials, private source references, or personal data were added. Local env files and private references remain excluded by repository rules.
- No dependencies were added, and no Git stage, commit, or push was performed.

## 7. Requirements and traceability

The requirement index remains 36 technical requirement IDs. The crosswalk continues to contain the 18-operation proposed API inventory, 10 proposed UI screens, and 116 planned test cases. The four Task 006 runtime operations now have implementation evidence; API-07 is explicitly deferred and the other proposed business operations remain planned. The static OpenAPI contract is an inventory/design artifact and is not presented as 18 implemented routes.

## 8. Remaining blockers and acceptance

1. Record an authorized decision on whether administrators may create facility reports; until then, the implemented student-only rule is provisional.
2. Decide report deletion actors and hard-delete/soft-delete semantics, ReportHistory treatment, and DetectionLogs retention/detachment before adding DELETE.
3. Implement and test a validated detection-log association only with the dependent NLP/logging workflow and decisions.
4. Obtain formal Task 006 human acceptance. Task 005 and prior Task 004 formal acceptance, proposal approval evidence, and Tasks 001–003 milestone records remain separate pending matters.
5. Continue only with the next roadmap task after this checkpoint; do not count Task 007, Task 008, frontend, NLP, or evaluation as completed.

## 9. Recommended next action

Submit the Task 006 implementation evidence for formal review and request a recorded decision on administrator report creation and deletion/retention semantics. When authorized to proceed, follow the roadmap to Task 007 (Location CRUD), preserving the unresolved decisions until their dependent work.
