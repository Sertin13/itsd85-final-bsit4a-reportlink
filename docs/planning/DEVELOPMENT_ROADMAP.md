# Development Roadmap

Status vocabulary: **Not started**, **In progress**, **Implementation complete**, **Automated tests passed**, **Manual verification pending**, **External configuration pending**, **Blocked**, **Fully verified**. Current statuses below are grounded in this repository inspection. No roadmap task is complete merely because planning text exists.

| Task | Objective | Scope / acceptance gate | Dependencies | Requirements | Status / verification / blockers |
|---|---|---|---|---|---|
| 001 — Requirements validation and proposal approval | Read official sources and settle approved requirements | Complete traceability and record instructor approval or changes | Readable source documents, instructor confirmation | All | Crosswalk verification: 36 requirements, 18 API operations, 10 screens and 116 planned tests linked; project owner reports proposal approval, written evidence not independently verified; internal review remains in progress |
| 002 — Architecture, ERD and API design | Agree interfaces and data model | Reconcile architecture, ERD, API and role/status contracts; confirm NLP topology before NLP work | 001 inputs | All cross-cutting | In progress; Checkpoint 05 draft package and unresolved alternatives recorded; review remains open but does not block independent Task 004.1 foundation work; settle each policy before its dependent feature |
| 003 — Project foundation and configuration | Establish safe repository and planning baseline | Safe repository and verified source-derived plans | 001, 002 inputs; independent foundation work may proceed | DP/T and documentation items TBD | In progress; repository and traceability inspected; Task 004.1 is generating isolated environment/configuration/test evidence; formal milestone acceptance remains pending and is not a prerequisite for this work |
| 004: Application scaffolding, database, migrations and seed data | Create minimal app structure and persistence | Task 004.1 foundation and Task 004.2 database baseline; auth, report services and NLP are separate later tasks | Owner-authorized foundation work; unresolved business decisions before dependent features | B, D, T TBD | Task 004.1 technical review is recorded separately. As of Checkpoint 08.1, Task 004.2 had five models, two Alembic revisions, isolated PostgreSQL verification, database readiness, and 33 passing backend tests; no auth/report/NLP feature had started at that checkpoint. Task 005 auth implementation is now recorded in its own report; formal human acceptance of Task 004.1/004.2 remains pending. |
| 005 — Authentication and authorization | Implement approved roles and access controls | Auth and negative permission tests pass | 004 | B, Q TBD | Backend login and current-user routes, explicit-parameter Argon2id, HS256 validation, database-derived role dependency, bounded input, and atomic process-local login throttling implemented. Checkpoint 09.1: 55 backend tests pass, Ruff and pip checks pass, Docker auth smoke test passes. Formal Task 005 acceptance remains pending; browser session behavior and protected business endpoints remain for dependent tasks. |
| 006 — Report CRUD | Implement report lifecycle | API and permission tests pass | 005 | F, B, D TBD | Core collection list/create and item read/update operations implemented and covered by synthetic PostgreSQL API tests. DELETE remains deferred pending report deletion, history, and detection-log retention policy decisions; optional detection-log association is unavailable pending NLP/logging work. Admin creation denial remains a proposed, unapproved policy. See Checkpoint 10 and 10.1 reports. Automated tests for the implemented subset pass; formal Task 006 acceptance remains pending. |
| 007 — Location CRUD | Implement location management | API tests and admin permissions pass | 005 | B, D TBD | Location list/create/read/update/delete implemented with synthetic PostgreSQL authorization, normalization, uniqueness, concurrency, and referential-integrity tests; local loopback and Docker runtime checks pass. No migration was required. Technical implementation evidence is in Checkpoint 11; formal Task 007 human acceptance remains pending. |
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

- Proposal approval is the academic gate before development credit; the project owner reports approval, but the written decision is not present for independent verification. Keep that distinction. Complete requirements/design reviews before claiming compliance or implementing dependent business features.
- Task 003 foundation can proceed alongside source validation, but its matrix and report stay explicitly provisional until detailed endpoint-to-screen-to-test mapping and acceptance are complete.
- Owner-authorized independent Task 004.1 foundation work may proceed while Task 001-003 reviews continue. Do not implement unresolved business policies or real-data evaluation activities before their specific approvals. Preserve the no-credit-before-proposal-approval academic rule; the owner reports that proposal approval has occurred.
- The 116 numbered test specifications remain planning inventory items; selected Task 004.1 and Task 004.2 foundation behaviors now have separately evidenced executable tests. Administrator report-creation and detection-log retention decisions remain unapproved, and deployment/CI/CD/logging/security/NLP specifications remain planned. See the technical test specification and Checkpoint 08 report.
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

Task numbering is a tracking index, not a reason to postpone milestone-critical work. This document alone is not an approval record. The project owner explicitly authorized Task 004.2 database foundation work for Checkpoint 08 and Task 005 authentication work for Checkpoint 09; human acceptance remains pending. Task 005 evidence and remaining decisions are recorded in `docs/reports/CHECKPOINT_09_TASK_005_AUTHENTICATION_IMPLEMENTATION_REPORT.md`.
