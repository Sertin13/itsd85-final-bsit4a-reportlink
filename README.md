# ReportLink

**Intelligent Campus Facility Reporting System with Automated Duplicate Detection** is an academic project for ITSD 85 — Special Topics in Software Development. It aims to help students report campus facility issues and help administrators review, track, and manage them. The project owner reports instructor proposal approval and authorizes development; written decision evidence is not present for independent verification. Task 001–003 remain internal review milestones in progress and do not block the isolated Task 004.1 foundation.

## Objectives

- Provide a clear reporting and status-tracking workflow for campus facility issues.
- Give administrators tools to manage reports and locations.
- Offer advisory NLP duplicate suggestions to reduce repeated reports while leaving the decision to the student.

## Target users and planned features

- **Students:** secure sign-in, create and manage own reports, view report status/history, receive ranked possible duplicate suggestions and choose an existing report or continue submission.
- **Administrators:** review/report queue, manage existing reports and locations, inspect change history and duplicate-detection logs. The proposed design denies administrators creation of student-submitted facility reports; this policy remains unapproved and must be resolved before implementing report authorization.

All features are proposed and not implemented.

## Proposed technology

React, Vite, Tailwind CSS; Python FastAPI; PostgreSQL, SQLAlchemy, Alembic; scikit-learn TF-IDF/cosine similarity; JWT/Argon2; Pytest, Playwright; OpenAPI; Docker Compose and Nginx. CI runner and public HTTPS host remain to be confirmed. See [architecture](docs/architecture/SYSTEM_ARCHITECTURE.md).

## Architecture overview

Planned architecture: browser -> Nginx -> React frontend or FastAPI backend; backend -> PostgreSQL. The recommended NLP topology is one private scikit-learn container called only by the backend under T3; it is a proposal adjustment pending instructor confirmation. The proposal-described in-process option remains documented. Duplicate suggestions are advisory and never automatically reject or merge reports.

## Repository contents and planned structure

Currently present: the backend scaffold, planning/architecture/API/progress/report documents, and static diagrams/prototypes. The local `frontend/` and `deploy/` directories are empty. `.github/workflows/` is also empty; no CI workflow has been implemented. Git does not track empty directories, so they will not appear in a commit unless files (often `.gitkeep`) are added deliberately.

The following are planned areas, not current files: frontend application, deployment configuration, evaluation materials, and GitHub Actions workflows. `docs/references/` contains private source material locally and is excluded from Git.

## Development status

**Planning plus a minimal backend foundation; no functional business API.** `backend/app/main.py` contains FastAPI configuration, sanitized JSON error handling, and a health endpoint that intentionally returns HTTP 503 because database configuration is absent. The `/api/v1` operations remain in the contract/OpenAPI draft; no report, authentication, persistence, or NLP routes are implemented. Task 004.1 includes isolated settings, Ruff configuration, and 14 passing foundation tests. Host loopback and a Docker container both returned HTTP 200 for docs/OpenAPI and the expected HTTP 503 health response. There are no database migrations, frontend application, or deployed service. Checkpoint 04 recorded OpenAPI 3.0.3 validation; Checkpoint 05 structurally rechecked the 18 operations against the API contract; the static prototype previously passed its documented 360px check. The matrix indexes 36 technical requirement IDs; the detailed crosswalk links 36 requirements, 18 API operations, 10 proposed screens, and 116 planned test cases. Those 116 planned cases remain unexecuted. The project owner reports instructor proposal approval; written decision evidence is not present for independent verification. Task 001–003 remain internal review milestones in progress, not separate academic prerequisites for this foundation work. See the [technical test specifications](docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md), [technical design readiness report](docs/reports/TECHNICAL_DESIGN_READINESS_REPORT.md), [Task 004.1 report](docs/reports/TASK_004_1_REPORT.md), [Task 004 progress](docs/progress/TASK_004_PROGRESS.md), [Checkpoint 07 gate report](docs/reports/CHECKPOINT_07_TASK_004_1_IMPLEMENTATION_REPORT.md), [Checkpoint 07.1 reconciliation](docs/reports/CHECKPOINT_07_1_APPROVAL_GATE_RECONCILIATION.md), [Checkpoint 07.2 report](docs/reports/CHECKPOINT_07_2_TASK_004_1_IMPLEMENTATION_REPORT.md), [Checkpoint 07.3 review](docs/reports/CHECKPOINT_07_3_BACKEND_FOUNDATION_REVIEW.md), and [traceability matrix](docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md). Private academic references remain excluded from Git.

## Local setup

The ignored Python 3.11 `.venv` contains the Task 004.1 development dependencies. Docker is operational. Exact test, lint, loopback, and Docker results are recorded in the [Checkpoint 07.3 review](docs/reports/CHECKPOINT_07_3_BACKEND_FOUNDATION_REVIEW.md) and [environment readiness record](docs/planning/DEVELOPMENT_ENVIRONMENT_READINESS.md). Keep secrets in ignored local configuration; `backend/.env.example` contains only non-secret defaults. Do not begin Task 004.2.

## Testing plan

The 14 Task 004.1 foundation tests pass; Ruff lint/format, dependency imports, and `pip check` pass. The backend image and loopback runtime were verified. The separate 116 planned API/auth/database/NLP/UI/system tests remain unexecuted, and no business API, frontend, persistence, authentication, or NLP behavior is claimed.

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
- [Task 001 progress](docs/progress/TASK_001_PROGRESS.md)
- [Task 002 progress](docs/progress/TASK_002_PROGRESS.md)

## Team

- Member 1: **Pending confirmation**
- Member 2: **Pending confirmation**

## License and credits

License: pending team/instructor decision. Project-specific ideas and materials: ReportLink team and course materials. Third-party credits and licenses will be documented when dependencies are selected.

## Final README checklist
Before release, align headings with guideline section 10.3, including live URL, API docs, team/section/instructor, architecture image, run locally, test, deployment, sample demo accounts and links to D1-D4. Do not invent credentials or URLs.
