# Concern Grouping Revision Report

**Status:** Implemented in the local worktree; formal review/acceptance pending.

**Scope classification:** Owner-directed supplemental change, not an explicit requirement in the current approved proposal inventory.

**Baseline:** `84e4b3d95937d23bf210c955f20737d56a275230` in the specified checkpoint 18 clone.

**Git publication:** No staging, commit, or push performed.

## Summary

New reports require one of eight stable concern categories: `appliance`, `electrical`, `plumbing`, `furniture`, `facility`, `connectivity`, `sanitation`, or `others`. The category is validated, persisted, shown in report views, editable under the existing report-edit authorization rules, and available as a list filter.

The administrator queue is presented as nested location and category groups. Groups use `location_id` as their identity, so repeated room/building labels cannot merge locations. Group and category summaries are calculated server-side after applicable search, status, category, and location filters. Location pages and individual category-report pages are bounded and have accurate totals. Admin report rows link to the existing detail and management screens. Student routes continue to expose only the authenticated student's reports.

The migration backfills existing rows as `uncategorized`. Synthetic migration verification confirmed report ID and timestamp preservation, unchanged history, and unchanged detection-log association. Duplicate detection, ownership, status transitions/history, detection logging, attachments, and report content were not redefined.

## Implementation inventory

- `backend/app/schemas/reports.py`: category request/read/filter contracts and grouped response schemas.
- `backend/app/models/entities.py`: non-null category field, allowed-value check constraint, and `(location_id, category)` index.
- `backend/migrations/versions/a4c9d2e7f130_add_report_categories.py`: historical backfill, constraint, and composite index. Downgrade removes category assignments made after upgrade; it is data-destructive and was not run on a persistent database.
- `backend/app/api/reports.py`: required category on create; category update/list filtering; admin-only group and bounded category-report endpoints.
- `frontend/src/pages/ReportFormPage.tsx`, `frontend/src/pages/ReportsPage.tsx`, `frontend/src/pages/ReportDetailsPage.tsx`, `frontend/src/components/AdminReportGroups.tsx`, and `frontend/src/lib/api.ts`: student category entry/display/filter and the nested admin queue.
- `docs/api/openapi.yaml`: regenerated public OpenAPI document, including the two supplemental grouping routes.
- `docs/architecture/UI_DESIGN_SPECIFICATION.md`: updated student category and administrator grouping behavior.
- `backend/tests/test_report_grouping_api.py`: six focused synthetic PostgreSQL API tests. Existing backend tests and frontend tests were updated for the required category and grouped queue behavior.

The existing planned inventory remains 36 technical requirement IDs, 18 baseline API operations, 10 proposed UI screens, and 116 numbered planned test cases. The two grouping API routes and CG-01 through CG-06 are supplemental; they do not change those baseline counts. No official requirement is marked newly accepted by this implementation.

## Migration and database verification

The isolated `reportlink_test` database was independently verified using the existing disposable-database identity guard before migration operations. A synthetic schema at revision `01ad7aa7c2a5` was populated with a legacy report, its history row, and an associated detection log, using a fixed synthetic timestamp. After upgrading to `a4c9d2e7f130`, checks confirmed:

- The existing report ID remained unchanged and its category became `uncategorized`.
- `created_at` and `updated_at` remained unchanged.
- The existing report-history row and timestamp remained unchanged.
- The detection-log row remained associated with the same report.
- `ck_reports_category` and `ix_reports_location_category` exist.
- Alembic current revision was `a4c9d2e7f130 (head)` and `alembic check` reported no new upgrade operations.

The test fixture later resets the disposable database schema as part of its normal cleanup. No development or demonstration database was migrated or modified. A first migration attempt encountered tables created by the test fixture without an Alembic revision marker; the disposable database identity was verified, only that disposable schema was reset, and the migration sequence was rerun successfully. No user or persistent data was targeted.

## Test and quality evidence

### Backend

- Command: `backend/.venv/Scripts/python.exe -m pytest -q` — **169 passed, 2 existing dependency deprecation warnings**.
- Focused new API tests: `pytest tests/test_report_grouping_api.py -q` — **6 passed**.
- OpenAPI and main-route checks after regenerating the static schema: `pytest tests/test_openapi_static.py tests/test_main.py -q` — **11 passed**.
- Ruff lint and format checks passed after formatting the changed backend files.
- `pip check` reported no broken requirements.
- `alembic check` reported no schema drift at the new head.
- The final clean-schema migration run reached `a4c9d2e7f130 (head)` and `alembic check` reported no new upgrade operations.

### Frontend

- Vitest: **20 passed across 4 test files**.
- Playwright: **5 passed, 1 skipped**. The skipped full-stack scenario requires separately configured synthetic account identifiers/credentials; the remaining browser cases exercised the category-aware administrator group flow, status transition, narrow viewport, student navigation, location conflicts, and minimized detection-log view.
- ESLint passed when run sequentially after Playwright completed. An earlier concurrent lint invocation encountered Playwright's transient `test-results` directory while it was being created; the sequential lint rerun passed.
- TypeScript production build and Vite production build passed.

Frontend browser scenarios use API mocks. This is not a live frontend-to-backend Playwright integration claim. Backend API behavior and persistence were separately exercised with synthetic data against isolated PostgreSQL.

Commands used: `npm run lint`, `npm run build`, `npm test -- --run --reporter=dot`, and `npm run test:e2e` from `frontend/`; `ruff check app tests`, `ruff format --check app tests`, `python -m pip check`, and `python -m pytest -q` from `backend/`.

### Scope and safety limits

- No dependencies were installed or changed.
- No Docker application stack or production deployment was run for this revision.
- No production/demo database, real student data, or real NLP input was used.
- `backend/.env` is ignored by Git; the repository ignore rule for `/docs/references/` remains present, although that private directory is absent from this clone. Backup patterns remain ignored.
- No manuscript document was edited.
- Gitleaks 8.30.1 scanned 11 source/documentation targets without emitting matched values. Ten targets had no findings. One `generic-api-key` match at `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md:14` is an unchanged placeholder/example token; metadata-only review confirmed the token itself is a placeholder. No new credential finding was identified in this revision. This is a scoped worktree scan, not a full historical Git-object audit.

## Manuscript availability and proposed replacement text

The requested `ReportLink_Final_Manuscript_Revised(1).docx` was not present in the specified clone. No DOCX manuscript was available there, so its location, wording, layout, citations, and downstream table/figure references could not be verified or safely edited. The following paragraphs are provisional replacement text for an authorized manuscript copy; verify against the actual instructor-approved requirements and manuscript structure before insertion:

> **Concern category.** A report records one selected concern category from appliance, electrical, plumbing, furniture, facility, connectivity, sanitation, or other. New submissions require a category. Historical reports without category data are retained as uncategorized. This classification supports organization and filtering and does not change the report's status or duplicate-detection decision.

> **Administrator report organization.** Administrators can browse reports grouped first by the system location identifier and then by concern category. The group view displays aggregate counts and provides bounded pages of individual reports that link to the existing report-management view. Location IDs, rather than room labels, define a group. Category grouping is an added project revision and should not be described as an instructor-approved or original proposal requirement unless separate written approval confirms that status.

## Outstanding review and acceptance

- Instructor/project-owner review of the additional category taxonomy and grouping behavior.
- Confirmation whether this revision is included in the approved project scope and final manuscript.
- Human acceptance of the feature and its accessibility/usability evidence.
- Full-stack live browser verification remains deferred because the existing credential-dependent Playwright scenario was skipped; only synthetic mocked browser coverage and backend API/PostgreSQL tests are claimed.
- Formal application acceptance, NLP privacy/data-flow and retention approvals, and manuscript-specific edits remain separate outstanding items.

## Recommendation

Review this supplemental feature against the instructor-approved proposal, then update the actual manuscript copy after it is supplied. Keep the original requirement and test inventories unchanged and record this feature as an accepted scope revision only after the required human decision is evidenced.
