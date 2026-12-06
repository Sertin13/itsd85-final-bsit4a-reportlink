# Task 001 Progress Checkpoint

## Current status

**In progress; technical source audit prepared, instructor approval pending.**

## Completed technical preparation

- Reviewed the readable local text copies of the official guideline, ReportLink proposal and Project Development Workflow. Original PDFs were preserved.
- Expanded the requirements matrix with the 36 official F/B/D/Q/DP/T IDs, proposal approval criteria, documentation/evaluation requirements, repository/milestone rules, defense/grading and academic-honesty requirements.
- Added a design-to-test crosswalk. The 76 existing API/auth/status/UI cases and 39 new technical test specifications are plans only; `AUTH-21` adds a proposed administrator report-creation denial case.
- Documented the proposed decision that administrators manage existing reports but do not create student-submitted facility reports.
- Documented a proposed detection-log retention schedule through final grades, followed by deletion/anonymization within 30 days and backup expiry within 30 days after primary deletion.
- Preserved the distinction between official requirements and proposal-specific targets.

## Pending acceptance and blockers

- No instructor approval, approved revision decision, or written acceptance evidence was found.
- Confirm proposal contents, real user group/problem, team roles, pilot representative, privacy plan and eight-week feasibility with the instructor.
- Instructor approval is required before development receives credit (guideline section 2, p. 4).
- Proposal-specific NLP split/targets and the proposed administrator/retention decisions remain unapproved.

## Resume instructions

1. Obtain and record the instructor's proposal decision and revisions.
2. Update the matrix and proposal scope to match that decision.
3. Keep all test entries labeled planned until implementation and execution evidence exist.
4. Do not mark Task 001 complete or begin implementation solely because the technical draft is internally consistent.


## Current-state reconciliation (2026-12-06)

This dated summary supersedes older repository-state observations in this checkpoint. The public GitHub API returned HTTP 200 for the repository and an empty branch list; `git ls-remote origin` and `git ls-remote --heads origin` both exited 0 with no refs. Local `main` has no commit and project files are untracked. Tasks 001-003 remain in progress; no instructor approval or task acceptance evidence was found. The consolidated open items and evidence owners are in `docs/planning/TASK_001_003_ACCEPTANCE_CHECKLIST.md`.
