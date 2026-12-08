# Task 014 — Automated Testing and Security Audit Progress

**Status:** In progress; Checkpoint 19 added and verified local packaging, synthetic browser integration, and focused regression coverage. Formal task acceptance remains pending.

## Completed through Checkpoint 19

- Added fail-closed disposable PostgreSQL test database URL and runtime identity verification.
- Added 26 regression tests for missing/invalid/mismatched configuration, exact disposable port, the narrowly allowlisted Compose test host, database marker, role privileges, session-start fallback and unsafe identity.
- Added two SQL-like search regression tests and a frontend test that markup-like report content is rendered as inert text.
- Added a synthetic E2E seed tool that checks test mode, exact database URLs, database marker/owner/restricted role and migration head before any writes.
- Updated database Compose/init configuration to mark disposable test databases and clear the marker on development databases.
- Ran backend Pytest: 163 passed; Vitest: 20 passed. Playwright's six tests passed in two full runs: one with NLP fallback and one with the private NLP service explicitly enabled for synthetic data.
- Ran frontend lint/build, Ruff lint/format, `pip check`, backend and NLP `pip-audit`, npm audit, Alembic migration/drift checks, Docker builds and local Compose health/routing/persistence checks.
- Remediated reported Python dependency vulnerabilities in the clone: FastAPI/Starlette and pytest pins updated; clone-local pip/setuptools upgraded. Regenerated the static OpenAPI snapshot from runtime schema and reverified it with the full backend suite.
- Updated the 116-case crosswalk evidence summary and README/roadmap status. Current case-level totals are 80 executed/evidenced, 19 partial, 15 planned, and 2 deferred. Case-by-case evidence and limits remain in the crosswalk.

## Evidence and limitations

See [`CHECKPOINT_19_DOCKER_PACKAGING_REPORT.md`](../reports/CHECKPOINT_19_DOCKER_PACKAGING_REPORT.md) and the prior [`CHECKPOINT_18_TASK_014_TESTING_AND_SECURITY_AUDIT_REPORT.md`](../reports/CHECKPOINT_18_TASK_014_TESTING_AND_SECURITY_AUDIT_REPORT.md). The updated crosswalk totals are not a claim that all 116 tests passed; partial/planned/deferred cases remain open.

Dedicated secret scanners remain unavailable; Checkpoint 19 repeated secret-safe source/configuration and image checks using targeted scans and ignore/tracked-file review. This fallback is not equivalent to a dedicated secret scanner or a complete historical binary-object scan. Accessibility review remains sampled and is not a WCAG or assistive-technology audit.

## Outstanding

- Complete or formally disposition the remaining 36 partial/planned/deferred inventory cases.
- Add CI security/test gates after CI design and hosting decisions are approved.
- Obtain privacy/data-flow, detection-log retention and NLP evaluation approvals before real-data processing.
- Complete broader accessibility and manual verification.
- Obtain formal Task 014 acceptance; do not infer it from these results.

## Next action

Obtain formal Task 014 acceptance and disposition the remaining partial/planned/deferred cases. Continue Task 015 formal review separately; do not treat local Docker verification as public deployment evidence.
