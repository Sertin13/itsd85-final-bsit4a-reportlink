# ReportLink Report Status Transition Rules

## 1. Supported Statuses

| Database value | Display label | Description |
|---|---|---|
| pending | Pending | Newly submitted or awaiting review |
| in_progress | In Progress | Reviewed and being addressed |
| resolved | Resolved | Facility concern marked as resolved |

Every newly created report starts with pending status.

## 2. Allowed Transitions

| Current status | Target status | Allowed |
|---|---|---|
| pending | in_progress | Yes |
| pending | resolved | No |
| in_progress | pending | Yes |
| in_progress | resolved | Yes |
| resolved | in_progress | Yes |
| resolved | pending | No |

Only administrators may perform status transitions.

Requests targeting the current status are treated
as no-op operations and must not create duplicate
history records.

## 3. Student Restrictions

Students may:

- Submit new reports.
- View their own reports and status history.
- Edit their own pending reports.
- Delete their own pending reports.
- Review sanitized duplicate suggestions.

Students may not:

- Change report status.
- Edit reports belonging to other users.
- Delete reports belonging to other users.
- Edit or delete their own non-pending reports.

Authorization must be enforced by the backend.

## 4. Administrator Capabilities

Administrators may:

- Review all reports.
- Move pending reports to in_progress.
- Return in_progress reports to pending.
- Mark in_progress reports as resolved.
- Reopen resolved reports by moving them to in_progress.
- Edit or delete reports according to authorized CRUD rules.

Administrators cannot bypass transition validation.

## 5. Report Creation

When a report is submitted:

1. Validate the authenticated user.
2. Validate the report title and description.
3. Validate the selected location.
4. Assign pending as the initial status.
5. Save the report.
6. Create the initial ReportHistory record.
7. Return the created report.

The client cannot override the initial status.
The proposed role policy permits student report submission and denies
administrator submission of student facility reports; instructor
approval remains pending.

Report creation and initial history insertion must
occur within the same database transaction.

## 6. Status Change Workflow

When an administrator changes a report status:

1. Verify the JWT.
2. Verify the administrator role.
3. Retrieve and lock the report for the transaction.
4. Validate the requested status.
5. Validate the transition against the current status.
6. Update the report status and updated_at.
7. Insert a ReportHistory record.
8. Commit the database transaction.
9. Return the updated report.

If any database operation fails, roll back the transaction. Concurrent status updates must serialize against the current report row (the design already specifies a row lock) and revalidate the transition after acquiring that lock. A stale request that no longer has a valid transition returns the documented business-rule response and creates no history row; implementation must test two simultaneous updates.

## 7. Report History

Every report creation and successful status change
creates a ReportHistory record.

Required information:

- id
- report_id
- changed_by
- previous_status
- status
- timestamp

The first history entry has:

- previous_status: null
- status: pending

History entries cannot be edited directly.

Timestamps are stored in UTC.

Under the proposed deletion policy, deleting a report
also removes its associated status history.

Detection logs remain with a nullable report reference.

## 8. API Response Rules

| Scenario | HTTP status |
|---|---|
| Report created | 201 |
| Valid status transition | 200 |
| Same status requested | 200 |
| Missing or invalid authentication | 401 |
| Student attempts status change | 403 |
| Report not found | 404 |
| Invalid state transition | 422 |
| Invalid status value | 400 |
| Unexpected server failure | 500 |

Return consistent JSON error responses.

Do not expose stack traces or database credentials.

## 9. NLP Integration Rules

Unresolved reports include:

- pending
- in_progress

Resolved reports are excluded from duplicate detection.

When a resolved report is reopened, it becomes
eligible for future duplicate detection.

Duplicate detection does not change report status.

The NLP service never automatically resolves,
rejects or merges reports.

## 10. Planned Status Tests

| ID | Scenario | Expected result |
|---|---|---|
| STATUS-01 | Create report | Initial pending status |
| STATUS-02 | Client overrides initial status | Rejected |
| STATUS-03 | Pending to in_progress | Allowed |
| STATUS-04 | Pending to resolved | HTTP 422 |
| STATUS-05 | In_progress to pending | Allowed |
| STATUS-06 | In_progress to resolved | Allowed |
| STATUS-07 | Resolved to in_progress | Allowed |
| STATUS-08 | Resolved to pending | HTTP 422 |
| STATUS-09 | Student changes status | HTTP 403 |
| STATUS-10 | Invalid status value | HTTP 400 |
| STATUS-11 | Nonexistent report | HTTP 404 |
| STATUS-12 | Successful transition | History entry created |
| STATUS-13 | Failed transition | No history entry |
| STATUS-14 | History insertion fails | Transaction rolled back |
| STATUS-15 | Duplicate detection finds resolved report | Excluded |
| STATUS-16 | Reopened report checked by NLP | Eligible |
| STATUS-17 | Student edits resolved report | Denied |
| STATUS-18 | Student deletes in_progress report | Denied |
| STATUS-19 | Student views own status history | Allowed |
| STATUS-20 | Same status requested | HTTP 200; unchanged report and no duplicate history |

## 11. Requirements Mapping

- B2: Report CRUD.
- B4: Server-side authorization.
- B5: Validation and consistent errors.
- D1: Relational database integrity.
- Q1: Automated success and failure tests.
- T1: Essential NLP integration.
- T4: Technology traceability.
- T6: Human confirmation.

## 12. Verification Status

The status lifecycle and transition rules are documented design decisions, not an independently verified instructor approval record. The three statuses follow the project proposal. Transition restrictions, reopening behavior, transaction handling and HTTP response conventions remain subject to formal Task 008 review.

Task 008 implements `PATCH /api/v1/reports/{id}/status` and `GET /api/v1/reports/{id}/history`. Synthetic PostgreSQL integration coverage verifies each listed transition, authorization, owner/admin history access, invalid transitions/input, rollback on history insertion failure, same-status no-op, deterministic history ordering, and serialized concurrent updates. Exact commands and results are recorded in `docs/reports/CHECKPOINT_12_TASK_008_IMPLEMENTATION_REPORT.md`. This implementation evidence does not constitute formal human acceptance or instructor policy approval.

Invalid input uses HTTP 400; invalid state transitions use HTTP 422 because they fail a business-rule validation under the official REST status-code guidance (section 6.2, p. 11).

Instructor approval remains pending. Detection-log retention is
specified as an unapproved proposal in `DATABASE_DESIGN.md`.
