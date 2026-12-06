# ReportLink Requirements Traceability Matrix

## Source Documents

- ITSD85 Final Project Requirements and Guidelines, Version 1.1, October 20, 2026.
- ReportLink Proposal: Intelligent Campus Facility Reporting System with Automated Duplicate Detection.
- Project Development Workflow (team process guidance; not an instructor approval record).

## Source Priority and Status

- The official guideline is the mandatory source. The proposal's scope and numerical evaluation targets remain proposed until instructor approval is evidenced.
- Technical/design inspection, prototype checks, runtime verification, executed tests, and instructor approval are separate evidence categories. A design artifact does not satisfy an implementation requirement.
- The readable official guideline and proposal text copies were reviewed locally. The original reference directory remains excluded from Git.

## Verification Status

The 36 technical IDs are mapped to guideline sections 3.1-3.6 (pp. 6-7). Draft architecture, schema/ERD, permissions, status rules, API contract/OpenAPI and ten-screen prototype were cross-checked. The current OpenAPI 3.0.3 draft validates; all 18 operations match the 18 contract headings, with request/response examples and role/auth metadata present. The proposed admin-denial 403 response is present; the status-change operation documents HTTP 400 for an invalid status value and HTTP 422 for an invalid transition. The ten-screen prototype passed the documented 360px no-overflow inspection. A requirement-to-design/test crosswalk and 39 additional numbered technical test specifications are included in `TECHNICAL_TEST_SPECIFICATIONS.md`; AUTH-21 is added to the existing role test plan. All test cases remain unexecuted. Runtime checks and final academic-document evidence remain pending.

All implementations and tests remain planned unless verified.
Instructor approval remains unconfirmed. Task 004.1 implementation is blocked until approval and the Task 001/002 design gates are recorded.

## Frontend Requirements (Guideline section 3.1, p. 6)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| F1 | Separate frontend communicating through REST API only | React and FastAPI | 004, 013 | API connectivity test | Pending |
| F2 | Minimum 8 screens including login, dashboard, lists, forms and details | 10 proposed screens | 011, 012 | Screen inventory and screenshots | Pending |
| F3 | Client validation and visible server errors | Form validation and API error handling | 011, 012 | Invalid input tests | Pending |
| F4 | Responsive at 360px and desktop | Tailwind responsive layout | 011, 012 | Prototype inspected at 360 CSS px; implementation test pending | Prototype check only; implementation pending |
| F5 | Role-based UI | Student and administrator menus | 005, 011, 012 | Role-based navigation tests | Pending |
| F6 | Accessibility, labels, keyboard navigation and contrast | Accessible HTML and UI controls | 011, 012 | Accessibility checklist | Pending |

## Backend REST API Requirements (Guideline section 3.2, p. 6; REST standards section 6, pp. 10-12)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| B1 | REST API following official HTTP/JSON standards, including the official 400/422 distinction | FastAPI /api/v1 resources | 004, 006, 007 | Contract/OpenAPI review; implementation tests pending | Draft aligned; implementation pending |
| B2 | Full CRUD on 2 resources and at least 4 related entities | Reports and Locations; 5 entities | 004, 006, 007 | CRUD and relationship tests | Pending |
| B3 | Hashed passwords and JWT or secure sessions | Argon2 and JWT | 005 | Authentication tests | Pending |
| B4 | Server-side authorization for at least 2 roles | Student and administrator RBAC | 005 | Unauthorized access tests | Pending |
| B5 | Server-side validation and consistent JSON errors | Pydantic and error handlers | 004, 006, 007 | Invalid request tests | Pending |
| B6 | Pagination, filtering and sorting | Report and location list queries | 006, 007 | Query parameter tests | Pending |
| B7 | OpenAPI 3 at /api/docs; every endpoint documents summary, role, request schema/example, every response/example and authentication | FastAPI Swagger UI | 004, 014 | OpenAPI 3 validation; 18/18 operation parity; request/response example and role/auth audit | Draft checks passed; live endpoint pending |
| B8 | /api/health with status, commit version and database connectivity | Health endpoint | 004, 016 | Health check and commit verification | Pending |
| B9 | Request and error logging without passwords or tokens | Sanitized application logs | 004, 014 | Log inspection | Pending |

## Database Requirements (Guideline section 3.3, p. 6)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| D1 | Relational database with PK, FK and constraints | PostgreSQL and SQLAlchemy | 004 | Schema and constraint tests | Pending |
| D2 | Repository migrations and sample data seed script | Alembic and deterministic seed data | 004 | Migration and seed execution | Pending |
| D3 | Database credentials in environment variables | Environment configuration | 004 | Configuration inspection | Pending |
| D4 | Documented and tested backup and restore | pg_dump and restore procedure | 015 | Successful restore evidence | Pending |

## Quality and Security Requirements (Guideline section 3.4, p. 7)

| ID | Official requirement summary | Planned implementation | Task | Verification evidence | Status |
|---|---|---|---|---|---|
| Q1 | Success and failure tests for every API endpoint; target 60 percent backend line coverage | Pytest and coverage | 004-010, 014 | Test and coverage reports | Pending |
| Q2 | Frontend tests for login and main workflow | Playwright | 011-014 | Frontend test reports | Pending |
| Q3 | Frontend and backend linting in CI | ESLint and Ruff | 004, 016 | Successful CI lint checks | Pending |
| Q4 | SQL injection, XSS, broken-access-control and secret protections; frontend-origin-only CORS; login rate limiting | ORM, validation, secure access controls | 005, 014 | Security test evidence | Pending |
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
| T1 | Essential enabling technology | NLP duplicate report detection | 009 | Working duplicate detection | Pending |
| T2 | Integration accessed only through team REST API | Backend duplicate-check endpoint | 009 | API integration test | Pending |
| T3 | Free integration in its own server container or permitted free external service; graceful failure | Internal NLP container using scikit-learn | 009, 010, 015 | Container and fallback tests | Pending |
| T4 | Log input reference, output, score, version, timestamp and user | DetectionLogs entity | 010 | Detection log verification | Pending |
| T5 | Evaluate integration with metric and test set; report in Chapter 6 | Precision, recall, F1 and latency | 017 | Evaluation dataset and results | Pending |
| T6 | Label machine output, require human confirmation and credit licenses | Advisory suggestions and dependency credits | 009, 019 | UI and documentation inspection | Pending |

## Requirement-to-Design and Planned-Test Crosswalk

The 116 test IDs across the existing endpoint/auth/status/UI plans and `TECHNICAL_TEST_SPECIFICATIONS.md` are specifications only, not executed tests. `UI-01`–`UI-10` are prototype screen IDs.

| Requirement | Design endpoint, entity or screen | Planned test references | Verification state |
|---|---|---|---|
| F1 | UI-01–UI-10; client uses documented REST contract | UI-TEST-01, UI-TEST-04 | Design only; frontend absent |
| F2 | UI-01–UI-10 | UI-TEST-03–UI-TEST-14 | Ten-screen prototype inspected; app/tests pending |
| F3 | Login, report create/edit and location forms | API-01, API-04, API-06, API-12, UI-TEST-02, UI-TEST-17 | Planned only |
| F4 | All ten screens; 360px minimum | UI-TEST-15 | Static prototype check passed; frontend test pending |
| F5 | Student/admin route and action rules | AUTH-06–AUTH-21, SEC-02, UI-TEST-09, UI-TEST-10 | Proposed admin creation restriction; implementation pending |
| F6 | All UI screens and shared controls | UI-TEST-16 | Checklist/test pending |
| B1 | All `/api/v1` routes | API-01–API-18 | Contract/OpenAPI reviewed; implementation tests pending |
| B2 | Reports and locations CRUD; five related entities | API-04, API-06, API-07, API-12, API-14, API-15 | Draft operations; persistence/tests pending |
| B3 | `/api/v1/auth/login`, `/api/v1/auth/me` | API-01, API-02, AUTH-01–AUTH-05 | Planned only |
| B4 | Protected report, location, history and detection-log routes | AUTH-06–AUTH-21, SEC-02, SEC-07 | Planned only |
| B5 | Every write route; JSON error contract | API-04, API-06–API-08, API-12, API-14, STATUS-02, STATUS-10, STATUS-13 | Draft 400/422 mapping; app/tests pending |
| B6 | `GET /api/v1/reports`, `/locations`, `/detection-logs` | API-03, API-11, API-16 | Planned only |
| B7 | `/api/docs`, OpenAPI 3 draft | API-18 | Structural, parity and example/role/auth audits passed; live route pending |
| B8 | `/api/health` | API-17 | Source inspected; health test and runtime pending |
| B9 | Backend request/error logging | LOG-01, LOG-02, LOG-03 | Planned; no logging implementation |
| D1 | Users, Locations, Reports, ReportHistory, DetectionLogs | DB-01–DB-05 | Planned; schema/constraint execution pending |
| D2 | Alembic migrations and synthetic seed script | DB-06–DB-08 | Planned; migration/seed implementation pending |
| D3 | Environment-based database credentials | DB-09, SEC-06 | Planned; configuration implementation pending |
| D4 | Backup and restore procedure | DB-10, DEPLOY-05 | Planned; no backup/restore run |
| Q1 | All REST operations | API-01–API-18; DB/DEPLOY/CI/LOG/SEC/NLP test sets | Specs only; coverage not measured |
| Q2 | Login and report workflow | UI-TEST-01, UI-TEST-04 | Planned only |
| Q3 | Ruff/ESLint CI checks | CI-01 | Planned; CI configuration pending |
| Q4 | Auth, authorization, input validation, CORS, rate limits and secrets | AUTH-03–AUTH-21, SEC-01–SEC-08, LOG-01, LOG-02, LOG-04 | Planned; execution pending |
| Q5 | `.env.example`, ignore rules and secret inspection | DB-08, DB-09, CI-04, SEC-06 | Planned; execution pending |
| DP1 | Five-service Compose deployment | DEPLOY-01, DEPLOY-02 | Planned; stack not implemented |
| DP2 | Nginx routing | DEPLOY-03, DEPLOY-04 | Planned; proxy not implemented |
| DP3 | Public HTTPS deployment | DEPLOY-04 | External host and manual verification pending |
| DP4 | PR checks, main deployment and health gate | CI-01, CI-03, CI-04, DEPLOY-06 | Planned; external runner/deployment pending |
| DP5 | Main ruleset | CI-02 | GitHub configuration evidence pending |
| DP6 | Persistent database volume | DEPLOY-05 | Planned; persistence test pending |
| T1 | Advisory duplicate-check flow; UI-04 | API-10, UI-TEST-05, NLP-01, NLP-02 | Proposed; no implementation |
| T2 | Backend-only `/api/v1/reports/duplicate-check` | API-10, NLP-01–NLP-03 | Proposed; no integration test executed |
| T3 | Private NLP container and graceful fallback | DEPLOY-03, NLP-03, NLP-04 | Proposed; service and fallback tests pending |
| T4 | DetectionLogs and admin log view UI-10 | API-10, API-16, UI-TEST-14, LOG-03, LOG-04, NLP-05 | Proposed; no implementation |
| T5 | Proposal's labeled-pair evaluation and metrics | P11, P12, NLP-06 | Protocol/targets proposed; approval, dataset and results pending |
| T6 | Sanitized suggestions and human continuation choice | UI-TEST-05, UI-TEST-06, AUTH-17, SEC-08, NLP-07 | Prototype only; license/credit evidence pending |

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
