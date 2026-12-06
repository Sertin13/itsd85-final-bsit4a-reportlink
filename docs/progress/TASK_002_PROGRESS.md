# Task 002 Progress Checkpoint

## Current status

**In progress; Checkpoint 05 technical design package prepared, academic acceptance pending.**

## Completed technical preparation

- Reconciled architecture fields against `DATABASE_DESIGN.md` and the ERD, including composite location uniqueness and nullable detection-log/history relationships.
- Aligned role, API and UI drafts to the proposed rule that students submit facility reports while administrators review/manage existing reports and cannot create student-submitted reports.
- Added a proposed detection-log retention policy through final grading, with a 30-day primary deletion/anonymization deadline and backup expiry deadline. It is not an approved institutional policy.
- Preserved the official REST distinction: invalid input is HTTP 400; invalid status-transition business-rule failures are HTTP 422.
- Added numbered technical test specifications for database integrity/migrations/backup, deployment, CI/CD, logging, security and NLP; none have been run.

## Pending acceptance and blockers

- Instructor approval of the architecture, schema/ERD, roles/permissions, status transitions, API contract/OpenAPI and private NLP-container boundary is not recorded.
- Instructor approval is still required for the proposed administrator creation restriction, detection-log retention and proposal-specific NLP evaluation details.
- Hosting, self-hosted runner, test database and retention-job implementation remain future work.

## Verification state

- The updated OpenAPI 3.0.3 draft validates; all 18 operations match the 18 API-contract headings. The proposed administrator-denial response is HTTP 403 and references the shared Error schema with its example. This validates the draft only, not a live API or approved policy.
- No application code, database, migrations or automated tests were implemented or executed.

## Resume instructions

1. Obtain Task 001 approval and record the instructor's Task 002 design decisions.
2. Reconcile all affected documents with approved decisions.
3. Keep the validated OpenAPI draft aligned with approved decisions and preserve the 400/422 semantics.
4. Keep test specifications as plans; do not claim implementation or test results.
5. Do not proceed to Task 004 until Tasks 001–003 acceptance gates are documented.


## Current-state reconciliation (2026-12-06)

This dated summary supersedes older repository-state observations in this checkpoint. GitHub's public repository API returned HTTP 200 and an empty branches list; both `git ls-remote` commands exited 0 with no refs. The draft designs remain unaccepted. The administrator report-creation rule, detection-log retention, HTTP 400/422 behavior, and private NLP service boundary remain decisions requiring review/approval as assigned in `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md`.


## Checkpoint 05 (2026-12-06)

- Created architecture decision register and verification matrix; added the checkpoint report.
- Compared NLP in-process versus private-container topology. Recommended the one private container called by the backend per `AGENTS.md` and T3 interpretation; in-process remains the proposal alternative. The proposal adjustment is pending instructor confirmation.
- Clarified proposed schema nullability, defaults, checks, referential actions, UTC/update semantics, ownership and index rationale. No database artifacts were created.
- Recorded the unresolved administrator report-creation policy and missing JWT logout/revocation semantics.
- Documented future FastAPI request-validation handling needed to maintain HTTP 400 for invalid request data and 422 for invalid transition business rules.
- Reused AUTH-05 to cover API expiry and client expiry handling. Inventory remains 36 requirements, 18 API operations, 10 screens and 116 planned cases.
- No application tests executed; no source code/dependencies changed. Formal acceptance remains pending.
