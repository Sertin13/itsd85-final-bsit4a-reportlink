# Checkpoint 19 — Final Regression Verification and Task 015 Docker Packaging

**Date:** 2026-12-08
**Workspace:** fresh clone of the published `main` branch
**Starting revision:** `37c863f835040f4e0b345ba6cdd520119d23aa78`

## Executive summary

Checkpoint 19 added a fail-closed synthetic Playwright account fixture, closed practical local integration gaps, and packaged the application for isolated local Docker testing. The final backend suite passed **163 tests**, Vitest passed **20 tests**, and Playwright passed all **6 tests in each of two full runs**: one exercised NLP-disabled fallback and one exercised the private NLP container using synthetic reports. Backend/NLP image builds, frontend build, lint, migration drift, dependency audits, health checks, proxy routes, database identity and persistence checks passed.

The Compose stack is **not a production deployment**. It serves only on loopback HTTP at port 8088. PostgreSQL and NLP have no host-published ports. TLS, public hosting, CI/CD, backups, monitoring, production secrets, formal Task 014/015 acceptance, privacy/retention decisions and real-report NLP approval remain outstanding. No public deployment or GitHub push was performed during implementation verification.

## Task 014 remaining-gap work

### Synthetic database and browser fixture

Added `backend/tests/e2e_seed.py` and regression tests. The seeder checks the explicit enable flag, `APP_ENV=test`, equality of `DATABASE_URL` and `TEST_DATABASE_URL`, exact database/role identity, database marker, ownership, absence of elevated role privileges, and the Alembic head before it opens a write transaction. It uses synthetic accounts, generated test passwords, a uniquely named location, synthetic reports, history, and a synthetic detection record. It prints only database row identifiers.

The database guard still requires the Checkpoint 18 loopback database identity for host tests. It now permits only the exact Compose test hostname and port when both `REPORTLINK_DOCKER_TEST_NETWORK=true` and `APP_ENV=test` are set. Two new guard tests prove this Docker exception is rejected unless both conditions are present. The seeder also independently queries the connected database identity before creating any fixture rows.

The final Playwright runs each passed **6/6** tests (5 existing UI scenarios plus the previously skipped live full-stack scenario). The live flow exercised student/admin login, role and ownership restrictions, report creation/editing, advisory duplicate suggestions, administrator status/history, location create/edit/delete and referenced-location conflict, minimized detection logs, session expiry, labels/focus, and horizontal-overflow checks at 360, 768 and 1440 pixels. In the first successful run NLP processing was disabled and the report submission fallback passed. In the second run the isolated test setting enabled the private service and the synthetic similarity result appeared while submission remained available. These are two executions of six tests, not twelve unique test cases.

Initial attempts exposed and corrected three test-environment issues: Docker Desktop could not forward the proxy port on an `internal` ingress network; the fixture used a reserved `.test` email suffix rejected by request validation; and a failed run left a duplicate location name. The final fixture uses accepted synthetic `example.com` addresses and suffix-specific unique names; the final browser runs are green.

### Added security regression coverage

- Two PostgreSQL-backed tests confirm SQL-like search text is treated as a parameter value for report and location searches and returns only the matching synthetic record.
- One Vitest test submits markup-like report title and description values and confirms they render as text without creating `img` or `script` DOM elements.
- Existing auth tests cover Argon2 hashing, expired/tampered tokens, role escalation rejection, HTTP 429 throttling and protected routes. Existing NLP/API tests cover sanitized suggestions, ownership, minimized logs and advisory behavior.
- A same-origin proxy health request returned 200. A request carrying an unapproved `Origin` received no `Access-Control-Allow-Origin` permission. The application uses a same-origin proxy and no permissive CORS allowlist.

This evidence is focused regression testing, not a penetration test, complete log-forensics review, WCAG audit, or accessibility certification.

## Task 015 Docker architecture

`compose.yaml` defines five services: `postgres-nlp-test`, one-shot `migrate`, `backend`, `nlp`, and `frontend` (Nginx serves the production-built React bundle and proxies `/api/`). The frontend image is multi-stage; backend and migration images include the application and Alembic files; NLP is built with the updated FastAPI/Starlette pins. `compose.e2e.yaml` adds read-only test/seeder mounts only for local synthetic browser setup.

| Service | Purpose | Host exposure | Network |
|---|---|---|---|
| `frontend` | Unprivileged Nginx, static React app, `/api/` proxy | `127.0.0.1:8088` only | `web` ingress |
| `backend` | FastAPI API and health endpoint | None; container port 8000 only | `web`, `backend-data`, `private-nlp` |
| `postgres-nlp-test` | Isolated PostgreSQL test DB | None; container port 5432 only | `backend-data` only |
| `nlp` | Private synthetic NLP operations | None; container port 8080 only | `private-nlp` only |
| `migrate` | Alembic upgrade before backend startup | None | `backend-data` only |

`backend-data` and `private-nlp` are Docker internal networks. The NLP container has no database network. The frontend is not attached to either private network. Network inspection confirmed the expected memberships; only the frontend had an active host binding. The application/browser uses the Nginx same-origin `/api/` path and has no direct NLP URL.

Docker Desktop did not forward the published proxy port while its ingress network was marked `internal`; the local `web` ingress is therefore a regular bridge network shared only by frontend and backend. This lets backend containers access outbound networks. It is an explicit local topology limitation, not a production egress design. A production deployment must review ingress and backend egress controls.

PostgreSQL uses a project-scoped named volume and a separate restricted runtime role. A synthetic row-count check returned **12 users and 9 associated reports** both before and after PostgreSQL and backend container recreation with the volume retained; the database marker and least-privilege runtime identity were reverified after recreation. `alembic check` reported no new upgrade operations. No volume was deleted.

## Verification results

| Check | Result |
|---|---|
| Backend Pytest | **163 passed**, 2 deprecation warnings, 138.36 seconds |
| Focused new SQL-like input tests | **2 passed** |
| Vitest | **20 passed** across 4 files |
| Playwright | **6 passed in fallback mode; 6 passed with synthetic private NLP enabled** (6 unique tests, two runs) |
| Frontend lint | Passed (`npm run lint`) |
| Frontend production build | Passed (`npm run build`; TypeScript and Vite) |
| Ruff | Passed (`ruff check .`; 56 files pass format check) |
| Python dependency consistency | Passed (`pip check`: no broken requirements) |
| Backend dependency audit | Passed (`pip-audit -r requirements.txt`: no known vulnerabilities) |
| NLP dependency audit | Passed (`pip-audit -r nlp_service/requirements.txt`: no known vulnerabilities) |
| Frontend dependency audit | Passed (`npm audit --audit-level=low`: 0 vulnerabilities) |
| Docker builds | Frontend, backend, migration and NLP images built successfully after dependency updates |
| Compose configuration | Placeholder template resolved; missing required variables failed configuration as expected |
| Compose runtime | PostgreSQL, migration, backend, NLP, and frontend/Nginx became healthy |
| Proxy routes | `/healthz`, `/api/health` and `/api/docs` returned 200; Swagger UI and live API/browser paths worked through the proxy |
| Database migration | Startup upgrade completed; `alembic check` reported no drift |
| Database safety and persistence | Test identity passed before fixture writes and after DB container recreation; 12 synthetic users and 9 associated reports remained across recreation |
| Git whitespace | `git diff --check` passed before staging; staged check remains required before commit |

The health endpoint reported healthy status and connected database in the configured local test environment. The unconfigured/unavailable database branch and production commit-ID injection were not tested. The local `APP_VERSION` is not evidence of a deployed revision.

## Planned-test crosswalk

The 116 unique test cases are now classified as follows in [`REQUIREMENTS_TRACEABILITY_CROSSWALK.md`](../planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md):

| Status | Count |
|---|---:|
| Executed/evidenced | 80 |
| Partial | 19 |
| Planned/not executed | 15 |
| Deferred/not implemented | 2 |
| **Total** | **116** |

Checkpoint 19 completed API-17/API-18 local health/docs routes, AUTH-15–AUTH-17 synthetic log/duplicate authorization checks, DEPLOY-01/02/05, and SEC-01/03/04/07/08 evidence. DEPLOY-03/04/06 and SEC-02/05/06 remain partial. HTTPS endpoint tests, an independent network penetration test, full logs credential-forensics checks, unapproved administrator report-creation policy, deployment commit identity, and the full accessibility matrix remain unverified or gated. CI-01–CI-04, DB-09–DB-10, LOG-01–LOG-02 and STATUS-15/16/18 remain planned; API-07 and LOG-04 remain deferred.

## Security, privacy and deployment limitations

- The tracked `deploy/.env.example` contains placeholders only and now leaves E2E seeding disabled. Actual local secrets live in an ignored environment file. Git ignore checks confirmed that environment files, virtual environments, dependency directories, generated outputs, backups, and `docs/references/` remain excluded.
- Docker build contexts exclude environment files and tests. Backend and frontend images were checked for environment files; the backend image excludes test code. Image config contains no database/JWT secret variables. Runtime secrets are supplied to the backend/PostgreSQL containers via the local Compose environment and are not built into images or browser assets.
- No real student data was used. NLP was enabled only for the synthetic test DB and private container. The template default remains `NLP_PROCESSING_ENABLED=false`; privacy/data-flow and evaluation approval remain required before real reports are processed.
- `gitleaks`, `trufflehog`, and `detect-secrets` were unavailable. Targeted secret-pattern, path, tracked-file, ignore-rule, image and Docker-context checks reported no credential or private-path findings across 184 eligible files. One broad assignment heuristic initially matched the existing runtime line that reads a login password from the request; source review confirmed that it contains no credential literal. The fallback is not equivalent to a dedicated scanner and does not prove all historical binary Git objects or external copies are clean.
- No TLS, public host, DNS, external secret manager, backup/restore, monitoring, or CI/CD runner is configured. Only loopback HTTP was tested. No public deployment took place.
- Formal Task 014 and Task 015 acceptance remain pending. The project owner reports instructor approval of the private NLP topology, but written evidence was not independently verified. Privacy/data-flow, log retention, evaluation dataset/protocol, production NLP and report-creation policy decisions remain open.

## Files changed

The checkpoint adds Compose manifests, frontend packaging and Nginx configuration, a placeholder-only environment template, local deployment instructions, Task 014/015 progress evidence, a task-local implementation plan, focused tests and test-only seed support. It updates the database-test guard, frontend Playwright configuration, NLP dependency pin, backend Docker image contents, README, system architecture, roadmap and case-level crosswalk. No production endpoints, application features, public settings, or external resources were deployed or changed; the NLP dependency pin was updated for the package/security verification in this task.

## Remaining blockers and next task

1. Obtain formal Task 014 and Task 015 acceptance and resolve required privacy/data-flow, detection-log retention, evaluation, report-creation and instructor-evidence decisions.
2. Complete the remaining 19 partial and 15 planned cases, or record approved dispositions; preserve the 2 deferred cases until deletion/retention policies exist.
3. For Task 016, approve hosting, DNS, HTTPS/TLS, production secret management, egress, backups, monitoring, CI/CD runner and branch protection before any public deployment.

The exact next roadmap task is **Task 016 — CI/CD and public HTTPS deployment**. Do not treat this local stack or the owner-reported architecture decision as production or academic acceptance.

## Publication record

The reviewed local changes are intended for one normal fast-forward commit to the published `main` branch after the staged inventory, staged privacy scan, whitespace check, repository-local author identity, and remote baseline are verified. No force-push or unrelated ref is authorized. The commit hash and remote result are recorded in the Checkpoint 19 completion response rather than self-referenced in this report.
