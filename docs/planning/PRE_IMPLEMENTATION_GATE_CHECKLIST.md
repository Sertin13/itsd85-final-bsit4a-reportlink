# Pre-Implementation Gate Checklist

**Status:** Prepared for review. No academic or institutional approval is recorded. Checklist completion must be supported by dated evidence; a checked technical item does not imply instructor acceptance.

## 1. Mandatory academic approval gates

| Gate | Status | Evidence required before implementation |
|---|---|---|
| Instructor proposal decision | Pending | Written approval or required revisions; record approver, date, conditions and approved proposal version |
| Problem, user group, facility representative, team roles and feasibility | Pending/unconfirmed | Accepted user/problem evidence, team commitments, pilot scope and instructor decision |
| Task 001 requirements acceptance | Pending | Reviewed 36-ID source traceability, interpretations/gaps and written disposition |
| Task 002 design acceptance | Pending | Written acceptance/revisions for architecture, NLP boundary, schema/ERD, RBAC, report lifecycle, API/OpenAPI and HTTP behavior |
| Task 003 repository foundation acceptance | Pending | Public-safe foundation review, documentation evidence, environment plan and recorded acceptance |
| Privacy/evaluation approval before any real data | Pending | Institutional/instructor approval of purpose, data minimization, consent, participants, retention, deletion, backup expiry, incident handling and evaluation protocol |
| NLP proposal adjustment (private container) | Pending | Written decision: approve one private container, or accept an alternative topology as satisfying T3 and revise design docs |
| Administrator report creation | Pending | Explicit allow/deny and authorship/ownership/audit behavior |
| Detection-log retention | Pending | Approved scope, retention clock, deletion/anonymization, backup expiry, exceptions and responsible owner |
| Hosting/CI/CD approvals | Pending | Host, HTTPS, cost/free-tier, deployment and runner owners, secret custody, rollback and resource plan before external deployment |

**Stop condition:** Do not begin Task 004.1 implementation, dependency installation, backend runtime verification or Docker build until the proposal approval and the Task 001-003 gates required by the roadmap are recorded. Task 004.2 remains not started.

## 2. Technical design prerequisites

- [ ] Reconcile the 36 requirements against the approved proposal and official source decisions; preserve IDs and record any gap.
- [ ] Accept the selected NLP topology. Keep browser access on the team API; if a separate NLP container is selected, keep it private and without direct database access.
- [ ] Resolve administrator report creation, student ownership rules, admin privileges, status transitions and history atomicity.
- [ ] Accept the database schema: five entities, nullability, unique/check constraints, foreign keys, delete actions, UTC timestamps and index rationale.
- [ ] Accept JWT/session approach, password hashing choice, token expiry, logout/revocation behavior and account provisioning.
- [ ] Accept HTTP 400 invalid-input and HTTP 422 business-rule semantics; implement a sanitized FastAPI validation handler when authorized.
- [ ] Approve the detection-log data fields and retention/deletion/backup policy before collecting linkable real data.
- [ ] Preserve the 18-operation API, 10-screen design and 116 planned tests unless an approved change is documented and every crosswalk/inventory is reconciled.
- [ ] Keep proposed features labeled; no planned test is marked passed until implemented and executed with recorded output.
- [ ] Confirm whether additional JWT/Argon2 packages are needed; add only after design approval and within the authorized implementation task.

## 3. Environment prerequisites (after academic gates)

| Check | Current state | Required before Task 004.1 verification |
|---|---|---|
| Python | 3.10.11 default; 3.11.9 available; no 3.12 local | Use approved interpreter; current pins support 3.11, container targets 3.12 |
| Isolated environment | No project venv; `.venv/` ignore rule verified | Create `.venv` only after gate; never install globally |
| Python packages | Declared packages absent | Install only existing `requirements-dev.txt`; run `pip check` and import check |
| Docker | CLI/Compose installed; daemon stopped/unreachable | Start Docker Desktop only as authorized; confirm `docker info` succeeds before build |
| Node/npm | Node/npm installed; no frontend manifest/app | No frontend install/build in Task 004.1 |
| Secrets/config | No `.env.example` or application config; README says no template needed before config design | Keep secrets out of tracked files; define an example template only when configuration is designed |
| Worktree | Checkpoint 04-06 docs remain uncommitted | Preserve all existing files; verify `git status` before/after; stage only authorized docs when requested |

No environment setup or runtime command below was executed in Checkpoint 06.1. The commands are resume instructions only.

### Isolated Python setup (repository root, after gates)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements-dev.txt
python -m pip check
python -c "import fastapi, uvicorn, sqlalchemy, alembic, psycopg, pydantic_settings, pytest, pytest_cov, httpx"
```

If the selected design accepts an auth implementation that requires JWT/Argon2 libraries, first add approved direct dependencies within the corresponding authorized implementation task, then regenerate/check the environment. Do not edit manifests during setup merely to force a resolution.

## 4. Exact Task 004.1 resume sequence

1. Record instructor proposal approval/revisions and dated Task 001, Task 002 and Task 003 acceptance in the decision/acceptance documents. If any gate remains pending, stop before install/build/runtime.
2. Re-read `AGENTS.md`, this checklist and `docs/progress/TASK_004_PROGRESS.md`; confirm current approval evidence and `git status`. Preserve current docs and verify source/manifests are unchanged.
3. Complete the isolated Python setup above. Record versions, import results and `python -m pip check` output. Do not install globally.
4. From the repository root, build only after the gate and when Docker is available:

   ```powershell
   docker info
   docker build -t reportlink-backend:dev -f backend/Dockerfile backend
   ```

5. Run the scaffold container on loopback only:

   ```powershell
   docker run --rm -p 127.0.0.1:8000:8000 reportlink-backend:dev
   ```

6. Verify in a separate PowerShell session:

   ```powershell
   (Invoke-WebRequest http://127.0.0.1:8000/api/docs).StatusCode
   (Invoke-WebRequest http://127.0.0.1:8000/api/openapi.json).StatusCode
   try { Invoke-WebRequest http://127.0.0.1:8000/api/health } catch { [int]$_.Exception.Response.StatusCode }
   ```

   Expected: docs and OpenAPI return 200; the unconfigured scaffold health route returns 503 with its intended JSON body. Stop only the process/container started for this verification. Do not connect a production database.

7. From `backend/`, complete only the approved Task 004.1 minimal configuration, consistent JSON error handling, Ruff configuration and focused initial tests. Then record exact results:

   ```powershell
   python -m ruff check .
   python -m pytest
   ```

8. Update the Task 004.1 report/progress and acceptance checklist with observed evidence. Do not claim that this scaffold check implements any of the 18 planned business operations. Do not start Task 004.2.

The existing Task 004.1 report remains the canonical resume instruction; if this checklist conflicts, follow the current approved roadmap and project instructions.

## 5. Later deployment gates (not Task 004.1)

- [ ] Obtain approved free/no-cost hosting, HTTPS method, ownership, URL and resource limits.
- [ ] Approve and implement Compose services, private networks, database persistence, selected private NLP boundary, frontend and reverse proxy.
- [ ] Define server-side secret custody and environment injection; no secrets in repository, browser, logs or images.
- [ ] Define migration/release strategy, readiness/health checks, logs, backup/restore and rollback.
- [ ] Approve CI runner ownership, access, branch protections and CI/CD secret handling.
- [ ] Run deployment, backup/restore, security, privacy-retention and evaluation tests only against approved isolated infrastructure/data.

These items remain future work; do not provision or deploy infrastructure as part of this checklist.
