# Requirements Traceability Crosswalk

**Status:** design traceability with task-specific implementation evidence. Planned cases remain planning inventory unless a task report records execution; Task 004.2 results are in the Checkpoint 08 reports, Task 005 evidence is in Checkpoint 09/09.1, Task 007 evidence in Checkpoint 11.1, Task 008 evidence in Checkpoint 12, and the isolated NLP algorithm tests in Checkpoint 13. Official F/B/D/Q/DP/T requirements are mandatory; proposal-derived implementation choices remain unconfirmed until the instructor decision is recorded. Source references use the private locally stored documents; no source text is reproduced here.

Checkpoint 11.1 re-reviewed the Task 007 implementation and re-executed its focused PostgreSQL/API cases and the full suite. The 18 focused and 85 full-suite results passed; formal human acceptance remains pending. See `../reports/CHECKPOINT_11_1_LOCATION_CRUD_SECURITY_REVIEW.md`.

## 1. Requirement inventory and acceptance criteria

| ID | Requirement summary | Source reference | Classification | Priority | Module / roadmap task | Dependencies | Acceptance criterion | Implementation status | Verification status | Approval status |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Separate frontend communicating through REST API only | Guideline section 3.1 p.6 | Functional | Mandatory (official guideline) | Separate client / API; roadmap 004, 013 | B1 | API-01..18; browser must use REST only. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| F2 | Minimum 8 screens including login, dashboard, lists, forms and details | Guideline section 3.1 p.6 | Functional | Mandatory (official guideline) | Frontend; roadmap 011, 012 | N/A (no explicit prerequisite in source) | At least 8 screens cover login, dashboard, list views with search/filter/pagination, forms and details; proposed inventory has 10. | Static prototype only; no frontend application. | 10-screen prototype previously reviewed; not application verification. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| F3 | Client validation and visible server errors | Guideline section 3.1 p.6 | Non-functional (usability/validation) | Mandatory (official guideline) | Frontend + API; roadmap 011, 012 | B5 | Invalid input is client-validated; server errors are clearly surfaced. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| F4 | Responsive at 360px and desktop | Guideline section 3.1 p.6 | Non-functional (responsive design) | Mandatory (official guideline) | Frontend; roadmap 011, 012 | N/A (no explicit prerequisite in source) | Layouts work at 360px phone width and desktop. | Static prototype only; no frontend application. | Prior 360px prototype check recorded; implementation check pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| F5 | Role-based UI | Guideline section 3.1 p.6 | Non-functional (authorization UX) | Mandatory (official guideline) | Frontend; roadmap 005, 011, 012 | B4 | Menus/actions shown only when permitted for the authenticated role. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| F6 | Accessibility, labels, keyboard navigation and contrast | Guideline section 3.1 p.6 | Non-functional (accessibility) | Mandatory (official guideline) | Frontend; roadmap 011, 012 | N/A (no explicit prerequisite in source) | Form labels, keyboard navigation and sufficient contrast are provided. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| B1 | REST API following official HTTP/JSON standards, including the official 400/422 distinction | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Non-functional (interface/interoperability) | Mandatory (official guideline) | Backend API; roadmap 004, 006, 007 | N/A (no explicit prerequisite in source) | REST resources/methods/status codes and JSON conventions follow section 6. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| B2 | Full CRUD on 2 resources and at least 4 related entities | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Functional | Mandatory (official guideline) | Backend + database; roadmap 004, 006, 007 | D1 | Full CRUD exists for at least two main resources and at least four related entities total. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| B3 | Hashed passwords and JWT or secure sessions | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Non-functional (security) | Mandatory (official guideline) | Authentication; roadmap 005 | N/A (no explicit prerequisite in source) | Passwords use bcrypt or Argon2; authentication uses JWT or secure session cookies. | Backend login and token validation implemented; no registration or browser client. | Synthetic PostgreSQL integration and token tests pass; see Checkpoint 09. | Official criterion is mandatory; technical implementation evidence exists, formal Task 005/design acceptance remains pending. |
| B4 | Server-side authorization for at least 2 roles | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Non-functional (security/authorization) | Mandatory (official guideline) | Authorization; roadmap 005 | B3 | At least two roles are enforced server-side on every protected endpoint. | Reusable student/admin dependency implemented; only `/auth/me` and a test-only protected probe exist. | Student and forged-role denial tested against database role; business route coverage remains for later tasks. | Official criterion remains mandatory; partial technical evidence only, formal acceptance pending. |
| B5 | Server-side validation and consistent JSON errors | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Non-functional (validation/error handling) | Mandatory (official guideline) | Backend API; roadmap 004, 006, 007 | B1 | Every write endpoint validates server-side and returns consistent JSON errors. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| B6 | Pagination, filtering and sorting | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Functional | Mandatory (official guideline) | Backend API / query services; roadmap 006, 007 | B2 | List endpoints support pagination, filtering and sorting. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| B7 | OpenAPI 3 at /api/docs; every endpoint documents summary, role, request schema/example, every response/example and authentication | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Non-functional (documentation) | Mandatory (official guideline) | API documentation; roadmap 004, 014 | B1 | OpenAPI 3 is served at /api/docs; each operation documents summary, role, request schema/example, every response/example, and authentication requirement. | OpenAPI draft and FastAPI default docs configuration only. | Prior draft validation/parity audit recorded; live endpoint not verified. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| B8 | /api/health with status, commit version and database connectivity | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Non-functional (operations/observability) | Mandatory (official guideline) | Backend health; roadmap 004, 016 | DP4 | Health response reports status, commit ID and database connectivity. | Database readiness endpoint returns configured version and database status. | Local PostgreSQL connected => 200; unavailable and unconfigured => 503 verified. Local version was `development`; production commit-ID injection remains unverified. | Official criterion is mandatory; formal implementation acceptance pending. |
| B9 | Request and error logging without passwords or tokens | Guideline section 3.2 p.6; REST section 6 pp.10-12 | Non-functional (security/observability) | Mandatory (official guideline) | Backend logging; roadmap 004, 014 | N/A (no explicit prerequisite in source) | Request/error logs exclude passwords and tokens. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| D1 | Relational database with PK, FK and constraints | Guideline section 3.3 p.6 | Non-functional (data integrity) | Mandatory (official guideline) | Database; roadmap 004 | N/A (no explicit prerequisite in source) | Relational schema uses primary keys, foreign keys and constraints. | Five SQLAlchemy entities and PostgreSQL constraints implemented. | Schema inspection and synthetic PostgreSQL integrity tests passed; see Checkpoint 08 report. | Official criterion is mandatory; formal Task 004.2 acceptance pending. |
| D2 | Repository migrations and sample data seed script | Guideline section 3.3 p.6 | Non-functional (schema lifecycle) | Mandatory (official guideline) | Database; roadmap 004 | D1 | Repository contains Alembic migrations and a sample-data seed script. | Initial and follow-up Alembic revisions plus idempotent synthetic location seed implemented. | Disposable PostgreSQL migration lifecycle and seed idempotency passed; follow-up upgrade preserved an existing synthetic row. See Checkpoint 08.1 review. | Official criterion is mandatory; formal Task 004.2 acceptance pending. |
| D3 | Database credentials in environment variables | Guideline section 3.3 p.6 | Non-functional (secrets management) | Mandatory (official guideline) | Backend configuration; roadmap 004 | Q5 | Database credentials are obtained from environment variables, never hard-coded. | SecretStr settings load environment variables and ignored `.env`; `.env.example` contains placeholders only. | Local runtime and privacy/ignore checks passed; no credentials committed. | Official criterion is mandatory; formal Task 004.2 acceptance pending. |
| D4 | Documented and tested backup and restore | Guideline section 3.3 p.6 | Non-functional (recoverability) | Mandatory (official guideline) | Database operations; roadmap 015 | DP1 | Backup and restore steps are documented and a restore is successfully tested. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| Q1 | Success and failure tests for every API endpoint; target 60 percent backend line coverage | Guideline section 3.4 p.7 | Non-functional (test quality) | Mandatory (official guideline) | Backend test suite; roadmap 004-010, 014 | B1 | Every API endpoint has success and at least one failure test; backend line coverage target is at least 60%. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| Q2 | Frontend tests for login and main workflow | Guideline section 3.4 p.7 | Non-functional (test quality) | Mandatory (official guideline) | Frontend test suite; roadmap 011-014 | F1 | Frontend automated test covers login and one main workflow. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| Q3 | Frontend and backend linting in CI | Guideline section 3.4 p.7 | Non-functional (code quality) | Mandatory (official guideline) | CI; roadmap 004, 016 | DP4 | Frontend and backend lint run in CI. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| Q4 | SQL injection, XSS, broken-access-control and secret protections; frontend-origin-only CORS; login rate limiting | Guideline section 3.4 p.7 | Non-functional (security) | Mandatory (official guideline) | System-wide; roadmap 005, 014 | B3,B4 | Mitigations/tests cover specified OWASP risks, frontend-origin-only CORS and login rate limit. | ORM-backed auth lookup, generic failures, role checks and a provisional process-local login limiter are implemented. | Auth throttling/escalation tests and secret configuration checks pass; CORS, broader OWASP coverage, shared production limiter and full-system audit remain pending. | Official criterion is mandatory; partial Task 005 evidence only. |
| Q5 | No repository secrets and complete .env.example | Guideline section 3.4 p.7 | Non-functional (secrets/configuration) | Mandatory (official guideline) | Repository configuration; roadmap 003, 004, 014 | N/A (no explicit prerequisite in source) | No repository secrets; `.env.example` documents all required variables with dummy values. | Ignore rules present; no `.env.example`. | Prior ignore checks recorded; required variable completeness not applicable until config specified. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| DP1 | Frontend, API and database containers started with Docker Compose | Guideline section 3.5 p.7; guideline section 7 pp.12-14 | Non-functional (deployment) | Mandatory (official guideline) | Container platform; roadmap 004, 015 | N/A (no explicit prerequisite in source) | Frontend, API and database start with one `docker compose up -d`. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| DP2 | Caddy or Nginx reverse proxy | Guideline section 3.5 p.7; guideline section 7 pp.12-14 | Non-functional (deployment/networking) | Mandatory (official guideline) | Reverse proxy; roadmap 015 | DP1 | Caddy or Nginx serves frontend and routes `/api` to backend. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| DP3 | Public HTTPS address during evaluation | Guideline section 3.5 p.7; guideline section 7 pp.12-14 | Non-functional (availability) | Mandatory (official guideline) | Hosting; roadmap 016 | DP1, DP2 | System is reachable at public HTTPS URL during evaluation. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| DP4 | PR lint and tests; automatic deployment on main with health check | Guideline section 3.5 p.7; guideline section 7 pp.12-14 | Non-functional (delivery automation) | Mandatory (official guideline) | CI/CD; roadmap 016 | Q1,Q2,Q3 | Each PR runs lint/tests; each merge to main deploys and passes health check. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| DP5 | Main branch ruleset requiring PR, passing backend/frontend checks and blocked force pushes (section 10.1) | Guideline section 3.5 p.7; guideline section 7 pp.12-14 | Non-functional (repository governance) | Mandatory (official guideline) | GitHub repository; roadmap 004/016 early setup | DP4 | Main ruleset requires PR and passing checks. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| DP6 | Persistent database volume across redeployments | Guideline section 3.5 p.7; guideline section 7 pp.12-14 | Non-functional (data durability) | Mandatory (official guideline) | Container platform/database; roadmap 015 | DP1 | Database data survives service redeployment through a volume. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| T1 | Essential enabling technology | Guideline section 3.6 p.7 | Functional (technology integration) | Mandatory (official guideline) | NLP duplicate detection; roadmap 009 | N/A (no explicit prerequisite in source) | An enabling technology is essential to the main workflow. | Partial: pure TF-IDF/cosine ranking component; no application/API integration. | Synthetic algorithm tests pass; endpoint and end-to-end evidence pending. | Official criterion remains mandatory; formal acceptance pending. |
| T2 | Integration accessed only through team REST API | Guideline section 3.6 p.7 | Non-functional (security/integration boundary) | Mandatory (official guideline) | Backend/NLP integration; roadmap 009 | B1 | Client accesses integration only via team REST API; client holds no model files/service keys. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| T3 | Free integration in its own server container or permitted free external service; graceful failure | Guideline section 3.6 p.7 | Non-functional (deployment/resilience) | Mandatory (official guideline) | Backend + NLP service; roadmap 009, 010, 015 | T2 | Integration is no-cost and runs in its own server container or uses eligible free-tier service; failure produces a clear message. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official choices are clear; separate private NLP container is a proposed architecture adjustment needing instructor confirmation. |
| T4 | Log input reference, output, score, version, timestamp and user | Guideline section 3.6 p.7 | Non-functional (auditability) | Mandatory (official guideline) | Detection logging; roadmap 010 | D1 | Each use records input reference, output, confidence/score, model/version, timestamp and user. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion is mandatory; project implementation/acceptance evidence pending. |
| T5 | Evaluate integration with metric and test set; report in Chapter 6 | Guideline section 3.6 p.7 | Non-functional (evaluation) | Mandatory (official guideline) | NLP evaluation; roadmap 017 | T1 | Integration output is evaluated with stated metric/test set and results reported in Chapter 6. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion identified; selected implementation/evaluation details remain subject to proposal approval. |
| T6 | Label machine output, require human confirmation and credit licenses | Guideline section 3.6 p.7 | Non-functional (responsible use/licensing) | Mandatory (official guideline) | UI + NLP + documentation; roadmap 009, 019 | T1 | Machine output is disclosed, people-affecting decisions require human confirmation, and model/data/library licenses are credited. | Not implemented; design only. | Source and design reference identified; implementation evidence pending. | Official criterion identified; selected implementation/evaluation details remain subject to proposal approval. |

## 2. Requirement-to-API, screen, entity and test map

N/A means a direct API, UI or database entity does not apply to that requirement. Operation and screen names are expanded in sections 3 and 4.

| Requirement | API operation IDs | UI screen IDs | Database entities | Planned test IDs |
|---|---|---|---|---|
| F1 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | N/A | UI-TEST-01 |
| F2 | API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | N/A | UI-TEST-01, UI-TEST-03, UI-TEST-04, UI-TEST-05, UI-TEST-06, UI-TEST-07, UI-TEST-08, UI-TEST-09, UI-TEST-10, UI-TEST-11, UI-TEST-12, UI-TEST-13, UI-TEST-14, UI-TEST-18 |
| F3 | API-01, API-03, API-04, API-06, API-08, API-11, API-12, API-14, API-15 | UI-01, UI-04, UI-06, UI-09 | N/A | API-04, NLP-04, NLP-07, UI-TEST-02, UI-TEST-04, UI-TEST-06, UI-TEST-12, UI-TEST-17 |
| F4 | N/A | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | N/A | UI-TEST-15 |
| F5 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | Users, Reports, Locations, ReportHistory, DetectionLogs | AUTH-06, AUTH-07, AUTH-08, AUTH-09, AUTH-10, AUTH-11, AUTH-12, AUTH-13, AUTH-20, STATUS-09, UI-TEST-01, UI-TEST-03, UI-TEST-05, UI-TEST-07, UI-TEST-08, UI-TEST-09, UI-TEST-10, UI-TEST-11, UI-TEST-14 |
| F6 | N/A | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | N/A | SEC-03, UI-TEST-16 |
| B1 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16, API-17, API-18 | N/A | N/A | API-08, SEC-01, STATUS-01, STATUS-02, STATUS-03, STATUS-04, STATUS-05, STATUS-06, STATUS-07, STATUS-08, STATUS-09, STATUS-10, STATUS-11, STATUS-12, STATUS-13, STATUS-14, STATUS-15, STATUS-16, STATUS-17, STATUS-18, STATUS-19, STATUS-20 |
| B2 | API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15 | UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09 | Users, Locations, Reports, ReportHistory, DetectionLogs | API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-11, API-12, API-13, API-14, API-15, AUTH-08, AUTH-09, AUTH-10, AUTH-12, AUTH-13, AUTH-14, AUTH-20, STATUS-01, STATUS-02, STATUS-03, STATUS-04, STATUS-05, STATUS-06, STATUS-07, STATUS-08, STATUS-09, STATUS-10, STATUS-11, STATUS-12, STATUS-13, STATUS-14, STATUS-15, STATUS-16, STATUS-17, STATUS-18, STATUS-19, STATUS-20, UI-TEST-03, UI-TEST-04, UI-TEST-05, UI-TEST-07, UI-TEST-08, UI-TEST-10, UI-TEST-12, UI-TEST-13 |
| B3 | API-01, API-02 | UI-01 | Users | API-01, API-02, AUTH-01, AUTH-02, AUTH-03, AUTH-04, AUTH-05, AUTH-19, LOG-02, SEC-07, UI-TEST-01 |
| B4 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | Users, Reports, Locations, ReportHistory, DetectionLogs | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-12, API-14, API-15, API-16, AUTH-04, AUTH-05, AUTH-06, AUTH-07, AUTH-08, AUTH-09, AUTH-10, AUTH-11, AUTH-12, AUTH-13, AUTH-14, AUTH-15, AUTH-16, AUTH-17, AUTH-18, AUTH-20, AUTH-21, DB-03, SEC-02, SEC-07, STATUS-09, STATUS-19, UI-TEST-05, UI-TEST-07, UI-TEST-08, UI-TEST-09, UI-TEST-10, UI-TEST-11, UI-TEST-12 |
| B5 | API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-04, UI-06, UI-09 | Users, Reports, Locations | API-04, API-06, API-08, API-10, API-12, API-14, AUTH-03, DB-01, DB-02, DB-04, NLP-04, SEC-01, STATUS-01, STATUS-02, STATUS-03, STATUS-04, STATUS-05, STATUS-06, STATUS-07, STATUS-08, STATUS-09, STATUS-10, STATUS-11, STATUS-12, STATUS-13, STATUS-14, STATUS-15, STATUS-16, STATUS-17, STATUS-18, STATUS-19, STATUS-20, UI-TEST-02, UI-TEST-11, UI-TEST-17 |
| B6 | API-03, API-11, API-16 | UI-03, UI-07, UI-08, UI-10 | Reports, Locations, DetectionLogs | API-03, API-11, API-16, UI-TEST-03, UI-TEST-10, UI-TEST-18 |
| B7 | API-18 | N/A | N/A | API-18 |
| B8 | API-17 | N/A | N/A | API-17, CI-03, DEPLOY-06 |
| B9 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16, API-17, API-18 | UI-10 | N/A | API-16, AUTH-16, LOG-01, LOG-02, NLP-05, SEC-05, UI-TEST-14 |
| D1 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | Users, Locations, Reports, ReportHistory, DetectionLogs | API-04, API-07, API-08, API-09, API-12, API-15, AUTH-14, DB-01, DB-02, DB-03, DB-04, DB-05, DB-07, DB-10, LOG-03, STATUS-12, STATUS-13, STATUS-14, STATUS-19, STATUS-20, UI-TEST-13 |
| D2 | N/A | N/A | Users, Locations, Reports, ReportHistory, DetectionLogs | DB-06, DB-07, DB-08 |
| D3 | N/A | N/A | N/A | DB-09, SEC-06 |
| D4 | N/A | N/A | N/A | DB-10, DEPLOY-05 |
| Q1 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16, API-17, API-18 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | All applicable entities | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16, API-17, API-18, AUTH-01, AUTH-02, CI-01, STATUS-01, STATUS-02, STATUS-03, STATUS-04, STATUS-05, STATUS-06, STATUS-07, STATUS-08, STATUS-09, STATUS-10, STATUS-11, STATUS-12, STATUS-13, STATUS-14, STATUS-15, STATUS-16, STATUS-17, STATUS-18, STATUS-19, STATUS-20 |
| Q2 | API-01, API-02, API-04, API-10 | UI-01, UI-04, UI-05 | Users, Reports, Locations, DetectionLogs | CI-01, UI-TEST-01, UI-TEST-02, UI-TEST-03, UI-TEST-04 |
| Q3 | N/A | N/A | N/A | CI-01 |
| Q4 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | Users, Reports, Locations, ReportHistory, DetectionLogs | API-01, API-02, AUTH-01, AUTH-02, AUTH-03, AUTH-04, AUTH-05, AUTH-06, AUTH-07, AUTH-08, AUTH-09, AUTH-10, AUTH-11, AUTH-12, AUTH-13, AUTH-14, AUTH-15, AUTH-16, AUTH-17, AUTH-18, AUTH-19, AUTH-20, AUTH-21, DEPLOY-03, LOG-01, LOG-02, LOG-03, LOG-04, NLP-03, SEC-01, SEC-02, SEC-03, SEC-04, SEC-05, SEC-07, SEC-08, UI-TEST-09 |
| Q5 | N/A | N/A | N/A | CI-04, DB-08, DB-09, DEPLOY-01, SEC-06 |
| DP1 | N/A | N/A | N/A | DEPLOY-01, DEPLOY-02, DEPLOY-05 |
| DP2 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16, API-17, API-18 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | N/A | DEPLOY-03, DEPLOY-04 |
| DP3 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16, API-17, API-18 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | N/A | DEPLOY-04 |
| DP4 | API-17 | N/A | N/A | CI-01, CI-03, CI-04, DEPLOY-06 |
| DP5 | N/A | N/A | N/A | CI-02 |
| DP6 | API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08, API-09, API-10, API-11, API-12, API-13, API-14, API-15, API-16 | UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07, UI-08, UI-09, UI-10 | Users, Locations, Reports, ReportHistory, DetectionLogs | DEPLOY-05 |
| T1 | API-10 | UI-04, UI-05 | Reports, Locations | API-10, NLP-01, NLP-02, STATUS-15, STATUS-16, UI-TEST-04 |
| T2 | API-10 | UI-04, UI-05 | Reports, Locations | API-10, DEPLOY-03, NLP-01, NLP-02, NLP-03, STATUS-15, STATUS-16, UI-TEST-04 |
| T3 | API-10 | UI-04, UI-05 | N/A | API-10, DEPLOY-02, DEPLOY-03, NLP-03, NLP-04, UI-TEST-04, UI-TEST-06 |
| T4 | API-10, API-16 | UI-10 | DetectionLogs, Users, Reports | API-10, API-16, AUTH-15, AUTH-16, DB-05, LOG-03, LOG-04, NLP-05, UI-TEST-14 |
| T5 | N/A | N/A | N/A | NLP-06 |
| T6 | API-10 | UI-04, UI-05 | Reports | API-10, AUTH-17, NLP-07, SEC-08, UI-TEST-04, UI-TEST-05, UI-TEST-06 |

## 3. API operation-to-requirement/screen/test map

| API test ID | Operation | Requirement IDs | UI screens | Entities | Planned test case |
|---|---|---|---|---|---|
| API-01 | `POST /api/v1/auth/login` | B3,B4,Q1,Q4, F1 | UI-01 | Users | API-01 |
| API-02 | `GET /api/v1/auth/me` | B3,B4,Q1,Q4, F1 | UI-01, UI-02 | Users | API-02 |
| API-03 | `GET /api/v1/reports` | B2,B4,B6,Q1, F1 | UI-03, UI-07 | Reports, Users, Locations | API-03 |
| API-04 | `POST /api/v1/reports` | F3,B2,B4,B5,D1,Q1, F1 | UI-04 | Users, Reports, Locations, ReportHistory, DetectionLogs (optional association) | API-04 |
| API-05 | `GET /api/v1/reports/{id}` | B2,B4,Q1, F1 | UI-05 | Reports, Users, Locations | API-05 |
| API-06 | `PATCH /api/v1/reports/{id}` | B2,B4,B5,Q1, F1 | UI-06 | Reports | API-06 |
| API-07 | `DELETE /api/v1/reports/{id}` | B2,B4,D1,Q1, F1 | UI-03, UI-05 | Reports, ReportHistory, DetectionLogs | API-07 |
| API-08 | `PATCH /api/v1/reports/{id}/status` | B1,B2,B4,B5,D1,Q1, F1 | UI-07 | Reports, ReportHistory, Users | API-08 |
| API-09 | `GET /api/v1/reports/{id}/history` | B2,B4,D1,Q1, F1 | UI-05 | Reports, ReportHistory, Users | API-09 |
| API-10 | `POST /api/v1/reports/duplicate-check` | B5,Q1,T1,T2,T3,T4,T6, F1 | UI-04, UI-05 | Reports, Locations, DetectionLogs, Users | API-10 |
| API-11 | `GET /api/v1/locations` | B2,B6,Q1, F1 | UI-08 | Locations | API-11 |
| API-12 | `POST /api/v1/locations` | B2,B4,B5,D1,Q1, F1 | UI-09 | Locations | API-12 |
| API-13 | `GET /api/v1/locations/{id}` | B2,Q1, F1 | UI-08 | Locations | API-13 |
| API-14 | `PATCH /api/v1/locations/{id}` | B2,B4,B5,Q1, F1 | UI-09 | Locations | API-14 |
| API-15 | `DELETE /api/v1/locations/{id}` | B2,B4,D1,Q1, F1 | UI-08, UI-09 | Locations, Reports | API-15 |
| API-16 | `GET /api/v1/detection-logs` | B4,B6,B9,Q1,T4, F1 | UI-10 | DetectionLogs, Users, Reports | API-16 |
| API-17 | `GET /api/health` | B8,Q1 | N/A | N/A | API-17 |
| API-18 | `GET /api/docs` | B7,Q1 | N/A | N/A | API-18 |


## 4. UI screen-to-requirement/API/test map

| Screen | Screen name | Requirement IDs | API operations | Planned UI tests | Relevant entities |
|---|---|---|---|---|---|
| UI-01 | Login | F1,F2,F3,F5,F6,B3 | API-01, API-02 | UI-TEST-01,02 | Users |
| UI-02 | Dashboard | F1,F2,F5 | API-02, API-03 | UI-TEST-03 | Reports, Users |
| UI-03 | Report list | F1,F2,F3,F5,B2,B6 | API-03, API-07 | UI-TEST-03,08,18 | Reports, Locations |
| UI-04 | Create report | F1,F2,F3,F5,B2,B5,T1,T2,T3,T6 | API-04, API-10 | UI-TEST-04..06 | Reports, Locations, DetectionLogs |
| UI-05 | Report details | F1,F2,F5,B2,B4,T6 | API-05, API-09, API-10 | UI-TEST-05,07 | Reports, Users, ReportHistory |
| UI-06 | Edit report | F1,F2,F3,F5,B2,B5 | API-06 | UI-TEST-07,17 | Reports |
| UI-07 | Admin report queue | F1,F2,F5,B2,B4,B6 | API-03, API-08 | UI-TEST-10,11 | Reports, ReportHistory |
| UI-08 | Location list | F1,F2,F5,B2,B6 | API-11, API-13, API-15 | UI-TEST-13,18 | Locations, Reports |
| UI-09 | Location create/edit | F1,F2,F3,F5,B2,B5 | API-12, API-14 | UI-TEST-12,17 | Locations |
| UI-10 | Detection history | F1,F2,F5,B9,T4 | API-16 | UI-TEST-14 | DetectionLogs, Users, Reports |

## 5. Individual planned test-to-requirement map

All rows below are specifications only. N/A is used for API/screen/entity links when the test checks infrastructure, CI or a cross-cutting property without a direct operation/screen/entity. A test without requirement IDs is a traceability gap.

| Test ID | Requirement IDs | API operation / target | Screen | Entity / subsystem | Execution status |
|---|---|---|---|---|---|
| API-01 | B3, B4, Q1, Q4 | POST /api/v1/auth/login | UI-01 | Users | Planned; not executed |
| API-02 | B3, B4, Q1, Q4 | GET /api/v1/auth/me | UI-01, UI-02 | Users | Planned; not executed |
| API-03 | B2, B4, B6, Q1 | GET /api/v1/reports | UI-03, UI-07 | Reports, Users, Locations | Executed in Checkpoint 10.1: owner-scoped listing, filters/search/sort/pagination, privacy-safe zero counts, invalid query/bounds and huge out-of-range pages; formal acceptance pending |
| API-04 | F3, B2, B4, B5, D1, Q1 | POST /api/v1/reports | UI-04 | Users, Reports, Locations, ReportHistory, DetectionLogs (optional association) | Core success, location/input validation, owner/status assignment, initial history and rollback executed; non-null detection link deferred; admin creation behavior tested under unapproved provisional rule; acceptance pending |
| API-05 | B2, B4, Q1 | GET /api/v1/reports/{id} | UI-05 | Reports, Users, Locations | Executed: owner/admin access, cross-user 404 and minimized response fields; formal acceptance pending |
| API-06 | B2, B4, B5, Q1 | PATCH /api/v1/reports/{id} | UI-06 | Reports | Executed: valid update, cross-user denial, protected-field and explicit-null rejection, pending-state restriction; formal acceptance pending |
| API-07 | B2, B4, D1, Q1 | DELETE /api/v1/reports/{id} | UI-03, UI-05 | Reports, ReportHistory, DetectionLogs | Deferred: delete/retention policy unresolved; no route is implemented |
| API-08 | B1, B2, B4, B5, D1, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory, Users | Task 008 executed: administrator transitions, invalid input/transitions, same-status no-op, atomic history rollback and concurrent revalidation; see Checkpoint 12 |
| API-09 | B2, B4, D1, Q1 | GET /api/v1/reports/{id}/history | UI-05 | Reports, ReportHistory, Users | Task 008 executed: owner/admin reads, cross-user 404, missing/invalid auth, ordered fields without staff identity; see Checkpoint 12 |
| API-10 | B5, Q1, T1, T2, T3, T4, T6 | POST /api/v1/reports/duplicate-check | UI-04, UI-05 | Reports, Locations, DetectionLogs, Users | Planned; not executed |
| API-11 | B2, B6, Q1 | GET /api/v1/locations | UI-08 | Locations | Executed in Checkpoint 11: authenticated student list, search, sorting, pagination, empty and huge out-of-range pages, invalid query bounds, and OpenAPI parameters; formal acceptance pending |
| API-12 | B2, B4, B5, D1, Q1 | POST /api/v1/locations | UI-09 | Locations | Executed: admin create/trim/201 Location header, required/blank/length/protected-field validation, student/unauthenticated denial, trimmed duplicate 409, case-sensitive pair behavior, and concurrent duplicate winner; formal acceptance pending |
| API-13 | B2, Q1 | GET /api/v1/locations/{id} | UI-08 | Locations | Executed: student/admin authenticated detail, 400 invalid/out-of-range ID, 404 missing row, minimized response and runtime OpenAPI; formal acceptance pending |
| API-14 | B2, B4, B5, Q1 | PATCH /api/v1/locations/{id} | UI-09 | Locations | Executed: admin update/trim, student denial, missing/empty/null/protected/oversized input rejection, duplicate 409, and preservation of report location identity; formal acceptance pending |
| API-15 | B2, B4, D1, Q1 | DELETE /api/v1/locations/{id} | UI-08, UI-09 | Locations, Reports | Executed: admin unreferenced delete 204, student/unauthenticated denial, referenced report 409, report/history preservation, missing row 404, and deterministic concurrent-reference insertion guarded by FK; formal acceptance pending |
| API-16 | B4, B6, B9, Q1, T4 | GET /api/v1/detection-logs | UI-10 | DetectionLogs, Users, Reports | Planned; not executed |
| API-17 | B8, Q1 | GET /api/health | N/A | N/A | Planned; not executed |
| API-18 | B7, Q1 | GET /api/docs | N/A | N/A | Planned; not executed |
| AUTH-01 | B3, Q1, Q4 | POST /api/v1/auth/login | UI-01 | Users | Executed: synthetic student login success; Checkpoint 09 |
| AUTH-02 | B3, Q1, Q4 | POST /api/v1/auth/login | UI-01 | Users | Executed: synthetic admin login success; Checkpoint 09 |
| AUTH-03 | B3, B5, Q4 | POST /api/v1/auth/login | UI-01 | Users | Executed: incorrect password returns generic HTTP 401; Checkpoint 09 |
| AUTH-04 | B3, B4, Q4 | Protected API operations | UI-01..10 | Users | Executed: missing bearer token on `/auth/me` returns HTTP 401; broader protected routes remain planned |
| AUTH-05 | B3, B4, Q4 | Protected API operations | UI-01 (login), UI-02 (post-login route) | Users | Partial: expired-token API rejection executed; UI clearing, message, redirect and no-render behavior unimplemented |
| AUTH-06 | B4, F5, Q4 | GET /api/v1/reports/{id} | UI-05 | Reports, Users | Executed: owner reads own report; Checkpoint 10.1 |
| AUTH-07 | B4, F5, Q4 | GET /api/v1/reports/{id} | UI-05 | Reports, Users | Executed: other student report returns 404; Checkpoint 10.1 |
| AUTH-08 | B2, B4, F5, Q4 | PATCH /api/v1/reports/{id} | UI-06 | Reports, Users | Executed: student updates own pending report; Checkpoint 10.1 |
| AUTH-09 | B2, B4, F5, Q4 | PATCH /api/v1/reports/{id} | UI-06 | Reports, Users | Executed: student edit of own resolved report returns 409; Checkpoint 10.1 |
| AUTH-10 | B2, B4, F5, Q4 | DELETE /api/v1/reports/{id} | UI-03, UI-05 | Reports | Planned; not executed |
| AUTH-11 | B4, F5, Q4 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: student status change denied with 403; state/history unchanged |
| AUTH-12 | B2, B4, F5, Q4 | POST /api/v1/locations | UI-09 | Locations | Executed in Checkpoint 11: student create, update and delete denied with 403; unauthenticated write returns 401 |
| AUTH-13 | B2, B4, F5, Q4 | POST /api/v1/locations | UI-09 | Locations | Executed in Checkpoint 11: authenticated database-role administrator creates, updates and deletes unreferenced locations |
| AUTH-14 | B2, B4, D1, Q4 | DELETE /api/v1/locations/{id} | UI-08, UI-09 | Locations, Reports | Executed in Checkpoint 11: admin delete of report-referenced location returns 409 and preserves report/history; formal acceptance pending |
| AUTH-15 | B4, T4, Q4 | GET /api/v1/detection-logs | UI-10 | DetectionLogs | Planned; not executed |
| AUTH-16 | B4, B9, T4, Q4 | GET /api/v1/detection-logs | UI-10 | DetectionLogs | Planned; not executed |
| AUTH-17 | B4, T6, Q4 | POST /api/v1/reports/duplicate-check | UI-04, UI-05 | Reports, DetectionLogs | Planned; not executed |
| AUTH-18 | B4, Q4 | Protected API operations | UI-01..10 | Users | Executed: student and forged `role=admin` token denied by test-only admin dependency; business-route coverage remains planned |
| AUTH-19 | B3, Q4 | POST /api/v1/auth/login and user responses | UI-01 | Users | Executed: login/current-user responses exclude password hash; Checkpoint 09 |
| AUTH-20 | B2, B4, F5, Q4 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: current database-role administrator changes status and creates an audit entry atomically |
| AUTH-21 | B4, Q4 | POST /api/v1/reports (proposed policy) | UI-04 | Reports, ReportHistory | Provisional behavior executed: admin gets 403 and no report/history is created; unapproved rule, not policy acceptance |
| CI-01 | DP4, Q1, Q2, Q3 | N/A | N/A | N/A | Planned; not executed |
| CI-02 | DP5 | N/A | N/A | N/A | Planned; not executed |
| CI-03 | DP4, B8 | N/A | N/A | N/A | Planned; not executed |
| CI-04 | DP4, Q5 | N/A | N/A | N/A | Planned; not executed |
| DB-01 | D1, B5 | N/A | N/A | Users, Locations | Partially executed: normalized email uniqueness, duplicate location uniqueness and database rejection of padded direct-SQL location values passed; remaining distinct-value cases remain planned. |
| DB-02 | D1, B5 | N/A | N/A | Reports, Users, Locations | Partially executed: valid persistence, invalid references and invalid role/status/range checks passed; full case remains planned. |
| DB-03 | D1, B4 | N/A | N/A | Reports, Users, Locations | Direct SQL/ORM restrictions plus Checkpoint 11 service tests executed: referenced location returns 409 without report/history loss; concurrent reference insertion is blocked by the restrictive FK and mapped to 409; location role authorization verified. |
| DB-04 | D1, B5 | N/A | N/A | Reports, ReportHistory | Partially executed: Task 008 PostgreSQL test forces history insertion failure and confirms the status update rolls back; report creation/history atomicity remains separately covered by Task 006. |
| DB-05 | D1, T4 | N/A | N/A | DetectionLogs, Reports | Partially executed: deleting a report cascades history and sets an attached detection log's report_id to null; pre-submission log lifecycle remains planned. |
| DB-06 | D2 | N/A | N/A | N/A | Executed against isolated disposable PostgreSQL: upgrade from initial revision, upgrade to follow-up head, repeated upgrade, one-revision downgrade, re-upgrade and schema-drift check passed (head `01ad7aa7c2a5`). |
| DB-07 | D2, D1 | N/A | N/A | N/A | Executed against disposable PostgreSQL: a synthetic location inserted at the initial revision remained present after follow-up upgrade, downgrade and re-upgrade. Production/data-volume migration safety remains unverified. |
| DB-08 | D2, Q5 | N/A | N/A | N/A | Partially executed: synthetic location seed is idempotent and production mode is rejected; account seed remains intentionally absent. |
| DB-09 | D3, Q5 | N/A | N/A | N/A | Planned; not executed |
| DB-10 | D4, D1 | N/A | N/A | N/A | Planned; not executed |
| DEPLOY-01 | DP1, Q5 | N/A | N/A | N/A | Planned; not executed |
| DEPLOY-02 | DP1, T3 | N/A | N/A | N/A | Planned; not executed |
| DEPLOY-03 | DP2, T2, T3, Q4 | N/A | N/A | N/A | Planned; not executed |
| DEPLOY-04 | DP2, DP3 | N/A | N/A | N/A | Planned; not executed |
| DEPLOY-05 | DP1, DP6, D4 | N/A | N/A | N/A | Planned; not executed |
| DEPLOY-06 | B8, DP4 | API-17 | N/A | N/A | Planned; not executed |
| LOG-01 | B9, Q4 | API operations | N/A | N/A | Planned; not executed |
| LOG-02 | B9, B3, Q4 | API operations | N/A | N/A | Planned; not executed |
| LOG-03 | T4, D1, Q4 | API-10, API-16 | UI-10 | DetectionLogs | Planned; not executed |
| LOG-04 | T4, Q4 | API-10, API-16 | UI-10 | DetectionLogs | Planned; not executed |
| NLP-01 | T1, T2 | API-10 | UI-04, UI-05 | Reports, Locations, DetectionLogs | Partially executed: synthetic unit tests verify same-location unresolved filtering; API/service/privacy integration remains pending. |
| NLP-02 | T1, T2 | API-10 | UI-04, UI-05 | Reports, Locations, DetectionLogs | Partially executed: synthetic unit tests verify TF-IDF/cosine scores, caller-configured threshold, deterministic ordering and five-result cap; no approved threshold value or API integration exists. |
| NLP-03 | T2, T3, Q4 | API-10 | UI-04, UI-05 | Reports, Locations, DetectionLogs | Planned; not executed |
| NLP-04 | T3, F3, B5 | API-10 | UI-04, UI-05 | Reports, Locations, DetectionLogs | Planned; not executed |
| NLP-05 | T4, B9 | API-10 | UI-04, UI-05 | Reports, Locations, DetectionLogs | Planned; not executed |
| NLP-06 | T5 | API-10 | UI-04, UI-05 | Reports, Locations, DetectionLogs | Planned; not executed |
| NLP-07 | T6, F3 | API-10 | UI-04, UI-05 | Reports, Locations, DetectionLogs | Planned; not executed |
| SEC-01 | Q4, B1, B5 | Protected/write operations | N/A | N/A | Planned; not executed |
| SEC-02 | B4, Q4 | Protected/write operations | N/A | Users, Reports | Planned; not executed |
| SEC-03 | Q4, F6 | Protected/write operations | N/A | N/A | Planned; not executed |
| SEC-04 | Q4 | Protected/write operations | N/A | N/A | Planned; not executed |
| SEC-05 | Q4, B9 | API-01 | N/A | N/A | Planned; not executed |
| SEC-06 | Q5, D3 | Protected/write operations | N/A | N/A | Planned; not executed |
| SEC-07 | B3, B4, Q4 | Protected/write operations | N/A | Users, Reports | Planned; not executed |
| SEC-08 | T6, Q4 | API-10 | UI-04, UI-05 | Users, Reports | Planned; not executed |
| STATUS-01 | B1, B2, B5, Q1 | POST /api/v1/reports | UI-04 | Reports, ReportHistory | Executed: created report is pending and initial history records null-to-pending; Checkpoint 10.1 |
| STATUS-02 | B1, B2, B5, Q1 | POST /api/v1/reports | UI-04 | Reports, ReportHistory | Executed: request-supplied status is rejected; Checkpoint 10.1 |
| STATUS-03 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: pending to in_progress accepted and history appended |
| STATUS-04 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: pending to resolved returns 422 without history |
| STATUS-05 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: in_progress to pending accepted and history appended |
| STATUS-06 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: in_progress to resolved accepted and history appended |
| STATUS-07 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: resolved to in_progress accepted and history appended |
| STATUS-08 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: resolved to pending returns 422 without history |
| STATUS-09 | B1, B2, B5, Q1, B4, F5 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: student status change returns 403 without state/history mutation |
| STATUS-10 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: invalid status value and unsupported fields return 400 |
| STATUS-11 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: missing report returns 404 |
| STATUS-12 | B1, B2, B5, Q1, D1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: valid transition creates a history row in the same transaction |
| STATUS-13 | B1, B2, B5, Q1, D1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: prohibited transition leaves history unchanged |
| STATUS-14 | B1, B2, B5, Q1, D1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: forced PostgreSQL history insertion failure rolls back status and does not expose SQL detail |
| STATUS-15 | B1, B2, B5, Q1, T1, T2 | POST /api/v1/reports/duplicate-check | UI-04 | Reports, Locations | Planned; not executed |
| STATUS-16 | B1, B2, B5, Q1, T1, T2 | POST /api/v1/reports/duplicate-check | UI-04 | Reports, Locations | Planned; not executed |
| STATUS-17 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id} | UI-07 | Reports, ReportHistory | Executed via PATCH /api/v1/reports/{id}: student edit of own non-pending report returns 409; Checkpoint 10.1 |
| STATUS-18 | B1, B2, B5, Q1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Planned; not executed |
| STATUS-19 | B1, B2, B5, Q1, B4, D1 | GET /api/v1/reports/{id}/history | UI-05 | Reports, ReportHistory | Task 008 executed: owner can read own history, another student's report is concealed with 404, admin can read all; no staff identity is returned |
| STATUS-20 | B1, B2, B5, Q1, D1 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Task 008 executed: same status returns 200 and leaves report timestamp/history unchanged |
| UI-TEST-01 | B3, F1, F2, F5, Q2 | POST /api/v1/auth/login | UI-01 | Users | Planned; not executed |
| UI-TEST-02 | F3, B5, Q2 | POST /api/v1/auth/login | UI-01 | Users | Planned; not executed |
| UI-TEST-03 | F2, F5, B2, B6, Q2 | GET /api/v1/reports | UI-03 | Reports | Planned; not executed |
| UI-TEST-04 | F2, F3, B2, T1, T2, T3, T6, Q2 | POST /api/v1/reports | UI-04 | Reports, Locations | Planned; not executed |
| UI-TEST-05 | F2, F5, B2, B4, T6 | POST /api/v1/reports/duplicate-check | UI-05 | Reports, DetectionLogs | Planned; not executed |
| UI-TEST-06 | F2, F3, T3, T6 | POST /api/v1/reports/duplicate-check | UI-04 | Reports, Locations | Planned; not executed |
| UI-TEST-07 | F2, F5, B2, B4 | PATCH /api/v1/reports/{id} | UI-06 | Reports | Planned; not executed |
| UI-TEST-08 | F2, F5, B2, B4 | DELETE /api/v1/reports/{id} | UI-05 | Reports | Planned; not executed |
| UI-TEST-09 | F2, F5, B4, Q4 | Protected admin operations | UI-07, UI-09, UI-10 | Users, Reports, Locations, DetectionLogs | Planned; not executed |
| UI-TEST-10 | F2, F5, B2, B4, B6 | GET /api/v1/reports | UI-03, UI-07 | Reports | Planned; not executed |
| UI-TEST-11 | F2, F5, B4, B5 | PATCH /api/v1/reports/{id}/status | UI-07 | Reports, ReportHistory | Planned; not executed |
| UI-TEST-12 | F2, F3, B2, B4 | POST /api/v1/locations | UI-09 | Locations | Planned; not executed |
| UI-TEST-13 | F2, B2, D1 | DELETE /api/v1/locations/{id} | UI-09 | Locations, Reports | Planned; not executed |
| UI-TEST-14 | F2, F5, B9, T4 | GET /api/v1/detection-logs | UI-10 | DetectionLogs | Planned; not executed |
| UI-TEST-15 | F4 | All proposed screens | UI-01..10 | N/A | Planned; not executed |
| UI-TEST-16 | F6 | All proposed screens | UI-01..10 | N/A | Planned; not executed |
| UI-TEST-17 | F3, B5 | API write/query operations | UI-04, UI-06, UI-09 | Reports, Locations | Planned; not executed |
| UI-TEST-18 | F2, B6 | GET /api/v1/reports and /locations | UI-03, UI-08 | Reports, Locations | Planned; not executed |

## 6. Source and status notes

- Official sources: ITSD85 Final Project Requirements and Guidelines v1.1 (20 Oct 2026), especially sections 2-3.6, 6-7, 9-10; local readable text copy and original PDF remain in ignored `docs/references/`.
- Proposal sources: ReportLink proposal sections 1-7 (pp.1-4), unapproved; Project Development Workflow is process advice, not instructor approval.
- The 36 technical IDs are exactly F1-F6, B1-B9, D1-D4, Q1-Q5, DP1-DP6, T1-T6. No ID was added, removed or renamed.
- The proposal describes TF-IDF/cosine processing in the backend; Checkpoint 05 recommends the private NLP container proposed by `AGENTS.md` under the own-container reading of T3, while retaining in-process as the proposal alternative. Instructor confirmation is pending; see architecture ADR-01.
- The official guideline permits bcrypt or Argon2, and JWT or secure session cookies. The project selects Argon2/JWT as a proposed stack choice; those specific choices are not independently mandated by the source.
- The proposal says administrators manage reports and locations; the current design proposes denying administrators creation of student-submitted reports. This narrower authorization rule remains a human decision.
- HTTP 400 for invalid input and HTTP 422 for business-rule validation follow official REST section 6.2 p.11. The API implementation has not been verified.
- API-18 is the public Swagger documentation route in the API inventory. `/api/openapi.json` and `/api/redoc` are framework documentation delivery routes, not additional functional API operations in the 18-operation count.
- The proposal's 60-pair method, 20/40 split and F1/latency targets remain unapproved; no dataset or evaluation result exists.
- The 116 planned test rows remain a larger system inventory. Selected Task 004.1/004.2 foundation behaviors have executable evidence; database case status is recorded individually in section 5. OpenAPI draft validation and 360px static prototype inspection are document/prototype verification only.
