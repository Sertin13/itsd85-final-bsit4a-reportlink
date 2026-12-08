# Checkpoint 17 — Task 013 Full-Stack Integration Report

**Baseline:** Started from `ef18bd74e7f64185a809c2167f68fc461efeae12`.

**Outcome:** Selected synthetic student and administrator workflows passed through the actual local frontend, FastAPI backend and disposable PostgreSQL test database. This is implementation evidence, not formal acceptance, production readiness, real-data NLP evaluation or accessibility certification.

## Credential remediation

Checkpoint 16 accidentally emitted a local environment file. The affected values were identified by inspecting the ignored local environment configuration and secret metadata; this report intentionally contains no values, tokens, hashes, or environment-file contents.

- Rotated the PostgreSQL passwords for the isolated `reportlink` development role and `reportlink_test` disposable test role at their respective PostgreSQL instances.
- Added role-specific SCRAM authentication entries for the two isolated containers so connections from the Docker bridge authenticate against the rotated passwords. Both containers remain mapped to loopback host ports; unrelated containers were not changed.
- Generated a replacement JWT signing secret using Python's cryptographic `secrets` module and synchronized the ignored `backend/.env` and `backend/.env.docker` settings that require it.
- Verified the superseded DB passwords are rejected and the replacement passwords authenticate over SCRAM. Verified a token signed with the superseded JWT key is rejected under the replacement key.
- Confirmed the development database retained its existing two location rows and otherwise unchanged table counts. The initially empty disposable test database was used only for synthetic test fixtures.
- Confirmed both local environment files remain ignored. No values were printed during remediation or verification.

Credential scope is limited to these local development/test resources. No production credentials or systems were accessed. The local `pg_hba.conf` edits are confined to the two ReportLink PostgreSQL containers and were not committed as repository files.

## Implemented integration evidence

The student and administrator interfaces were exercised against actual supported APIs. NLP remained disabled; duplicate handling exercised the documented graceful fallback and did not invoke the private NLP service or use real student reports.

The full-stack browser scenario verified:

- Student and administrator login and role-appropriate navigation.
- Required-field validation, report creation, and owner editing of a pending report.
- NLP-disabled submission fallback and advisory behavior.
- Cross-user report and history reads return not-found without disclosing report descriptions; student detection-log reads are forbidden.
- Administrator status transition and corresponding student-visible history.
- Administrator location create/edit/delete and conflict when deleting a referenced location.
- Administrator detection-log viewing, empty student dashboard state, and client logout/notice after a protected API returns 401.
- No horizontal overflow on sampled student dashboard, administrator queue and detection-log screens at 360, 768 and 1440 CSS pixels.

The browser test seeds only synthetic records in the disposable test database. The test runner disables NLP and is local-only.

## Verification results

Commands: backend `python -m pytest`; frontend `npm test`, `npm run lint`, `npm run build`, and `npm run test:e2e` (the live API scenario was enabled only by the local synthetic-data runner); dependency review `npm audit --audit-level=low`; backend quality `ruff check .`, `ruff format --check .`, `pip check`, and `alembic check`. The test runner used the isolated test database and redacted its generated fixture credentials from output.

| Check | Result |
|---|---|
| Backend Pytest | 132 passed; one existing Starlette/AnyIO deprecation warning |
| Frontend Vitest | 19 passed |
| Playwright | 6 passed (four existing administrator UI scenarios, one student UI scenario, one live full-stack scenario) |
| Frontend lint | Passed |
| Frontend production build | Passed |
| Ruff lint and format check | Passed |
| `pip check` | Passed; no broken requirements |
| `npm audit --audit-level=low` | Passed; zero vulnerabilities reported |
| Alembic drift (`alembic check`) | Passed; no new upgrade operations detected |
| Schema inspection | Expected six tables present: `alembic_version`, `users`, `locations`, `reports`, `report_history`, `detection_logs` |
| Docker Compose configuration | Database and NLP test compose files parsed successfully; existing isolated DB containers healthy, host-bound to loopback |
| Git whitespace | `git diff --check` passed; the staged candidate is checked again before commit |

The full Pytest run occurred after credential rotation and before the disposable E2E fixture seeding. Backend source was not changed afterward. The final frontend suites ran after the browser-test changes. Database drift check was run against the disposable test schema after the integration flow.

## UI quality and accessibility

Added an assertion that keyboard focus on the login email input has a visible solid outline. Sampled layouts at mobile, tablet and desktop widths showed no horizontal overflow on three representative screens. Key foreground/background pairs were measured at or above 4.5:1, including primary button text and common status/error text.

This was a focused check, not a complete WCAG audit. Full screen-by-screen keyboard and assistive-technology coverage, automated accessibility scans, and all component contrast combinations remain unverified. No accessibility certification is claimed.

## Scope and test traceability

The repository still documents 36 technical requirements, 18 API operations, 10 proposed screens and 116 planned test cases. Inventory verification counted 98 API/backend/role/deployment cases in crosswalk section 5 plus 18 UI cases in section 4, for 116 total. The executed results above are not the full 116-case inventory. The live scenario provides evidence for selected cases concerning login, report submit/edit, authorization/ownership, status/history, location CRUD/conflict, logs, fallback and responsive behavior. Requirements crosswalk rows were updated to describe this bounded evidence; cases with full acceptance criteria not exercised remain partial or pending.

## Security and disclosure review

- Scanned all currently tracked files and reachable Git history for private-key blocks, JWT-shaped values, AWS access-key patterns, credential assignments and credential-bearing database/web URLs without printing matches. No private-key, JWT-shaped or AWS-key findings occurred in reachable tracked history. Credential-assignment and URL patterns resolved to expected test fixtures, variable names, example configuration or synthetic URLs; no actual credential value was emitted or included in the reviewed commit candidate.
- Verified ignored environment files are not tracked or staged. Private academic references, backups, local credentials, `.venv`, generated build output and temporary E2E runner artifacts are excluded from the commit candidate. Separate unreferenced local Git objects contain secret-shaped historical/test material but are not reachable from any ref and will not enter the commit or a normal push; affected DB/JWT credentials were rotated and their prior values rejected. No object cleanup or history rewrite was performed.
- The candidate consists only of reviewed Task 013 source test additions and documentation. No production application implementation or dependency manifest was changed in this checkpoint.
- No push was performed.

## Remaining decisions and blockers

- Formal Task 013 acceptance remains pending.
- The separate-container NLP topology is owner-reported as instructor-approved; independent written approval evidence was not verified. NLP stayed disabled for this checkpoint.
- Written privacy/data-flow approval for real-report processing, detection-log retention and approved NLP evaluation procedure/dataset remain outstanding. Do not activate NLP for real student reports or claim accuracy metrics.
- Formal acceptance of earlier tasks, full 116-case execution, full accessibility verification, hosting, CI/CD and deployment remain open. No unsupported report deletion or account management was added.

## Files reviewed for this checkpoint

- `frontend/e2e/full-stack.spec.ts` — live synthetic full-stack integration scenario.
- `frontend/e2e/student.spec.ts` — visible keyboard-focus regression assertion.
- `README.md` — current status, results and documentation links.
- `docs/planning/DEVELOPMENT_ROADMAP.md` — Task 013 evidence and remaining gates.
- `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md` and `REQUIREMENTS_TRACEABILITY_MATRIX.md` — bounded coverage evidence.
- `docs/progress/TASK_013_PROGRESS.md` — task status.

## Next roadmap task

Task 014 — Automated testing and security audit. It should close agreed coverage/security gaps and preserve outstanding privacy, retention and evaluation approvals as explicit gates. Do not infer Task 013 formal acceptance from these technical results.
