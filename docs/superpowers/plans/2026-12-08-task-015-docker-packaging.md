# Task 015 Docker Packaging Implementation Plan

> **For agentic workers:** This plan is executed inline by the primary agent under the owner's explicit autonomous-work authorization.

**Goal:** Complete feasible Task 014 regression verification and package a loopback-only full-stack Docker/Nginx configuration for synthetic local testing without public deployment.

**Architecture:** Add a production frontend image that serves Vite assets and proxies `/api` to FastAPI. Add a unified Compose configuration with one public-facing loopback proxy, private backend/database and private NLP networks, persistent local PostgreSQL, migration dependency, and health checks. Default NLP off; a test-only overlay may enable it only for synthetic data against a disposable marked test database.

**Tech Stack:** Docker Compose, PostgreSQL 16, FastAPI/SQLAlchemy/Alembic, React/Vite, Nginx, pytest, Vitest and Playwright.

**Spec:** Checkpoint 19 request, `AGENTS.md`, `docs/planning/DEVELOPMENT_ROADMAP.md` Task 014/015 rows, `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`, `docs/architecture/SYSTEM_ARCHITECTURE.md`, `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`, Checkpoint 18 report.

## Global Constraints

- Use the published development clone; do not modify the original repository or its backup.
- Use synthetic accounts and data; database fixtures must verify disposable DB identity before writing.
- Public NLP remains disabled pending privacy/data-flow and retention approval.
- Do not publish PostgreSQL, backend, or NLP ports; bind only the local web proxy to loopback.
- Use environment-injected secrets and never include `.env` in Git or Docker build contexts.
- No public deployment, real-data use, formal-acceptance claims, force push, or unrelated Docker resource cleanup.

## Review Focus

- URL and server identity mismatches must fail before seed writes or destructive operations.
- Nginx must proxy API routes without exposing backend/NLP/db ports and retain SPA routing.
- Runtime NLP enablement must remain test-only and require the marked disposable DB.
- Database persistence and restart behavior must not erase existing user or unrelated container state.
- Browser routing, auth and report/status workflows must work through the reverse proxy.

## Files and Responsibilities

- `backend/tests/e2e_seed.py`: guarded synthetic account/location/report/history/log fixture for the existing opt-in Playwright scenario.
- `frontend/playwright.config.ts`, `frontend/e2e/full-stack.spec.ts`: allow the same scenario to target the local proxy and use same-origin API requests.
- `frontend/Dockerfile`, `frontend/.dockerignore`, `deploy/nginx/default.conf`: production static build, safe image context and reverse proxy.
- `backend/Dockerfile`: include Alembic assets needed by container migration service.
- `compose.yaml`, `compose.e2e.yaml`: local stack and test-only overlay; unique project name isolates resources.
- `docs/deployment/LOCAL_DOCKER.md`: exact build/run/test/stop instructions and exposed-port/network matrix.
- `docs/progress/TASK_014_PROGRESS.md`, `docs/progress/TASK_015_PROGRESS.md`, README, architecture/traceability and checkpoint report: evidence and limitations.

## Implementation Tasks

1. Add guarded fixture behavior; prove missing/wrong database identity refuses seeding, then seed only the Checkpoint 18 marked test DB and run the live Playwright flow.
2. Add Nginx production serving/proxy and frontend image; verify frontend build, image context exclusions and config syntax.
3. Add the Compose topology with private networks, named DB volume, least-privilege role, migration one-shot dependency, health checks and loopback-only proxy publication. NLP defaults off; test overlay enables it only with the approved synthetic test constraints.
4. Build all images and run local stack. Verify health, proxy/docs/API, seeded logins, report submission/status/history, DB persistence/restart, NLP synthetic matching/fallback and network/port isolation.
5. Run backend/frontend/browser suites, lint/build, dependency audits and Alembic checks; review accessibility at 360/768/1440 widths and keyboard/form labels. Update Task 014/015 evidence and report blocked cases honestly.
6. Review staged diff, secrets/build contexts, whitespace and remote fast-forward state; commit and push only reviewed `main` changes if required checks pass.

## Verification Commands

- Backend: `python -m pytest -q`, `python -m ruff check`, `python -m ruff format --check`, `python -m pip check`, `python -m pip_audit` (or available tool runner), `alembic upgrade head`, `alembic check`.
- Frontend: `npm run test -- --run`, `npm run lint`, `npm run build`, `npm run test:e2e`, `npm audit --audit-level=low`.
- Containers: `docker compose -p reportlink-checkpoint19 -f compose.yaml config --quiet`, `docker compose ... build`, `docker compose ... up -d`, health/ports/network inspection and local HTTP checks.
- Source/privacy: `git diff --check`, tracked and ignored-file checks, secret-safe scan of staged contents; never print env files or resolved secrets.

## Acceptance Limits

Task 014 remains in progress until the remaining feasible crosswalk cases are executed or formally dispositioned; privacy, retention, evaluation and deployment cases remain approval-gated. Task 015 completion does not imply approval to deploy publicly. Any container network check is limited to the local isolated Compose project.
