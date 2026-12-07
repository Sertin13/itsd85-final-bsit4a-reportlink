# Checkpoint 13 — Task 009 NLP Duplicate Detection

**Result:** Partial implementation completed. The pure TF-IDF/cosine ranking component is implemented and tested with synthetic inputs. Backend API integration, service topology, detection logging, evaluation, frontend behavior, and formal acceptance remain pending.

## 1. Scope and architecture decision

The proposal section 5 describes local scikit-learn processing in the backend. Official guideline T3 (section 3.6, p. 7) allows an integration in its own server container or an eligible free service. The private container recommendation in `AGENTS.md`/ADR-01 changes the proposal topology and is not recorded as an instructor-approved decision. DEC-06 and ADR-01 therefore remain pending.

The project owner authorized this Task 009 checkpoint. That authorizes the isolated algorithm and synthetic tests; it does not establish academic approval, select an integration topology, or approve real-data processing. To stay within the independently permitted scope, this implementation has no FastAPI route, HTTP client/server, database access, or runtime connection to the NLP code. No private-service boundary has been represented as implemented.

The proposal's evaluation method (20 development pairs, 40 held-out pairs), target F1 and latency values, and the example API threshold remain unapproved. No dataset or evaluation was performed. No accuracy or performance metric is claimed.

## 2. Implemented algorithm

- Uses `sklearn.feature_extraction.text.TfidfVectorizer` and `sklearn.metrics.pairwise.cosine_similarity` from pinned `scikit-learn==1.9.1`.
- Combines stripped report title and description. The vectorizer uses its documented defaults, including lowercase word analysis and the standard token pattern; no stemming, lemmatization, or unapproved stop-word policy was added.
- Filters candidates to the requested location and unresolved `pending`/`in_progress` statuses. Resolved and other-location candidates are excluded.
- Requires a caller-supplied finite threshold within `[0, 1]`; no threshold value is selected or defaulted. It returns results whose score meets the supplied value.
- Bounds returned scores to `[0, 1]`, sorts by score descending and report ID ascending for ties, and caps output at five candidates, as the draft API contract proposes.
- Empty/whitespace input, empty candidate sets, and empty vector vocabularies return no suggestions. Identical text scores 1.0. No report is rejected, resolved, or merged.

scikit-learn is distributed under a BSD license; the implementation dependency and required project credit are recorded in Task 009 progress. See the [official scikit-learn project information](https://scikit-learn.org/stable/about.html) and [TfidfVectorizer documentation](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

## 3. Verification

| Check | Result |
|---|---|
| New synthetic NLP tests | 9 passed |
| Complete backend suite | 111 passed, 0 failed, 0 skipped; one existing Starlette/AnyIO deprecation warning |
| Ruff lint | Passed |
| Ruff format check | Passed |
| `pip check` | No broken requirements |
| Isolated test-database Alembic check | After upgrading the disposable test DB to head `01ad7aa7c2a5`, `alembic check` reported no new upgrade operations |
| Local Uvicorn runtime | `/api/docs` 200; `/api/health` 200, development DB connected; read-only requests |
| Docker build | `reportlink-backend:checkpoint13-local` built successfully |
| Isolated Docker runtime | Loopback-only temporary container: `/api/docs` 200; `/api/health` 503 with `database=not_configured`; container auto-removed, no data volume |
| Initial Docker probe | First readiness attempt observed a transient connection close during startup; the readiness-loop retry passed |
| Static OpenAPI YAML parsing | A YAML/OpenAPI parser was not available in the local toolchain; changes were limited to scalar example placeholders and comments, and were reviewed textually |

The full suite's PostgreSQL fixtures are synthetic and use the isolated loopback test database. The first Alembic check found that this disposable database had no current migration revision after test teardown. Only this isolated test database was upgraded to the existing head revision before the successful drift check. No development data or schema was changed.

## 4. Privacy and public-disclosure review

Changed source and test content uses generic synthetic facility text and contains no student reports, database URLs, or private academic source text. The pre-existing OpenAPI draft's credential-like example fields were replaced with explicitly invalid placeholders; no operational credential was identified. `docs/references/` remains excluded and was not changed. Existing untracked Task 005 planning/spec files were preserved and excluded from this checkpoint. The local `.venv`, `.env`, PostgreSQL data volumes, and Docker temporary container are not commit candidates. The temporary Docker container used only loopback port `18090` and no volume; the smoke-test process stopped it.

## 5. Files changed

- `backend/app/nlp/__init__.py` — isolated algorithm package marker.
- `backend/app/nlp/similarity.py` — pure ranking implementation.
- `backend/tests/test_nlp_similarity.py` — nine synthetic unit cases.
- `backend/requirements.txt` — pinned scikit-learn dependency.
- `docs/api/API_CONTRACT.md`, `docs/api/openapi.yaml` — clarify that example threshold values are illustrative and not approved; distinguish algorithm code from an unimplemented route.
- `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`, `docs/architecture/SYSTEM_ARCHITECTURE.md` — retain unresolved topology and record algorithm-only status.
- `docs/planning/DEVELOPMENT_ROADMAP.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md` — record partial implementation evidence without closing official requirements or planned test inventory.
- `docs/progress/TASK_009_PROGRESS.md` — implementation status, verification, blockers, and resume criteria.
- This report.

No application API, persistence model, migration, Dockerfile, frontend, deployment service, or external resource was modified. The Docker image was a local verification artifact and was not pushed.

## 6. Remaining acceptance gates

1. Written instructor decision selecting in-process processing or the proposed private NLP container and documenting its interpretation of T3; update the proposal/ADR documents accordingly.
2. Privacy/data-flow approval before any real report data is processed; synthetic-only work can continue in isolated development.
3. An approved numeric threshold or approved threshold-tuning procedure; current example values are not decisions.
4. Task 010 decisions for detection-log fields, retention, failure behavior and report-submission fallback before implementing/persisting logs.
5. Approved evaluation method, labeled data provenance, privacy/consent approvals, and evaluation procedure before any evaluation claim.
6. Frontend disclosure and human-choice verification under later frontend tasks; license acknowledgments in final project credits.
7. Formal human acceptance of Task 009 and still-pending project milestones.

## 7. Local commit status

The repository history is authoritative for the local checkpoint commit and its file inventory. This report does not include its own commit hash because doing so would be self-referential; the hash and local-only outcome are supplied in the checkpoint response. No push is part of this checkpoint.
