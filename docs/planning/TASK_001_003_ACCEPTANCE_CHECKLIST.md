# Tasks 001-003 Acceptance Checklist

**Status as of 2026-12-06:** Tasks 001-003 are in progress; no acceptance is inferred. Owners are roles, not named individuals, because team identities are unconfirmed.

| Acceptance item | Current status | Required evidence | Responsible role | Dependency | Recommended next action |
|---|---|---|---|---|---|
| Complete official source-to-requirement and endpoint/screen/test traceability (Task 001) | Partial; 36 technical IDs indexed; detailed crosswalk remains open | Reviewed source citations and complete traceability matrix with each gap identified | Developer team | Readable authoritative source documents | Finish the endpoint-screen-test links and document unresolved interpretations |
| Approve proposal or required revisions | Pending; no evidence found | Written instructor decision and approved proposal/revision | Instructor; team prepares submission | Proposal and confirmed users/problem/scope | Obtain decision; record date and changes without inferring approval |
| Confirm users, problem, team roles, pilot representative, and feasibility | Unconfirmed | Team-confirmed details and instructor acceptance as required | Team; instructor for course acceptance | Proposal decision | Resolve details and update proposal/matrix |
| Accept architecture, schema/ERD, roles, status rules and API contract (Task 002) | Draft reconciled; acceptance pending | Explicit review/acceptance record and reconciled artifacts | Instructor/team per course process | Task 001 decision | Review artifacts against approved proposal and record changes |
| Administrator report creation policy | Proposed denial; unapproved | Written instructor/team decision and aligned role/API/UI rules | Instructor and team | Task 002 design review | Confirm whether administrators may create student-submitted reports |
| Detection-log retention and deletion policy | Proposed schedule; unapproved and unimplemented | Institutional/instructor-approved retention, deletion and backup expiry policy | Instructor/institution; team implements later | Privacy review and evaluation period | Approve or revise policy before collecting linkable data |
| HTTP 400 invalid input / 422 invalid transition | Draft contract aligned to guideline; implementation absent | Accepted API decision plus implementation tests when implemented | Instructor/team for design; developers for tests | Task 002 acceptance | Confirm contract semantics; preserve distinction in future tests |
| Private NLP service boundary | Proposed separate private service; approval pending; no integration | Accepted architecture and boundary review (browser -> API; backend -> NLP; no NLP DB access) | Instructor/team; developers verify later | Task 001/T2 design acceptance | Obtain approval for separate service/container and its data boundary |
| Privacy/data handling plan | Pending approval | Approved data minimization, access, retention, incident and synthetic/test-data handling | Instructor/institution; team prepares | User/pilot and evaluation design | Review before collection or deployment |
| Evaluation protocol and targets | Proposal targets unconfirmed; no evaluation performed | Approved dataset/protocol, consent/participant process, metrics, limitations and approvals | Instructor/institution; team prepares | Privacy review and NLP design | Approve methodology and numeric targets before evaluation |
| Task 003 repository foundation and documentation acceptance | In progress | Reviewed public-safe baseline, verified ignore rules, complete traceability, accepted docs | Developers; instructor as applicable | Task 001/002 decisions | Resolve publication redactions and complete acceptance evidence |
| Hosting, HTTPS, CI/CD and runner | Undecided; no deployment/workflow | Approved host, ownership, HTTPS, cost/free-tier status, runner access and deployment plan | Team/instructor/institution as applicable | Approved architecture and operational access | Agree arrangements before deployment work |

## Sequencing gate

Keep Task 004.1 blocked until written proposal approval and Tasks 001-003 acceptance are recorded. Keep Task 004.2 not started. The current backend remains a scaffold; no application tests have been implemented or executed.
