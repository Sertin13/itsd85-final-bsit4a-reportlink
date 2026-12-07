# ReportLink

**Intelligent Campus Facility Reporting System with Automated Duplicate Detection** is an academic project for ITSD 85: Special Topics in Software Development. The project owner reports instructor proposal approval and authorized foundation development; written decision evidence is not present for independent verification. Tasks 001–003 remain internal review milestones in progress and do not block owner-authorized, isolated foundation work.

## Objectives

- Provide a clear reporting and status-tracking workflow for campus facility issues.
- Give administrators tools to manage reports and locations.
- Offer advisory NLP duplicate suggestions to reduce repeated reports while leaving the decision to the student.

## Target users and planned features

- **Students:** secure sign-in, create and manage own reports, view report status/history, receive ranked possible duplicate suggestions and choose an existing report or continue submission.
- **Administrators:** review/report queue, manage existing reports and locations, inspect change history and duplicate-detection logs. The proposed design denies administrators creation of student-submitted facility reports; this policy remains unapproved. Task 006 currently applies that denial provisionally, pending a recorded decision.

Task 005 implements backend authentication endpoints for login and current-user identity, plus reusable student/admin authorization dependencies. Task 006 implements report collection listing/creation and item reading/updating with synthetic PostgreSQL API tests. Report deletion is deferred pending retention and deletion-policy decisions; non-null detection-log association and NLP remain unimplemented. The administrator report-creation denial is a provisional proposal, not an approved rule. Frontend features remain unimplemented.

## Proposed technology

React, Vite, Tailwind CSS; Python FastAPI; PostgreSQL, SQLAlchemy, Alembic; scikit-learn TF-IDF/cosine similarity; JWT/Argon2; Pytest, Playwright; OpenAPI; Docker Compose and Nginx. CI runner and public HTTPS host remain to be confirmed. See [architecture](docs/architecture/SYSTEM_ARCHITECTURE.md).

## Architecture overview

Planned architecture: browser -> Nginx -> React frontend or FastAPI backend; backend -> PostgreSQL. The recommended NLP topology is one private scikit-learn container called only by the backend under T3; it is a proposal adjustment pending instructor confirmation. The proposal-described in-process option remains documented. Duplicate suggestions are advisory and never automatically reject or merge reports.

## Repository contents and planned structure

Currently present: the FastAPI foundation, SQLAlchemy database models, initial Alembic migration, synthetic location seed, isolated Docker PostgreSQL configuration, planning/architecture/API/progress/report documents, and static diagrams/prototypes. The local `frontend/` and `deploy/` directories are empty. `.github/workflows/` is also empty; no CI workflow has been implemented. Git does not track empty directories, so they will not appear in a commit unless files (often `.gitkeep`) are added deliberately.

The following are planned areas, not current files: frontend application, deployment configuration, evaluation materials, and GitHub Actions workflows. `docs/references/` contains private source material locally and is excluded from Git.

## Development status

**Backend foundations, authentication, and the Task 006 report and Task 007 location API subsets are implemented; the system remains incomplete.** `backend/app/main.py` contains FastAPI configuration, sanitized JSON error handling, database readiness, authentication, report, and location routes. Task 004.1/004.2 provide settings, database models, migrations, seed, and readiness foundation. Task 005 adds Argon2id password verification, HS256 access tokens, database-derived identity/role authorization, a provisional atomic process-local login limiter, and synthetic PostgreSQL tests; formal Task 005 acceptance remains pending. Task 006 implements report list, create, read, and update; report deletion and non-null detection-log association remain deferred, and the proposed administrator report-create denial remains unapproved. Task 007 implements location list, create, read, update, and delete with role controls and restrictive report-reference protection. Checkpoint 11's full suite has 85 passing tests, including 17 location API integration tests; formal Task 006 and 007 acceptance remains pending. The database development and disposable test services run in Docker on loopback; no frontend application or deployed service exists. The matrix indexes 36 technical requirement IDs; the detailed crosswalk links 36 requirements, 18 proposed API operations, 10 proposed screens, and 116 planned test cases. The 116 remain the broader planning inventory. The project owner reports instructor proposal approval; written evidence is not present for independent verification. Tasks 001–003 and Task 004 human acceptance remain pending. See [Task 004.2 implementation report](docs/reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md), [Checkpoint 08.1 review](docs/reports/CHECKPOINT_08_1_DATABASE_FOUNDATION_REVIEW.md), [Checkpoint 09 report](docs/reports/CHECKPOINT_09_TASK_005_AUTHENTICATION_IMPLEMENTATION_REPORT.md), [Checkpoint 09.1 security review](docs/reports/CHECKPOINT_09_1_AUTHENTICATION_SECURITY_REVIEW.md), [Checkpoint 10 Task 006 report](docs/reports/CHECKPOINT_10_TASK_006_REPORT_CRUD_IMPLEMENTATION_REPORT.md), [Checkpoint 10.1 report CRUD security review](docs/reports/CHECKPOINT_10_1_REPORT_CRUD_SECURITY_REVIEW.md), [Checkpoint 11 location implementation report](docs/reports/CHECKPOINT_11_TASK_007_LOCATION_CRUD_IMPLEMENTATION_REPORT.md), [technical test specifications](docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md), [Task 004 progress](docs/progress/TASK_004_PROGRESS.md), and [traceability matrix](docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md). Private academic references remain excluded from Git.

Task 008 now implements administrator-only report status transitions and owner/admin status-history reads. Status and history writes are atomic and concurrent transitions are revalidated under a report row lock. The documented transition policy remains subject to formal review; implementation does not establish approval or formal acceptance.

## Local setup

The ignored Python 3.11 `.venv` contains the declared backend development dependencies. Docker Compose runs isolated PostgreSQL development and disposable test services. Local credentials are stored only in ignored `backend/.env`; `backend/.env.example` contains placeholders only. Authentication requires a unique random `AUTH_JWT_SECRET` of at least 32 bytes supplied through the environment or ignored local `.env`; there is no development fallback, and the tracked example value must never be used as a real signing key. See the Checkpoint 08 report for startup, migration, test and shutdown commands.

## Testing plan

The Checkpoint 11 run records 85 passing backend tests, including 12 PostgreSQL report API tests and 17 PostgreSQL location API tests; Ruff lint/format and `pip check` pass. This is evidence for implemented backend subsets, not execution of the 116-case application inventory. Report list/create/read/update and location list/create/read/update/delete are implemented; report deletion, other business APIs, frontend, and NLP are not claimed.

Checkpoint 12 adds 17 Task 008 PostgreSQL status/history tests. The current full backend suite passes **102 tests**; Ruff, pip and Alembic verification also pass. Status transitions and history reads are implemented; report deletion, NLP, and frontend functionality remain unimplemented. See the [Checkpoint 12 report](docs/reports/CHECKPOINT_12_TASK_008_IMPLEMENTATION_REPORT.md).

## Deployment plan

Planned Docker Compose and Nginx. CI runner model, HTTPS host, deployment ownership, and production configuration are pending instructor/team decisions. No deployment is active.

## Documentation

- [Scope](docs/planning/PROJECT_SCOPE.md)
- [Development roadmap](docs/planning/DEVELOPMENT_ROADMAP.md)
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
- [Task 001 progress](docs/progress/TASK_001_PROGRESS.md)
- [Task 002 progress](docs/progress/TASK_002_PROGRESS.md)
- [Task 006 progress](docs/progress/TASK_006_PROGRESS.md)

## Team

- Member 1: **Pending confirmation**
- Member 2: **Pending confirmation**

## License and credits

License: pending team/instructor decision. Project-specific ideas and materials: ReportLink team and course materials. Third-party credits and licenses will be documented when dependencies are selected.

## Final README checklist
Before release, align headings with guideline section 10.3, including live URL, API docs, team/section/instructor, architecture image, run locally, test, deployment, sample demo accounts and links to D1-D4. Do not invent credentials or URLs.
