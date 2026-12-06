# Task 003 Progress Checkpoint

## Current phase
Task 003 — foundation and configuration. Status: **In progress; source text reviewed and documentation checks updated. Detailed traceability and approval gates remain open.**

## Completed work
- Confirmed workspace `[LOCAL WORKSPACE PATH]`, branch `main`, origin URL `https://github.com/Sertin13/itsd85-final-bsit4a-reportlink.git`, and initially no commits with existing untracked `docs/` reference material.
- Inspected the three references and preserved their files.
- Recorded installed tool versions (see report).
- Created root instructions, ignore rules, README, proposed scope/architecture, roadmap, and a traceability scaffold with every requested identifier.
- Created the requested directory layout.

## Remaining work
- Close the crosswalk gaps by defining test cases for database constraints/migrations/backup, deployment, logging, CI and security; link eventual executed evidence.
- Record instructor proposal approval or approved revisions; do not infer approval.
- Record Task 002 acceptance of the architecture, ERD, role/status rules, API contract and private NLP-container proposal.
- Finish the final Markdown/repository checks after the current documentation updates.

## Important files
`AGENTS.md`, `.gitignore`, `README.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/planning/PROJECT_SCOPE.md`, `docs/planning/DEVELOPMENT_ROADMAP.md`, `docs/architecture/SYSTEM_ARCHITECTURE.md`, `docs/reports/TASK_003_REPORT.md`.

## Actual verification so far
- Git branch/status/remote inspected; no staging, commit, branch switch, or push performed.
- Versions: Git 2.47.0.windows.2; Node v25.9.0; npm 11.12.1 (via npm.cmd); Python 3.10.11; WSL 2.3.5.0; Docker 29.9.3; Docker Compose v5.7.1.
- `npm` PowerShell shim is blocked by local execution policy; `npm.cmd` works.
- Docker version commands emitted a warning that `[LOCAL DOCKER CONFIG PATH]` is inaccessible, then returned versions. Docker daemon/container runtime status was not verified.
- Native PDF extraction modules/utilities were absent. Office COM automation failed with Windows error 80070520. PDFs use embedded encodings with no usable ToUnicode maps for the guideline; full reliable extraction was not completed.
- No application tests were run or claimed.

## Known limitations and prerequisites
The readable local text copies of the guideline and proposal have since been reviewed, superseding the earlier source-extraction limitation. The original PDFs have not been independently re-extracted in this continuation. The matrix now maps official technical and cross-cutting requirements, but endpoint-to-screen-to-test traceability is incomplete. Proposal approval, NLP-container design acceptance, milestone dates, deployment host, runner access, and team identities remain pending.

## Resume instructions
1. Read `AGENTS.md`, this checkpoint, and `docs/reports/TASK_003_REPORT.md`.
2. Confirm the readable local text copies represent the complete source documents; preserve the originals.
3. Complete endpoint-to-screen-to-test traceability with source section/page citations.
4. Record instructor approval and Task 002 acceptance evidence.
5. Perform final Task 003 verification. Do not proceed to Task 004 until approval and design gates are satisfied.

## Current manual checkpoint (supersedes earlier status)
Task 003 is in progress. The matrix contains all 36 technical IDs and a draft requirement-to-design/planned-test crosswalk; the 76 existing API/auth/status/UI cases are specifications only. OpenAPI 3.0.3 validation and 18/18 API-contract parity passed. All ten prototype screens passed the recorded 360px no-overflow inspection. Numbered database/deployment/logging/CI/security test plans, instructor approval and Task 002 acceptance remain pending. No application tests were run.

Resume: complete remaining detailed endpoint-to-screen-to-test traceability; record instructor proposal approval and any revisions; record Task 002 acceptance of the ERD, role/status rules, API contract and private NLP-container boundary. The database, deployment, logging, CI and security test-plan cases have since been numbered and mapped. Then finish Task 003 acceptance. Do not start Task 004 or stage/commit without authorization.

## Technical test planning continuation

- Added 39 numbered planned cases: DB-01–DB-10, DEPLOY-01–DEPLOY-06, CI-01–CI-04, LOG-01–LOG-04, SEC-01–SEC-08, and NLP-01–NLP-07. Each case maps to one or more official technical requirement IDs.
- Added AUTH-21 to the existing role plan for the proposed rule that administrators cannot create student-submitted facility reports. It expects HTTP 403 with no report/history write; instructor approval is pending.
- Documented a proposed minimum-data detection-log retention policy through evaluation and final grades, with primary deletion/anonymization within 30 days after final grades and backup expiry within 30 days after primary deletion. It is not approved or implemented.
- The existing 76 planned API/auth/status/UI cases plus these 40 additions total 116 planned cases. None have been executed.
- The matrix crosswalk now maps database integrity, migrations, backup/restore, deployment, CI/CD, logging, security and NLP cases to D1-D4, DP1-D6, B9, Q4-Q5 and T1-T6 as applicable.
- Revalidated the changed OpenAPI 3.0.3 draft: structural validation passed, all 18 operations match the 18 API-contract headings, the proposed administrator 403 response references the shared Error schema/example, and the status operation documents 400 for an invalid value and 422 for an invalid transition.

Task 003 remains **in progress**. Endpoint-to-screen-test traceability, instructor approval, Task 001/002 acceptance, and application implementation/tests remain pending. Do not proceed to Task 004.1 implementation.

## Follow-up verification (2026-12-02)
- The readable local text copies of the official guidelines, ReportLink proposal, and Project Development Workflow were reviewed during Task 004.1 inspection. This supersedes the earlier statement that the source wording could not be read, but does not close Task 003.
- The official guideline states in section 2 (p. 4) that development work is not credited until instructor proposal approval. No approval evidence was found in the repository; approval remains unconfirmed.
- The full evidence crosswalk, instructor approval, and final Task 002 design approval remain outstanding. Task 003 therefore remains incomplete, and Task 004 implementation remains blocked.
- Historical extraction attempts and findings above are retained as a record of the earlier state.

## Technical audit continuation

- Updated the traceability matrix with source sections/pages for technical IDs, approval criteria, documentation/evaluation, repository rules, milestones, defense, grading and academic honesty. The 36 technical IDs remain present.
- Validated `docs/api/openapi.yaml` as OpenAPI 3.0.3. All 18 OpenAPI operations match the 18 API contract headings. Request/response examples, summaries, role descriptions and security declarations were present; report/location create responses document `Location` headers.
- Aligned request input errors with HTTP 400 and invalid status-transition business-rule errors with HTTP 422 (guideline section 6.2, p. 11).
- Reconciled architecture entity fields, location composite uniqueness, nullable detection/history fields, administrator report-creation uncertainty and prototype-only admin controls.
- Reviewed all ten static wireframe screens at a 360 CSS-pixel viewport; the mobile breakpoint applied and no horizontal document overflow was measured. This is not application or accessibility acceptance.
- The 76 existing API/auth/status/UI test entries (18/20/20/18) are specifications only; none were executed.
- Instructor approval and Task 002 design acceptance remain unconfirmed. The draft crosswalk marks missing numbered database, deployment, logging, CI and security tests; runtime checks and application testing remain pending.
- Final documentation checks passed: 36 technical IDs present, 76 planned test IDs counted, Markdown tables consistent, and no trailing whitespace in the reviewed files. Git remains on `main` with no commits or staged files; all repository files remain untracked.

## Current checkpoint: technical test preparation

- Numbered 39 additional cases in `TECHNICAL_TEST_SPECIFICATIONS.md` (DB-01–10, DEPLOY-01–06, CI-01–04, LOG-01–04, SEC-01–08, NLP-01–07) and added AUTH-21 to the role plan. Total planned cases: 116. None have been executed.
- Each new technical case includes official requirement-ID mappings; the matrix crosswalk now covers the database, deployment, CI/CD, logging, security and NLP areas.
- Revalidated the updated OpenAPI 3.0.3 draft: structural validation passed, all 18 operations match the API-contract headings, the proposed admin 403 response references the shared Error schema/example, and status-change responses include HTTP 400 for invalid values and HTTP 422 for invalid transitions.
- The proposed admin report-creation restriction and detection-log retention schedule are aligned across affected design documents, but remain subject to instructor approval. The retention schedule is unimplemented.
- The prior ten-screen 360px inspection remains the recorded result; prototype HTML did not change and was not re-inspected.
- Task 003 remains **in progress** pending detailed endpoint-to-screen-to-test traceability, instructor approval, Task 001/002 acceptance and foundation acceptance. No implementation or application tests were performed.

## Current-state reconciliation (2026-12-06)

This summary supersedes earlier statements about current files and Git state; historical entries above are retained as records of earlier checkpoints. `frontend/`, `deploy/`, and `.github/workflows/` exist locally and are empty; Git does not include empty directories. No frontend application, deployment files, or workflow are implemented. The backend is a scaffold: only the FastAPI app and deliberate HTTP 503 health endpoint exist; the 18 API operations are documented drafts, not implemented routes. The 116 tests are plans, and prior OpenAPI/prototype checks are specification/prototype verification, not executed application tests.

On 2026-12-06, `git ls-remote origin` and `git ls-remote --heads origin` both exited 0 with no refs. GitHub's public API returned HTTP 200 and an empty branch list, confirming the remote had no branches at that time. Local `main` has no commit; all eligible project files remain untracked. Tasks 001-003 remain in progress and Task 004.1 remains blocked. See `docs/reports/CHECKPOINT_02_SECURITY_AND_DOCUMENTATION_REPORT.md` and `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md`.
