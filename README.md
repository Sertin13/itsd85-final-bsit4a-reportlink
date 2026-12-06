# ReportLink

**Intelligent Campus Facility Reporting System with Automated Duplicate Detection** is an academic project for ITSD 85: Special Topics in Software Development. The project owner reports instructor proposal approval and authorized foundation development; written decision evidence is not present for independent verification. Tasks 001–003 remain internal review milestones in progress and do not block owner-authorized, isolated foundation work.

## Objectives

- Provide a clear reporting and status-tracking workflow for campus facility issues.
- Give administrators tools to manage reports and locations.
- Offer advisory NLP duplicate suggestions to reduce repeated reports while leaving the decision to the student.

## Target users and planned features

- **Students:** secure sign-in, create and manage own reports, view report status/history, receive ranked possible duplicate suggestions and choose an existing report or continue submission.
- **Administrators:** review/report queue, manage existing reports and locations, inspect change history and duplicate-detection logs. The proposed design denies administrators creation of student-submitted facility reports; this policy remains unapproved and must be resolved before implementing report authorization.

Task 005 now implements backend authentication endpoints for login and current-user identity, plus reusable student/admin authorization dependencies. Report workflows, NLP, and frontend features remain unimplemented; no report-management endpoint is operational.

## Proposed technology

React, Vite, Tailwind CSS; Python FastAPI; PostgreSQL, SQLAlchemy, Alembic; scikit-learn TF-IDF/cosine similarity; JWT/Argon2; Pytest, Playwright; OpenAPI; Docker Compose and Nginx. CI runner and public HTTPS host remain to be confirmed. See [architecture](docs/architecture/SYSTEM_ARCHITECTURE.md).

## Architecture overview

Planned architecture: browser -> Nginx -> React frontend or FastAPI backend; backend -> PostgreSQL. The recommended NLP topology is one private scikit-learn container called only by the backend under T3; it is a proposal adjustment pending instructor confirmation. The proposal-described in-process option remains documented. Duplicate suggestions are advisory and never automatically reject or merge reports.

## Repository contents and planned structure

Currently present: the FastAPI foundation, SQLAlchemy database models, initial Alembic migration, synthetic location seed, isolated Docker PostgreSQL configuration, planning/architecture/API/progress/report documents, and static diagrams/prototypes. The local `frontend/` and `deploy/` directories are empty. `.github/workflows/` is also empty; no CI workflow has been implemented. Git does not track empty directories, so they will not appear in a commit unless files (often `.gitkeep`) are added deliberately.

The following are planned areas, not current files: frontend application, deployment configuration, evaluation materials, and GitHub Actions workflows. `docs/references/` contains private source material locally and is excluded from Git.

## Development status

**Backend foundations and authentication implemented; business APIs remain incomplete.** `backend/app/main.py` contains FastAPI configuration, sanitized JSON error handling, database readiness, and the two Task 005 auth routes. Task 004.1/004.2 provide the settings, database models, migrations, seed, and readiness foundation. Task 005 adds explicit-parameter Argon2id password verification, HS256 access tokens, database-derived identity/role authorization, a provisional atomic process-local login limiter, and synthetic PostgreSQL tests. Its implementation and security review are recorded in the [Checkpoint 09 report](docs/reports/CHECKPOINT_09_TASK_005_AUTHENTICATION_IMPLEMENTATION_REPORT.md) and [Checkpoint 09.1 security review](docs/reports/CHECKPOINT_09_1_AUTHENTICATION_SECURITY_REVIEW.md); the latest full backend suite has 55 passing tests and formal Task 005 acceptance remains pending. The database development and disposable test services run in Docker on loopback; no frontend application or deployed service exists. The matrix indexes 36 technical requirement IDs; the detailed crosswalk links 36 requirements, 18 API operations, 10 proposed screens, and 116 planned test cases. The 116 planned cases remain a broader planning inventory; selected foundation and auth behaviors have executable tests. The project owner reports instructor proposal approval; written decision evidence is not present for independent verification. Tasks 001–003 and Task 004 human acceptance remain pending. See [Task 004.2 implementation report](docs/reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md), [Checkpoint 08.1 review](docs/reports/CHECKPOINT_08_1_DATABASE_FOUNDATION_REVIEW.md), [technical test specifications](docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md), [Task 004 progress](docs/progress/TASK_004_PROGRESS.md), and [traceability matrix](docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md). Private academic references remain excluded from Git.

## Local setup

The ignored Python 3.11 `.venv` contains the declared backend development dependencies. Docker Compose runs isolated PostgreSQL development and disposable test services. Local credentials are stored only in ignored `backend/.env`; `backend/.env.example` contains placeholders only. Authentication requires a unique random `AUTH_JWT_SECRET` of at least 32 bytes supplied through the environment or ignored local `.env`; there is no development fallback, and the tracked example value must never be used as a real signing key. See the Checkpoint 08 report for startup, migration, test and shutdown commands.

## Testing plan

The combined backend suite results are recorded in the Checkpoint 09 report, separating foundation, database, and authentication evidence. Ruff lint/format and `pip check` are part of that checkpoint verification. The 116 planned API/auth/database/NLP/UI/system cases remain a broader specification inventory and are not all executed. Report management, frontend, and NLP behavior are not claimed.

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
- [Task 001 progress](docs/progress/TASK_001_PROGRESS.md)
- [Task 002 progress](docs/progress/TASK_002_PROGRESS.md)

## Team

- Member 1: **Pending confirmation**
- Member 2: **Pending confirmation**

## License and credits

License: pending team/instructor decision. Project-specific ideas and materials: ReportLink team and course materials. Third-party credits and licenses will be documented when dependencies are selected.

## Final README checklist
Before release, align headings with guideline section 10.3, including live URL, API docs, team/section/instructor, architecture image, run locally, test, deployment, sample demo accounts and links to D1-D4. Do not invent credentials or URLs.
