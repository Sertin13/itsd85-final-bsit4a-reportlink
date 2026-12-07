# Task 011 — Student Frontend Progress

**Status:** Student frontend implementation and focused verification are recorded for Checkpoint 15. Formal Task 011 acceptance remains pending.

## Implemented student scope

- React, Vite, TypeScript and Tailwind application foundation with browser routing, shared responsive layout, reusable alerts/loading/empty/status components, and a typed API client.
- UI-01 login, UI-02 student dashboard, UI-03 report list with backend search/status/location/sort/pagination, UI-04 report submission and advisory duplicate suggestions, UI-05 report details and history, and UI-06 editing of the student's own pending report.
- Uses existing login, current-user, report, history, location and duplicate-check APIs. It does not add backend operations.
- Duplicate candidates are rendered only as the sanitized title, status and score returned by the backend; the UI does not request or link to another student's private report. Suggestions do not block submission.
- Disabled, unavailable, timeout, network and malformed duplicate-check responses produce a safe fallback and allow a normal report submission. When an optional detection-log association conflicts, the UI retries report creation without the optional association.
- Client validation mirrors title (5–150), description (10–2,000) and positive location requirements. Server errors are mapped for 400, 401, 403, 404, 409, 422, 429 and 503; field details are attached to relevant inputs where available.

## Authentication and privacy

- Access token exists only in volatile React application memory. It is not written to local/session storage, cookies, URLs or logs. Refresh requires a new login.
- A 401 from a protected request clears auth state, displays “Your session expired. Sign in again.” and redirects to login without displaying the failed protected response.
- Sign out clears the client token only. The stateless backend token remains valid until expiry; no server-side logout or revocation endpoint exists.
- The student workspace rejects non-student login responses. Public registration is not implemented.
- Frontend duplicate checking does not enable NLP. Backend processing remains default-off and constrained to the authorized synthetic-test boundary. No real student data or reports were used.

## Scope exclusions and blockers

- UI-07–UI-10 (administrator report queue, location administration and detection-log history) belong to later Task 012.
- Report deletion is omitted because its endpoint/policy is deferred. Account registration and token revocation are also absent from the API contract.
- Written NLP privacy/data-flow and detection-log retention approvals, approved production threshold/evaluation method, formal academic/task acceptance, contrast verification, usability evaluation, production hosting and CI/CD remain pending.
- The UI does not select/merge an existing report. Duplicate suggestions remain advisory and the student can continue submission.

## Verification evidence

- Frontend component/unit suite: 15 passing tests (Vitest + Testing Library).
- Browser suite: one passing Playwright Chromium test; login keyboard tab order verified; at 360 CSS pixels login, dashboard and report form have no horizontal document overflow; 1440px layout also has no horizontal overflow.
- Production build: `npm run build`.
- Lint: `npm run lint`.
- Dependency audit: `npm audit`.
- Live local integration: Vite `/api` proxy to FastAPI over the verified disposable loopback PostgreSQL test database. Synthetic-only login, location list, NLP-disabled fallback, report create/list/detail/history/edit and unauthenticated 401 were verified. No credentials/tokens were printed.
- Backend regression: 132 passing tests, one existing Starlette/AnyIO deprecation warning; Ruff lint/format and `pip check` passed.
- Full command output and commit evidence are in `docs/reports/CHECKPOINT_15_TASK_011_STUDENT_FRONTEND_REPORT.md`.
