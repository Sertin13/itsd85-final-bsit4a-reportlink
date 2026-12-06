# Checkpoint 05 - Task 002 Technical Design Report

**Date:** 2026-12-06
**Workspace:** ReportLink, branch `main`
**Task 002:** In progress; technical design package prepared for review.
**Formal academic acceptance:** Pending. No instructor approval is claimed.

## 1. Executive summary

Checkpoint 05 reconciles the architecture, data model, permissions, API/error behavior, report lifecycle, privacy/logging, UI expiry behavior and deployment assumptions into an internally consistent *proposed* design package. It adds an architecture decision register and a verification matrix. The requirement and design inventory remains **36 requirements, 18 API operations, 10 proposed screens and 116 planned tests**. Existing Checkpoint 04 work was preserved. No application source, dependency, schema, migration, deployment or external resource was changed; no application tests were run.

Task 001 approval remains pending. Therefore this work is preparatory design analysis only; it does not mark Task 001 accepted or authorize implementation. Task 002 is not formally accepted. Task 004.1 remains blocked and Task 004.2 remains not started.

## 2. Sources inspected

- `AGENTS.md`, `README.md`, project scope, development roadmap, requirements matrix/crosswalk/decision register, test specifications, acceptance checklist, Task 001/002 progress, and Checkpoint 04 report.
- `docs/architecture/SYSTEM_ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `ROLE_PERMISSION_MATRIX.md`, `REPORT_STATUS_RULES.md`, `UI_DESIGN_SPECIFICATION.md`, `docs/api/API_CONTRACT.md`, `docs/api/openapi.yaml`, `docs/diagrams/DATABASE_ERD.mmd`, and static UI prototype source.
- Local readable copies under ignored `docs/references/` of the official ITSD 85 guideline, ReportLink proposal, and Project Development Workflow. Source interpretations are cited by document section/page in project docs; no private source text is reproduced. Original PDFs were not independently re-extracted during this checkpoint, so exact source wording remains to be checked before formal approval.
- Current Git state was inspected before changes: baseline HEAD `4016458300ea8fa9f835e6dbbbd0949403a88728`; branch `main`; no staged changes. Checkpoint 04 existing modified/untracked files were retained.

## 3. NLP architecture comparison and recommendation

The proposal section 5 describes TF-IDF/cosine processing within the backend. Official guideline T3 section 3.6 p.7 allows a no-cost integration in its own server container (or eligible free external service). The project instruction specifically calls for considering a private NLP container, but requires instructor confirmation of that adjustment.

| Criterion | A: In-process NLP | B: Private NLP service |
|---|---|---|
| Proposal fit | Direct match to proposal backend-process description | Explicit proposal adjustment; may align more literally with T3 own-container wording |
| Complexity/time | Lowest: one service lifecycle, no internal API/network configuration | Higher: separate contract, container, network, health/readiness and failure paths |
| CPU/memory | Shared process/container budget; no duplicate service overhead; actual need unmeasured | Separate limits/isolation, but baseline memory and operational overhead increase; actual need unmeasured |
| Security/privacy | No NLP network boundary; backend still controls data and results | Better process/network isolation if private; requires securing the internal endpoint and payload |
| Failure/testing/maintenance | Fewer network failures and simpler tests; NLP resource pressure can affect API process | Clear service failure boundary and independent tests; more deployment/contract/fallback tests |
| Scale/student-project fit | Appropriate default for small two-developer project unless T3 interpretation requires isolation | Justifiable when required by source/approval or measured resource/isolation need; added operations for team |

**Recommendation:** B, one private NLP container called only by the backend, is the project design recommendation because `AGENTS.md` explicitly proposes that boundary to meet T3 and the literal own-container reading provides process isolation. This is not because a separate service is generally superior: it adds API/network/deployment/testing and resource overhead for a two-person project. A remains the proposal-described alternative and is simpler. Since B differs from proposal section 5, it is an unapproved proposed architecture adjustment; obtain written instructor confirmation before implementation. Preserve A as the alternative if the instructor accepts it as satisfying T3. ADR-01 records both options and required evidence.

For either option, the browser calls only the team REST API, NLP output stays advisory, no raw input should be retained in logs, and a failed NLP request must not block manual submission when the core report service is available. CPU/memory needs require a later synthetic workload measurement on the selected host.

## 4. Database and ERD findings

The proposed five entities remain `Users`, `Locations`, `Reports`, `ReportHistory`, and `DetectionLogs`. The relationships/cardinality and referential actions are consistent between the design and ERD: user/report and location/report one-to-many; report/history one-to-many; user/history actor and user/log one-to-many; optional report/log reference. `Reports.user_id` and `location_id` should be required; `ReportHistory.previous_status`, `DetectionLogs.report_id`, `score`, and `processing_ms` remain nullable. Detection log `report_id` uses `SET NULL`; report history cascades with a report; user/location references restrict deletion. The input reference should be an opaque random value or keyed HMAC rather than an unsalted digest of guessable report text.

Checkpoint 05 clarifies proposed `NOT NULL`, default and CHECK constraints: roles (`student`, `admin`), statuses (`pending`, `in_progress`, `resolved`), score/threshold range [0,1], and nonnegative processing time. Transition-graph checks remain service/transaction logic rather than a simple row CHECK. Creation/update timestamps use `TIMESTAMPTZ`; updating `updated_at` requires explicit future application behavior (no trigger is designed). `threshold` is recommended non-null for completed detection records; clarify handling of failed calls before implementation. Preserve normalized email uniqueness and composite `(building, room)` uniqueness. Existing indexes cover the documented query and FK paths; do not add more until real query plans justify their cost.

Ownership must derive from verified authentication, not request `user_id`. History creation with report creation/status update remains one transaction. Report deletion cascades history but leaves a detection row detached, subject to the unapproved retention proposal. No actual tables, ORM models, migrations, database tests, or database were created or verified. See `DATABASE_DESIGN.md` and the ERD source.

## 5. Authentication and authorization findings

The draft selects two roles, student and administrator; server-side checks; ownership filtering; Argon2/JWT; public registration outside MVP. Official B3 permits bcrypt or Argon2 and JWT or secure session cookies; those specific technology choices are proposed stack selections. The document now identifies Argon2id as the recommendation and leaves cost parameters for target-hardware benchmarking. Tokens must be signed and validated against configured algorithm/expiry and appropriate issuer/audience; signing keys remain server-side.

The proposal assigns submission to students and report management to administrators, but does not explicitly forbid administrators from creating facility reports. The current student-only POST policy and AUTH-21 403/no-write test are therefore *proposed*, not source-mandated. The alternative is to permit administrator-authored reports with clear ownership/audit semantics. DEC-07/ADR-02 requires a recorded decision before implementing either behavior.

The 18-operation API has no logout endpoint. Removing a stateless JWT in the browser does not revoke it before expiration. This gap is recorded: choose an accepted short-lived token limitation or add server-side revocation/session state and a logout contract if immediate termination is required. No immediate server logout behavior is claimed. Existing AUTH-05 was refined (no new test ID) to assert HTTP 401, clearing client auth state, expiry feedback, redirect to login, and no rendering of protected response data. The total remains 116.

## 6. API and OpenAPI consistency

The API contract defines 18 operations, matching the existing OpenAPI path/method inventory by structural inspection. Routes, role boundaries, core request/response schemas and error cases were reviewed against the crosswalk and UI. Protected resources use owner/admin rules; admin detection logs remain restricted. The API has no route for logout. OpenAPI excludes internal NLP routes, as intended, and continues to describe a draft?not a running service.

The contract follows the official guideline HTTP 400 invalid-input and HTTP 422 business-rule distinction. FastAPI standard `RequestValidationError` behavior returns 422. A future implementation must register a sanitized handler mapping request shape/field/path/query validation errors to HTTP 400 and the shared JSON envelope, while retaining explicit 422 for invalid status transitions. Do not return/log raw bodies or framework internals. No application handler was written.

A structural OpenAPI check was performed: paths and methods were inspected against contract headings and relevant security/error declarations. A formal YAML/OpenAPI validator **was not executable in this checkpoint environment**: Python checks found no `yaml`, `openapi_spec_validator`, or `prance` modules, and no packages were installed. The prior Checkpoint 04 report records a successful draft validation at that time; it is historical evidence, not a new validation claim. Live API consistency is unverified because only the health scaffold exists.

## 7. Report lifecycle findings

Three statuses and the existing transition graph were preserved: pending to in_progress; in_progress to pending or resolved; resolved to in_progress. Pending to resolved and resolved to pending remain invalid; same-state requests are no-ops without duplicate history. Only administrators change status; students can change/delete only their own pending reports. The role policy for administrator editing/deleting remains distinct from the unresolved creation policy and must be interpreted as privileged admin management, not ?own pending? unless the admin is the owner.

Create plus initial history and status update plus history must be atomic. The status service existing row-lock step now explicitly requires revalidating after lock acquisition, so simultaneous requests cannot both act on stale state. Invalid value is 400; invalid transition is 422; unauthorized role is 403; missing/inaccessible resource may be 404. Tests and implementation remain planned.

## 8. Privacy, detection logs and retention

The minimum proposed event fields are user reference, optional report reference, non-reversible input reference, candidate/result metadata, model version, threshold, outcome, timestamp and optional latency. Do not persist raw submitted report text, credentials, tokens, or unnecessary personal data. Access is proposed admin-only for log listing. Candidate suggestions shown to students must be sanitized. The log must have a clear purpose and only remain linkable as long as approved evaluation/verification requires.

The existing proposed schedule is technically implementable but is **not approved institutional policy**: retain minimum linkable metadata through evaluation/final grading; delete or irreversibly anonymize within 30 calendar days after final grades; expire backups within 30 days after primary deletion. Feasibility depends on an identified policy owner, reliable grade-date trigger, deletion/anonymization job, backup lifecycle/expiry, audit evidence and tested restore/deletion interactions. No retention/deletion mechanism exists. Obtain written instructor/institution privacy approval for data categories, purpose, consent, start/end clock, deletion/anonymization, backup expiry, exceptions, ownership and incident handling before collecting real evaluation data. `LOG-04` remains planned only.

## 9. UI and planned test coverage

All 10 screens remain proposed and mapped. UI error-state requirements now specify expired-session handling. AUTH-05 is the applicable existing test and now covers both protected API and client behavior. No additional test ID was needed; inventory remains 116. The planned test outcome for AUTH-21/SEC-02 should verify both the proposed 403 and unchanged report/history data. Existing design includes mobile 360px, loading, empty, validation, unauthorized, network and server-error states. The prior prototype 360px inspection is not an application UI test; final contrast/usability/keyboard behavior remains unverified.

## 10. Updated inventories and technical state

| Inventory | Count | Checkpoint 05 result |
|---|---:|---|
| Technical requirements | 36 | Preserved; crosswalk remains the detailed map |
| API operations | 18 | Preserved; structurally reviewed against contract/OpenAPI |
| UI screens | 10 | Preserved; expiry behavior specified |
| Planned test cases | 116 | Preserved; AUTH-05 refined; no test executed |
| Database entities | 5 | Preserved; integrity and nullability documented |

Implementation remains planning-only plus the previously documented minimal FastAPI health scaffold. No frontend, authentication, report API, database, migration, NLP integration, deployment, CI/CD or application tests exist as verified features. No source code or dependency files were changed.

## 11. Files modified and created

Created:
- `docs/architecture/ARCHITECTURE_DECISION_REGISTER.md`
- `docs/architecture/TECHNICAL_DESIGN_VERIFICATION_MATRIX.md`
- `docs/reports/CHECKPOINT_05_TECHNICAL_DESIGN_REPORT.md`

Updated for design reconciliation/progress:
- `README.md`
- `docs/api/API_CONTRACT.md`
- `docs/architecture/DATABASE_DESIGN.md`
- `docs/architecture/REPORT_STATUS_RULES.md`
- `docs/architecture/ROLE_PERMISSION_MATRIX.md`
- `docs/architecture/SYSTEM_ARCHITECTURE.md`
- `docs/architecture/UI_DESIGN_SPECIFICATION.md`
- `docs/diagrams/DATABASE_ERD.mmd`
- `docs/planning/DEVELOPMENT_ROADMAP.md`
- `docs/planning/REQUIREMENTS_DECISION_REGISTER.md`
- `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md`
- `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`
- `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md`
- `docs/planning/TECHNICAL_TEST_SPECIFICATIONS.md`
- `docs/progress/TASK_002_PROGRESS.md`

Checkpoint 04 existing modifications/untracked documents were preserved. No files were staged or committed.

## 12. Verification results

- Requirement, API, screen and test inventory counts preserved; AUTH-05 reused, not added.
- Database entity and relationship terminology reconciled across DB design and ERD; no physical schema implied.
- Role, ownership, report creation and status rules cross-checked across role matrix, API, UI and lifecycle documents; admin creation remains pending approval.
- API/OpenAPI route/method inventory inspected. Formal current-run OpenAPI validation unavailable; details above.
- 23/23 README-relative links resolve; Markdown table delimiter checks and `git diff --check` completed after edits; `git diff --check` run after documentation changes.
- Ignored `docs/references/` and repository privacy constraints were not changed; sensitive-path scan was run on changed project documentation.
- No application tests were run, by scope. No application source or dependency manifests were modified.
- Git worktree remains on `main`; no stage/commit/push occurred. Remote was not contacted during this checkpoint, so current remote state is not reverified here.

## 13. Remaining human approval decisions

1. Task 001: written proposal approval/revisions and required feasibility/team/user/problem evidence remain pending.
2. Task 002: instructor/team acceptance of architecture, ERD/schema, role permissions, state machine, API/OpenAPI, privacy boundary and error contract remains pending.
3. NLP topology: clarify whether proposal in-process placement satisfies T3 or approve the separate private-container adjustment.
4. Administrator report creation: decide allow/deny and authorship semantics.
5. Detection logs: approve purpose, categories, consent, retention, deletion/anonymization and backup expiry with the institution as applicable.
6. Auth: select logout/revocation behavior and token lifecycle; benchmark password-hash settings later.
7. Privacy/evaluation: approve data collection, consent, participant protocol, test set and NLP evaluation targets before real data collection.
8. Hosting/CI/CD: identify host, HTTPS method, deployment and runner owners, cost limits, secret custody, resource capacity and recovery plan.
9. Confirm exact local academic source wording against preserved originals before formal acceptance; this checkpoint used readable text copies.

## 14. Readiness verdicts

- **Task 002 technical design readiness:** Prepared for instructor/team review; not fully ready for implementation because several mandatory acceptance choices are unresolved. Technical documentation is internally reconciled to the extent possible without deciding policy.
- **Task 002 formal academic acceptance:** **Pending / not accepted.** Task 001 approval remains pending; no approval evidence was found or fabricated.
- **Task 001:** Technical crosswalk work from Checkpoint 04 remains intact; formal acceptance pending.
- **Task 004.1:** Remains blocked. **Task 004.2:** Not started.

## 15. Recommended next development action

Submit the Task 001 proposal and Checkpoint 05 decision package for instructor review. Request written resolutions for ADR-01/02/03/05/06/08 and the design acceptance checklist, including privacy authority review where applicable. Record dated evidence, update the decision register and dependent docs, then ask the instructor/team to formally accept Task 002 before beginning implementation. Continue Task 003 repository acceptance independently only within its existing scope; do not start Task 004.1/004.2 before all recorded gates are satisfied.
