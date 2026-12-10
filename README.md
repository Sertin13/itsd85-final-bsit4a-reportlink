# ReportLink

**Intelligent Campus Facility Reporting System with Automated Duplicate Detection** is an academic project for ITSD 85: Special Topics in Software Development. The project owner reports instructor proposal approval and authorized foundation development; written decision evidence is not present for independent verification. Tasks 001–003 remain internal review milestones in progress and do not block owner-authorized, isolated foundation work.

## Objectives

- Provide a clear reporting and status-tracking workflow for campus facility issues.
- Give administrators tools to manage reports and locations.
- Offer advisory NLP duplicate suggestions to reduce repeated reports while leaving the decision to the student.

## Target users and planned features

- **Students:** secure sign-in, create and manage own reports, view report status/history, review ranked possible duplicate suggestions, and decide whether to continue submission.
- **Administrators:** review/report queue, manage existing reports and locations, inspect change history and duplicate-detection logs. The proposed design denies administrators creation of student-submitted facility reports; this policy remains unapproved. Task 006 currently applies that denial provisionally, pending a recorded decision.

Task 005 implements backend authentication endpoints for login and current-user identity, plus reusable student/admin authorization dependencies. Tasks 006–008 implement report/location operations and report status/history. Checkpoint 14 implements the backend duplicate-check route, private NLP service, admin-only detection-log read endpoint, and atomic report/log association for synthetic tests. Task 011 implements student frontend flows; Task 012 adds administrator report, status/history, location management and detection-log screens using existing APIs. NLP remains disabled outside `APP_ENV=test`; privacy/data-flow and retention approvals are still pending. Report deletion remains unimplemented. The administrator report-creation denial is a provisional proposal, not an approved rule.

## Proposed technology

React, Vite, Tailwind CSS; Python FastAPI; PostgreSQL, SQLAlchemy, Alembic; scikit-learn TF-IDF/cosine similarity; JWT/Argon2; Pytest, Playwright; OpenAPI; Docker Compose and Nginx. CI runner and public HTTPS host remain to be confirmed. See [architecture](docs/architecture/SYSTEM_ARCHITECTURE.md).

## Architecture overview

Planned production architecture: browser -> Nginx -> React frontend or FastAPI backend; backend -> PostgreSQL and a private NLP container. The project owner reports instructor approval of the separate container; written evidence was not independently verified. The local test Compose stack keeps NLP on an internal-only network with no published port or database access. Duplicate suggestions are advisory and never automatically reject or merge reports.

## Repository contents and planned structure

Currently present: the FastAPI backend, SQLAlchemy database models, Alembic migrations, student and administrator frontend screens under frontend/, isolated PostgreSQL test configuration, local Docker Compose packaging, Nginx proxy configuration, a pull-request/main CI workflow and production deployment preparation documents. The Compose stack is for loopback-only synthetic development and test use; it is not a public deployment. The Task 016 workflow has not yet been confirmed by a GitHub Actions run and does not deploy.

The following remain planned: report deletion, public/production deployment, and evaluation materials. CI workflow execution, branch protection and repository security settings require GitHub verification/owner configuration. Local Compose packaging is documented for synthetic testing only. `docs/references/` contains private source material locally and is excluded from Git.

## Development status

**The backend is partially implemented; the system remains incomplete and is not deployed.** Task 004 supplies settings, database models, migrations, seed and readiness. Task 005 adds authentication; Tasks 006–008 add report, location, status and history operations. Checkpoint 14 adds synthetic-test-only private NLP integration, advisory duplicate suggestions, detection-log listing, failure fallback and report/log transaction association. Tasks 011–012 implement student and administrator frontend flows using existing APIs. Checkpoint 19 adds local Docker Compose packaging and Nginx proxy verification. A separate local-only demo seeder provisions synthetic accounts, locations, categorized reports, and valid histories; details and safety controls are in [Demo seed data](docs/deployment/DEMO_SEED_DATA.md). NLP processing is disabled by default and restricted to `APP_ENV=test`, a private service and a verified disposable test database; no real student data has been used. Written privacy/data-flow, detection-log retention, evaluation, formal task acceptance, and independent written evidence for the owner-reported instructor topology approval remain outstanding. Report deletion, public deployment and evaluation remain unimplemented. The requirements crosswalk indexes 36 technical requirement IDs, 18 API operations, 10 proposed screens and 116 planned test cases; see its case-level executed, partial, planned and deferred statuses rather than treating the inventory as passed tests. See the [Checkpoint 19 packaging report](docs/reports/CHECKPOINT_19_DOCKER_PACKAGING_REPORT.md), [local Compose instructions](docs/deployment/LOCAL_DOCKER_COMPOSE.md), [Task 014 progress](docs/progress/TASK_014_PROGRESS.md), [Task 015 progress](docs/progress/TASK_015_PROGRESS.md), the [Checkpoint 18 audit report](docs/reports/CHECKPOINT_18_TASK_014_TESTING_AND_SECURITY_AUDIT_REPORT.md), [Checkpoint 17 full-stack integration report](docs/reports/CHECKPOINT_17_TASK_013_FULL_STACK_INTEGRATION_REPORT.md), [Task 013 progress](docs/progress/TASK_013_PROGRESS.md), the [Checkpoint 14 report](docs/reports/CHECKPOINT_14_NLP_INTEGRATION_AND_FALLBACK_REPORT.md), [Checkpoint 15 student frontend report](docs/reports/CHECKPOINT_15_TASK_011_STUDENT_FRONTEND_REPORT.md), [Checkpoint 16 administrator frontend report](docs/reports/CHECKPOINT_16_TASK_012_ADMIN_FRONTEND_REPORT.md), [Task 011 progress](docs/progress/TASK_011_PROGRESS.md), [Task 012 progress](docs/progress/TASK_012_PROGRESS.md), [Task 009 progress](docs/progress/TASK_009_PROGRESS.md), [Task 010 progress](docs/progress/TASK_010_PROGRESS.md), [architecture decision register](docs/architecture/ARCHITECTURE_DECISION_REGISTER.md), [requirements traceability matrix](docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md), and [technical test specifications](docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md). Private academic references remain excluded from Git.

Task 008 now implements administrator-only report status transitions and owner/admin status-history reads. Status and history writes are atomic and concurrent transitions are revalidated under a report row lock. The documented transition policy remains subject to formal review; implementation does not establish approval or formal acceptance.

Owner-directed concern grouping revision: new reports require a concern category; historical reports are migrated to a legacy `uncategorized` value. The administrator queue groups by location ID and category, with bounded report pages and filters; students retain their own-report list with category display/filter. This supplemental feature was not an explicit requirement in the current approved proposal and remains subject to formal review and acceptance. See the [revision report](docs/reports/CONCERN_GROUPING_REVISION_REPORT.md) and [revision progress](docs/progress/CONCERN_GROUPING_REVISION_PROGRESS.md).

## Local setup

The ignored Python 3.11 virtual environment contains the declared backend development dependencies. Docker Compose runs isolated PostgreSQL development and disposable test services. Local credentials are stored only in ignored backend/.env; backend/.env.example contains placeholders only. Authentication requires a unique random AUTH_JWT_SECRET of at least 32 bytes supplied through the environment or ignored local .env; there is no development fallback, and the tracked example value must never be used as a real signing key. For frontend development, run npm ci and npm run dev from frontend/; Vite proxies /api to http://127.0.0.1:8000. VITE_API_BASE_URL is optional public build-time configuration: remote APIs and production builds require HTTPS, while development HTTP is limited to loopback. It must never contain credentials or secrets.

## Testing plan

Checkpoint 15 records the earlier 132 passing backend tests, 15 passing frontend unit/component tests, and one Playwright Chromium browser test. Frontend build, lint and dependency audit pass; the browser test checks keyboard navigation and no horizontal overflow at 360px for login, dashboard and report form. A live Vite-proxy smoke flow used synthetic data against the disposable test database. This is evidence for implemented subsets, not execution of the 116-case application inventory or formal acceptance.

Checkpoint 17 re-ran the backend suite (132 passed), frontend suite (19 passed) and six Playwright tests, including one real Vite-to-FastAPI-to-isolated-PostgreSQL browser flow. Frontend lint/build, Ruff, pip check, Alembic drift, Docker Compose configuration and npm audit passed. Credential rotation and local role authentication were verified without disclosing values. These results remain synthetic-only and do not establish academic acceptance, production readiness, privacy/retention approval or full accessibility coverage.

Checkpoint 18 re-ran the backend suite (157 passed), Vitest (19 passed), frontend lint/build, Ruff, pip check, npm audit and Python dependency audit. Five Playwright tests passed; the live full-stack scenario was skipped because this fresh clone did not contain a synthetic-account fixture, so the previously verified Checkpoint 17 live-flow evidence is referenced rather than recreated. The test database guard now verifies an explicit disposable database marker, runtime role and URL identity before database tests and again before destructive fixture cleanup. The 116-case inventory remains partly executed, partial, planned or deferred; see the [Checkpoint 18 report](docs/reports/CHECKPOINT_18_TASK_014_TESTING_AND_SECURITY_AUDIT_REPORT.md).

Checkpoint 14 adds synthetic tests for NLP request validation, private service ranking, candidate privacy, threshold boundaries, admin-only log reads, persistence, fallback, atomic association and rollback. Exact current suite counts and tool results are recorded in the [Checkpoint 14 report](docs/reports/CHECKPOINT_14_NLP_INTEGRATION_AND_FALLBACK_REPORT.md). These checks do not constitute real-data evaluation or formal academic acceptance.

## Deployment plan

The local Docker Compose stack is synthetic-test-only. A production Nginx HTTPS template, secret provisioning guidance, backup/restore procedure and operations checklist are documented in [Production deployment preparation](docs/deployment/PRODUCTION_DEPLOYMENT_PREPARATION.md). No host, DNS, TLS certificate, production secret manager, trusted-proxy topology, CI runner or deployment automation is configured. The CI workflow validates changes but never deploys. Production NLP remains disabled pending written approvals. No deployment is active.

## Documentation

- [Scope](docs/planning/PROJECT_SCOPE.md)
- [Development roadmap](docs/planning/DEVELOPMENT_ROADMAP.md)
- [Local synthetic demo seed data](docs/deployment/DEMO_SEED_DATA.md)
- [Demo seeder implementation report](docs/reports/DEMO_SEEDER_IMPLEMENTATION_REPORT.md)
- [Requirements traceability](docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md)
- [Detailed requirements crosswalk](docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md)
- [Requirements decision register](docs/planning/REQUIREMENTS_DECISION_REGISTER.md)
- [Task 001-003 acceptance checklist](docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md)
- [Checkpoint 04 requirements report](docs/reports/CHECKPOINT_04_REQUIREMENTS_FINALIZATION_REPORT.md)
- [Technical test specifications](docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md)
- [Technical design readiness report](docs/reports/TECHNICAL_DESIGN_READINESS_REPORT.md)
- [System architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Architecture decision register](docs/architecture/ARCHITECTURE_DECISION_REGISTER.md)
- [Technical design verification matrix](docs/architecture/TECHNICAL_DESIGN_VERIFICATION_MATRIX.md)
- [Checkpoint 05 technical design report](docs/reports/CHECKPOINT_05_TECHNICAL_DESIGN_REPORT.md)
- [Development environment readiness](docs/planning/DEVELOPMENT_ENVIRONMENT_READINESS.md)
- [Pre-implementation gate checklist](docs/planning/PRE_IMPLEMENTATION_GATE_CHECKLIST.md)
- [Checkpoint 06 foundation verification report](docs/reports/CHECKPOINT_06_FOUNDATION_VERIFICATION_REPORT.md)
- [Pre-implementation approval package](docs/reports/PRE_IMPLEMENTATION_APPROVAL_PACKAGE.md)
- [Task 003 progress](docs/progress/TASK_003_PROGRESS.md)
- [Task 003 report](docs/reports/TASK_003_REPORT.md)
- [Checkpoint 08 Task 004.2 database implementation report](docs/reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md)
- [Checkpoint 09 Task 005 authentication implementation report](docs/reports/CHECKPOINT_09_TASK_005_AUTHENTICATION_IMPLEMENTATION_REPORT.md)
- [Checkpoint 10 Task 006 implementation report](docs/reports/CHECKPOINT_10_TASK_006_REPORT_CRUD_IMPLEMENTATION_REPORT.md)
- [Checkpoint 10.1 report CRUD security review](docs/reports/CHECKPOINT_10_1_REPORT_CRUD_SECURITY_REVIEW.md)
- [Task 007 progress](docs/progress/TASK_007_PROGRESS.md)
- [Checkpoint 11 Task 007 location CRUD report](docs/reports/CHECKPOINT_11_TASK_007_LOCATION_CRUD_IMPLEMENTATION_REPORT.md)
- [Checkpoint 11.1 location CRUD security review](docs/reports/CHECKPOINT_11_1_LOCATION_CRUD_SECURITY_REVIEW.md)
- [Task 008 progress](docs/progress/TASK_008_PROGRESS.md)
- [Checkpoint 12 Task 008 report](docs/reports/CHECKPOINT_12_TASK_008_IMPLEMENTATION_REPORT.md)
- [Task 009 progress](docs/progress/TASK_009_PROGRESS.md)
- [Task 010 progress](docs/progress/TASK_010_PROGRESS.md)
- [Checkpoint 14 NLP integration and fallback report](docs/reports/CHECKPOINT_14_NLP_INTEGRATION_AND_FALLBACK_REPORT.md)
- [Task 001 progress](docs/progress/TASK_001_PROGRESS.md)
- [Task 002 progress](docs/progress/TASK_002_PROGRESS.md)
- [Task 006 progress](docs/progress/TASK_006_PROGRESS.md)

- Task 011 student frontend progress: docs/progress/TASK_011_PROGRESS.md
- Checkpoint 15 student frontend report: docs/reports/CHECKPOINT_15_TASK_011_STUDENT_FRONTEND_REPORT.md
- Task 012 administrator frontend progress: docs/progress/TASK_012_PROGRESS.md
- Checkpoint 16 administrator frontend report: docs/reports/CHECKPOINT_16_TASK_012_ADMIN_FRONTEND_REPORT.md
- Task 013 integration progress: docs/progress/TASK_013_PROGRESS.md
- Checkpoint 17 full-stack integration report: docs/reports/CHECKPOINT_17_TASK_013_FULL_STACK_INTEGRATION_REPORT.md

## Team

- Member 1: **Pending confirmation**
- Member 2: **Pending confirmation**

## License and credits

License: pending team/instructor decision. Project-specific ideas and materials: ReportLink team and course materials. NLP uses scikit-learn, distributed under the BSD-3-Clause license; third-party credits for other dependencies will be completed in final project acknowledgments.

## Final README checklist
Before release, align headings with guideline section 10.3, including live URL, API docs, team/section/instructor, architecture image, run locally, test, deployment, sample demo accounts and links to D1-D4. Do not invent credentials or URLs.
