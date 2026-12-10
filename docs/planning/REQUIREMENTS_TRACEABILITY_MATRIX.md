# ReportLink Requirements Traceability Matrix

## Source Documents

- ITSD85 Final Project Requirements and Guidelines, Version 1.1, October 20, 2026.
- ReportLink Proposal: Intelligent Campus Facility Reporting System with Automated Duplicate Detection.
- Project Development Workflow (team process guidance; not an instructor approval record).

## Source Priority and Status

- The official guideline is the mandatory source. The project owner reports that the proposal was approved; written evidence has not been supplied for independent verification. Proposal-specific scope and evaluation targets remain marked proposed where the decision record or conditions are unavailable.
- Technical/design inspection, prototype checks, runtime verification, executed tests, and instructor approval are separate evidence categories. A design artifact does not satisfy an implementation requirement.
- The readable official guideline and proposal text copies were reviewed locally. The original reference directory remains excluded from Git.

## Verification Status

The 36 technical IDs are mapped to guideline sections 3.1-3.6 (pp. 6-7). Each row-level acceptance criterion and its API, screen, entity, and individual test links are expanded in `REQUIREMENTS_TRACEABILITY_CROSSWALK.md`. Draft architecture, schema/ERD, permissions, status rules, API contract/OpenAPI and ten-screen prototype were cross-checked. The Checkpoint 04 report records OpenAPI 3.0.3 draft validation at that time; Checkpoint 05 structurally inspected route/method parity, but did not rerun a formal validator because validator modules were unavailable. The proposed admin-denial 403 response is present; the status-change operation documents HTTP 400 for an invalid status value and HTTP 422 for an invalid transition. The ten-screen prototype passed the documented 360px no-overflow inspection. A requirement-to-design/test crosswalk and 39 additional numbered technical test specifications are included in `TECHNICAL_TEST_SPECIFICATIONS.md`; AUTH-21 is added to the existing role test plan. The 116 documented system test cases remain the planned application inventory. For Task 004.2, all 14 existing Task 004.1 foundation tests and 19 database/foundation regression tests passed (33 total); this does not complete the 116 planned application cases. See `../reports/CHECKPOINT_07_3_BACKEND_FOUNDATION_REVIEW.md`, `../reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md`, and the review addendum `../reports/CHECKPOINT_08_1_DATABASE_FOUNDATION_REVIEW.md`. Local runtime and PostgreSQL migration/integrity checks passed; formal academic and human acceptance remains pending.

Checkpoint 05 records unresolved architecture, auth/logout, privacy, admin report-creation, error-handler and deployment decisions in `../architecture/ARCHITECTURE_DECISION_REGISTER.md`; verification scope and limits are in `../architecture/TECHNICAL_DESIGN_VERIFICATION_MATRIX.md`.

Business implementations and most of the 116 planned application test cases remain unimplemented/unexecuted unless verified below. SQLAlchemy persistence models, two Alembic revisions, synthetic location seed and database readiness checks are implemented under owner-authorized Task 004.2 scope. The project owner reports proposal approval; written approval evidence is not present for independent verification. Task 001-003 remain in-progress internal review milestones, not separate academic entry gates for the authorized foundation work. Task 004.1 evidence is in `../reports/CHECKPOINT_07_2_TASK_004_1_IMPLEMENTATION_REPORT.md`; original Task 004.2 evidence is in `../reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md`, with focused review fixes and current verification in `../reports/CHECKPOINT_08_1_DATABASE_FOUNDATION_REVIEW.md`.

## Frontend Requirements (Guideline section 3.1, p. 6)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| F1 | Separate frontend communicating through REST API only | React/Vite student and administrator client with FastAPI | 011, 012 | Synthetic live Vite-proxy API flows; Checkpoints 15-16 | Student and admin workflows use existing REST operations; formal system acceptance pending |
| F2 | Minimum 8 screens including login, dashboard, lists, forms and details | 10 proposed screens | 011, 012 | UI-01..10 implemented; Checkpoint 16 | All ten proposed screen routes are implemented; formal acceptance and broader UI evaluation pending |
| F3 | Client validation and visible server errors | Student/admin form validation and API error feedback | 011, 012 | Component tests and admin Playwright conflict/422 checks; Checkpoint 16 | Student/admin validation and supported error states implemented; full error matrix remains pending |
| F4 | Responsive at 360px and desktop | Tailwind responsive layout | 011, 012 | Playwright Chromium samples for student and administrator routes at 360px; Checkpoints 15-16 | Sampled routes passed no-overflow checks; full screen/desktop matrix and formal acceptance pending |
| F5 | Role-based UI | Student and administrator menus/routes | 005, 011, 012 | Student route rejection and administrator browser flows; Checkpoint 16 | Role-specific navigation and guarded admin routes tested; backend remains authorization authority; formal acceptance pending |
| F6 | Accessibility, labels, keyboard navigation and contrast | Accessible HTML and UI controls | 011, 012 | Labeled admin forms, semantic navigation/status/error roles, keyboard login and location form checks; Checkpoints 15-16 | Basic semantics/keyboard checks recorded; complete keyboard, assistive technology and contrast audit pending |

## Backend REST API Requirements (Guideline section 3.2, p. 6; REST standards section 6, pp. 10-12)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| B1 | REST API following official HTTP/JSON standards, including the official 400/422 distinction | FastAPI /api/v1 resources | 004, 006, 007 | Contract/OpenAPI review; report and location route tests | Implemented report and location request validation returns the shared HTTP 400 envelope; business-rule 422 remains distinct; runtime OpenAPI omits automatic 422 for implemented routes. Remaining resources and formal acceptance pending |
| B2 | Full CRUD on 2 resources and at least 4 related entities | Reports and Locations; 5 entities | 004, 006, 007 | CRUD and relationship tests | Location CRUD and report relationship protections implemented/tested. Report DELETE remains deferred pending policy; full B2 acceptance and human acceptance remain pending |
| B3 | Hashed passwords (bcrypt or Argon2) and JWT or secure session cookies | Argon2id and JWT access tokens | 005 | Checkpoint 09.1 explicit Argon2id parameters, bounded login input, JWT-claim tests, response redaction, PostgreSQL integration and Docker runtime; formal acceptance and lifecycle approval remain pending. | Partial: backend auth implemented and tested; formal review pending |
| B4 | Server-side authorization for at least 2 roles | Student and administrator RBAC | 005 | Checkpoints 09.1, 10.1 and 11 synthetic PostgreSQL API/runtime tests | Report and location role checks tested, including student location read/write denial and administrator location writes. Proposed admin report-create denial remains unapproved; other business routes and formal acceptance pending |
| B5 | Server-side validation and consistent JSON errors | Pydantic and error handlers | 004, 006, 007 | Invalid report and location request/query tests | Report and location validation, protected-field rejection, normalization and shared JSON error envelopes implemented/tested; other resources and formal acceptance pending |
| B6 | Pagination, filtering and sorting | Report and location list queries | 006, 007 | Query parameter tests | Report and location list pagination, search, sorting, bounded parameters and empty/out-of-range results implemented/tested; formal acceptance pending |
| B7 | OpenAPI 3 at /api/docs; every endpoint documents summary, role, request schema/example, every response/example and authentication | FastAPI Swagger UI | 004, 014 | Runtime OpenAPI assertions for report/location paths, response codes, parameters, schemas and bearer security; static contract structural comparison | Implemented report and location routes match tested runtime OpenAPI and manually reviewed static draft; standalone YAML parser unavailable; other proposed operations and full-system audit remain pending |
| B8 | /api/health with status, commit version and database connectivity | Health endpoint | 004, 016 | Health check and commit verification | Database readiness and configured version response implemented; local connected/unavailable/not_configured responses verified. Production commit-ID injection remains unverified. |
| B9 | Request and error logging without passwords or tokens | Sanitized application logs | 004, 014 | Log inspection | Pending |

## Database Requirements (Guideline section 3.3, p. 6)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| D1 | Relational database with PK, FK and constraints | PostgreSQL and SQLAlchemy | 004 | Schema and constraint tests | Implemented; PostgreSQL integrity and schema checks passed. Formal Task 004.2 acceptance pending. |
| D2 | Repository migrations and sample data seed script | Alembic and deterministic seed data | 004 | Migration and seed execution | Implemented: Alembic migration and synthetic location seed verified; owner-authorized local demo seeder provisions 11 accounts, 19 locations, 100 categorized reports, and valid status histories with idempotent reruns. The seeder is development-only, opt-in, and refuses the test/production database identities. Checkpoint seeder tests and local demo evidence are supplemental to the 116-case inventory. Formal D2 acceptance remains pending. |
| D3 | Database credentials in environment variables | Environment configuration | 004 | Configuration inspection | Implemented with SecretStr settings and ignored local env file; no credential committed. Formal acceptance pending. |
| D4 | Documented and tested backup and restore | pg_dump and restore procedure | 015 | Successful restore evidence | Pending |

## Quality and Security Requirements (Guideline section 3.4, p. 7)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| Q1 | Success and failure tests for every API endpoint; target 60 percent backend line coverage | Pytest and coverage | 004-010, 014 | Checkpoints 10.1 and 11 full suite and focused report/location route tests; coverage report not generated | Partial: implemented foundation/auth/report/location operations have automated evidence; remaining endpoints and 60 percent whole-backend coverage target are unverified |
| Q2 | Frontend tests for login and main workflow | Vitest and Playwright | 011-014 | 19 Vitest tests and 6 Playwright browser tests across Checkpoints 15-17 | Student and admin flows tested; full requirement coverage and formal acceptance remain pending |
| Q3 | Frontend and backend linting in CI | ESLint and Ruff | 004, 016 | Successful CI lint checks | Pending |
| Q4 | SQL injection, XSS, broken-access-control and secret protections; frontend-origin-only CORS; login rate limiting | ORM, validation, secure access controls, provisional process-local login limiter | 005, 014 | Checkpoint 09 tests login throttling and role-claim escalation denial; broader security, CORS and production shared limiting remain pending. | Partial; system-wide requirement not complete |
| Q5 | No repository secrets and complete .env.example | Gitignore and environment template | 003, 004, 014 | Secret and config inspection | Pending |

## Deployment Requirements (Guideline section 3.5, p. 7; section 7, pp. 12-14)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| DP1 | Frontend, API and database containers started with Docker Compose | Docker Compose stack | 004, 015 | Running containers | Pending |
| DP2 | Caddy or Nginx reverse proxy | Nginx routing frontend and API | 015 | Reverse proxy test | Pending |
| DP3 | Public HTTPS address during evaluation | Approved free hosting or tunnel | 016 | Accessible public URL | Pending |
| DP4 | PR lint and tests; automatic deployment on main with health check | GitHub Actions and self-hosted runner | 016 | Successful CI/CD runs | Pending |
| DP5 | Main branch ruleset requiring PR, passing backend/frontend checks and blocked force pushes (section 10.1) | GitHub branch protection | 004/016 early setup | Ruleset screenshot | Pending |
| DP6 | Persistent database volume across redeployments | Named PostgreSQL volume | 015 | Persistence test | Pending |

## Technology Integration Requirements (Guideline section 3.6, p. 7)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| T1 | Essential enabling technology | NLP duplicate report detection | 009 | Integrated duplicate detection and API verification | Partial: private service/API and synthetic runtime integration implemented; student advisory UI is integrated; real-data evaluation remains pending |
| T2 | Integration accessed only through team REST API | Backend duplicate-check endpoint | 009 | API integration test | Synthetic backend-to-service route and student REST client exercised; production verification pending |
| T3 | Free integration in its own server container or permitted free external service; graceful failure | Internal NLP container using scikit-learn | 009, 010, 015 | Container and fallback tests | Local internal Docker topology and failure fallback verified synthetically; owner reports instructor topology approval, written evidence not independently verified; production deployment pending |
| T4 | Log input reference, output, score, version, timestamp and user | DetectionLogs entity | 010 | Synthetic tests verify opaque reference, minimized candidate-ID/score output, user link, version, threshold, outcome, timing and timestamp; real-data collection/retention approval remains pending | Partially implemented |
| T5 | Evaluate integration with metric and test set; report in Chapter 6 | Precision, recall, F1 and latency | 017 | Evaluation dataset and results | Pending |
| T6 | Label machine output, require human confirmation and credit licenses | Advisory suggestions and dependency credits | 009, 019 | Backend marks suggestions advisory and synthetic tests verify sanitization; UI confirmation workflow remains unimplemented; scikit-learn BSD-3-Clause attribution added to README |

## Detailed Traceability

The detailed crosswalk records the 36 technical requirement definitions, source references, classification, priority, module/task, dependencies, acceptance criteria, implementation/verification/approval status, and mappings to API operations, UI screens, database entities and individual planned test IDs. It also provides operation-to-screen and screen-to-operation links, and a row for each of the 116 planned tests. See [`REQUIREMENTS_TRACEABILITY_CROSSWALK.md`](REQUIREMENTS_TRACEABILITY_CROSSWALK.md).

The crosswalk remains the system design trace. Checkpoint 14 adds synthetic integration tests and a local Docker runtime check for the backend/private NLP boundary and log fallback. Checkpoints 15-16 add student and administrator UI flows; Checkpoint 17 adds a real Vite-to-FastAPI-to-isolated-PostgreSQL browser flow with credential-remediation verification. These results do not establish privacy approval, real-data behavior, evaluation accuracy, production deployment, full accessibility, or whole-system compliance. The 116 planned cases remain a broader application inventory.

## ReportLink Proposal Requirements (proposed; approval unconfirmed)

Source: `docs/references/ReportLink_Proposal.txt`. These requirements and the evaluation targets below remain unconfirmed until the instructor's written decision is recorded.

| ID | Requirement | Task | Status |
|---|---|---|---|
| P1 | Student and administrator roles | 005 | Proposed; approval unconfirmed |
| P2 | Report and location CRUD | 006, 007 | Proposed; approval unconfirmed |
| P3 | Pending, In Progress and Resolved report statuses | 008 | Proposed; approval unconfirmed |
| P4 | Report status history | 008 | Proposed; approval unconfirmed |
| P5 | TF-IDF and cosine similarity duplicate detection | 009 | Proposed; approval unconfirmed |
| P6 | Compare unresolved reports at the same location | 009 | Proposed; approval unconfirmed |
| P7 | Human review of potential duplicates; no automatic rejection or merging | 009 | Proposed; approval unconfirmed |
| P8 | Detection history and graceful fallback | 010 | Proposed; approval unconfirmed |
| P9 | Ten proposed frontend screens | 011, 012 | Proposed; prototype inspected, approval unconfirmed |
| P10 | Five related database entities | 004 | Proposed; approval unconfirmed |
| P11 | Evaluate using 60 labeled pairs: 20 development and 40 held-out test pairs without report overlap | 017 | Proposed method; approval and dataset pending |
| P12 | Compare against exact-text matching; target F1 >= 0.75 and median latency <= 1 second | 017 | Proposed target; not a result or approved criterion |

## Proposal Approval Gate (Guideline section 2, pp. 4-5)

| ID | Mandatory approval criterion | Evidence required | Status |
|---|---|---|---|
| APR-01 | Specific real user group/problem and current difficulty | Approved 2-3 page proposal and instructor decision | Pending |
| APR-02 | Essential, no-cost enabling technology | Proposal rationale, deployment feasibility and approved decision | Pending |
| APR-03 | At least 4 related entities, 2 roles and full CRUD on at least 2 resources | Approved data model and scope | Draft shows 5 entities, 2 roles and 2 CRUD resources; approval pending |
| APR-04 | Feasible eight-week MVP for team of at most 3; extras marked optional | Approved scope, team and timeline | Team details and approval pending |
| APR-05 | Separate client/API, relational database, free deployable tools | Approved architecture and stack | Draft only; approval pending |
| APR-06 | Originality and similar-system acknowledgment | Proposal literature/originality review | Pending |
| APR-07 | Necessary personal data and protection consistent with RA 10173 | Approved privacy plan | Draft safeguards only; approval pending |
| APR-08 | Avoid rejected project patterns: CRUD-only, static site, tutorial/reused project, decorative/un-evaluated external-chatbot AI or paid-service dependency | Proposal scope, integration design, license and cost review | Draft uses local scikit-learn NLP; originality, cost and approval review pending |

Development work is not credited until proposal approval (guideline section 2, p. 4). No approval evidence is present in the repository.

## Documentation and Evaluation Requirements (Guideline sections 9.1-9.7, pp. 15-17)

| ID | Requirement | Source | Task | Status |
|---|---|---|---|---|
| DOC-01 | Proposal PDF (2-3 pages) with title(s), team/roles, problem, objectives, users, scope, 5-8 MVP stories, integration/evaluation/license, free stack, data model, REST resources, privacy and weekly timeline; obtain one recorded instructor decision | Sections 2.1-2.3, pp. 4-5 | 001 | Approval evidence and final acceptance pending |
| DOC-02 | System documentation, 40-80 pages plus appendices | Section 9.1 | 019 | Pending |
| DOC-03 | User manual, 10-25 pages | Section 9.1 | 019 | Pending |
| DOC-04 | Every endpoint has a summary, role, request schema/example, every response/example and authentication requirement; commit OpenAPI YAML, serve live /api/docs and include PDF export in D1 | Sections 6.5, 9.1, pp. 12, 15 | 019 | OpenAPI draft checks passed; runtime and PDF pending |
| DOC-05 | IEEE research paper, 6-8 pages | Section 9.1 | 020 | Pending |
| DOC-06 | README (1-3 screens) with all section 10.3 headings and required project/team/live/demo links | Section 10.3, p. 18 | 003, 019 | Incomplete; required headings and verified values pending |
| DOC-07 | Eight system documentation chapters and required appendices | Section 9.2 | 019 | Pending |
| DOC-08 | At least 15 IEEE references, including 8 from the last 5 years | Section 9.2 | 019 | Pending |
| DOC-09 | At least 12 research paper references | Section 9.5 | 020 | Pending |
| DOC-10 | Editable documentation sources and final PDFs | Section 9.6 | 019, 020 | Pending |
| DOC-11 | Required diagrams, data dictionary and traceability matrix | Section 9.2 | 002, 019 | Pending |
| EVAL-01 | User acceptance testing with at least 5 target users | Section 9.2, p. 16 | 018 | Pending |
| EVAL-02 | Standard 10-item SUS questionnaire | Section 9.3 | 018 | Pending |
| EVAL-03 | ISO 25010 questionnaire with five required quality characteristics and 3-4 items each | Section 9.3 | 018 | Pending |
| EVAL-04 | Written consent, anonymized respondent data and RA 10173 handling | Section 9.3, p. 16 | 018 | Pending |
| EVAL-05 | AI tool disclosure in D1/D4 acknowledgment; credit libraries, models and datasets/licenses; no fabricated results/references | Sections 3.6, 9.5, 9.7 and 13, pp. 7, 16-17, 22 | 019, 020 | Pending |
| EVAL-06 | D1 includes test results, coverage, evaluation results, means/interpretations, limitations and required appendices | Sections 9.2 and 9.7, pp. 16-17 | 018-019 | Pending |
| EVAL-07 | Research paper reports at least one measured result and at least 12 references | Sections 9.1 and 9.5, pp. 15-16 | 020 | Pending |
| EVAL-08 | Publication readiness: deployed-system consistency check, figure/table references, citations, language check, signed post-defense approval sheet and accessible PDFs | Section 9.7, p. 17 | 019-021 | Pending |

## Repository and Milestone Requirements (Guideline section 10, pp. 18-19)

| ID | Requirement | Source | Task | Status |
|---|---|---|---|---|
| REPO-01 | Required repository naming convention | Section 10.1, p. 18 | 003 | Configured |
| REPO-02 | Each member commits weekly under own account; branch-based work and peer-reviewed pull requests | Section 10.2, p. 18 | All tasks | Pending |
| REPO-03 | GitHub Issues, Project board, linked pull requests and meaningful commit messages | Section 10.2, p. 18 | 003 onward | Pending |
| REPO-04 | Main protection and required CI checks | Section 10.1, p. 18 | 016 | Pending |
| M1 | Week 1: Proposal approval | 8-week schedule, section 8, p. 15 | 001 | Pending approval |
| M2 | Week 2: Design, repository, ruleset and CI lint | 8-week schedule, section 8, p. 15 | 002-004, 016 early setup | Pending |
| M3 | Weeks 3-4: Working MVP, integration prototype, CI and first deployment | 8-week schedule, section 8, p. 15 | 005-009, 011, 015-016 early deployment | Pending |
| M4 | Weeks 5-6: Feature complete, HTTPS, automatic deployment and tested backup | 8-week schedule, section 8, p. 15 | 010-016 | Pending |
| M5 | Week 7: Evaluation, UAT and documentation | 8-week schedule, section 8, p. 15 | 017-020 | Pending |
| FINAL | Week 8: Final release and defense | 8-week schedule, section 8, p. 15 | 021 | Pending |

## Final Submission Requirements (Guideline sections 10.4-10.6, pp. 18-19)

| ID | Required deliverable | Status |
|---|---|---|
| SUB-01 | GitHub repository link | Pending |
| SUB-02 | GitHub v1.0 release | Pending |
| SUB-03 | Live HTTPS system URL | Pending |
| SUB-04 | System documentation PDF | Pending |
| SUB-05 | User manual PDF | Pending |
| SUB-06 | IEEE research paper PDF | Pending |
| SUB-07 | Defense presentation PDF | Pending |
| SUB-08 | Demo video of 5-8 minutes | Pending |
| SUB-09 | Individual contribution reports with commit links | Pending |
| SUB-10 | Printed and signed final project scoresheet | Pending |
| SUB-11 | Google Classroom submission | Pending |
| SUB-12 | Post-defense revisions and v1.1 release | Pending |
| SUB-13 | Maintain live public URL until final grades are posted | Pending |

## Defense and Grading Requirements (Guideline sections 11-12, pp. 20-22)

- 15-minute presentation/demo followed by 15 minutes of panel questions; each member presents and answers.
- Use the deployed public system, not localhost; prepare a recorded backup and printed scoresheets.
- Demonstrate both user roles and main workflow.
- Demonstrate authorization enforcement.
- Demonstrate Swagger API documentation.
- Demonstrate NLP integration, logs, fallback and evaluation.
- Demonstrate CI/CD deployment and commit-version health check.
- Present testing, SUS and ISO 25010 results.
- Team score is 80% and individual score is 20%; retain weekly contribution evidence, peer evaluation and each member's individual report.
- Apply all rubric categories and mandatory score caps/deductions; do not claim a grade or rubric result in advance.

## Outstanding Verification

- Instructor approval.
- Full proposal approval criteria and approval decision.
- Team member information.
- Hosting and self-hosted runner configuration.
- Detailed endpoint, screen and test-case traceability.
- Full document formatting and submission checklist.
- Actual implementation and testing.

No application compliance or passing tests are claimed by this planning document.

## Owner-directed concern grouping revision (proposed)

The category dropdown, persistence, filtering, and administrator location/category grouping are an owner-directed project revision, not an explicit requirement in the current official inventory. Trace this work to existing report CRUD, filtering, pagination, authorization, API documentation, and quality topics (B1, B2, B4, B6, B7, Q1) without adding official requirement IDs or changing the 36-requirement / 116-test inventory. Supplemental checks CG-01 through CG-06 are listed separately in `TECHNICAL_TEST_SPECIFICATIONS.md`. Formal instructor acceptance remains pending.
