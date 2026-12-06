# Checkpoint 09 — Task 005 Authentication and Authorization

**Date:** 2026-12-07

**Status:** Owner-authorized backend implementation and technical verification completed for the scoped operations; formal Task 005 and design acceptance remain pending. This report does not claim instructor approval or overall requirement compliance.

**Checkpoint 09.1 addendum:** The exposed ignored local development database credential noted in this report was rotated. The previous credential was rejected, the existing development data counts were preserved, and the distinct disposable-test credential remained unchanged. Checkpoint 09.1 also documents subsequent authentication hardening and verification. Do not use this historical report's original rotation recommendation as current state; see `CHECKPOINT_09_1_AUTHENTICATION_SECURITY_REVIEW.md`.

## 1. Executive summary

Task 005 adds Argon2id password verification, signed JWT access tokens, database-derived authenticated identity and role checks, a provisional failed-login limiter, and the two authentication operations already in the API contract. Work used synthetic accounts and the isolated loopback PostgreSQL test database. No schema change or migration was needed. The full Pytest suite passed (49 tests); dependency, Ruff, Alembic, and temporary Docker runtime checks passed. No frontend, report-management, or NLP feature was implemented. No files were staged, committed, or pushed.

## 2. Verified scope and subtasks

The implemented production routes are exactly:

| Method and path | Access | Behavior |
|---|---|---|
| `POST /api/v1/auth/login` | Public | Validates and normalizes email, verifies the stored hash, issues an access token, and returns only the public user fields. |
| `GET /api/v1/auth/me` | Bearer token | Validates the token and loads the current user identity and role from PostgreSQL. |

Reusable `get_current_user` and `require_roles(...)` dependencies are available for later protected endpoints. A separate test-only admin probe exercises those dependencies; it is not registered by the production application. The runtime OpenAPI operation list contains only `/api/health` and these two authentication routes.

Public registration, password changes/resets, refresh tokens, logout, server-side revocation, role management, account-status checks, report endpoints, NLP, and frontend behavior remain out of scope. AUTH-05 client expiry behavior and future protected business routes are still planned.

## 3. Authentication design decisions

- **Password storage:** Argon2id via `argon2-cffi`'s high-level `PasswordHasher`. Passwords are not persisted in plaintext; generated hashes include random salts. Malformed hashes fail closed. A dummy hash verification is used for unknown users and malformed stored hashes to reduce obvious account-enumeration timing differences.
- **Local benchmark:** One Argon2id default hash took approximately 127.5 ms in this local environment. This is a single local observation, not a deployment performance guarantee or a formal parameter approval.
- **JWT:** PyJWT with fixed HS256; no algorithm is selected from an untrusted request. The secret is held in `SecretStr`, must be at least 32 UTF-8 bytes, and is never given a development fallback. Production `Settings` rejects a missing, short, or obvious placeholder secret.
- **Claims:** `sub`, `iat`, `nbf`, `exp`, `iss`, `aud`, and `token_use=access` are required. Role and email are deliberately omitted; current role is loaded from the database for each protected request. Signature, fixed algorithm, issuer, audience, expiry, not-before, subject, and token purpose are validated.
- **Lifetime and token lifecycle:** Default lifetime is 3600 seconds, matching the proposed API example. This value remains a draft choice pending formal review. There is no logout endpoint, refresh token, denylist, or immediate revocation. A discarded token remains valid until expiry.
- **Email:** `EmailStr` validates syntax (without DNS deliverability lookups); email is trimmed and lowercased to match the existing user model and normalized unique index. The existing maximum of 254 characters is enforced at the request boundary.
- **Roles:** Only `student` and `admin` values are accepted. The role in a signed token is not trusted; the database is authoritative. Clients cannot self-assign roles because registration/role editing is not exposed.
- **Rate limiting:** A provisional, in-process sliding-window default is 10 failed login requests per source address per 60 seconds, configurable through environment settings. It uses the directly observed request client address, does not trust forwarded headers, does not lock accounts, and resets the count after successful login. This single-process limiter is not a sufficient production control behind multiple workers/proxies; configure an approved shared edge limiter before production.
- **Provisioning:** No production or real student account was created. Tests use synthetic accounts in the disposable test database. Account provisioning remains a future controlled process and is not exposed as an API.

## 4. Dependencies

Added to `backend/requirements.txt` and installed only in the repository virtual environment:

| Package | Version | Purpose |
|---|---:|---|
| `argon2-cffi` | 25.1.0 | Argon2id password hash and verify operations |
| `PyJWT` | 2.15.1 | HS256 JWT issue and validation |
| `email-validator` | 2.4.0 | Pydantic `EmailStr` syntax validation |

Transitive packages were installed by pip. No unrelated dependencies were upgraded. `pip check` and import verification passed.

## 5. Error and response behavior

- Invalid JSON fields, email syntax, extra request fields, and empty passwords return the existing HTTP 400 JSON error envelope; error details identify fields only.
- Unknown account, wrong password, malformed stored hash, unsupported role, missing/invalid/expired/tampered token, wrong signature, and deleted user are rejected with generic HTTP 401 behavior. Unknown and wrong-password login responses are tested for identical status and body.
- A valid user without a required role receives HTTP 403.
- Exhausted failed-login allowance returns HTTP 429 and `Retry-After` through the shared JSON error envelope.
- Missing/unusable database or missing/weak signing configuration fails closed with a sanitized HTTP 503 from auth operations.
- Password hashes and passwords are absent from public response schemas. Existing middleware does not log exception values or stack traces; auth code does not log credentials or complete tokens.

## 6. Role authorization results

The reusable role dependency checks the current database role. PostgreSQL-backed tests verify that a student is denied an admin-only probe and that a token carrying a forged `role=admin` claim is still denied. The probe exists only in the test app. No production business route was added solely to test permissions. Actual report/location/history/detection-log permission behavior remains for the tasks that implement those routes.

## 7. Database and migration results

- No database model, constraint, or migration changed.
- Development database Alembic current: `01ad7aa7c2a5` (head); `alembic check`: no new upgrade operations.
- Disposable test database migration lifecycle: upgrade to head, current check, drift check, downgrade to base, and re-upgrade to head all passed, ending that verification at revision `01ad7aa7c2a5`. The full Pytest fixtures subsequently dropped the disposable test schema; final post-test inspection confirmed the disposable database is empty by design.
- Schema inspection found `users`, `locations`, `reports`, `report_history`, `detection_logs`, and `alembic_version`. Existing `users` columns/indexes were unchanged. Runtime synthetic user was removed after verification.
- No persistent development data was deleted or modified.

## 8. Test results

Commands were run from `backend/` using the repository `.venv`:

| Command | Result |
|---|---|
| `..\.venv\Scripts\python.exe -m pytest tests/test_auth_unit.py tests/test_auth_api.py -q` | 14 passed |
| `..\.venv\Scripts\python.exe -m pytest -q` | **49 passed, 0 failed**, one existing Starlette/AnyIO deprecation warning |
| `..\.venv\Scripts\python.exe -m pip check` | No broken requirements found |
| `..\.venv\Scripts\python.exe -m ruff check .` | All checks passed |
| `..\.venv\Scripts\python.exe -m ruff format --check .` | 29 files already formatted |
| Auth dependency import check | `argon2`, `jwt`, and `email_validator` imports passed |

The 14 focused Task 005 tests cover Argon2id format/salt/verification/malformed hashes; JWT claims, expiry, purpose, tampering and signature; student/admin login; generic wrong/unknown account failure; request validation; malformed stored hash; missing token; user identity; expired/tampered/deleted identity; rate limiting; database-derived role versus a forged token claim; response hash exclusion; and missing database configuration. The remaining 35 tests are the foundation/database suite and settings regression checks. No Pytest test was skipped in the reported run. The 116 planned system cases remain a separate inventory and are not represented as passed.

During final verification, a parallel runner timed out and overlapped a second full run against the single shared disposable test database, causing transient fixture setup/teardown errors. No Python test process remained active afterward. The disposable test database alone was returned to Alembic head, then the focused and full suites were rerun sequentially and passed as recorded above. The persistent development database was not changed.

## 9. Runtime, API contract, OpenAPI, and Docker

- A temporary backend container was built as local image `reportlink-backend:checkpoint09` from the updated production requirements and application package.
- The temporary container bound only to loopback port 8765, joined the existing ReportLink database network, and used only the disposable test database with a generated synthetic user. Health returned 200 with PostgreSQL connected; synthetic login and `/auth/me` succeeded; responses contained no password hash; runtime OpenAPI paths were exactly health, login, and current-user.
- The temporary container, generated temporary environment file, and synthetic user were cleaned up. No other Docker container, image, volume, or network was changed. The built local image remains available for inspection.
- Static `docs/api/openapi.yaml` retains its 18 planned operations. Its document-wide bearer requirement is explicitly overridden for public login; `/auth/me` remains protected. Runtime OpenAPI was inspected through the container. A standalone OpenAPI YAML validator was unavailable in the existing environment (`PyYAML` and `openapi-spec-validator` are not installed); no package was installed for this check.
- The API contract and README were reconciled to show the two auth routes as implemented and other business routes as planned.

## 10. Security and privacy verification

- `.gitignore` excludes `backend/.env`, `.env.*` (while allowing `.env.example`), virtual environments, caches, databases, backups, logs, temporary files, keys, and `/docs/references/`. `git check-ignore` confirmed the local `backend/.env`, `backend/.env.docker`, and private reference directory are ignored. A unique random local `AUTH_JWT_SECRET` was added to ignored `backend/.env`; only its presence/length was verified, and its value was never output.
- Targeted repository scanning found no machine-specific absolute user paths, private-key headers, GitHub token patterns, or JWT-shaped credential matches in eligible source/documentation files. The scan is heuristic, not a complete secret audit.
- Synthetic credentials in tests and explicit placeholders in `.env.example` are not real credentials. No environment file, private reference, backup, production data, or generated test artifact was staged; the staging area remains empty.
- Inventory/link recheck preserved 36 technical requirements, 18 documented API operations, 10 proposed UI screens, and 116 planned test IDs; all 30 README-relative documentation links resolve. These counts are planning/design inventory, not evidence all requirements or tests passed.
- **Disclosure incident:** One earlier inspection command inadvertently emitted the contents of ignored `backend/.env.docker` to tool output. The credential is not repeated in this report. The file remains ignored and uncommitted, and no push/deployment occurred. Rotate that local development database credential before any public sharing because it appeared in the tool transcript.

## 11. Files changed for Checkpoint 09

**Application and tests:**

- Modified: `backend/requirements.txt`, `backend/.env.example`, `backend/app/config.py`, `backend/app/main.py`, `backend/tests/test_config.py`, `backend/tests/test_database_integration.py`, `backend/tests/test_main.py`.
- Added: `backend/app/api/auth.py`, `backend/app/auth/__init__.py`, `backend/app/auth/passwords.py`, `backend/app/auth/tokens.py`, `backend/app/auth/rate_limit.py`, `backend/app/auth/dependencies.py`, `backend/app/schemas/auth.py`, `backend/tests/test_auth_unit.py`, `backend/tests/test_auth_api.py`.

**Documentation:**

- Modified: `README.md`, `docs/api/API_CONTRACT.md`, `docs/api/openapi.yaml`, `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`, `docs/architecture/ROLE_PERMISSION_MATRIX.md`, `docs/architecture/SYSTEM_ARCHITECTURE.md`, `docs/architecture/TECHNICAL_DESIGN_VERIFICATION_MATRIX.md`, `docs/planning/DEVELOPMENT_ROADMAP.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`.
- Added: `docs/progress/TASK_005_PROGRESS.md` and this report.

The pre-existing untracked Task 005 design and plan under `docs/superpowers/` were preserved; they were present before implementation and are not counted as newly created by this checkpoint.

## 12. Task 005 technical acceptance matrix

| Criterion | Evidence | Status |
|---|---|---|
| Implement documented login operation | Synthetic student/admin login, normalization, generic failures and validation tests; Docker runtime request | Technically implemented and verified |
| Implement authenticated current-user operation | Missing, valid, expired, tampered and deleted-user tests; Docker runtime request | Technically implemented and verified |
| Passwords hashed and verified securely | Argon2id hash/verify tests, malformed hash handling, no hash in responses | Technically implemented and verified |
| Signed tokens validated safely | Fixed HS256, required claims, expiry, issuer/audience/purpose, invalid signature/tamper tests | Technically implemented and verified |
| Server-side role checks for student/admin | Database-derived role dependency and forged-role denial in test-only app | Reusable mechanism verified; future business routes not implemented |
| No role escalation from client | Forged role claim does not override database student role | Verified for the implemented dependency |
| Safe request/error envelope and no sensitive response data | Validation/generic failures, response redaction and existing sanitized handlers | Verified for scoped auth routes |
| No unsupported registration/logout/revocation or schema policy | Only two documented auth endpoints; no migration/account creation | Scope preserved; lifecycle decision remains open |
| Formal acceptance and selected auth policy approval | No written approval record provided in this checkpoint | Pending human review |

## 13. Remaining blockers and next action

**Technical/deployment work remaining:** shared production rate limiting; approved signing-key custody/rotation; production configuration validation in the actual host; frontend AUTH-05 expiry clearing/message/redirect; permissions on future business endpoints; broader security testing and CI.

**Human decisions/acceptance remaining:** formal Task 005 and Task 002 design acceptance; token lifetime and logout/revocation semantics; production account provisioning; login rate-limit policy; any privacy/evaluation decisions before real user data. The proposed administrator report-creation decision remains unresolved but does not block these auth routes.

Do not proceed to the next roadmap task until the project owner reviews this evidence and resolves decisions needed by that task. No Task 004.1/004.2 acceptance is inferred. Next recommended action: review the Checkpoint 09 implementation and record Task 005 technical/human acceptance and token/rate-limit decisions; then begin the next authorized API task only within its accepted scope.

## 14. Repository state

The worktree is intentionally modified and unstaged on branch `main`. There are no staged files, no new commit, and no push. Latest baseline remains `61feff7c542365084167bd9e0116037a757604e2`. The existing origin remains configured for the ReportLink GitHub repository. GitHub remote state was not rechecked in this checkpoint; no remote operation was attempted.
