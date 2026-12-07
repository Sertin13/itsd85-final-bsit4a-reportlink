# Task 009 — NLP Duplicate Detection Progress

**Status:** Synthetic-test implementation is present. Formal acceptance, written privacy/data-flow approval, production threshold selection, and evaluation remain pending.

## Implemented scope

- `backend/app/nlp/similarity.py` performs deterministic TF-IDF and cosine ranking using scikit-learn.
- `backend/nlp_service/app/main.py` exposes the internal `POST /internal/similarity` operation for candidate scoring and imports the existing ranking implementation.
- `backend/app/api/nlp.py` implements authenticated `POST /api/v1/reports/duplicate-check`; the backend selects up to 100 pending/in-progress reports at the requested location and returns no more than five suggestions.
- Backend service requests include only new report text and eligible candidate IDs, titles, descriptions and statuses; user identity and credentials are not sent.
- The backend validates candidate membership, uniqueness, score bounds, configured threshold and result order. Foreign report titles are replaced by `Potentially similar report`; owner details and report descriptions are not returned.
- Suggestions remain advisory. The endpoint never rejects or merges a report.
- Request timeouts are bounded (default two seconds, maximum ten seconds); network failure, timeout and malformed service output return a safe unavailable response.
- The feature is disabled by default. Enabling it requires `APP_ENV=test`, an explicit threshold, an allowlisted private HTTP service URL, and a verified disposable database identity (loopback test DB or dedicated tmpfs Compose test DB). `0.70` appears only in synthetic tests and the isolated Docker verification stack; it is not a selected or evaluated production value.

## Verification scope

- Synthetic integration tests cover candidate eligibility, response privacy, authentication, service response validation, timeout/unavailability, and threshold inclusion at `0.70`.
- `backend/compose.nlp-test.yaml` defines a test-only backend, NLP and PostgreSQL topology with no public NLP port and no database network for the NLP service. Docker execution results are recorded in Checkpoint 14.
- No real student report, labeled dataset, precision/recall/F1 calculation, or evaluation result was used or claimed.

## Approval and remaining work

- The project owner reports instructor approval of the separate private container architecture. Written evidence was not supplied for independent verification; ADR-01 remains pending documentary verification/formal acceptance.
- ADR-08 privacy/data-flow approval and DEC-08 detection-log retention policy remain pending. NLP is restricted to `APP_ENV=test`; do not enable real report processing or persistent linkable logging before the written approvals.
- The production similarity threshold and evaluation method/dataset remain unapproved. No automated retention/deletion job exists.
- Frontend display, human continuation, and end-to-end browser behavior remain unimplemented.
- Formal Task 009, Task 001/002 and related human acceptance remain pending.

See `docs/reports/CHECKPOINT_13_TASK_009_NLP_IMPLEMENTATION_REPORT.md` for the isolated algorithm baseline and `docs/reports/CHECKPOINT_14_NLP_INTEGRATION_AND_FALLBACK_REPORT.md` for integration evidence.
