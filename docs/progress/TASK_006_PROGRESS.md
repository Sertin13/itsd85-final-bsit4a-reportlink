# Task 006 Progress — Report CRUD

**Status:** Implementation and automated verification complete for the authorized report API subset; formal Task 006 acceptance remains pending.

## Scope delivered

- `GET /api/v1/reports`: authenticated student listings are owner-scoped; administrators can list all reports. Pagination, filtering, searching, and allowlisted sorting are implemented.
- `POST /api/v1/reports`: authenticated student submission creates a pending report and its initial history record atomically. Ownership and status are server-assigned; location existence is checked.
- `GET /api/v1/reports/{id}`: owner or administrator access; inaccessible student records are concealed as not found.
- `PATCH /api/v1/reports/{id}`: students can edit their own pending reports; administrators can edit report fields without changing status. Ownership and status cannot be mass-assigned.

## Explicitly deferred

- `DELETE /api/v1/reports/{id}` is not implemented. Actor scope, hard-delete behavior, history cascade, and detection-log retention/detachment need a recorded project decision.
- Non-null `detection_log_id` is rejected with HTTP 400 until the NLP/detection-log workflow can establish and validate the association.
- The proposed student-only creation rule denies administrators, but administrator report creation is an unapproved policy decision. This implementation behavior is provisional pending formal review.
- Task 007 location endpoints, Task 008 status/history endpoints, NLP, and frontend work remain outside this task.

## Verification evidence

- `backend/tests/test_reports_api.py`: 12 synthetic PostgreSQL API tests, including ownership, role enforcement, response minimization, validation, privacy-safe counts, huge out-of-range pagination, atomic history, and rollback after forced history failure.
- Full backend suite at Checkpoint 10.1: 67 passed, 1 third-party Starlette/AnyIO deprecation warning.
- Ruff lint and format checks passed; `pip check` reported no broken requirements.
- Local runtime exposed the four report operations in runtime OpenAPI; health returned 200 with the configured local database; unauthenticated report listing returned 401.
- Docker backend image built and ran on the isolated ReportLink database network; runtime OpenAPI exposed all four operations, health returned 200, and unauthenticated listing returned 401.
- No schema or migration change was required. No application dependency was added.

## Acceptance

Technical evidence is recorded in [Checkpoint 10 report](../reports/CHECKPOINT_10_TASK_006_REPORT_CRUD_IMPLEMENTATION_REPORT.md) and [Checkpoint 10.1 security review](../reports/CHECKPOINT_10_1_REPORT_CRUD_SECURITY_REVIEW.md). Human acceptance remains pending. Resolve the administrator creation policy and report deletion/retention decisions before implementing the dependent behaviors. Do not describe the provisional authorization choice as instructor-approved.
