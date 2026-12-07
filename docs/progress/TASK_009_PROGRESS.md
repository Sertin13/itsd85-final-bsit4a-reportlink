# Task 009 — NLP Duplicate Detection Progress

**Status:** Algorithm implementation and synthetic unit tests are complete for the isolated ranking component. Task 009 API/service integration and formal acceptance remain pending.

## Implemented scope

- Added `backend/app/nlp/similarity.py` using the declared scikit-learn TF-IDF vectorizer and cosine similarity functions.
- Combined trimmed title and description, retaining scikit-learn's default lowercase word preprocessing/token pattern.
- Ranked only `pending` and `in_progress` candidates at the requested location; excluded resolved and other-location records.
- Required the caller to provide a finite threshold from 0 through 1. No default threshold is selected because neither the proposal nor API contract provides an approved numeric value; examples are illustrative.
- Returned bounded scores, sorted descending by similarity with report ID as a deterministic tie-break, with an absolute maximum of five results.
- Added nine synthetic unit cases for identical text, empty query/candidate sets and empty candidate text, location/status eligibility, threshold filtering, deterministic order, score bounds, result cap, and invalid thresholds.
- Added pinned `scikit-learn==1.9.1` to `backend/requirements.txt`.

This component is pure and has no database, API, network, user identity, detection-log, or report mutation behavior. It never rejects, resolves, or merges a report. The synthetic fixtures do not represent student records.

## Verification evidence

- Focused NLP tests: **9 passed**.
- Full backend suite: **111 passed**, one pre-existing Starlette/AnyIO deprecation warning; no failures or skips.
- Ruff lint: passed. Ruff format check: passed after formatting the new test file.
- `pip check`: no broken requirements; scikit-learn 1.9.1 imports under local Python 3.11.9.
- Alembic: the isolated disposable test database had no current migration revision after the test fixture teardown. It was upgraded to head `01ad7aa7c2a5`; `alembic check` then reported no new upgrade operations. The development database was not migrated or changed.
- Local Uvicorn smoke check: `/api/docs` returned 200 and `/api/health` returned 200 with the development database connected; requests were read-only.
- Docker image `reportlink-backend:checkpoint13-local` built. An isolated loopback-only container returned `/api/docs` 200 and `/api/health` 503 with `database=not_configured`; that temporary container was stopped and auto-removed. No data volume was attached.

## Approval and integration blockers

- `DEC-06` / `ADR-01`: instructor confirmation is still required to select either the proposal's in-process backend topology or the proposed separate private NLP container. The latter is a proposal adjustment under the own-container reading of guideline T3. This checkpoint implements neither topology and adds no endpoint.
- `ADR-08`: approval of privacy/data-flow handling is still required before processing real reports. Only synthetic data was used here.
- The API contract's duplicate-check route, authorization, candidate retrieval and sanitization, bounded service timeout/fallback, and persistence are not implemented. Detection-log lifecycle/retention is an unapproved Task 010 policy.
- The similarity threshold has no approved numeric value. The proposal's 20-development/40-held-out dataset split and F1/latency targets remain unapproved; no labeled dataset, evaluation, accuracy metric, or latency claim exists.
- Advisory labeling and human continuation are documented design requirements; no frontend exists in this task to verify that workflow. License credit for scikit-learn (BSD license) is recorded here and must be carried into final project acknowledgments.
- Formal Task 009, Task 001/002 and related human acceptance remains pending. The owner authorization for this technical checkpoint is not instructor or institutional approval.

## Resume criteria

Record the instructor's written NLP topology/T3 decision and approved privacy/data-flow path; decide a numeric threshold or approve the threshold-tuning protocol; then implement the corresponding private integration, API authorization/filtering, sanitized output, failure fallback and authorized logging in their scoped tasks. Evaluation requires its own approved dataset/protocol and consent/privacy gate. Do not claim Task 009 fully accepted until integration and its criteria are evidenced.
