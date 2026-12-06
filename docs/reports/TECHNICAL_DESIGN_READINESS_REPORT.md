# ReportLink Technical Design Readiness Report

## Status

**Technical preparation is documented; academic approval and acceptance remain pending.** Tasks 001-003 are still in progress. Task 004.1 implementation remains blocked. This report does not claim that the proposal, design decisions, application, or tests have been approved or implemented.

## Scope and evidence

This continuation completed the requested planning and design updates without modifying application source, dependency manifests, wireframe HTML, or reference documents. The official guideline and proposal are represented in the traceability matrix by 36 technical IDs; proposal-specific requirements and numeric evaluation targets remain explicitly unconfirmed.

### Numbered test specifications

Added 39 planned cases in `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`:

| Category | IDs | Count | Requirement mapping |
|---|---|---:|---|
| Database integrity, migrations, backup/restore | DB-01–DB-10 | 10 | D1–D4, B5, T4, Q5 |
| Deployment and service boundaries | DEPLOY-01–DEPLOY-06 | 6 | DP1–DP4, DP6, B8, T2–T3, Q4–Q5 |
| CI/CD and repository controls | CI-01–CI-04 | 4 | DP4–DP5, Q1–Q3, Q5 |
| Request, error and detection logging | LOG-01–LOG-04 | 4 | B3, B9, D1, Q4, T4 |
| Security and authorization | SEC-01–SEC-08 | 8 | B1, B3–B5, F6, Q4–Q5, T6 |
| NLP integration | NLP-01–NLP-07 | 7 | B5, T1–T6, F3, Q4 |

Added `AUTH-21` to the existing role test plan. The planned inventory is now 116 cases: API 18, AUTH 21, status 20, UI 18, plus 39 technical cases. **None have been executed.** The cases require future implementation, approved requirements, and isolated test resources where applicable.

The matrix crosswalk links the new cases to official requirement IDs. The specifications include isolated/disposable database conditions, synthetic-data expectations, private NLP boundaries, redaction, and explicit non-destructive backup/restore constraints.

### Proposed decisions, not approved policy

- **Administrator report creation:** the proposed design permits students to submit student facility reports and denies administrator creation. The planned denial response is HTTP 403, with no report or history write (`AUTH-21`, `SEC-02`). Administrators continue to manage existing reports. Instructor approval is pending.
- **Detection-log retention:** retain minimum linkable metadata through evaluation and final grading; delete or irreversibly anonymize within 30 calendar days after final grades; expire backup copies no later than 30 days after primary deletion. An extension requires written instructor/institution approval and an end date. This is a proposal, not an approved institutional policy; no retention job exists.
- **HTTP behavior:** invalid input uses HTTP 400; invalid status-transition business-rule failures use HTTP 422, following guideline section 6.2 (p. 11).

These decisions are reconciled in the scope, architecture, database design, role matrix, status rules, API contract, OpenAPI draft, UI design and requirements matrix. The OpenAPI `POST /api/v1/reports` operation documents the proposed administrator 403 response.

## Verification results

- **OpenAPI:** `openapi-spec-validator` 0.7.2 validated the changed OpenAPI 3.0.3 draft. The 18 method/path operations match the 18 API-contract endpoint headings. The proposed administrator 403 response references the shared Error schema, which has an example. This is specification validation, not live API verification.
- **Status-code consistency:** the status-change operation documents HTTP 400 for an invalid status value and HTTP 422 for an invalid transition, matching the API contract and status rules.
- **Existing wireframe inspection:** all ten static prototype screens were previously inspected at a 360 CSS-pixel viewport, with no horizontal document overflow recorded. The wireframe HTML did not change in this continuation; the browser inspection was not repeated.
- **Inventory:** 36 technical requirement IDs and 116 distinct planned test IDs were confirmed. Each new test row identifies applicable requirement IDs.
- **Documentation checks:** checked Markdown tables have consistent row widths, no trailing whitespace was found in the reviewed Markdown, and README-local documentation links resolve.
- **References:** `docs/references/` remains excluded from Git; local ignore checks confirmed the readable text references are covered by the directory rule.
- **Git:** branch remains `main`; the repository has no initial commit and project files remain untracked. No files were staged, committed, pushed, or discarded.

## Not performed

No application source or dependency manifests were changed. No Pytest, Ruff, frontend test, security scan, database/migration test, backup/restore, Docker build, ReportLink runtime check, CI workflow, deployment, or live endpoint verification was run. No instructor approval or academic acceptance evidence was found.

## Remaining blockers

1. Written instructor proposal approval or an approved-revisions decision; no such evidence is recorded.
2. Task 001 acceptance, including remaining detailed endpoint-to-screen-to-test traceability and recorded approval outcome.
3. Task 002 acceptance of the architecture, schema/ERD, role and status rules, API/OpenAPI contract, private NLP-container proposal, and the proposed administrator and retention decisions.
4. Task 003 acceptance of the foundation and source-derived plans.
5. Confirmation of team/user/pilot details, privacy and evaluation approvals, host and CI runner arrangements as applicable.

## Exact prerequisites to resume

Resume **Task 004.1 only** after all of the following are recorded:

1. Instructor proposal approval or approved revisions.
2. Task 001 requirement traceability and approval-gate acceptance.
3. Task 002 design acceptance, including explicit decisions on administrator report creation, detection-log retention, HTTP 400/422 behavior, and the private NLP service boundary.
4. Task 003 acceptance of the repository foundation and verified planning baseline.

Then follow `docs/progress/TASK_004_PROGRESS.md` and `docs/reports/TASK_004_1_REPORT.md`. Do not begin Task 004.2 as part of this continuation.

## Documentation files

Created:
- `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`
- `docs/progress/TASK_001_PROGRESS.md`
- `docs/progress/TASK_002_PROGRESS.md`
- `docs/reports/TECHNICAL_DESIGN_READINESS_REPORT.md`

Updated:
- `README.md`
- `docs/planning/PROJECT_SCOPE.md`
- `docs/planning/DEVELOPMENT_ROADMAP.md`
- `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`
- `docs/architecture/DATABASE_DESIGN.md`
- `docs/architecture/ROLE_PERMISSION_MATRIX.md`
- `docs/architecture/REPORT_STATUS_RULES.md`
- `docs/architecture/SYSTEM_ARCHITECTURE.md`
- `docs/architecture/UI_DESIGN_SPECIFICATION.md`
- `docs/api/API_CONTRACT.md`
- `docs/api/openapi.yaml`
- `docs/progress/TASK_003_PROGRESS.md`
- `docs/progress/TASK_004_PROGRESS.md`
- `docs/reports/TASK_003_REPORT.md`
- `docs/reports/TASK_004_1_REPORT.md`


## Current-state reconciliation (2026-12-06)

The backend is a scaffold, not a functional API: only the FastAPI app and the source-defined HTTP 503 health endpoint exist. The 18 API operations remain draft documentation. No application tests were implemented or executed. Draft OpenAPI validation and the previously recorded static-prototype viewport check are specification/prototype checks only.

Repository layout: `frontend/`, `deploy/`, and `.github/workflows/` exist locally but are empty. Git does not track empty directories; no frontend, deploy configuration, or CI workflow is implemented. The remote was verified empty at this audit time: GitHub's public repository API returned HTTP 200 and `branches: []`; both Git remote-list commands exited 0 without refs. Local `main` has no commit.

Tasks 001-003 remain in progress; Task 004.1 remains blocked and Task 004.2 is not started. The exact outstanding acceptance evidence, role ownership, and next actions are listed in `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md`. See `docs/reports/CHECKPOINT_02_SECURITY_AND_DOCUMENTATION_REPORT.md` for publication-safety and Git exclusion findings.
