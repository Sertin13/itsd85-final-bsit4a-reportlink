# Pre-Implementation Gate Checklist

**Status:** Prepared for review; see the Checkpoint 08 addendum below for current implementation status. The owner reports instructor proposal approval; written decision evidence was not supplied for independent verification. No institutional privacy approval is represented. Checklist completion must be supported by dated evidence; a checked technical item does not imply instructor acceptance.

## 1. Proposal approval and project decision gates

The official guideline requires instructor approval of the proposal before the team can receive development credit. The project owner reports instructor approval and has authorized isolated Task 004.1 and Task 004.2 foundation work; written approval evidence was not supplied and is not claimed as independently verified.

| Gate | Status | Applies before |
|---|---|---|
| Instructor proposal decision | Owner-reported approved; no written decision or revision is recorded here | Development credit and any scope departure. The owner-authorized local foundation work may proceed on this report. |
| Task 001 requirements review | Crosswalk prepared; internal acceptance remains pending | Declaring Task 001 complete; it does not block independent Task 004.1 foundation work. |
| Task 002 design review | Design package prepared; internal acceptance and several design decisions remain pending | Declaring Task 002 complete and implementing features that depend on those decisions. |
| Task 003 foundation review | Foundation documentation prepared; acceptance remains pending | Declaring Task 003 complete; setup/runtime evidence can now be generated rather than serving as its prerequisite. |
| NLP topology / T3 interpretation | Pending instructor confirmation under `AGENTS.md` | Before NLP integration (later Task 009). |
| Administrator report creation | Proposed student-only policy; unresolved | Before implementing report creation authorization. |
| Authentication/token lifecycle | JWT/Argon2 proposed; logout/revocation unresolved | Before authentication implementation (Task 005). |
| Detection-log retention | Proposed schedule unapproved | Before retaining linkable real data or implementing retention/deletion. |
| Privacy and evaluation | Synthetic local development permitted; respondent consent/anonymization required for user evaluation | Before collecting real personal data or conducting user evaluation. Apply any actual institutional review rules; no undocumented approval process is inferred. |
| Hosting / CI/CD | Host and ownership undecided | Before deployment and public evaluation. |

**Scope condition:** Continue only within owner-authorized foundation scope. Task 004.2 database foundation has been implemented as documented in Checkpoint 08; do not mark Tasks 001-003 or Task 004.1/004.2 accepted without review. Use synthetic data. Do not implement features with unresolved policy dependencies, collect real evaluation data, or deploy without applicable decisions.

## 2. Technical design prerequisites (for the relevant feature; not all Task 004.1 entry gates)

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

## 3. Environment prerequisites (Task 004.1 local setup)

The following table records the Task 004.1 setup state at that checkpoint; Task 004.2 Docker/PostgreSQL and verification status is recorded in the Checkpoint 08 report.

| Check | Current state | Required before Task 004.1 verification |
|---|---|---|
| Python | 3.11.9 used for Task 004.1 | Host verification used Python 3.11; container uses 3.12 |
| Isolated environment | Repository `.venv` exists and is ignored | Retain local environment; never install globally |
| Python packages | Existing development requirements installed | `pip check` and imports passed; requirements manifests unchanged |
| Docker | Engine reachable; local image built and checked | Docker foundation verification passed; deployment remains later |
| Node/npm | Node/npm installed; no frontend manifest/app | No frontend install/build in Task 004.1 |
| Secrets/config | No `.env.example` or application config; README says no template needed before config design | Keep secrets out of tracked files; define an example template only when configuration is designed |
| Worktree | Checkpoint 04-06 docs remain uncommitted | Preserve all existing files; verify `git status` before/after; stage only authorized docs when requested |

Checkpoint 06.1 had not executed setup. Checkpoint 07.2 completed the authorized setup and verification; see the dated environment update for actual results.

### Isolated Python setup (repository root, after gates)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements-dev.txt
python -m pip check
python -c "import fastapi, uvicorn, sqlalchemy, alembic, psycopg, pydantic_settings, pytest, pytest_cov, httpx"
```

If a later accepted design requires additional JWT/Argon2 libraries, add approved direct dependencies within that later authorized implementation task. Do not edit manifests during this setup.

## 4. Exact Task 004.1 resume sequence

1. The project owner reports proposal approval and has authorized Task 004.1 foundation work. No written decision was supplied for independent verification. Task 001-003 reviews remain pending and do not block independent foundation scope.
2. Re-read `AGENTS.md`, this checklist and `docs/progress/TASK_004_PROGRESS.md`; inspect `git status` and preserve unrelated work.
3. The isolated setup and Task 004.1 foundation verification are complete. Detailed results are in the Checkpoint 07.2 report and environment record.
4. Future image builds use the following command when Docker is available:

   ```powershell
   docker info
   docker build -t reportlink-backend:dev -f backend/Dockerfile backend
   ```

5. A prior Checkpoint 07.2 loopback container verification passed. For future rechecks, bind to loopback only:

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

7. Task 004.1 minimal configuration, consistent JSON error handling, Ruff configuration and focused initial tests are implemented. Re-run focused verification from `backend/` when needed:

   ```powershell
   python -m ruff check .
   python -m pytest
   ```

8. Keep reports current. The scaffold does not implement the 18 planned business operations. Task 004.2 database foundation is now implemented under owner authorization; see the Checkpoint 08 report. Do not begin authentication/report/NLP or later roadmap tasks without their applicable scope and approvals.

The existing Task 004.1 report remains the canonical resume instruction; if this checklist conflicts, follow the current approved roadmap and project instructions.

## 5. Later deployment gates (not Task 004.1)

- [ ] Obtain approved free/no-cost hosting, HTTPS method, ownership, URL and resource limits.
- [ ] Approve and implement Compose services, private networks, database persistence, selected private NLP boundary, frontend and reverse proxy.
- [ ] Define server-side secret custody and environment injection; no secrets in repository, browser, logs or images.
- [ ] Define migration/release strategy, readiness/health checks, logs, backup/restore and rollback.
- [ ] Approve CI runner ownership, access, branch protections and CI/CD secret handling.
- [ ] Run deployment, backup/restore, security, privacy-retention and evaluation tests only against approved isolated infrastructure/data.

These items remain future work; do not provision or deploy infrastructure as part of this checklist.

## Checkpoint 08 status update (2026-12-06)

The project owner authorized Task 004.2. Its SQLAlchemy models, initial migration, isolated PostgreSQL test environment, synthetic location seed, database readiness endpoint, and focused verification are documented in `../reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md`. Technical implementation is ready for human review; formal Task 004.2 and Task 004.1 acceptance remain pending. Tasks 001–003 remain in progress. No later task, production system, real-data evaluation, or deployment was started.
