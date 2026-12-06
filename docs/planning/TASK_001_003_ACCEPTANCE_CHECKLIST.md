# Tasks 001-003 Acceptance Checklist

**Status as of 2026-12-06:** Tasks 001-003 are in progress; no acceptance is inferred. Owners are roles, not named individuals, because team identities are unconfirmed.

| Acceptance item | Current status | Required evidence | Responsible role | Dependency | Recommended next action |
|---|---|---|---|---|---|
| Complete official source-to-requirement and endpoint/screen/test traceability (Task 001) | Developer crosswalk verification passed: 36 requirements, 18 API operations, 10 screens and 116 planned tests linked; academic acceptance pending | Source-cited crosswalk with all gaps, N/A decisions and unresolved interpretations reviewed | Developer team | Readable authoritative source documents | Submit the verified crosswalk and decision register for instructor review; record the written proposal decision |
| Approve proposal or required revisions | Pending; no evidence found | Written instructor decision and approved proposal/revision | Instructor; team prepares submission | Proposal and confirmed users/problem/scope | Obtain decision; record date and changes without inferring approval |
| Confirm users, problem, team roles, pilot representative, and feasibility | Unconfirmed | Team-confirmed details and instructor acceptance as required | Team; instructor for course acceptance | Proposal decision | Resolve details and update proposal/matrix |
| Accept architecture, schema/ERD, roles, status rules and API contract (Task 002) | Checkpoint 05 reconciled draft package; formal acceptance pending | Explicit review/acceptance record and reconciled artifacts | Instructor/team per course process | Task 001 decision | Review artifacts against approved proposal and record changes |
| Administrator report creation policy | Proposed denial; unapproved | Written instructor/team decision and aligned role/API/UI rules | Instructor and team | Task 002 design review | Confirm whether administrators may create student-submitted reports |
| Authentication token lifecycle and logout | JWT is proposed; no logout route or immediate revocation design exists | Written decision on client discard/expiry versus server revocation/session state and corresponding API behavior | Instructor/team per course process | Task 002 auth design | Record accepted behavior before authentication implementation |
| Detection-log retention and deletion policy | Proposed schedule; unapproved and unimplemented | Institutional/instructor-approved retention, deletion and backup expiry policy | Instructor/institution; team implements later | Privacy review and evaluation period | Approve or revise policy before collecting linkable data |
| HTTP 400 invalid input / 422 invalid transition | Draft contract aligned to guideline; implementation absent | Accepted API decision plus implementation tests when implemented | Instructor/team for design; developers for tests | Task 002 acceptance | Confirm contract semantics; preserve distinction in future tests |
| Private NLP service boundary | Private service recommended under AGENTS.md; proposal describes in-process; written confirmation of the proposal adjustment pending; no integration | Accepted architecture and boundary review (browser -> API; backend -> NLP; no NLP DB access) | Instructor/team; developers verify later | Task 001/T2 design acceptance | Obtain approval for separate service/container and its data boundary |
| Privacy/data handling plan | Pending approval | Approved data minimization, access, retention, incident and synthetic/test-data handling | Instructor/institution; team prepares | User/pilot and evaluation design | Review before collection or deployment |
| Evaluation protocol and targets | Proposal targets unconfirmed; no evaluation performed | Approved dataset/protocol, consent/participant process, metrics, limitations and approvals | Instructor/institution; team prepares | Privacy review and NLP design | Approve methodology and numeric targets before evaluation |
| Task 003 repository foundation and documentation acceptance | Foundation review complete; formal acceptance pending | Public-safe baseline, verified ignore rules, complete traceability, current docs, and approved environment/implementation readiness evidence | Developers; instructor as applicable | Task 001/002 decisions | Review Checkpoint 06 report and record remaining acceptance evidence |
| Development environment setup | Toolchain inspected; venv/dependency setup gated and not performed | Approved isolated environment, successful declared dependency install, imports and `pip check`; runtime only after Task 004.1 gate | Developers; instructor for upstream gates | Written proposal approval and Task 001-003 acceptance | Record approvals, then follow `DEVELOPMENT_ENVIRONMENT_READINESS.md` resume commands |
| Hosting, HTTPS, CI/CD and runner | Undecided; no deployment/workflow | Approved host, ownership, HTTPS, cost/free-tier status, runner access and deployment plan | Team/instructor/institution as applicable | Approved architecture and operational access | Agree arrangements before deployment work |

### Task 002 design decisions surfaced in Checkpoint 05

The architecture decision register records unresolved topology, administrator report creation, logout/revocation, retention/privacy, HTTP 400/422 implementation, schema integrity, and deployment choices. These remain proposed. Written source approval and institutional privacy evidence are required where identified; no item is treated as approved by this checklist update.

## Sequencing gate

Keep Task 004.1 blocked until written proposal approval and Tasks 001-003 acceptance are recorded. Keep Task 004.2 not started. The current backend remains a scaffold; no application tests have been implemented or executed.

### Checkpoint 06.1 update (2026-12-06)

The pre-implementation approval package and gate checklist are prepared for review; neither constitutes approval. Task 003 acceptance remains pending. See `../reports/PRE_IMPLEMENTATION_APPROVAL_PACKAGE.md` and `PRE_IMPLEMENTATION_GATE_CHECKLIST.md`. Checkpoint 04-06 documentation changes remain uncommitted at this point; the prior baseline commit remains HEAD.
