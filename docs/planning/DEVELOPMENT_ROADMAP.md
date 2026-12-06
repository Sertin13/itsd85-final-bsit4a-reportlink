# Development Roadmap

Status vocabulary: **Not started**, **In progress**, **Implementation complete**, **Automated tests passed**, **Manual verification pending**, **External configuration pending**, **Blocked**, **Fully verified**. Current statuses below are grounded in this repository inspection. No roadmap task is complete merely because planning text exists.

| Task | Objective | Scope / acceptance gate | Dependencies | Requirements | Status / verification / blockers |
|---|---|---|---|---|---|
| 001 — Requirements validation and proposal approval | Read official sources and settle approved requirements | Complete traceability and record instructor approval or changes | Readable source documents, instructor confirmation | All | Technically ready pending academic approval; 36/36 requirement rows, 18/18 API operations, 10/10 screens and 116/116 planned tests are cross-linked in the detailed crosswalk; written instructor decision remains pending |
| 002 — Architecture, ERD and API design | Agree interfaces and data model | Approved architecture, ERD, API and role/status contracts; confirm separate NLP container design for T3 | 001 | All cross-cutting | In progress; Checkpoint 05 reconciles draft decisions and records unresolved alternatives; Task 001 approval and Task 002 instructor/team acceptance remain pending; no schema/API implementation |
| 003 — Project foundation and configuration | Establish safe repository and planning baseline | Foundation files and verified source-derived plans | 001, 002 inputs; can bootstrap in parallel | DP/T and documentation items TBD | In progress; repository foundation and traceability verified; host tools inspected; isolated dependency installation and Task 004.1 runtime remain blocked by proposal/Task 001-002 acceptance; Docker CLI/Compose are present but daemon is unavailable; Task 003 acceptance remains pending |
| 004 — Application scaffolding, database, migrations and seed data | Create minimal app structure and persistence | Local app starts; migrations and deterministic development seed verified | Approved 001, approved 002, 003 | B, D, T TBD | Blocked before Task 004.1 implementation; proposal approval, Task 001 acceptance, Task 002 acceptance and Task 003 acceptance are not recorded |
| 005 — Authentication and authorization | Implement approved roles and access controls | Auth and negative permission tests pass | 004 | B, Q TBD | Not started |
| 006 — Report CRUD | Implement report lifecycle | API and permission tests pass | 005 | F, B, D TBD | Not started |
| 007 — Location CRUD | Implement location management | API tests and admin permissions pass | 005 | B, D TBD | Not started |
| 008 — Report status and history | Track transitions and audit history | Valid transition and history tests pass | 006–007 | B, D, Q TBD | Not started |
| 009 — NLP duplicate detection | Implement advisory TF-IDF/cosine ranking | Deterministic tests for same-location unresolved filtering, ranking, scores; never auto-merge | 002, 006, 008 | T TBD | Not started; proposal evaluation protocol recorded |
| 010 — Detection logs and fallback | Record results and handle NLP failures | Logs and fallback paths tested without losing user submission | 009 | B, Q TBD | Not started |
| 011 — Student frontend | Build student screens | Responsive student flows verified | 005–010 API contracts (can scaffold earlier only by explicit sequencing) | F TBD | Not started |
| 012 — Administrator frontend | Build admin screens | Admin management flows and access handling verified | 005–010, 011 | F TBD | Not started |
| 013 — Frontend and backend integration | Connect real client to API | End-to-end flows pass with configured local services | 011–012 | F, B TBD | Not started |
| 014 — Automated testing and security audit | Close coverage and security gaps | Agreed test suite and documented audit evidence | 004–013 | Q TBD | Not started |
| 015 — Docker and reverse proxy | Package deployment | Reproducible compose stack and proxy config verified | 004, 014 | DP TBD | Not started |
| 016 — CI/CD and public HTTPS deployment | Automate build and deploy to approved host | CI pipeline and live HTTPS verified; secrets protected | 014–015, host/runner access | DP TBD | Not started; external hosting/runner pending |
| 017 — NLP evaluation | Evaluate against approved protocol | Dataset/protocol, metrics, results and limitations documented | 009–010; source proposal method | T TBD | Not started; no results claimed |
| 018 — UAT, SUS and ISO/IEC 25010 | Conduct approved evaluation | Instruments, participants, consent, analysis, evidence documented | Stable deployment, instructor criteria | Evaluation TBD | Not started; criteria and approvals pending |
| 019 — System documentation and user manual | Produce technical and user docs | Current docs match delivered system | 013–018 | Documentation TBD | Not started |
| 020 — IEEE research paper | Prepare final paper | Meets instructor template/citation/evidence criteria | 017–019, rubric | Submission TBD | Not started; format criteria unverified |
| 021 — Final release, submission and defense | Package and defend project | Final checklist, deliverables, contribution evidence, demo and defense materials complete | 001–020 | All | Not started |

## Scheduling notes (technical recommendation)

- Task 001 and Task 002 are gates: resolve requirements before designing schemas or claiming compliance.
- Task 003 foundation can proceed alongside source validation, but its matrix and report stay explicitly provisional until detailed endpoint-to-screen-to-test mapping and acceptance are complete.
- Do not begin Task 004.1 implementation, builds, or runtime verification until the instructor's proposal approval and the Task 001/002 acceptance gates are documented. The Docker Hub pull succeeded during the latest diagnostic, so the prior registry DNS failure is not currently reproducible.
- The 39 database, deployment, CI/CD, logging, security and NLP test specifications and proposed administrator/retention decisions are planning artifacts only; none are implemented or executed. See the technical test specification and design readiness report.
- Establish a minimal CI workflow early after Task 004 (or once deterministic checks exist) instead of waiting until Task 016; Task 016 then hardens deployment automation. Confirm instructor milestones before rescheduling deliverable work.
- Plan a first deployable vertical slice soon after a minimal backend/frontend integration and compose path exist; this reduces late host surprises. Do not publish until approved host/privacy configuration is reviewed.
- Evaluation protocol, data collection, approvals, and test dataset should be planned before NLP implementation, not after it.
- Relative milestones are recorded below. Calendar deadlines remain unconfirmed.

## Milestone execution overlay (proposal p. 3; guideline section 10.1)
| Week | Required planned work |
|---|---|
| 1 | Confirm users and team; obtain instructor approval before development credit. |
| 2 | ERD, wireframes, stories, OpenAPI draft, repository, .env.example, ruleset and CI lint. Start relevant portions of Tasks 004 and 016 only after approval and design gates. |
| 3-4 | Login, roles, CRUD, NLP prototype, API tests and first deployment. Bring forward minimal portions of Tasks 011, 013, 015 and 016 as needed. |
| 5-6 | Feature completion, public HTTPS, automated deployment, client tests and tested backup/restore. |
| 7 | NLP evaluation, UAT, documentation drafts and fixes. |
| 8 | v1.0 release, final documents, demonstration and defense. |

Task numbering is a tracking index, not a reason to postpone milestone-critical work. No application development is authorized by this document alone.