# Development Environment Readiness

**Checkpoint:** 06 (2026-12-06)
**Status:** Inspection complete; project setup and runtime verification are gated by the existing Task 004.1 acceptance rules. No packages were installed and no environment was created.

## 1. Verified local tools

| Tool | Observed version/state | Result |
|---|---|---|
| Windows PowerShell | 5.1.26100.9818 | Available |
| Git | 2.47.0.windows.2 | Available; repository is on `main` |
| Python default command | 3.10.11 | Available; resolves to a system Python, not a venv |
| Python launcher (`py`) | 3.11.9 and 3.10.11 installed | Available; Python 3.12 is not registered locally |
| pip | 25.3 for Python 3.10 | Available |
| Node.js | v25.9.0 | Available; no frontend `package.json` exists to validate project compatibility |
| npm | 11.12.1 | Available; `npm --version` succeeded in PowerShell |
| Docker CLI | 29.9.3 | Available |
| Docker Compose | v5.7.1 | CLI available |
| Docker Desktop process/service | No Desktop process; `com.docker.service` is Stopped | Not running |
| Docker engine | Named-pipe connection failed; server information unavailable | Not ready; containers/resources cannot be queried |
| Available C: storage | 24.6 GB | Observed; Docker image/storage capacity was not evaluated |

No environment-variable values were read or reported. The Python process is not isolated (`sys.prefix == sys.base_prefix`) and `VIRTUAL_ENV` is unset. No project `.venv`, `backend/.venv`, `venv`, or `env` exists. `.gitignore` excludes `.venv/`; an ignore-rule check confirmed that a future project venv path would be ignored.

## 2. Dependency manifests

The `pip` vendored requirement parser accepted each declared pinned requirement and the development manifest include. These manifests remain unchanged.

| Manifest | Declared contents | Review |
|---|---|---|
| `backend/requirements.txt` | FastAPI 0.115.12; Uvicorn 0.34.2; SQLAlchemy 2.0.40; Alembic 1.15.2; `psycopg[binary]` 3.2.9; pydantic-settings 2.9.1 | Exact direct pins; runtime-only set |
| `backend/requirements-dev.txt` | Includes `requirements.txt`; pytest 8.3.5; pytest-cov 6.1.1; httpx 0.28.1; Ruff 0.11.8 | Exact direct pins; test/lint tools separated from production image install |

PyPI release metadata for the reviewed versions indicates support for Python 3.10 and 3.11 locally and Python 3.12 in the Dockerfile. FastAPI 0.115.12 declares Python >=3.8; Uvicorn 0.34.2 and pydantic-settings 2.9.1 require Python >=3.9; Psycopg 3.2.9 requires Python >=3.8 and its binary distribution publishes supported Windows/Linux wheels. SQLAlchemy, Alembic, pytest, pytest-cov, httpx and Ruff list the relevant 3.10-3.12 releases in their package metadata. Relevant primary metadata: [FastAPI 0.115.12](https://pypi.org/project/fastapi/0.115.12/), [Uvicorn 0.34.2](https://pypi.org/project/uvicorn/0.34.2/), [SQLAlchemy 2.0.40](https://pypi.org/project/sqlalchemy/2.0.40/), [Alembic 1.15.2](https://pypi.org/project/alembic/1.15.2/), [Psycopg 3.2.9](https://pypi.org/project/psycopg/3.2.9/), [pydantic-settings 2.9.1](https://pypi.org/project/pydantic-settings/2.9.1/), [pytest 8.3.5](https://pypi.org/project/pytest/8.3.5/), [pytest-cov 6.1.1](https://pypi.org/project/pytest-cov/6.1.1/), [httpx 0.28.1](https://pypi.org/project/httpx/0.28.1/), and [Ruff 0.11.8](https://pypi.org/project/ruff/0.11.8/).

At metadata level there is no evident direct version conflict: FastAPI permits Pydantic below 3 and pydantic-settings requires Pydantic 2.7 or later. Uvicorn's Python floor is met by both local interpreters. This is not a dependency resolver result. No package imports, wheel installation, dependency graph resolution or `pip check` was run; transitive compatibility remains unverified until an approved isolated installation. The Python 3.12 Docker target was not built.

The manifests do not yet declare JWT or Argon2 password-hashing packages even though the proposed auth design selects JWT/Argon2id. Do not select/add them during this checkpoint; resolve the accepted auth approach and add only approved packages during its implementation task. Direct pins do not lock transitive package versions; assess a generated lock/constraints approach only if reproducibility requirements demand it.

## 3. Setup gate and exact resume commands

`README.md` says not to build or run the backend until proposal approval and Task 001/002 gates are recorded. `docs/progress/TASK_004_PROGRESS.md` says no dependency installation before approved implementation/validation and instructs to install only after the written proposal decision and Task 001-003 acceptance. Therefore this checkpoint did not create `.venv`, install packages, run `pip check`, import application dependencies, start Uvicorn, run tests, or build an image.

After the approvals and Task 003 acceptance are recorded, the planned isolated setup (from repository root) is:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements-dev.txt
python -m pip check
python -c "import fastapi, uvicorn, sqlalchemy, alembic, psycopg, pydantic_settings, pytest, pytest_cov, httpx"
```

Python 3.11 is the newest locally registered interpreter and the reviewed pinned packages support it. The production container targets Python 3.12; a 3.12 local interpreter would improve parity if available through an approved environment process.

Only after the same gate, from the `backend` directory, the existing scaffold runtime command is:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In another PowerShell window, verify `http://127.0.0.1:8000/api/docs` and `http://127.0.0.1:8000/api/openapi.json` return HTTP 200, and verify `/api/health` returns the intentional HTTP 503 JSON while DB configuration is absent. Stop only the Uvicorn process started for that check. This is a Task 004.1 command, not permitted before the gate.

After approvals and when the Docker daemon is available, the reviewed Docker build context requires this command from repository root:

```powershell
docker build -t reportlink-backend:dev -f backend/Dockerfile backend
```

Do not run it in Checkpoint 06. A later loopback-only container run would use `docker run --rm -p 127.0.0.1:8000:8000 reportlink-backend:dev` and then use the same documentation/health checks.

## 4. Docker review

`backend/Dockerfile` uses `python:3.12-slim`, copies only `requirements.txt`, installs runtime dependencies without retaining pip cache, creates and switches to a non-root `appuser`, exposes 8000, and starts Uvicorn on container interface `0.0.0.0:8000`. Its build context must be `backend/`, as shown above. No healthcheck, Compose service, database, NLP, frontend, proxy, HTTPS, secrets runtime, or deployment config is present.

`backend/.dockerignore` excludes bytecode/cache, `.venv`, `.env*`, `.git`, pytest/Ruff caches and coverage output. Before any build, consider also excluding `venv/`, `env/`, `secrets/`, `*.pem`, `*.key`, `requirements-dev.txt`, and `tests/` (unless a build later needs them). No such sensitive key or test fixture was added by this checkpoint. The currently configured Docker daemon is unavailable, so existing images/containers and live Docker resource availability could not be inspected. No Docker build, pull, container action or cleanup was performed.

## 5. Repository foundation gaps

Present: backend package scaffold and empty module packages; `backend/tests/__init__.py` but no test cases; documentation, API/OpenAPI draft, ERD, and static HTML wireframe; empty `frontend/`, `deploy/`, and `.github/workflows/` directories. Git does not record empty directories.

Not present: frontend package manifest/source; Alembic config or migration directory; root or backend `.env.example`; Docker Compose file; database service configuration; private NLP service configuration; proxy/HTTPS configuration; CI workflow; actual application tests; implemented authentication or NLP dependencies. These are roadmap implementation artifacts, not missing Task 003 placeholders. README correctly says no environment template is needed before configuration is designed. No placeholders were created.

## 6. Baseline integrity

Before documentation changes for Checkpoint 06, SHA-256 hashes were recorded for `backend/app/main.py`, both requirements files, `backend/Dockerfile`, and `backend/.dockerignore`; the final report records the values and confirms they remain unchanged. No application source or dependency manifest was edited. Private references remain excluded by `/docs/references/`; `.env`, `.env.*` (except intentionally trackable `.env.example`), `.venv/`, key files, secrets, backup/database/log/temp patterns remain ignored.

## 7. Readiness conclusion

- Repository planning foundation: **Verified as present; acceptance pending.**
- Development environment: **Blocked for project setup** by acceptance gate; host tool inspection verified.
- Dependency manifests: **Syntax and Python metadata reviewed; dependency graph not verified.**
- Docker: **Not ready**; CLI installed but daemon stopped/unavailable.
- Task 003 technical readiness: **In progress; not ready for acceptance.**
- Formal academic acceptance: **Pending; no approval evidence.**

Resume by recording proposal approval, Task 001 acceptance, Task 002 design acceptance, and Task 003 acceptance. Then prepare the isolated environment and continue only the authorized Task 004.1 verification steps documented in `docs/progress/TASK_004_PROGRESS.md`. Keep Task 004.2 not started.
