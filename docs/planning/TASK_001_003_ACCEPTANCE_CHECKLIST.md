# Tasks 001-003 Acceptance Checklist

**Status as of 2026-12-06:** Tasks 001-003 are in progress; no acceptance is inferred. Owners are roles, not named individuals, because team identities are unconfirmed.

| Acceptance item | Current status | Required evidence | Responsible role | Dependency | Recommended next action |
|---|---|---|---|---|---|
| Complete official source-to-requirement and endpoint/screen/test traceability (Task 001) | Developer crosswalk verification passed: 36 requirements, 18 API operations, 10 screens and 116 planned tests linked; internal milestone review pending, not a separate academic sign-off | Source-cited crosswalk with all gaps, N/A decisions and unresolved interpretations reviewed | Developer team | Readable authoritative source documents | Maintain the crosswalk; continue review independently of Task 004.1 foundation work |
| Approve proposal or required revisions | Owner reports instructor approval (Checkpoints 07-07.2); no written decision/revision supplied, so it remains owner-reported and not independently verified | Written instructor decision and approved proposal/revision | Instructor; team prepares submission | Proposal and confirmed users/problem/scope | Preserve the owner-reported status; add documentary details only if actually supplied |
| Confirm users, problem, team roles, pilot representative, and feasibility | Unconfirmed | Team-confirmed details and instructor acceptance as required | Team; instructor for course acceptance | Proposal decision | Resolve details and update proposal/matrix |
| Accept architecture, schema/ERD, roles, status rules and API contract (Task 002) | Checkpoint 05 reconciled draft package; internal review pending; not an academic Task 002 sign-off | Explicit review/acceptance record and reconciled artifacts | Instructor/team per course process | Task 001 decision | Continue design review; settle each decision before the feature that depends on it |
| Administrator report creation policy | Proposed denial; unapproved | Written instructor/team decision and aligned role/API/UI rules | Instructor and team | Task 002 design review | Confirm whether administrators may create student-submitted reports |
| Authentication token lifecycle and logout | JWT is proposed; no logout route or immediate revocation design exists | Written decision on client discard/expiry versus server revocation/session state and corresponding API behavior | Instructor/team per course process | Task 002 auth design | Record accepted behavior before authentication implementation |
| Detection-log retention and deletion policy | Proposed schedule; unapproved and unimplemented | Institutional/instructor-approved retention, deletion and backup expiry policy | Instructor/institution; team implements later | Privacy review and evaluation period | Approve or revise policy before collecting linkable data |
| HTTP 400 invalid input / 422 invalid transition | Draft contract aligned; Task 004.1 generic request-validation 400 and synthetic 422 handling implemented and tested; business endpoint tests remain pending | Accepted API decision plus endpoint tests when implemented | Developers; human design review remains pending | Relevant endpoint implementation | Preserve distinction and verify it in each business endpoint test |
| Private NLP service boundary | Private service recommended under AGENTS.md; proposal describes in-process; written confirmation of the proposal adjustment pending; no integration | Accepted architecture and boundary review (browser -> API; backend -> NLP; no NLP DB access) | Instructor/team; developers verify later | Task 001/T2 design acceptance | Obtain approval for separate service/container and its data boundary |
| Privacy/data handling plan | Pending approval | Approved data minimization, access, retention, incident and synthetic/test-data handling | Instructor/institution; team prepares | User/pilot and evaluation design | Review before collection or deployment |
| Evaluation protocol and targets | Proposal targets unconfirmed; no evaluation performed | Approved dataset/protocol, consent/participant process, metrics, limitations and approvals | Instructor/institution; team prepares | Privacy review and NLP design | Approve methodology and numeric targets before evaluation |
| Task 003 repository foundation and documentation acceptance | Foundation review pending as an internal milestone; does not block independent Task 004.1 foundation work | Public-safe baseline, verified ignore rules, complete traceability, current docs, and approved environment/implementation readiness evidence | Developers; instructor as applicable | Task 001/002 decisions | Continue Task 003 review; gather environment evidence during authorized Task 004.1 setup |
| Development environment setup | Checkpoint 07.2 setup and verification completed; Task 003 review pending | Isolated environment, declared dependency install, imports and `pip check`; recorded test/lint/runtime/build evidence | Developers | Authorized Task 004.1 foundation scope | Review evidence; do not infer Task 003 acceptance |
| Hosting, HTTPS, CI/CD and runner | Undecided; no deployment/workflow | Approved host, ownership, HTTPS, cost/free-tier status, runner access and deployment plan | Team/instructor/institution as applicable | Approved architecture and operational access | Agree arrangements before deployment work |

### Task 002 design decisions surfaced in Checkpoint 05

The architecture decision register records unresolved topology, administrator report creation, logout/revocation, retention/privacy, HTTP 400/422 implementation, schema integrity, and deployment choices. These remain proposed. Written source approval and institutional privacy evidence are required where identified; no item is treated as approved by this checklist update.

## Sequencing gate

The owner reports proposal approval and has authorized Task 004.1 and Task 004.2 foundation work; written approval evidence is not independently verified. Tasks 001-003 remain internal review milestones and are not separate academic prerequisites to this independent foundation work. Do not infer acceptance of any task from implementation evidence.

### Checkpoint 06.1 update (2026-12-06)

The pre-implementation approval package and gate checklist are prepared for review; neither constitutes approval. Task 003 acceptance remains pending. See `../reports/PRE_IMPLEMENTATION_APPROVAL_PACKAGE.md` and `PRE_IMPLEMENTATION_GATE_CHECKLIST.md`. Checkpoint 04-06 documentation changes remain uncommitted at this point; the prior baseline commit remains HEAD.

### Checkpoint 07 update (2026-12-06)

The project owner reports instructor proposal approval and authorizes development. This report does not include written approval evidence or individual Task 001-003 acceptances. Those gates remain pending; Task 004.1 setup and implementation have not started. See `../reports/CHECKPOINT_07_TASK_004_1_IMPLEMENTATION_REPORT.md`.

### Checkpoint 07.2 gate correction (2026-12-06)

The project owner explicitly authorized correction of internal gates and isolated Task 004.1 foundation implementation. Tasks 001-003 remain in progress and are not marked accepted. The proposal approval remains owner-reported; no written evidence was supplied. Unresolved NLP, administrator, auth, retention, privacy/evaluation and hosting decisions apply only before their dependent features or activities.


### Checkpoint 07.2 implementation evidence

Task 004.1 foundation work was authorized and verified; this does not mark Tasks 001-003 accepted. The project owner reports instructor proposal approval; no written evidence was supplied. Foundation test/lint/runtime/build outcomes are recorded in ../reports/CHECKPOINT_07_2_TASK_004_1_IMPLEMENTATION_REPORT.md. At the time of this 2026-12-06 entry, Task 004.2 had not started.

### Checkpoint 08 update (2026-12-06)

The project owner authorized and the developer implemented the Task 004.2 database foundation. Technical verification and limitations are recorded in `../reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md`. Formal Task 004.2 and Task 004.1 human acceptance remains pending; Tasks 001–003 remain in progress. This update does not supply or imply instructor approval evidence, privacy/evaluation approval, or acceptance of the proposed NLP/admin/retention decisions.
