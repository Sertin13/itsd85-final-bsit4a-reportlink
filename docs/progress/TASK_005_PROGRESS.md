# Task 005 Progress — Authentication and Authorization

**Status:** Backend implementation in progress pending technical report review and formal human acceptance. Owner-authorized implementation work is recorded separately from academic/design approval. Last updated: 2026-12-07 (Checkpoint 09.1).

## Verified scope

Task 005 implemented only the two existing API-contract operations:

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

It also adds reusable student/admin authorization dependencies for later protected business routes. There is no public registration, account/role management, password change/reset, refresh-token operation, logout route, token revocation store, account-status field, report API, NLP, or frontend implementation. No user-model change or Alembic migration was required. Synthetic user records were used only in the disposable test database and removed after runtime checks.

## Implementation and decisions

- Pinned `argon2-cffi==25.1.0`, `PyJWT==2.15.1`, and `email-validator==2.4.0`; installed only in the repository `.venv`.
- Passwords use explicit Argon2id v19 parameters: 65,536 KiB memory, 3 iterations, parallelism 4, 16-byte salt, and 32-byte hash. The local single-hash benchmark measured about 128 ms; performance may differ on deployment hardware.
- Login password input is bounded to 1–1,024 characters. This is a resource/input bound, not a password composition requirement.
- Access tokens use fixed HS256, a server-side signing secret of at least 32 bytes, required `sub`, `iat`, `nbf`, `exp`, `iss`, `aud`, and `token_use=access` claims, and no role/email claims. The 3600-second default matches the draft API example and remains subject to formal design review.
- Production configuration rejects a missing, short, or obvious placeholder signing key. Development has no signing-key fallback; authentication is unavailable until a local key is configured outside tracked files.
- A unique random local signing key is configured only in ignored `backend/.env`; its value is not recorded in repository documentation.
- Email syntax is validated and normalized with the existing trim/lowercase database rule. Generic login failure behavior avoids distinguishing unknown accounts, wrong passwords, malformed password hashes, and unsupported roles.
- A provisional process-local limiter defaults to 10 failed attempts per client source address per 60 seconds. It atomically reserves attempts before database/password work, releases reservations on service errors, resets failures after success, and prunes expired state. It does not trust forwarded headers and is not sufficient by itself behind multiple workers/proxies; production needs an approved shared edge limiter.
- Current identity and role are loaded from PostgreSQL for each protected request. There is no immediate server-side logout/revocation; a discarded token remains valid until its expiry.
- Account provisioning, token lifetime/revocation, rate-limit threshold and production control remain pending review. No password composition rule or public account-creation behavior was invented.

## Verification evidence

Checkpoint 09 and 09.1 reports record exact commands and results. At the latest checkpoint run:

- Full backend Pytest suite: 55 passed, 0 failed, 0 skipped, 1 existing Starlette/AnyIO deprecation warning (Checkpoint 09.1).
- Focused Task 005 tests: 20 passed in the Checkpoint 09.1 run (password/JWT utility and PostgreSQL API/authorization tests).
- `pip check`: passed; required auth dependency imports passed.
- Ruff lint and format check: passed.
- Development DB Alembic current/check: head `01ad7aa7c2a5`, no drift.
- Disposable test DB: migration upgrade, drift check, downgrade to base and re-upgrade passed, ending at revision `01ad7aa7c2a5`. The full Pytest fixture teardown subsequently emptied this disposable database; its post-test schema is empty by design.
- Docker backend image build and temporary loopback runtime passed; health, PostgreSQL readiness, synthetic login, `/auth/me`, response redaction and runtime OpenAPI path inventory were verified. The temporary container, env file and synthetic user were cleaned up.
- No auth migration was created. No application tests were added for future report routes or browser session behavior.

## Acceptance evidence map

| Planned case | Task 005 evidence | Status |
|---|---|---|
| AUTH-01 | Synthetic student login | Executed |
| AUTH-02 | Synthetic administrator login | Executed |
| AUTH-03 | Wrong password produces generic 401 | Executed |
| AUTH-04 | Missing bearer on `/auth/me` produces 401 | Executed |
| AUTH-05 | Expired token rejected by API | Partial; client clearing/message/redirect not implemented |
| AUTH-18 | Student and forged role claim denied by test-only admin route | Executed for reusable backend dependency |
| AUTH-19 | Login/current-user responses exclude password hash | Executed |
| Other AUTH cases | Depend on report, location, status, NLP, logging, or frontend work | Planned |

The planned 116-case system inventory remains unchanged and is not a count of passed tests. Requirements B3/B4 and Q4 have partial Task 005 implementation evidence; they are not fully accepted or complete systemwide. The role matrix, crosswalk, traceability matrix, API contract, static OpenAPI notes, ADR register, roadmap, and README were reconciled to this evidence.

## Remaining blockers and resume guidance

- Formal academic/design acceptance for selected Argon2/JWT and token-lifecycle behavior is still pending; implementation results do not imply instructor approval.
- Confirm an acceptable token expiry/logout-revocation lifecycle and production signing-key custody.
- Confirm a production login-throttling policy and shared edge limiter before deployment.
- Account provisioning must be approved and implemented through a controlled future process; no production admin or real student account exists from this task.
- The previous Checkpoint 09 inspection disclosed an ignored local development database credential in tool output. The shared development role credential was rotated in Checkpoint 09.1, the previous credential was rejected, the ignored local configs were updated, the disposable test credential was confirmed distinct, and development table counts were preserved. No push or external deployment occurred.
- AUTH-05 browser expiration handling remains for the frontend task. Protected business-route permissions remain for their respective API tasks.
- The proposed administrator report-creation policy remains unresolved and must be decided before report creation authorization is implemented.

See `../reports/CHECKPOINT_09_1_AUTHENTICATION_SECURITY_REVIEW.md` for the focused security review, credential-rotation evidence, and current verification outcomes.

Do not add registration, logout/revocation, report, NLP, or frontend functionality as part of this progress record. Review the Checkpoint 09 report and acceptance evidence before starting a dependent roadmap task. No files were staged, committed, or pushed.
