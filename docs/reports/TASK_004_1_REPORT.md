# Task 004.1 — Backend Foundation and Docker Diagnostics Report

## Completion status

**Checkpoint 07 baseline:** initially blocked before implementation; superseded by authorized Task 004.1 implementation recorded in Checkpoints 07.2 and 07.3 below. The project owner reports instructor proposal approval; written evidence was not supplied for independent verification. Task 001-003 reviews remain pending and are not separate academic prerequisites to this foundation.

The official guideline states: “No development work shall be credited until the subject instructor has approved the proposal” (section 2, p. 4). Repository documents still say approval is pending. The development roadmap also treats requirements validation and approved design as gates. No approval was assumed.

## Repository inspection

- Workspace: `[LOCAL WORKSPACE PATH]`.
- Branch: `main`; no initial commit. Existing project files are untracked. Origin is `https://github.com/Sertin13/itsd85-final-bsit4a-reportlink.git`.
- No staging, commit, push, branch switch, merge, or history rewrite was performed.
- Three unrelated containers were already running (`esb-integration-postgres-1`, `esb-integration-rabbitmq-1`, and `esb-integration-mailpit-1`). No ReportLink image or container existed. No existing container or volume was changed.
- The project root and required documents were reviewed. The backend currently has only the FastAPI scaffold, package initializers, pinned requirements, Dockerfile, and `.dockerignore`; `backend/tests/` contains only `__init__.py`.
- `backend/app/main.py` defines `/api/docs`, `/api/redoc`, `/api/openapi.json`, and `/api/health`. Health deliberately returns HTTP 503 with `database: "not_configured"`. This response was inspected in source, not verified at runtime.
- The five-service architecture (frontend, backend, database, private NLP, proxy) remains a proposal. Official guideline T3 requires a free integration in its own server container or an eligible free-tier external service (section 3.6, p. 7); the chosen private NLP container still needs approved design status.
- Instructor approval was not found. The ERD, role/status rules, API contract, and architecture exist as drafts; final Task 002 approval is not recorded.

## Docker DNS/network diagnosis

### Commands executed

```powershell
git status --short --branch
git branch --show-current
git remote -v
git check-ignore -v docs/references/ITSD85_Official_Requirements.txt docs/references/ReportLink_Proposal.txt docs/references/Project_Development_Workflow.txt
docker info
docker context ls
Get-PSDrive -PSProvider FileSystem
Test-NetConnection 1.1.1.1 -Port 443
Resolve-DnsName registry-1.docker.io
nslookup registry-1.docker.io
Test-NetConnection registry-1.docker.io -Port 443
Get-DnsClientServerAddress
docker ps
docker image ls
docker pull python:3.12-slim
python --version
node --version
npm --version
```

### Actual results

- Windows resolved `registry-1.docker.io` to multiple A and AAAA records.
- `Test-NetConnection 1.1.1.1 -Port 443` and `Test-NetConnection registry-1.docker.io -Port 443` both reported `TcpTestSucceeded: True`. Ping did not succeed, which does not negate the successful TCP checks.
- `docker info` showed a working Docker Desktop Linux engine on context `desktop-linux`, Docker Engine 29.9.3, Docker Desktop 4.100.1, WSL2 kernel 6.18.58.1, 16 CPUs, and 7.428 GiB memory. Docker reports its HTTP/HTTPS proxy as `http.docker.internal:3128`.
- `docker pull python:3.12-slim` **succeeded**, downloading the image (`sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`).
- Available space on `C:` was 29,038,260,224 bytes (about 27.1 GB decimal / 27.0 GiB), lower than the earlier handover estimate of 43.38 GB.
- Current versions observed: Python 3.10.11, Node.js 25.9.0, npm 11.12.1, Docker Compose 5.7.1.

### Root-cause conclusion

The earlier `lookup registry-1.docker.io: no such host` failure **cannot be conclusively attributed to a specific historical cause from current evidence**. It is not currently reproducible: Windows DNS and TCP connectivity work, Docker Desktop is running, and the registry image pull succeeds. This is consistent with a transient Docker Desktop/WSL/proxy-side resolution failure at the earlier time, but that is not proven. No DNS, proxy, firewall, Docker Desktop, WSL, or system-wide network settings were changed.

## Build, runtime, tests, and lint

| Check | Result |
|---|---|
| Docker base-image pull | **Passed** — `python:3.12-slim` pulled successfully |
| Backend Docker build | **Not run** — implementation gate not satisfied |
| ReportLink container start | **Not run** — no image built |
| Swagger HTTP check | **Not run** — no app container |
| Health HTTP 503 check | **Not run** — expected behavior confirmed from source only |
| Automated tests | **Not run** — no test cases exist yet |
| Ruff lint | **Not run** — no Ruff config/run; dependencies not installed |
| Python 3.12 application compatibility | **Not verified** — base image is available, but the app was not built or run |

Host Python 3.10.11 does not match the Dockerfile’s Python 3.12 base. The dependency files pin versions, but there has been no resolver/test run or package security audit. Do not infer incompatibility or security vulnerabilities without running the appropriate checks after approval.

## Security and compatibility findings

- Positive scaffold property: the Dockerfile creates and uses a non-root `appuser`.
- Application configuration, JSON error handling, input boundaries, and tests are not yet established. Only the health endpoint exists.
- The health endpoint currently exposes a static development version fallback and a deliberate `not_configured` database state; do not make it return healthy without a real configured database check.
- Requirements are version-pinned but not hash-pinned; no dependency vulnerability scan was performed.
- The private reference directory `/docs/references/` is excluded by `.gitignore`; `git check-ignore -v` confirmed all three text references and both original PDFs are ignored. Both PDFs remain in place and their SHA-256 hashes matched the values captured before documentation edits.

## Files created or modified

Created:
- `docs/progress/TASK_004_PROGRESS.md`
- `docs/reports/TASK_004_1_REPORT.md`

Modified:
- `README.md` — current scaffold and gate status.
- `docs/api/API_CONTRACT.md` — corrected implementation/OpenAPI-draft status.
- `docs/planning/DEVELOPMENT_ROADMAP.md` — approval/design gates and blocked Task 004 status.
- `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md` — approval gate evidence.
- `docs/progress/TASK_003_PROGRESS.md` — appended follow-up while preserving the historical checkpoint.

No application source, dependency manifest, reference document, or Docker/system configuration was changed.

## Documentation verification

- A trailing-whitespace scan of all seven created/modified documentation files found no matches.
- `git diff --check` exited successfully. Because the repository has no initial commit and all project files are untracked, this does not validate an indexed or committed diff; the explicit whitespace scan covered the documentation changes.
- Final `git status --porcelain --untracked-files=all` confirmed no files were staged and the project remains uncommitted.

## Manual verification commands (after approval and design gates)

Do not run these until approval and Task 001/002 acceptance are documented:

```powershell
docker build -t reportlink-backend:dev ./backend
docker run --detach --name reportlink-backend-dev -p 127.0.0.1:8000:8000 reportlink-backend:dev
curl.exe -i http://127.0.0.1:8000/api/docs
curl.exe -i http://127.0.0.1:8000/api/health
docker logs reportlink-backend-dev
```

Expected, not yet observed: Swagger responds HTTP 200; health responds HTTP 503 with JSON status `unhealthy` and database `not_configured`. Bind only to localhost. If the named container already exists, inspect it first; do not remove or alter containers that are not created for this test.

After the approved Ruff configuration and tests exist, run the project’s documented dependency setup, then:

```powershell
python -m ruff check backend
python -m pytest backend/tests
```

## Remaining blockers and next task

1. Record instructor proposal approval (or approved revisions).
2. Complete detailed Task 001 traceability and record its acceptance.
3. Approve the Task 002 architecture/design artifacts, including the private NLP-container boundary.
4. Resume **Task 004.1 only** after those gates. Do not begin Task 004.2 automatically.

No application compliance, runtime behavior, automated test pass, lint pass, or completed Task 004.1 is claimed.

## Later design-readiness continuation

The subsequent Task 001-003 design-preparation work added 39 numbered database, deployment, CI/CD, logging, security and NLP test specifications, and `AUTH-21` to the existing role plan. The total plan is 116 test cases (API 18, AUTH 21, status 20, UI 18, technical 39); none have been executed.

The updated OpenAPI 3.0.3 draft was structurally validated and all 18 operations match the 18 API-contract endpoint headings. Its proposed administrator report-creation denial response is HTTP 403 and references the shared Error schema/example. The status-change operation documents HTTP 400 for an invalid status value and HTTP 422 for an invalid transition. The wireframe HTML was unchanged; the previously recorded ten-screen 360px inspection was not repeated.

The proposed administrator creation restriction and detection-log retention schedule are documented across the affected design artifacts but remain subject to instructor approval. The retention schedule is not implemented. HTTP 400 remains for invalid input and HTTP 422 for invalid status-transition business-rule failures.

No application source, build, runtime check, Pytest, Ruff, frontend test, security scan, database test, backup/restore or deployment was performed. Instructor approval and Task 001/002/003 acceptance remain prerequisites. See `docs/reports/TECHNICAL_DESIGN_READINESS_REPORT.md` for current evidence and exact resume gates. Task 004.1 remains blocked; do not start Task 004.2.

## Later Task 001-003 documentation verification

This continuation does not change the blocked implementation status above and does not repeat the completed Docker network diagnostics.

- OpenAPI 3.0.3 validation: **Passed**.
- OpenAPI/API-contract endpoint parity: **Passed**, 18 operations and 18 endpoint headings.
- OpenAPI metadata/example audit: **Passed**; no missing request or response examples, summaries, role descriptions or authentication declarations. The two resource-creation operations include `Location` headers.
- Ten static wireframe screens at 360 CSS px: mobile breakpoint applied; no horizontal document overflow measured. Prototype-only result.
- The 76 existing API/auth/status/UI test entries are specifications only. No Pytest or application test was run; database, deployment, logging, CI and security test specifications remain gaps.
- Corrected documented HTTP behavior to use 400 for invalid input and 422 for invalid status-transition business rules under guideline section 6.2 (p. 11).

No application source, dependency manifest, Docker configuration, instructor approval record, or reference file was changed. A temporary `openapi-spec-validator` installation was used outside the repository and removed after verification. No application build/runtime check, Pytest, Ruff, frontend test or security scan was run. Task 004.1 remains blocked until written proposal approval and Task 001/002 acceptance are recorded.

Final documentation/repository checks passed: 36 technical IDs and 76 planned test IDs were counted; Markdown table shape and whitespace checks passed; `git diff --check` passed. Git remains on `main` with no commit or staged files, and `docs/references/` remains ignored. The repository's untracked-file state means `git diff --check` alone does not cover those files; the separate Python whitespace/table check was run over the reviewed files.

## Checkpoint 07 gate recheck (2026-12-06; historical)

The project owner now reports that the instructor approved the proposal and authorized development. No written approval/revision, decision date or conditions, or separate Task 001-003 acceptance record was supplied or found in the repository. This owner report is not formal academic acceptance. The explicit gate in `docs/planning/PRE_IMPLEMENTATION_GATE_CHECKLIST.md` and the roadmap therefore remains unsatisfied, and Task 004.1 is blocked before setup and implementation.

Python 3.11.9, Docker CLI 29.9.3 and Compose v5.7.1 were available; C: had 25.19 GB free. Docker Desktop was started through its normal application entry point and Docker Engine 29.9.3/Linux became reachable (16 CPUs, approximately 7.43 GiB reported memory). No virtual environment, dependency installation, Docker build, container, application runtime check, lint, or test was performed. No source or dependency files were changed. See `CHECKPOINT_07_TASK_004_1_IMPLEMENTATION_REPORT.md` for the point-in-time gate evidence.

## Checkpoint 07.2 — gate correction and Task 004.1 foundation (2026-12-06)

The project owner explicitly authorized revising the internally introduced blanket Task 001-003 implementation gates and carrying out Task 004.1 foundation work. The owner reports that the instructor approved the proposal; no written decision, approved revision, date or conditions were supplied for independent verification. Task 001-003 reviews remain open; none is marked accepted. The earlier blocker statements above are historical and superseded for the authorized foundation scope.

Implemented only environment-driven settings, a non-secret `.env.example`, centralized sanitized JSON errors, Ruff config and focused foundation tests. No dependency manifest changed. Request-validation errors return 400, while business-rule 422 behavior remains available. Debug tracebacks are disabled in all environments. No database, model, migration, report/auth/NLP route, frontend, or Task 004.2 work was started.

Verification performed on 2026-12-06:

- `..\\.venv\\Scripts\\python.exe -m pytest -q` (from `backend/`): **12 passed**, 1 Starlette TestClient deprecation warning.
- Ruff lint, Ruff format check, dependency import check: **passed**.
- `python -m pip check`: **No broken requirements found**.
- Host loopback: `/api/docs`, `/api/redoc`, `/api/openapi.json` returned 200; OpenAPI listed only `/api/health`; health returned HTTP 503 with `database: not_configured`. Uvicorn was stopped after the check.
- Docker Engine 29.9.3/Linux: image `reportlink-backend:dev` built successfully from the existing Dockerfile. A unique temporary container bound to `127.0.0.1` returned docs/OpenAPI 200 and health 503, then was removed.

The foundation checks do not execute the 116 planned application cases or implement any of the 18 API business operations. Task 004.1 acceptance remains pending review; Tasks 001-003 remain in progress. Unresolved policy decisions remain gates for their dependent features/data activities only. Task 004.2 remains not started. Detailed source inventory, disclosure and verification evidence: `CHECKPOINT_07_2_TASK_004_1_IMPLEMENTATION_REPORT.md`.

## Checkpoint 07.3 backend foundation review (2026-12-06)

Focused review found that Starlette's outer server-error middleware re-raises unexpected exceptions after sending a handled response, allowing the ASGI server to log exception tracebacks and values. `backend/app/main.py` now contains a small ASGI error boundary that returns the generic 500 response and records only a generic log message. Regression tests verify that the exception does not escape and its sensitive message is absent from response/log capture. Additional checks cover empty configuration values, HTTP exception headers, OpenAPI metadata and application path isolation.

The Starlette TestClient warning comes from the installed third-party Starlette 0.46.2 source at `testclient.py:37`, where it references AnyIO 4.16.0's deprecated `anyio.abc.BlockingPortal` alias. No current runtime failure was observed. Dependencies were not upgraded and the warning was not suppressed.

Updated verification: 14 Pytest tests passed with one such warning; Ruff lint and format checks, required imports and `pip check` passed. Host and Docker checks are refreshed in the Checkpoint 07.3 review report. B8 remains incomplete because health does not yet report a commit identifier or query live DB connectivity. Human Task 004.1 acceptance remains pending; see `CHECKPOINT_07_3_BACKEND_FOUNDATION_REVIEW.md`.
