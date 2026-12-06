# Checkpoint 09.1 — Credential Rotation and Authentication Security Review

**Date:** 2026-12-07
**Status:** Credential rotation and scoped security corrections completed; local technical verification passed. Formal Task 005 acceptance and policy decisions remain pending. No push occurred.

## 1. Executive summary

The development database credential accidentally disclosed in Checkpoint 09 tool output was treated as compromised and rotated on the ReportLink-local development PostgreSQL account. Both ignored local configuration files that used that account were updated, the prior credential was rejected by a new connection, the development service remained on its existing named volume, and development row counts were preserved. The disposable test database uses a distinct credential and was not rotated.

The authentication review confirmed safe fixed-algorithm JWT validation, database-derived identity and roles, generic login failures, and secret-free responses. Corrections bound password input to 1–1,024 characters, explicitly set Argon2id parameters, precomputed the dummy password hash before requests, and made login throttling reserve attempts atomically before database and hash work. Focused and full tests, dependency checks, Ruff, Alembic drift checks, and a rebuilt Docker authentication smoke test passed. Task 005 remains pending formal review; this report does not claim instructor approval or full-system compliance.

## 2. Credential exposure containment

- **Incident:** Checkpoint 09 inspection output included the contents of ignored `backend/.env.docker`. No value is reproduced here. Treat the disclosed development database credential as compromised.
- **Affected resource:** ReportLink's local `reportlink-postgres-dev` service, database `reportlink_dev`, role `reportlink`, loopback port 55432, owned by the `reportlink-db` Compose project. No production or unrelated database was affected.
- **Configuration scope:** The same development-role credential was present in ignored `backend/.env` and `backend/.env.docker`. `TEST_DATABASE_URL` and the test role use a distinct credential.
- **Rotation:** A cryptographically secure replacement was generated in memory, applied to the actual PostgreSQL role, and written only to the two ignored local files. Compose synchronized the existing service using the original named volume. No volume recreation or unrelated connection termination occurred.
- **Verification:** A fresh connection using the replacement authenticated as the intended database and role. A fresh connection using the prior credential was rejected. The disposable test database remained reachable with its separate credential.
- **Data preservation:** Before and after rotation, counts matched: users 0, locations 2, reports 0, report history 0, detection logs 0. Existing development records were not modified. The post-rotation verification also confirmed the current development connection and those counts.
- **Git exposure:** The working tree had no staged files before this checkpoint. The local environment files are ignored and absent from the tracked file inventory. Credential scans of eligible repository files found no actual credential; test-only synthetic secrets and explicit placeholders are not production credentials. No push or external deployment occurred.

## 3. Authentication source review and corrections

| Area | Finding and evidence | Checkpoint 09.1 action |
|---|---|---|
| Password hashing | `backend/app/auth/passwords.py` used library defaults implicitly. | Set Argon2id v19 parameters explicitly: memory 65,536 KiB, time cost 3, parallelism 4, salt 16 bytes, hash 32 bytes. Unit tests inspect the encoded hash parameters and verify random salts and password matching. |
| Password request bounds | `backend/app/schemas/auth.py` accepted any non-empty password length. | Set maximum length to 1,024 characters and synchronized the API contract and static OpenAPI schema. Oversized input receives sanitized HTTP 400 without echoing the value. This is a technical input bound, not a password-composition rule. |
| Account-enumeration timing | A lazy dummy Argon2 hash made the first unknown-account request perform hash generation and verification. | Precompute the dummy hash when the auth module loads so unknown-account and wrong-password paths each perform one verification operation after startup. No statistical timing benchmark was run. |
| Login throttling | The previous check-then-record flow allowed concurrent attempts to pass the threshold before failures were recorded; per-client keys were retained after expiry. | Add atomic in-flight reservations before database lookup/password verification, failure/success/cancel completion, and expiry sweeping. Tests exercise concurrency, reset behavior, and stale-key cleanup. |
| Role authorization | Authorization dependencies load the user and current role from PostgreSQL for each protected request; token role claims do not control access. | Extend the test-only probe to verify student denial, same-token access after a database role change to admin, denial after reverting the role, and forged-role denial. The production OpenAPI document excludes the probe. |
| API disclosure | Login and identity responses use the public-user schema. | Verify password hash and plaintext password are absent from responses. No auth credentials are logged by the scoped route code. |

The implementation remains limited to `POST /api/v1/auth/login`, `GET /api/v1/auth/me`, and reusable role dependencies. No registration, account provisioning, logout/revocation, refresh-token, password reset, role-management, report, NLP, or frontend route was added.

## 4. JWT and authorization verification

The access token uses fixed HS256 and requires signature, `sub`, `iat`, `nbf`, `exp`, `iss`, `aud`, and `token_use=access` validation. The subject must be a positive decimal user ID. Tests cover expiry, future timestamps, wrong issuer/audience, HS384 and unsigned algorithm attempts, missing required claims, wrong purpose, tampering, wrong signature key, malformed subject, deleted users, and database role changes. Production configuration rejects absent, short, and obvious placeholder signing keys. Runtime output does not contain stored hashes.

Current lifecycle limitations remain: default expiry is provisionally 3,600 seconds; there is no server-side logout or immediate token revocation, denylist, refresh token, account-status field, or password reset. A deleted account is rejected on the next database-backed request; a role change is observed on the next authorization request. Formal review is still required for selected auth design and token lifecycle.

## 5. Login limiter assessment

The configured default remains 10 failures per source address within 60 seconds. The limiter uses the ASGI client source address and does not trust forwarded headers. A thread lock protects the in-process sliding window and reservations. Expired failures and abandoned reservations are pruned on limiter operations; successful authentication resets that source's failure window. IPv4 and IPv6 are treated as source-address strings supplied by the ASGI server.

This limiter is process-local. Separate workers/replicas do not share state, and a trusted proxy deployment requires explicit source-address configuration. A high volume of distinct active source addresses can still consume process memory during the window; there is no global cap or shared edge control. Do not use this implementation as the only production brute-force control. Production threshold, proxy trust, and shared edge throttling remain open decisions; no Redis or additional service was added.

## 6. Verification results

Commands ran from `backend/` using the existing repository `.venv` unless noted.

| Verification | Result |
|---|---|
| Focused auth tests: `..\.venv\Scripts\python.exe -m pytest tests/test_auth_unit.py tests/test_auth_api.py -q` | 20 passed in the focused run; the PostgreSQL cases ran against the isolated test service. |
| Full backend suite: `..\.venv\Scripts\python.exe -m pytest -q` | 55 passed, 0 failed, 0 skipped; one existing Starlette/AnyIO deprecation warning. |
| `..\.venv\Scripts\python.exe -m pip check` | No broken requirements found. |
| `..\.venv\Scripts\ruff.exe check app tests` | All checks passed after formatting/import correction. |
| `..\.venv\Scripts\ruff.exe format --check app tests` | 26 files already formatted. |
| Development DB connectivity and preservation check | Rotated credential connects to `reportlink_dev` as `reportlink`; counts preserved at 0/2/0/0/0. |
| Alembic development checks | `current` is `01ad7aa7c2a5 (head)`; `alembic check` reports no new upgrade operations. No migration was added. |
| Docker build | `reportlink-backend:checkpoint091` built successfully from the current backend source. |
| Docker runtime against disposable test PostgreSQL | Health/readiness passed; synthetic login and `/auth/me` passed; password hash absent; runtime OpenAPI contains only `/api/health`, login, and current-user paths. Temporary container/env and synthetic test schema were cleaned up. |
| README relative documentation links | Rechecked after this report was added; 31 README-relative documentation links resolve; none are broken. |
| Inventory | 36 distinct technical requirements, 18 API operations, 10 proposed screens, and 116 planned test IDs remain documented. Planned cases are not represented as executed tests. |

An initial Docker smoke attempt ended during health polling because the harness did not tolerate a short-lived connection close while the container started. It created no persistent changes. The subsequent run reached healthy status and completed all runtime requests successfully. Another early disposable-runtime setup used SQLAlchemy's masked URL rendering and failed to authenticate; no database state changed in that attempt. The successful run used the original secret URL only in an access-controlled temporary env file and did not display it.

## 7. Security and privacy checks

- `backend/.env` and `backend/.env.docker` remain ignored; `.env.example` is the tracked placeholder template. Private `docs/references/`, backup patterns, virtual environments, caches, and temporary runtime files remain excluded by ignore rules.
- No environment file, replacement credential, private academic reference, backup, production data, or Docker runtime environment was added to the staged area. At report preparation, no files had been staged.
- The runtime Docker container and temporary env file were removed. Only the existing ReportLink development and disposable PostgreSQL containers remain; unrelated Docker resources were not changed.
- A targeted heuristic scan reviewed 88 eligible tracked and non-ignored candidate files. It found no private-key header, GitHub/AWS token, JWT-shaped credential, or absolute user-machine path. The only database-URI patterns were the explicit placeholders in `backend/.env.example` and synthetic local test fixtures; no actual credential was found. No dedicated secret-scanning executable is installed, so this is not a guarantee against every secret format.
- The previous credential value was not recovered or repeated for scanning. Its source file was ignored and unstaged, its configured database role was rotated, and post-rotation authentication with the replacement succeeded while the prior credential was rejected.

## 8. Files changed or created

**Authentication implementation and tests:** `backend/app/auth/passwords.py`, `backend/app/auth/rate_limit.py`, `backend/app/api/auth.py`, `backend/app/schemas/auth.py`, `backend/app/config.py`, `backend/app/main.py`, `backend/requirements.txt`, `backend/tests/test_auth_unit.py`, `backend/tests/test_auth_api.py`, `backend/tests/test_config.py`, `backend/tests/test_database_integration.py`, and `backend/tests/test_main.py`; plus placeholder-only `backend/.env.example`.

**Documentation:** `README.md`; `docs/api/API_CONTRACT.md` and `docs/api/openapi.yaml`; `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`, `ROLE_PERMISSION_MATRIX.md`, `SYSTEM_ARCHITECTURE.md`, and `TECHNICAL_DESIGN_VERIFICATION_MATRIX.md`; `docs/planning/DEVELOPMENT_ROADMAP.md`, `REQUIREMENTS_TRACEABILITY_CROSSWALK.md`, and `REQUIREMENTS_TRACEABILITY_MATRIX.md`; `docs/progress/TASK_005_PROGRESS.md`; the Checkpoint 09 implementation report; and this report.

The pre-existing untracked plan and design spec under `docs/superpowers/` were preserved and excluded from the authentication commit as unrelated files. Ignored local environment files were preserved and not staged.

## 9. Task 005 technical readiness

| Criterion | Evidence | Status |
|---|---|---|
| Existing login and current-user operations | PostgreSQL tests and Docker runtime smoke test | Technically verified |
| Argon2id hashing and input bound | Parameter extraction, password tests, oversized-input 400 | Technically verified |
| JWT claim and signature validation | Invalid algorithm/claim/time/signature tests | Technically verified |
| Current-database role authorization | Student/admin role changes, forged claim denial | Reusable dependency verified; future business routes pending |
| Limiter concurrency/expiry | Atomic-reservation concurrency and cleanup unit tests | Technically verified for one process |
| Runtime/config/security redaction | Docker test DB runtime, generic failures, no password hash in responses | Technically verified for scoped routes |
| Formal Task 005/design acceptance | Not supplied | Pending; no acceptance is inferred |

**Verdict:** Task 005 scoped technical work is ready for human technical review, but the task is not formally accepted and production deployment is not ready.

## 10. Decisions and next roadmap task

Still unresolved: access-token duration; server-side logout/revocation policy; whether refresh tokens are needed; student/admin account provisioning; password-reset policy; approved production login throttling and key custody; frontend expired-session clearing/message/redirect behavior; and formal Task 005 design acceptance. The 3,600-second expiry and process-local limiter remain provisional implementation choices.

The next roadmap task is **Task 006 — Report CRUD**. Before report creation permissions are implemented, obtain the unresolved administrator report-creation decision. Task 006 also needs a settled request/response contract; verified user identity and owner checks; allowed location references; report status defaults; transactional report/history behavior; student-owner and admin retrieval permissions; pagination/filter limits as applicable; and synthetic tests for validation, ownership, transaction rollback, and authorization. Account provisioning affects real-user usability and demo setup but does not block synthetic implementation tests. No Task 006 endpoint was started here.

## 11. Git and publication state

The latest baseline remains `61feff7c542365084167bd9e0116037a757604e2` on branch `main`, with origin set to the ReportLink GitHub repository. Local GitHub noreply author and committer identities were verified without printing contact details. The remote branch listing returned no refs at the time of this check. No push occurred. The intended local commit is authorized only for the reviewed Task 005 implementation and documentation; pre-existing `docs/superpowers/` plan/spec files are excluded. The actual commit hash and final status are recorded in the final checkpoint response, not in this self-referential report.

Public push readiness remains **NO** until formal Task 005/design review, outstanding auth policies, and the public-disclosure review are addressed. Do not begin the next roadmap task within this checkpoint.
