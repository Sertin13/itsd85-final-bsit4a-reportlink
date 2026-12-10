# ReportLink Technical Test Specifications

## Status and safe execution

These are specifications for the broader 116-case application suite, not evidence that every case has executed or that requirements are fully compliant. Selected database-foundation scenarios have been partially or fully executed against isolated synthetic PostgreSQL as recorded per case in `REQUIREMENTS_TRACEABILITY_CROSSWALK.md` and in the Checkpoint 08 report. Remaining destructive database, restore and deployment cases must use isolated disposable resources. Use synthetic data, never production data or real credentials. External CI, hosting and instructor-dependent checks remain pending setup and approval.

The official requirement IDs are from the ITSD 85 guideline sections 3.1-3.6 (pp. 6-7), REST standards section 6 (pp. 10-12), and deployment section 7 (pp. 12-14). Proposal-specific NLP evaluation details are marked proposed and require approval.

## Database integrity, migrations and backup

| ID | Planned scenario | Expected result | Requirement IDs |
|---|---|---|---|
| DB-01 | Insert duplicate normalized user emails and duplicate `(building, room)` pairs; also use distinct rooms/buildings | Unique constraints reject duplicates and allow distinct locations | D1, B5 |
| DB-02 | Insert reports with nonexistent users/locations, invalid statuses, and valid references/statuses | Invalid foreign keys/statuses are rejected; valid records persist | D1, B5 |
| DB-03 | Delete a location referenced by a report and a user referenced by protected records | Referential restrictions prevent deletion without damaging related records | D1, B4 |
| DB-04 | Create a report and its initial history; force history insertion failure; perform a valid status change | Creation/history and status/history are atomic; failures leave neither partial report/status changes nor orphaned history | D1, B5 |
| DB-05 | Create a detection log before report submission, attach it to a report, then delete the report in a disposable database | Nullable `report_id` is supported; report deletion cascades history and sets the log's report reference to null | D1, T4 |
| DB-06 | Run Alembic upgrade to head against a new isolated PostgreSQL database, then repeat the command | All expected tables/constraints are created; a second upgrade succeeds without unintended schema/data changes | D2 |
| DB-07 | Upgrade a disposable database from the previous supported migration revision containing synthetic records | Migration completes and preserves representative data and constraints | D2, D1 |
| DB-08 | Run the synthetic seed script on a clean test database and repeat it | Only synthetic accounts/data are created; repeated execution is deterministic or safely idempotent | D2, Q5 |
| DB-09 | Start configuration with required database environment variables, then omit a required variable | Valid configuration is read from the environment; missing configuration fails explicitly without a hard-coded credential fallback | D3, Q5 |
| DB-10 | Back up an isolated database and restore to a separate disposable database | Restore completes; representative records, relationships, history and constraints are verified against the source | D4, D1 |

## Deployment and service boundaries

| ID | Planned scenario | Expected result | Requirement IDs |
|---|---|---|---|
| DEPLOY-01 | Validate the Compose configuration with documented dummy/environment values | The five proposed services resolve; missing required values are surfaced; no secret is embedded in the configuration | DP1, Q5 |
| DEPLOY-02 | Start the stack under a unique disposable Compose project name | Frontend, backend, database, NLP and proxy become ready; failures are visible and do not produce a false healthy state | DP1, T3 |
| DEPLOY-03 | Inspect published ports and attempt access to database/NLP from outside the Compose network | Only the intended proxy entry point is published; database and NLP remain private; the browser cannot call NLP directly | DP2, T2, T3, Q4 |
| DEPLOY-04 | Request the frontend and `/api` routes through the proxy using the approved test HTTPS endpoint | Frontend and API routes reach the intended services over HTTPS without exposing internal service addresses | DP2, DP3 |
| DEPLOY-05 | Write synthetic records, recreate/redeploy services without removing volumes, and read the records | Database records persist across redeployment; test does not remove shared or production volumes | DP1, DP6, D4 |
| DEPLOY-06 | Check health with a configured database, an intentionally unconfigured database, and after deployment | Health reports the real database state and deployed commit; an unavailable database is never reported healthy | B8, DP4 |

## CI/CD and repository controls

| ID | Planned scenario | Expected result | Requirement IDs |
|---|---|---|---|
| CI-01 | Open a test pull request with passing and failing frontend/backend lint and test runs | Required checks run for both sides; a failed check blocks merge | DP4, Q1, Q2, Q3 |
| CI-02 | Inspect the main-branch ruleset and attempt an unreviewed/unchecked change in a test repository or approved test branch | Pull request review and required checks are enforced; force pushes are blocked | DP5 |
| CI-03 | Merge an approved test change to main with the configured deployment workflow | Deployment runs automatically only after checks pass; post-deploy health commit matches the deployed revision | DP4, B8 |
| CI-04 | Inspect workflow configuration and test logs for secret handling and failure reporting | Secrets are injected server-side, never printed, and failed deployment/health checks fail the workflow visibly | DP4, Q5 |

## Request, error and detection logging

| ID | Planned scenario | Expected result | Requirement IDs |
|---|---|---|---|
| LOG-01 | Exercise successful requests and controlled server errors; inspect structured logs | Required request/error metadata is recorded without passwords, access tokens or authorization headers | B9, Q4 |
| LOG-02 | Submit synthetic password/token values through success and failure paths, then inspect logs and captured error output | Sensitive values are redacted in all application/proxy logs and are not returned in errors | B9, B3, Q4 |
| LOG-03 | Run a synthetic duplicate check and inspect its detection record | Input reference, output/candidate scores, model version, timestamp and user are recorded; raw report text and unnecessary personal data are not stored | T4, D1, Q4 |
| LOG-04 | Use a controlled clock to test the proposed detection-log expiry and backup-purge schedule | Linkable logs remain available through evaluation and final grading; primary records are deleted or irreversibly anonymized within 30 calendar days after final grades, and backup copies expire no later than 30 days after primary deletion; an extension requires recorded written approval | T4, Q4 |

## Security and authorization

| ID | Planned scenario | Expected result | Requirement IDs |
|---|---|---|---|
| SEC-01 | Send boundary/hostile input through report and location fields using local synthetic fixtures | Parameterized queries/ORM prevent SQL injection; invalid input receives the documented HTTP 400 response | Q4, B1, B5 |
| SEC-02 | Attempt cross-user report access, unauthorized edits/deletes, student status changes, student access to admin logs, and administrator report creation | Server-side ownership/role checks deny each operation; the proposed administrator creation restriction returns HTTP 403 with no report/history write; no unauthorized data is returned or mutated | B4, Q4 |
| SEC-03 | Submit markup-like synthetic text and inspect rendered report/suggestion views | User-controlled text is safely rendered as data; script execution is prevented | Q4, F6 |
| SEC-04 | Request the API from the configured frontend origin and from an unapproved origin | The approved frontend origin is allowed; unapproved origins are rejected by CORS policy | Q4 |
| SEC-05 | Exceed the approved login-attempt limit using synthetic accounts | Further attempts receive HTTP 429; responses/logs do not disclose credentials or account secrets | Q4, B9 |
| SEC-06 | Scan repository/configuration and review `.env.example` with dummy values | No real secret is present; every required variable is documented with a non-secret placeholder | Q5, D3 |
| SEC-07 | Verify password storage, token expiry/signature handling, and protected routes with synthetic accounts | Passwords are Argon2-hashed; invalid/expired tokens are denied; roles cannot be escalated from client input | B3, B4, Q4 |
| SEC-08 | Review duplicate suggestions for reports owned by another user | Suggestions are clearly machine-generated, sanitized, and advisory; no private personal data is exposed and no report is automatically rejected or merged | T6, Q4 |

## NLP integration

| ID | Planned scenario | Expected result | Requirement IDs |
|---|---|---|---|
| NLP-01 | Compare synthetic reports at the same location across pending, in-progress and resolved statuses | Only unresolved reports at the same location are candidates; resolved and other-location reports are excluded | T1, T2 |
| NLP-02 | Run deterministic candidate ranking with synthetic text, configured threshold and result limit | Scores are within 0-1, ordering is deterministic for the fixture, and only candidates meeting the configured rule and limit are returned | T1, T2 |
| NLP-03 | Inspect network/service boundaries and call paths in an isolated stack | The browser calls only the team API; only the backend calls the private NLP service; NLP has no direct database access | T2, T3, Q4 |
| NLP-04 | Make the NLP service unavailable during duplicate checking and report submission | A clear unavailable message is returned; the student can still submit; no duplicate is automatically rejected or merged | T3, F3, B5 |
| NLP-05 | Complete a synthetic detection request and inspect the resulting audit record | Required traceability fields are present and correlate to the authenticated user without storing raw input text | T4, B9 |
| NLP-06 | Evaluate the approved labeled-pair set against the exact-text baseline | Precision, recall, F1 and latency are reported with the test-set method and limitations; the proposal's 20-development/40-held-out split and numeric targets remain unapproved until instructor confirmation | T5 |
| NLP-07 | Inspect the suggestion workflow for machine-output labeling and user choice | Students are told suggestions are automated and may continue submission; no automated rejection, resolution or merge occurs | T6, F3 |

## Proposed design decisions tested above

- Administrators manage existing reports but do not create student-submitted facility reports. An administrator POST attempt is covered by `AUTH-21` in the role/permission matrix and `SEC-02`; expected result is HTTP 403 with no report/history write. This is a proposed authorization decision pending instructor approval. `AUTH-21` and `SEC-02` must assert unchanged report/history counts, not only a 403 response.
- Detection logs retain the minimum linkable data through the project evaluation period and final grading. The proposed purge deadline is 30 calendar days after final grades; backup copies must expire within 30 days after primary deletion. Extensions require written instructor/institution approval. This policy and `LOG-04` are proposals, not approved retention requirements.
- Invalid input is HTTP 400; invalid status-transition business-rule failures are HTTP 422 (guideline section 6.2, p. 11). `SEC-01`, existing `STATUS-10`, and `STATUS-04`/`STATUS-08` cover this distinction.

## Execution status

`AUTH-05` in `ROLE_PERMISSION_MATRIX.md` now includes both API and UI expectations for expiry: 401 from the protected API, no protected response rendered, local auth state cleared, expiry message shown, and navigation to login. This is an existing planned case and preserves the total of 116.

## Owner-directed concern grouping revision checks (additional; not part of the 116)

The following focused checks were added for the proposed category/grouping scope. They do not change the existing 116-case inventory:

| ID | Check | Evidence expectation |
|---|---|---|
| CG-01 | New report requires a supported category; null, missing, and unsupported values reject | HTTP 400, no report/history writes |
| CG-02 | Category persists on create/read/update; uncategorized legacy rows remain readable | Returned category matches storage and existing fields remain unchanged |
| CG-03 | Admin group counts partition by `location_id` and category | Duplicate building/room labels remain separate groups; totals equal filtered reports |
| CG-04 | Search/status/category filters and page bounds apply consistently | Group counts, category counts and individual pages agree |
| CG-05 | Admin-only group and category-report operations enforce role checks | Student receives 403 and no private report details |
| CG-06 | Grouped individual rows link to report detail without description/detection fields | Only permitted summary fields are returned |

Execution and migration-preservation evidence for this revision is recorded in `docs/reports/CONCERN_GROUPING_REVISION_REPORT.md`; these are separate supplemental tests and are not counted among the 116 planned cases.

Execution status is recorded per case in `REQUIREMENTS_TRACEABILITY_CROSSWALK.md`. Checkpoint 11 executed the location CRUD API and authorization cases mapped to API-11 through API-15, AUTH-12 through AUTH-14, and the service-level referenced-location portion of DB-03 using synthetic disposable PostgreSQL data. This does not execute the frontend cases UI-TEST-12/13 or the remaining test specifications. Other cases still require their corresponding implementation, isolated infrastructure, and (for CI/CD, HTTPS, retention and NLP evaluation) external configuration or instructor decisions.
