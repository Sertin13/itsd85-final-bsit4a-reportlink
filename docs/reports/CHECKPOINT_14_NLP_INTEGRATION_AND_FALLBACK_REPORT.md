# Checkpoint 14 — NLP Integration and Detection Fallback

**Date:** 2026-12-08
**Baseline:** `266d44932d853f50d72fcc95ece19de3d251fabf`
**Scope:** Complete the synthetic-test implementation for Tasks 009–010. No real student reports or evaluation data were used.

## Summary

Checkpoint 14 adds an internal FastAPI NLP service in a separate Docker container and connects it through the backend. The backend remains the public API boundary. In the isolated Compose stack, the backend and NLP service share an internal-only network; PostgreSQL is attached to a different internal-only network. The NLP service has no database network and no published port. Docker inspection confirmed these network attachments and the absence of host port bindings.

The project owner reports instructor approval of the separate private-container architecture. This is owner-reported approval only: written instructor evidence was not supplied for independent verification, and ADR-01 remains pending documentary verification/formal acceptance. The feature is disabled by default and configuration permits enabling it only in `APP_ENV=test` with an explicit threshold, private service URL, and one of the two verified disposable database identities: loopback `127.0.0.1:55433/reportlink_test` or the Compose-only `postgres-nlp-test:5432/reportlink_test`. This restriction blocks test mode from selecting a remote or development database and keeps the implementation out of real-data use pending written privacy/data-flow approval.

## Implemented behavior

- Public `POST /api/v1/reports/duplicate-check` requires an authenticated user. The backend selects no more than 100 `pending` or `in_progress` reports at the requested location. Resolved and other-location reports are excluded.
- The backend sends only submitted title/description and candidate IDs, titles, descriptions and statuses to the NLP service. It sends no user ID, email, credentials or token.
- Internal `POST /internal/similarity` reuses `backend/app/nlp/similarity.py` and its TF-IDF/cosine ranking. The backend validates candidate membership, uniqueness, score bounds, explicit threshold and deterministic result order, and caps output at five.
- Scores at the configured threshold are included. `0.70` is used only in synthetic tests and the test Compose stack; there is no default or approved production threshold, and no accuracy evaluation was performed.
- A foreign student's candidate title is returned as `Potentially similar report`. Candidate owner, email and description are never returned. Candidate report ID/status remain in the contract response. Suggestions remain advisory; the API does not reject or merge submissions.
- Service timeouts are bounded (default two seconds, maximum ten seconds). Timeout, service unavailability and malformed/invalid service responses produce a safe unavailable response and minimized synthetic detection log. A student can still submit a report when NLP is unavailable.
- Processing is disabled by default. In the disabled state, the duplicate-check route returns no candidates and a null log ID without calling NLP or persisting a linkable event.
- `GET /api/v1/detection-logs` is administrator-only and supports pagination and user, report, outcome and timestamp filters.
- Logs use the existing `DetectionLog` model and migration. They store an opaque random reference, candidate IDs/scores, result score, algorithm version, threshold, outcome, elapsed time and timestamp. They do not store report text, names, email addresses, passwords, credentials or tokens.
- Optional report creation association is owner-scoped and row-locked. The report, initial history row and detection-log association commit together; tests verify rollback if history insertion fails. Existing report status/history behavior remains intact.
- No retention, deletion, anonymization or backup-expiry period has been selected or implemented. No cleanup job was added.

## Verification evidence

| Check | Result |
|---|---|
| Full backend suite | **132 passed**, 1 existing Starlette/AnyIO deprecation warning; 0 failed, 0 skipped (`.venv\Scripts\python.exe -m pytest -q`) |
| Focused NLP/configuration/service suite | **20 passed**, 1 same deprecation warning (`pytest tests/test_nlp_api.py tests/test_nlp_configuration.py tests/test_nlp_service.py -q`) |
| Ruff lint | Passed (`python -m ruff check .`) |
| Ruff formatting | Passed (`python -m ruff format --check .`) |
| Local `pip check` | No broken requirements |
| Docker backend `pip check` | No broken requirements; pip emitted a non-failing cache-permission warning because the container runs as the non-root application user |
| Docker NLP `pip check` | No broken requirements; same non-failing cache warning |
| Alembic | Disposable test database upgraded to head `01ad7aa7c2a5`; `alembic check` reported no new upgrade operations. No migration was needed for existing DetectionLog fields. The persistent development database was not migrated. |
| OpenAPI | Static `docs/api/openapi.yaml` regenerated from the FastAPI routes and equality-tested against runtime schema. It contains JSON syntax, which is a YAML 1.2-compatible subset. Public schema includes duplicate-check and detection-log operations but intentionally excludes internal NLP. |
| Docker build/runtime | Backend and NLP images built. Synthetic end-to-end flow returned duplicate-check 200, report-submit 201 and admin-log 200 with the report/log association verified. |
| Docker network | NLP attached only to `reportlink-cp14_private-nlp`; PostgreSQL attached only to `reportlink-cp14_backend-data`; backend attached to both. No service has a published host port. Compose configuration validation passed. |
| Git whitespace | `git diff --check` found no whitespace errors; Git emitted only normal LF-to-CRLF working-copy notices. Ruff covered all Python files. |
| Sensitive-pattern scan | No credential/token/private-key patterns or machine-specific user paths found in changed candidates. `.gitignore` confirms `docs/references/`, `*.bak`, `.env` and `.venv` are ignored. Actual local environment values were not printed. |
| README links | All 42 local documentation links resolve after this report was created. Changed Markdown files have balanced code fences. |

The `compose.nlp-test.yaml` database is a dedicated tmpfs-backed test database, separate from both existing PostgreSQL development/test containers. It contains synthetic fixtures only. The stack will be stopped and removed after the verification; no persistent volume is configured.

## Files changed

- Backend API/configuration: `backend/app/api/nlp.py`, `backend/app/api/detection_logs.py`, `backend/app/api/reports.py`, `backend/app/config.py`, `backend/app/main.py`.
- Backend schemas/client/dependency: `backend/app/nlp/client.py`, `backend/app/schemas/nlp.py`, `backend/app/schemas/detection_logs.py`, `backend/requirements.txt` (`httpx==0.28.1`).
- Private NLP service: `backend/nlp_service/app/main.py`, package initializers, `backend/nlp_service/Dockerfile`, `backend/nlp_service/requirements.txt`.
- Isolated test topology: `backend/compose.nlp-test.yaml`.
- Tests: `backend/tests/test_nlp_api.py`, `backend/tests/test_nlp_configuration.py`, `backend/tests/test_nlp_service.py`, `backend/tests/test_openapi_static.py`, plus updated report and OpenAPI tests.
- Documentation: `README.md`, `docs/api/API_CONTRACT.md`, `docs/api/openapi.yaml`, `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`, `docs/architecture/SYSTEM_ARCHITECTURE.md`, roadmap, requirements decision/traceability documents, and Task 009/010 progress files.
- This report: `docs/reports/CHECKPOINT_14_NLP_INTEGRATION_AND_FALLBACK_REPORT.md`.

No application feature outside the Task 009–010 scope was added. No database migration, frontend code or dependency outside the NLP HTTP client was added. Pre-existing untracked Task 005 planning documents remain untouched and excluded from this checkpoint's commit.

## Remaining approvals and limitations

- Written evidence for the instructor's private-container approval was not independently verified; the project owner reported it.
- Written privacy/data-flow approval is required before processing real reports or collecting linkable logs. The runtime flag currently restricts NLP to synthetic test environment use.
- Detection-log retention, deletion/anonymization and backup-expiry policy and owner remain unresolved; no automatic cleanup exists.
- Production threshold and evaluation protocol/dataset remain unapproved. No accuracy, precision, recall, F1 or real-world latency claims are made.
- Formal Task 009/010 and earlier academic/task acceptance remain pending. Implementation and automated tests do not constitute human acceptance.
- Frontend presentation and human-confirmation flow are not implemented. Hosting, public HTTPS and CI/CD remain later deployment decisions.

## Local baseline status

The implementation, tests, OpenAPI and progress documentation were committed locally on `main` in feature commit `01fb92b18e372c8f419456d24b971a83b7a912e4` with message `feat: integrate private NLP service and detection fallback` (33 files). The staged-content and security checks passed before commit. This report was then updated in a documentation-only follow-up commit to record the actual outcome; it does not reference its own follow-up commit hash. No GitHub push was performed or authorized.

**Recommended next roadmap task:** Task 011 — Student Frontend. Preserve privacy, threshold, retention and evaluation gates, and do not begin real-data evaluation or production NLP operation until its written approvals exist.
