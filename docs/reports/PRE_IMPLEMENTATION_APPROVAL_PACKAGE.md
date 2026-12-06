# ReportLink Pre-Implementation Approval Package

**Purpose:** Consolidated review package for instructor, team and relevant institutional approval before implementation.
**Status:** Prepared for review only. The project owner reports that the instructor approved the proposal and authorized development; no written decision, approved revision, date, or conditions were supplied for independent verification. No other proposal requirement, privacy plan, or design is represented as approved.
**Project state:** Planning documents plus a minimal FastAPI health scaffold and the Task 004.1 configuration/error-handling foundation; no business API, frontend, persistence, authentication, or NLP integration.

## 1. Project and scope summary

ReportLink is a proposed campus facility reporting system for student-submitted facility concerns, administrator review/status management, and advisory duplicate suggestions. Planned roles are Student and Administrator. The current MVP design includes sign-in, report CRUD under role/ownership constraints, report history/status workflow, campus locations, duplicate checking and restricted detection-log review.

The system must remain small and manageable for a two-developer team. Duplicate suggestions are advisory: a student decides whether to continue; the system must not automatically reject, resolve, or merge a report.

Out of scope: GPS/maps, image uploads, chat/messaging, push notifications, native apps, computer vision, chatbots/LLMs, paid AI services and automatic duplicate merging. These scope boundaries are also recorded in `AGENTS.md` and the project scope document.

## 2. Requirement baseline

The technical traceability inventory contains 36 official technical identifiers:

- F1-F6: six functional requirements.
- B1-B9: nine backend/API requirements.
- D1-D4: four database requirements.
- Q1-Q5: five quality/security requirements.
- DP1-DP6: six deployment requirements.
- T1-T6: six technology-integration requirements.

The crosswalk links 18 API operations, 10 proposed UI screens and 116 planned test cases to this inventory. The identifiers and mappings have been checked as documentation, not as evidence of implementation compliance. Official instructor requirements take priority over an unapproved proposal and technical recommendations. Full detail is maintained in `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md` and `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`.

## 3. Proposed architecture

The proposed application uses a React/Vite/Tailwind client, FastAPI backend, PostgreSQL, SQLAlchemy/Alembic, OpenAPI, Pytest and Playwright. The architecture prefers a modular monolith.

The proposal describes TF-IDF/cosine processing inside the backend process. `AGENTS.md` recommends one private NLP service container called by the backend to address T3. The Checkpoint 05 technical recommendation is therefore a single private NLP container, with the simpler in-process approach retained as the proposal alternative. This is a proposal adjustment and remains pending written instructor confirmation. Under the private-service option, the browser reaches only the team API; NLP is private, has no direct database access, and returns advisory suggestions. The backend must provide a clear fallback if NLP is unavailable.

The proposed deployment also includes a frontend service, backend, database, private NLP service and Nginx proxy. Only an approved HTTPS entry point should be public. No Compose configuration, deployed host, runner, CI workflow or live infrastructure exists. See `docs/architecture/SYSTEM_ARCHITECTURE.md` and ADR-01 in `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`.

## 4. Proposed data model and lifecycle

The logical ERD has five entities:

1. `Users`: identity, name, normalized unique email, password hash, role and UTC timestamps.
2. `Locations`: building and room, unique as a pair, and UTC timestamps.
3. `Reports`: owner and location foreign keys, title, description, status and UTC timestamps.
4. `ReportHistory`: report and actor foreign keys, nullable prior status, resulting status and timestamp.
5. `DetectionLogs`: user, optional report, opaque input reference, minimized result metadata, model version, threshold, outcome, optional latency and timestamp.

The proposed statuses are `pending`, `in_progress` and `resolved`. Admin-only transitions are pending to in_progress; in_progress to pending or resolved; and resolved to in_progress. Pending to resolved and resolved to pending are invalid. Report creation and initial history, and status updates and history, must be atomic. No database tables, ORM models or migrations exist.

Proposed constraints include primary/foreign keys, required fields, role/status checks, numeric bounds, unique normalized email, unique building/room, and explicit delete actions. User and location references restrict deletion; report history cascades with report deletion; detection logs retain an optional report reference using `SET NULL`. Detailed fields and constraints are in `docs/architecture/DATABASE_DESIGN.md` and `docs/diagrams/DATABASE_ERD.mmd`.

## 5. API, permissions and authentication design

The API draft has 18 operations. It uses JSON, UTC timestamps, Bearer JWT, pagination/filtering where specified, a shared error envelope, and server-side role and ownership checks. Proposed errors distinguish HTTP 400 for malformed/invalid input from HTTP 422 for invalid status-transition business rules; 401 is unauthenticated, 403 is forbidden, 404 may hide inaccessible resources, and 409 is a resource conflict. FastAPI's default request validation is 422; future code needs a sanitized handler to implement the draft 400 behavior. This is design only.

Argon2id and JWT are selected as proposed technologies; they are not the only officially permitted choices. The requirements files do not yet declare JWT or Argon2 packages. Token logout/revocation is unresolved: no logout operation exists, and discarding a stateless token in the client does not immediately revoke it.

The proposal assigns report submission to students and report management to administrators, but does not explicitly decide whether admins can create facility reports. The current student-only create rule and 403 test are proposed and require a decision. Students may edit/delete only their own pending reports; admins have proposed broader report-management rights; backend checks are required.

Canonical design documents: `docs/api/API_CONTRACT.md`, `docs/api/openapi.yaml`, `docs/architecture/ROLE_PERMISSION_MATRIX.md`, and `docs/architecture/REPORT_STATUS_RULES.md`.

## 6. Security, privacy and data handling

Before implementation, approve the account-provisioning and access model, data minimization, consent/participation rules for any real evaluation data, privacy/incident handling, retention, deletion and backup expiry. Use synthetic test data until required approvals exist. Keep secrets server-side; do not commit credentials, private academic references, personal/production data, or secrets in browser code or logs. Restrict detection-log access, avoid raw report text in logs, use opaque references rather than guessable unsalted digests, and sanitize duplicate suggestions.

The existing proposed detection-log schedule retains minimum linkable metadata through evaluation/final grading, deletes or irreversibly anonymizes it within 30 days after final grades, and expires backups within 30 days after primary deletion. This is not approved institutional policy and no deletion mechanism exists. Institutional approval must identify purpose, scope, consent, start/end clock, deletion/anonymization, backup lifecycle, exceptions and owner. See ADR-06 and `docs/architecture/DATABASE_DESIGN.md`.

## 7. Planned verification

There are 116 uniquely identified planned tests: API 18, authorization 21, CI 4, database 10, deployment 6, logging 4, NLP 7, security 8, status lifecycle 20, and UI 18. The cases cover success/failure responses, ownership and role restrictions, status/history transactions, constraints/migrations/backups, NLP ranking/fallback/privacy, logging, responsive/accessibility flows, CI and deployment. AUTH-05 includes expired-token API rejection and client session clearing/redirect behavior.

The 116 planned application test specifications do not establish feature compliance. Task 004.1 now has 14 focused foundation tests; all passed on 2026-12-06, including the Checkpoint 07.3 regression test. This does not implement the planned 18 business API operations or execute the planned application test inventory. Prior OpenAPI and static-wireframe checks are document/prototype checks only.

## 8. Approval decisions to record

| Decision | Current state | Required written record |
|---|---|---|
| Proposal approval or required revisions; users/problem, team, pilot and feasibility | Owner reports instructor approval; no written decision/revision, date or conditions supplied for independent verification | Instructor decision, approved proposal/revision, date and conditions |
| Task 001 requirements acceptance | Crosswalk prepared; academic acceptance pending | Instructor review and recorded disposition of requirement gaps/interpretations |
| Task 002 design acceptance | Technical package prepared; acceptance pending | Accepted architecture/topology, ERD/schema, permissions, status rules, API/OpenAPI, error behavior and privacy boundary |
| NLP deployment topology (ADR-01 / DEC-06) | Private service recommended by project instructions; proposal says in-process; unapproved change | Written T3 interpretation and approved topology/proposal revision |
| Administrator report creation (ADR-02 / DEC-07) | Student-only creation is a proposed rule | Explicit allow/deny decision and ownership/audit semantics |
| HTTP 400/422 behavior (ADR-03 / DEC-09) | Foundation 400/422 error handlers implemented and tested; business endpoint tests pending | Later endpoint tests and human design review |
| Authentication/token lifecycle (ADR-04/05) | Argon2id/JWT proposed; logout/revocation unresolved | Accepted hash/token approach, token expiry and logout/revocation behavior |
| Detection-log retention and privacy (ADR-06/08 / DEC-04/08/11) | Proposed 30-day windows unapproved; no mechanism | Instructor/institution approval of data, consent, purpose, retention, deletion, backup expiry and evaluation protocol |
| Database integrity decisions (ADR-07) | Proposed logical model only | Accepted nullability, checks, unique/FK actions and schema design |
| Hosting, HTTPS, CI/CD and resources (ADR-09) | Host/runner/owner/resources undecided | Approved owner, cost/free-tier, HTTPS, runner, secret custody, rollback and resource plan |
| Task 003 foundation acceptance | Setup and foundation verification evidence available; internal milestone review pending | Reviewer acceptance and reconciliation of remaining documentation evidence |

No approval is implied by preparing this package. Record the decision-maker, date, exact approved scope, conditions and resulting document changes below or in the acceptance checklist; do not leave an unresolved checkbox treated as accepted.

### Review record (to be completed by authorized reviewers)

- Instructor proposal decision/date: **Owner reports approved; written decision/date not supplied; independent verification pending**
- Task 001 acceptance/date: **Pending**
- Task 002 acceptance/date: **Pending**
- Privacy/institutional decision/date, if applicable: **Pending**
- Task 003 acceptance/date: **Pending**
- Conditions/revisions: **Pending**

## 9. Implementation authorization boundary

Task 004.1 foundation work is owner-authorized and in progress while internal Task 001-003 review milestones remain pending. Do not treat this package or the owner's report as documentary instructor approval. Keep unresolved decisions as gates for the dependent feature or activity: NLP topology before NLP integration, authorship and status policies before report endpoints, token lifecycle before authentication, and privacy/retention/evaluation approvals before real identifiable data or participant evaluation. Keep Task 004.2 not started until separately authorized. Do not treat this package as approval.

## 10. Reference index

- Requirements and crosswalk: `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`.
- Approval/decisions: `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md`, `docs/planning/REQUIREMENTS_DECISION_REGISTER.md`, `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`.
- Architecture/schema/security/API: `docs/architecture/`, `docs/api/`, `docs/diagrams/DATABASE_ERD.mmd`.
- Planned tests: `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`.
- Environment and blocked resume: `docs/planning/DEVELOPMENT_ENVIRONMENT_READINESS.md`, `docs/progress/TASK_004_PROGRESS.md`.
- Latest technical design and foundation evidence: `docs/reports/CHECKPOINT_05_TECHNICAL_DESIGN_REPORT.md`, `docs/reports/CHECKPOINT_06_FOUNDATION_VERIFICATION_REPORT.md`.

Private source files remain in ignored `docs/references/`; this public-facing package summarizes the project design and does not reproduce private reference documents.
