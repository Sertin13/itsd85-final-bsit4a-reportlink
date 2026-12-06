# ReportLink

**Intelligent Campus Facility Reporting System with Automated Duplicate Detection** is a proposed academic project for ITSD 85 — Special Topics in Software Development. It aims to help students report campus facility issues and help administrators review, track, and manage them. Proposal approval has not been confirmed; requirements remain subject to instructor validation.

## Objectives

- Provide a clear reporting and status-tracking workflow for campus facility issues.
- Give administrators tools to manage reports and locations.
- Offer advisory NLP duplicate suggestions to reduce repeated reports while leaving the decision to the student.

## Target users and planned features

- **Students:** secure sign-in, create and manage own reports, view report status/history, receive ranked possible duplicate suggestions and choose an existing report or continue submission.
- **Administrators:** review/report queue, manage existing reports and locations, inspect change history and duplicate-detection logs. The proposed design denies administrators creation of student-submitted facility reports; instructor approval remains pending.

All features are proposed and not implemented.

## Proposed technology

React, Vite, Tailwind CSS; Python FastAPI; PostgreSQL, SQLAlchemy, Alembic; scikit-learn TF-IDF/cosine similarity; JWT/Argon2; Pytest, Playwright; OpenAPI; Docker Compose and Nginx. CI runner and public HTTPS host remain to be confirmed. See [architecture](docs/architecture/SYSTEM_ARCHITECTURE.md).

## Architecture overview

Planned architecture: browser -> Nginx -> React frontend or FastAPI backend; backend -> PostgreSQL and a private scikit-learn NLP container. This separate NLP service is proposed to meet T3. Duplicate suggestions are advisory and never automatically reject or merge reports.

## Repository contents and planned structure

Currently present: the backend scaffold, planning/architecture/API/progress/report documents, and static diagrams/prototypes. The local `frontend/` and `deploy/` directories are empty. `.github/workflows/` is also empty; no CI workflow has been implemented. Git does not track empty directories, so they will not appear in a commit unless files (often `.gitkeep`) are added deliberately.

The following are planned areas, not current files: frontend application, deployment configuration, evaluation materials, and GitHub Actions workflows. `docs/references/` contains private source material locally and is excluded from Git.

## Development status

**Planning plus a minimal backend scaffold, not a functional API implementation.** `backend/app/main.py` contains a FastAPI app and a health endpoint that intentionally returns HTTP 503 because database configuration is absent. The `/api/v1` operations exist only in the contract/OpenAPI draft; no report, authentication, persistence, or NLP routes are implemented. The requirements files and Dockerfile exist, but there are no implemented application tests, database migrations, frontend, or running ReportLink service. The current OpenAPI 3.0.3 draft validates and its 18 operations match the API-contract headings; the prototype previously passed the documented 360px check. The documented matrix indexes 36 technical requirement IDs. Its crosswalk links 116 planned test cases, including 39 new database, deployment, CI/CD, logging, security and NLP specifications; none have been executed. Instructor approval and final design acceptance remain pending. Per guideline section 2 (p. 4), Task 004.1 implementation is blocked. See the [technical test specifications](docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md), [technical design readiness report](docs/reports/TECHNICAL_DESIGN_READINESS_REPORT.md), [Task 004.1 report](docs/reports/TASK_004_1_REPORT.md), [Task 004 progress](docs/progress/TASK_004_PROGRESS.md), and [traceability matrix](docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md). The entire private references directory is excluded from Git. GitHub connectivity was checked on 2026-12-06: the public repository API returned HTTP 200 and an empty branches list; `git ls-remote` exited 0 with no refs, confirming an empty remote at audit time.

## Local setup

Not available yet. Do not build or run the backend until proposal approval and the Task 001/002 design gates are recorded. After those gates are satisfied, resume Task 004.1 using its report and progress checkpoint. Do not create real credentials in tracked files. A future `.env.example` is permitted by `.gitignore`; no environment template is needed before configuration is designed.

## Testing plan

Planned: Pytest for API/domain/NLP behavior and Playwright for key user flows. No application tests have been written or run. The current backend scaffold has not been built or runtime-tested.

## Deployment plan

Planned Docker Compose and Nginx. CI runner model, HTTPS host, deployment ownership, and production configuration are pending instructor/team decisions. No deployment is active.

## Documentation

- [Scope](docs/planning/PROJECT_SCOPE.md)
- [Development roadmap](docs/planning/DEVELOPMENT_ROADMAP.md)
- [Requirements traceability](docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md)
- [Technical test specifications](docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md)
- [Technical design readiness report](docs/reports/TECHNICAL_DESIGN_READINESS_REPORT.md)
- [System architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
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
