# Checkpoint 08.1 — Database Foundation Review

**Date:** 2026-12-07
**Scope:** Review and correction of Task 004.2 database foundation.
**Human acceptance:** Pending. This report records technical evidence only.

## 1. Review summary

Reviewed the Task 004.2 scope and acceptance evidence against `AGENTS.md`, the roadmap, database design, ERD, Task 004 progress, and Checkpoint 08 implementation report. Work remained within the authorized SQLAlchemy/PostgreSQL foundation. No authentication endpoints, report-management endpoints, NLP processing, frontend work, or later roadmap task was started.

The review found and corrected two database defects:

1. ORM normalization trimmed location strings, but direct SQL could insert padded values that bypassed the ORM. Added PostgreSQL CHECK constraints in follow-up revision `01ad7aa7c2a5`.
2. Deleting an ORM-loaded `Report` attempted to set loaded history foreign keys to NULL before PostgreSQL could apply `ON DELETE CASCADE`. Parent relationships now delegate delete handling to the configured database referential actions. Regression coverage verifies `RESTRICT`, `CASCADE`, and `SET NULL` through both SQL and ORM paths.

Additional focused hardening applies a transaction-local 2-second timeout to readiness SQL, verifies ORM `updated_at` behavior and connection/session cleanup, tests synthetic seed rollback, and ensures test migrations fail closed unless they target the dedicated loopback test identity.

## 2. Implemented schema and relationship review

The five application tables remain `users`, `locations`, `reports`, `report_history`, and `detection_logs`. The initial revision `b3da3d075c7c` creates the baseline schema; follow-up revision `01ad7aa7c2a5` adds the two location trim constraints. Existing FK actions and indexes match the documented design:

| Area | Verified behavior |
|---|---|
| Users | Identity BIGINT PK; normalized unique email index; role CHECK; required name/hash/role/timestamps |
| Locations | Identity BIGINT PK; unique `(building, room)`; ORM trims values; DB rejects leading/trailing whitespace; comparison remains case-sensitive |
| Reports | Required user/location FKs with `RESTRICT`; supported status CHECK; indexes for user, location/status and creation time |
| ReportHistory | Required report/user FKs; report deletion `CASCADE`; actor deletion `RESTRICT`; allowed status checks and report/timestamp index |
| DetectionLogs | Required user FK with `RESTRICT`; nullable report FK with `SET NULL`; score/threshold range and duration checks; user/report/timestamp indexes |
| Timestamps | Timezone-aware timestamps with database defaults; ORM updates refresh `updated_at`; no database trigger is defined |

## 3. PostgreSQL isolation and migration evidence

The development target was verified as `reportlink_dev` / `reportlink` at loopback port 55432, mapped to the healthy `reportlink-postgres-dev` service and its existing named volume. It was not reset or downgraded. It was upgraded additively to revision `01ad7aa7c2a5`; `alembic check` found no drift. PostgreSQL inspection confirmed both location CHECK constraints and the two existing synthetic sample locations.

The test target was verified immediately before migration operations as `reportlink_test` / `reportlink_test`, `127.0.0.1:55433`, mapped to healthy `reportlink-postgres-test` with in-container tmpfs storage. The Alembic environment and Pytest fixture validate the dedicated test username as well as loopback host, port and database name. The disposable test database was rebuilt from its tmpfs state after a previous failed round trip had left a stale revision marker from an empty draft migration; no dev database data was affected.

Against the clean disposable test target, the following passed:

- Upgrade from base to initial revision `b3da3d075c7c`.
- Upgrade to follow-up head `01ad7aa7c2a5`.
- Repeated upgrade at head.
- Downgrade one revision to `b3da3d075c7c`.
- Re-upgrade to `01ad7aa7c2a5`.
- A synthetic location inserted at the initial revision remained present after follow-up upgrade, downgrade and re-upgrade.
- `alembic check` with no new operations.
- Post-test restoration to head after the test fixture cleaned its schema; all five application tables and `alembic_version` were present.

No production database was accessed. No persistent development migration was downgraded. The development service uses its named volume; the test service uses tmpfs. Test and development connections have distinct database users and separate passwords in ignored local environment configuration; values are not included here.

## 4. Regression and verification results

The final full backend command was `python -m pytest -q` from `backend/` using the existing virtual environment:

| Check | Result |
|---|---|
| Full Pytest suite | **33 passed**, 1 third-party Starlette/AnyIO TestClient deprecation warning |
| Existing Task 004.1 foundation tests | 14 passed as part of the full suite |
| Database/foundation regression tests | 19 passed as part of the full suite |
| `ruff check .` | Passed |
| `ruff format --check .` | Passed; 20 Python files checked |
| `python -m pip check` | Passed; no broken requirements |
| Test and development `alembic check` | Passed; no schema drift |
| Local Uvicorn runtime | `/api/health` returned HTTP 200, healthy/connected, version `development`; `/api/docs` returned HTTP 200 via Python `httpx` |
| Docker | Both PostgreSQL services were healthy; backend image `reportlink-backend:checkpoint081` built successfully. The new image was not separately launched in this checkpoint; Checkpoint 08 recorded an earlier backend container runtime check. |
| Whitespace, docs and privacy checks | See sections 5 and 6 below |

The test suite exercises PostgreSQL persistence, direct-SQL and ORM referential behavior, normalized uniqueness, FK and CHECK constraints, transaction rollback and cleanup, timestamp defaults/update, seed idempotency/rollback, bounded health-readiness SQL, and healthy/unhealthy API responses. The 116 planned system test cases remain a planning inventory; 33 executed backend tests do not indicate completion of that inventory.

The official B8 health response returns status, configured version and database connectivity. Locally the configured version is `development`; the production mechanism for injecting the deployed commit ID has not been verified. Do not claim deployment-level B8 completion.

## 5. Documentation and traceability updates

Updated the database design and ERD to include database-level location trim checks and current migration evidence; updated ADR-07 with the follow-up integrity decision; updated DB requirement crosswalk rows; corrected the requirements matrix’s test totals and evidence links; and updated the roadmap and Task 004 progress with current test and migration status. Checkpoint 08 remains the historical record of the initial implementation; this review report is the current evidence source.

Rechecked the documented inventories: **36 unique technical requirements, 18 API operations, 10 proposed UI screens, and 116 planned test cases**. README local documentation links were verified to resolve. Changed Markdown files were checked for balanced fenced code blocks and trailing whitespace.

## 6. Security and privacy review

- Private academic references remain under the ignored `docs/references/` path and are not included in the reviewed commit candidates.
- Local development/test environment files, credentials, private keys, backups, virtual environment, caches and generated artifacts remain ignored and untracked.
- Test credentials are distinct from development credentials; the test service uses its own PostgreSQL identity. Credential values are deliberately omitted.
- Database URLs remain `SecretStr`; SQLAlchemy hides parameters; health responses expose no connection details.
- Synthetic test values use `.test` addresses and non-usable hash placeholders. No production data was queried or used.
- Review found no personal machine path or live credential in the newly authored report/docs or reviewed implementation candidates. Documentation examples containing credential field names remain illustrative, not live values.
- No dependencies were installed or manifests changed. The existing `.venv` was used.

## 7. Task 004.2 acceptance assessment

**Technical readiness:** The database foundation is technically ready for human review. All Task 004.2 implementation and local verification work authorized in this checkpoint is complete.

**Formal acceptance:** Pending. No instructor or project-owner acceptance is fabricated or implied by the technical evidence.

Remaining limitations include service-level report/history transactions, auth/authorization, real detection-log generation and retention, production commit-version injection, backup/restore, deployment/hosting/CI/CD, production privacy evaluation, and formal human acceptance. These remain outside the database foundation or need their own decisions and later tasks.

## 8. Next roadmap task and prerequisites

The next numbered task is **Task 005 — Authentication and authorization**. It has not started. Before implementing it, resolve or record the feature decisions already identified in the planning documents: password-hash library and parameters; JWT/session approach, signing algorithm and key rotation; token lifetime and logout/revocation semantics; account provisioning/self-registration policy; role permissions; admin report-creation policy where it affects role behavior; and the associated 400/422, rate-limit and negative authorization contracts. Keep signing secrets server-side. Formal Task 004.2 review should also be recorded before advancement under the project checkpoint process.

No push, publication, or public deployment was performed.
