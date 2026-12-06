# Checkpoint 04 - Task 001 Requirements Finalization Report

**Date:** 2026-12-06
**Task 001 outcome:** Technically ready, pending academic approval.
**Formal Task 001 status:** In progress; no instructor approval is claimed.

## 1. Executive summary

Completed the technically resolvable requirements and traceability documentation. The detailed crosswalk now has one metadata/acceptance row for each of the 36 official technical requirement IDs, maps all 18 API operations and 10 proposed UI screens, and maps each of the 116 unique planned tests to requirement IDs and relevant API/screen/entity targets or explicit N/A. Automated document checks found no unmapped technical requirement, API operation, screen or test. These are design mappings only: no application test was implemented or executed, and no implementation compliance is claimed.

The proposal remains unapproved. The most material source discrepancy is that the proposal places NLP in the backend process while the architecture proposes a separate private NLP container. This and other human decisions are explicitly recorded; they do not prevent independent traceability work but do block formal academic acceptance or dependent implementation.

## 2. Authoritative sources inspected

- `AGENTS.md`, `README.md`, project scope, roadmap, requirements matrix, technical test specifications, acceptance checklist and Task 001 checkpoint.
- Architecture/database/role/status/UI specifications, API contract, OpenAPI draft, database ERD and static wireframe prototype.
- Local readable text copies of the ITSD 85 Final Project Requirements and Guidelines v1.1 (20 Oct 2026), the ReportLink proposal, and Project Development Workflow, all retained under ignored `docs/references/`. Original PDFs were preserved and not modified. Source citations below refer to section/page locations in the guideline and proposal, not to copied source text. The original PDFs were not independently re-extracted during this checkpoint.

## 3. Requirements and test inventory

| Inventory | Count | Result |
|---|---:|---|
| Official technical requirements | 36 | F1-F6 (6), B1-B9 (9), D1-D4 (4), Q1-Q5 (5), DP1-DP6 (6), T1-T6 (6); IDs preserved |
| API operations | 18 | API-01..API-18; operation names linked to requirements, applicable screens/entities and API test IDs |
| Proposed UI screens | 10 | UI-01..UI-10; each linked to requirements, API operations and UI test IDs |
| Planned test cases | 116 | API 18 + AUTH 21 + STATUS 20 + UI-TEST 18 + technical 39; unique IDs |

The 36 technical items are not the entirety of the academic guideline. Separate APR, DOC, EVAL, repository, milestone and final-submission criteria remain in the main matrix and decision register; this crosswalk does not collapse those into the technical count.

## 4. Traceability coverage metrics

| Measure | Mapped | Coverage | Notes |
|---|---:|---:|---|
| Requirement metadata/acceptance rows | 36/36 | 100% | Includes source, type, priority, module/task, dependencies, criterion and implementation/verification/approval state |
| Requirements with at least one planned test | 36/36 | 100% | Every requirement row lists test IDs; test plan remains unexecuted |
| API operations with requirement and planned-test links | 18/18 | 100% | API-17 health and API-18 docs have N/A UI mapping, which is appropriate |
| UI screens with requirement, API and planned-test links | 10/10 | 100% | UI-01..UI-10 |
| Planned tests with requirement mapping | 116/116 | 100% | API/auth/status/UI/technical test rows; explicit N/A used for non-applicable endpoints/screens/entities |
| Duplicate requirement IDs / planned test IDs | 0 / 0 | 0 | Checked within canonical inventories |
| Tests executed | 0/116 | 0% | All are specifications only |

The complete row-level data is in `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`. This 100% is mapping coverage, not test pass rate or feature completion.

## 5. Source discrepancies, gaps and scope review

1. **NLP topology:** proposal section 5 describes TF-IDF/cosine processing locally in the backend. The architecture proposes a separate private NLP container to use the own-container option under official T3 (guideline section 3.6 p.7). The separate-service choice is an unapproved architecture/proposal adjustment; record instructor decision before Task 002 acceptance or integration work.
2. **Administrator report creation:** proposal section 4 says administrators manage reports and locations; the current role/API drafts add a student-only report-creation restriction (proposed HTTP 403). The proposal does not explicitly settle this restriction. It remains a Task 002 human decision, not an official requirement.
3. **Authentication choice:** official B3 allows bcrypt or Argon2 and JWT or secure session cookies (guideline section 3.2 p.6). The matrix now states the alternatives accurately. Argon2/JWT are selected by the proposed stack, not uniquely required by the guideline.
4. **List query names:** the guideline's section 6.3 example uses `limit`, `sort` and `q`; the API draft uses `page_size`, `sort_by` and `search`. The required capabilities (pagination/filtering/sorting) are represented, while parameter naming is a design choice to accept in Task 002.
5. **400/422 behavior:** the contract aligns invalid input to HTTP 400 and business-rule validation to HTTP 422 per guideline section 6.2 p.11. The scaffold has not implemented those handlers; runtime behavior is unverified.
6. **Coverage limits:** every item is linked, but some test cases are broad scenario summaries. The UI specification describes expired-session handling without a dedicated named UI-TEST case. Expand test granularity during implementation planning as needed; do not count this as executed coverage.
7. **No unsupported scope found in the inspected planning artifacts:** the documented feature scope follows the proposal and the stated exclusions; suggestions remain advisory. The private NLP topology and administrator creation rule are assumptions called out above.

No requirement IDs or planned test IDs were added, removed or renamed. No evaluation results, instructor decisions or new features were invented.

## 6. Corrections and files changed

Created:

- `docs/planning/REQUIREMENTS_TRACEABILITY_CROSSWALK.md`
- `docs/planning/REQUIREMENTS_DECISION_REGISTER.md`
- `docs/reports/CHECKPOINT_04_REQUIREMENTS_FINALIZATION_REPORT.md`

Updated:

- `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md` - corrected B3 alternatives and links to detailed crosswalk, replacing duplicate condensed mapping table.
- `docs/planning/PROJECT_SCOPE.md` - made the proposal/architecture NLP topology discrepancy explicit.
- `docs/planning/DEVELOPMENT_ROADMAP.md` - records technical readiness separately from approval.
- `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md` - updates Task 001 traceability evidence/status.
- `docs/progress/TASK_001_PROGRESS.md` - adds a dated current state and notes the initial local baseline commit supersedes old Git-state history.
- `README.md` - links the decision register, crosswalk, checklist and this report; updates traceability description.

Historical checkpoint entries were preserved. No application source, dependency manifest or private reference was modified. No files were staged, committed or pushed.

## 7. Human approval decisions

See `docs/planning/REQUIREMENTS_DECISION_REGISTER.md`. Mandatory Task 001 proposal approval blockers include the instructor's written proposal decision, validation of the real user/problem/pilot and feasibility, team role/timeline confirmation, proposal privacy and evaluation-plan acceptance, and originality/no-cost/license criteria as applicable under APR-01..08. Later decisions include the NLP service topology, administrator report-creation policy, detection-log retention, API design acceptance, UAT approvals, and hosting/CI/CD arrangements.

## 8. Verification results

- Unique technical requirement IDs: 36; all match the expected F/B/D/Q/DP/T ranges.
- Unique planned test IDs: 116; no duplicates in the canonical crosswalk test table.
- Requirement-to-test links: 36/36; no requirement row has an empty test mapping.
- API operation mappings: 18/18; no API row lacks a requirement mapping. The 18 contract method/path pairs and 18 OpenAPI method/path pairs were compared in this checkpoint and matched exactly; OpenAPI structural validation was previously reported, not rerun here.
- Screen mappings: 10/10; no screen row lacks a requirement mapping.
- Individual test mappings: 116/116; no test row lacks requirement IDs.
- All 20 README local links and Markdown/table shape passed the verification pass.
- No credential values or identifying machine paths are intended in changed documents; private source content remains excluded.
- No application tests were run. OpenAPI validation/mobile prototype checks cited in older reports are historical document/prototype evidence only.

## 9. Separate readiness conclusions

- **Technical requirements documentation:** Ready for Task 001 review. The 36 source-derived technical rows include acceptance criteria and statuses; source discrepancies are explicit.
- **Requirements traceability:** Technically ready for review. Crosswalk mapping coverage is 100% across 36 requirements, 18 API operations, 10 screens and 116 planned cases. Test execution and implementation compliance remain outstanding.
- **Formal academic acceptance:** Not ready. Task 001 remains in progress pending genuine instructor proposal decision and acceptance evidence.

## 10. Remaining blockers and next action

Do not mark Task 001 fully accepted or begin Task 004.1/004.2. Present the proposal and decision register to the instructor, record approval/revisions, then reconcile approved requirements and obtain Task 002 and Task 003 acceptance. Only after the explicit approval gates are evidenced should Task 004.1 resume.
