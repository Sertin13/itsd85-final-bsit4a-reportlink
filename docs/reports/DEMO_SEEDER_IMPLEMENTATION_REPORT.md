# Demo Seeder Implementation Report

## Summary

Implemented an explicit, opt-in local demonstration seeder for synthetic ReportLink data. It adds no API routes and is not part of application startup. Its scope is limited to the isolated `reportlink-demo` Docker project. Application runtime configuration remains `APP_ENV=production`; the seeder command receives a process-only development override. NLP processing remains disabled.

## Credential incident and remediation

During a local database connection-driver investigation, a diagnostic command emitted the pre-rotation demonstration database URL in local tool output. No student or administrator login credential was rotated or changed. After the owner explicitly authorized remediation, the affected `reportlink_demo_app` PostgreSQL role password was replaced with a cryptographically generated value and synchronized to the private local demo configuration outside the repository. The old credential was rejected, and the new credential authenticated successfully before recreating only the affected PostgreSQL/backend containers. The existing named data volume was preserved; pre-seed row counts were unchanged. No secret value is recorded here.

The original driver error came from passing a SQLAlchemy dialect URL directly to a lower-level psycopg connection function. The seeder now uses SQLAlchemy `create_engine`/URL parsing, and its failure path emits generic safe messages rather than exception text or database URL content. Database errors and credentials are not included in successful command output.

## Seed behavior

- 11 target accounts (one admin, ten students); two existing targets were reused after role checks without altering their names or password hashes, while nine synthetic student accounts were created.
- 19 target locations; two were reused and 17 created. Distinct building/room pairs permit same-numbered rooms in separate buildings.
- 100 synthetic categorized reports: 40 pending, 35 in progress, 25 resolved, across eight categories.
- Every status has the required valid history path and actor links; the deliberate IT Building / Room 3 group exercises category grouping with six distinct owners.
- The seeder has idempotency/shape checks, collision protection, a PostgreSQL advisory lock, one transaction, safe connection disposal, a no-write `--verify-only` mode, and refuses unsafe settings/database identity/migration state.
- Passwords for the nine new demo students are generated locally and stored in a restricted file outside the repository. Passwords for the existing administrator and student accounts were preserved. No passwords are included in repository files.

The seed data is synthetic and does not constitute NLP evaluation. No detection logs were generated and no real-student-report processing was activated.

## Actual verification

- Credential rotation: affected isolated demo role rotated; old credential rejection and replacement authentication verified. Only demo PostgreSQL/backend containers were recreated, with the named database volume retained.
- Migration/schema: the isolated demo database was brought to Alembic head `a4c9d2e7f130`; drift check passed. Existing users, locations, reports, history, and detection logs were counted before/after migration; migration added no rows.
- Seeder: first run created 9 accounts, 17 locations, and 100 reports; reused 2 accounts and 2 locations. Second run created zero new accounts, locations, and reports. Read-only aggregate verification found 11 users, 20 locations, 103 reports, 188 histories, and zero detection logs. The original three reports and original rows remained.
- Data distribution: seeded reports contain exactly 40 pending, 35 in-progress, and 25 resolved rows; categories are appliance 13, electrical 13, plumbing 13, furniture 12, facility 12, connectivity 12, sanitation 12, others 13. The 100 seeded reports have 10 owners and 19 distinct locations; report timestamps are within the intended recent window and none are future-dated.
- Backend: `pytest -q` — 183 passed. `pytest tests/test_seed_demo.py -q` — 14 passed. The full suite emitted two upstream deprecation warnings (OpenTelemetry logging import and Starlette's `httpx` TestClient integration).
- Backend quality: Ruff lint passed; Ruff format check passed for 53 files; `pip check` reported no broken requirements.
- Frontend: Vitest — 20 passed; Playwright — 5 passed and 1 pre-existing scenario skipped because the optional test-account fixture variables were not configured; ESLint passed; production build passed; `npm audit --audit-level=high` found zero vulnerabilities.
- Runtime: isolated backend and PostgreSQL health checks passed; frontend returned HTTP 200. A browser smoke check against the live frontend verified synthetic student login, student dashboard, role-appropriate navigation, location list availability, and no horizontal overflow at 360, 768, and 1440 pixels. Administrator live sign-in was not exercised because the existing administrator password was preserved and not available to this verification run; frontend mock administrator tests and backend authorization tests remain the available evidence.
- Container builds: backend and production frontend image builds completed; only ReportLink demo services were recreated. NLP stayed disabled.
- Git/security: origin/main was at the recorded starting baseline before implementation. The historical Gitleaks scan had no findings. A whole-directory scan previously produced noisy false positives from ignored virtual environments, caches, and a third-party licensedb. The final staged candidate scan and reachable-history scan both completed with no findings; the staged diff and filenames were reviewed, and whitespace verification passed. Private environment files and password maps remain outside Git; `.gitignore` excludes `.env*`, keys, secrets, backups, logs, caches, dependency/build directories, and `docs/references/`.

## Files in this change

- `backend/app/seed_demo.py` — guarded transactional seed CLI and deterministic synthetic catalogs.
- `backend/tests/test_seed_demo.py` — focused seed safety, distribution, idempotency, history, grouping, and rollback tests.
- `docs/deployment/DEMO_SEED_DATA.md` — local-only operator instructions, safety and verification.
- `README.md` — links and project status reference to local demo seed documentation.
- `docs/planning/DEVELOPMENT_ROADMAP.md` — Task 004 evidence updated without marking acceptance.
- `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md` — D2 evidence updated without formal acceptance.
- `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md` — DB-08 evidence updated; the 116-case inventory remains unchanged.
- This report.

## Remaining limits

The 116-case inventory retains its existing case statuses; seeder tests are supplemental and are not counted as planned cases. Formal Task 004/D2 acceptance remains pending. Existing admin account interactive login was not verified because the password was intentionally preserved. The broad scan's noise limits full-worktree scanner usefulness; the clean staged-only and reachable-history Gitleaks scans provide the publication candidate evidence. No GitHub Actions run for this change is claimed.
