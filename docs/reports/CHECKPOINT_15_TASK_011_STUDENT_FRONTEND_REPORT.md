# Checkpoint 15 — Task 011 Student Frontend

**Date:** 2026-12-08
**Baseline:** `58c76a4d47d7af903ed619a6f36f5ff5334510cd`
**Scope:** Student frontend implementation and local API integration. Administrator frontend, report deletion, NLP privacy approval, production deployment and formal academic acceptance remain outside this checkpoint.

## Summary

Task 011 adds the first application frontend using React 19, Vite 8, TypeScript, Tailwind CSS, React Router and a typed Fetch API client. It follows the existing ReportLink color, typography, spacing, status, navigation and screen specifications. The student UI contains login, dashboard, report list, report creation, report details/history, and pending-report editing (UI-01 through UI-06).

The frontend uses existing backend endpoints only. It does not implement account registration, report deletion, administrator screens, new API operations, automatic duplicate rejection or merging. Cross-student candidates are rendered only with the backend-sanitized title, status and score; the frontend does not expose a candidate detail link, description or owner identity.

## Screens and API integration

| Screen | Route | Implemented behavior | Existing API operations |
|---|---|---|---|
| Login | `/login` | Student sign-in, loading/error state, rejects admin role response | `POST /api/v1/auth/login` |
| Dashboard | `/dashboard` | Authorized total/status counts from API totals, recent reports, create shortcut | `GET /api/v1/reports` |
| Report list | `/reports` | Backend search, status/location filters, sorting, pagination, empty/error/loading states | `GET /api/v1/reports`, `GET /api/v1/locations` |
| Create report | `/reports/new` | Contract validation, location selection, duplicate check, advisory matches and submit | `GET /api/v1/locations`, `POST /api/v1/reports/duplicate-check`, `POST /api/v1/reports` |
| Report details | `/reports/:id` | Owner-scoped report information, location, status and history; edit shown only while own report is pending | `GET /api/v1/reports/{id}`, `GET /api/v1/reports/{id}/history`, `GET /api/v1/locations` |
| Edit report | `/reports/:id/edit` | Pre-filled form and PATCH for the current student's pending report; resolved/foreign report form suppressed | `GET /api/v1/reports/{id}`, `PATCH /api/v1/reports/{id}`, `GET /api/v1/locations` |

The HTTP client sends bearer authorization in request headers, omits cookies, disables HTTP cache, and never persists tokens. `VITE_API_BASE_URL` accepts only an origin without credentials/path/query/fragment; remote origins and production builds require HTTPS, and development HTTP is limited to loopback. Development Vite proxies `/api` to `127.0.0.1:8000`.

## Authentication, errors and NLP behavior

- The access token stays in volatile application memory. Refresh requires a new login. Client logout discards local state only; the stateless server token remains valid until expiry because the API has no logout/revocation operation.
- A 401 response to a protected request clears the user/token, displays “Your session expired. Sign in again.” and replaces the route with `/login`. Data from the failed protected response is not rendered.
- The student application refuses a login response with an admin role. Backend authorization and ownership checks remain the authority.
- UI feedback maps HTTP 400, 401, 403, 404, 409, 422, 429 and 503, with field details attached where the API provides them. Client validation mirrors the API title, description and location bounds.
- Duplicate check is an explicit user action after valid input. Editing title, description or location invalidates the previous result. The client checks response shape, candidate count, status and score range. Network, timeout, malformed response or NLP service failure produces an advisory unavailable message and leaves submission available. Optional detection-log association is omitted when no log ID exists; a log-association conflict retries normal submission without the optional association.
- Duplicate processing remains controlled by backend configuration. The live integration used the default disabled NLP path and synthetic data only. No real reports, accuracy measures, production threshold, privacy approval or evaluation result is claimed.

## Verification results

| Check | Result |
|---|---|
| Frontend unit/component tests | **15 passed** (`npm test -- --reporter=dot`, 4 test files) |
| Browser verification | **1 passed** (`npm run test:e2e`, Playwright Chromium). Login keyboard tab order was checked. Login, dashboard and create form showed no horizontal document overflow at 360 CSS pixels; the form also showed no overflow at 1440px. The runner emitted a non-failing Node notice that `NO_COLOR` was ignored because `FORCE_COLOR` is set. |
| Production build/type check | Passed (`npm run build`; Vite production bundle generated) |
| Frontend lint | Passed, no ESLint warnings (`npm run lint`) |
| npm dependency audit | **0 vulnerabilities** (`npm audit`) |
| Backend dependency check | Passed (`python -m pip check`) |
| Backend lint/format | Passed (`ruff check .`; `ruff format --check .`, 51 files already formatted) |
| Backend regression | **132 passed**, 1 existing Starlette/AnyIO deprecation warning, 0 failures (`python -m pytest -q`) |
| Live Vite-to-FastAPI integration | Passed through Vite `/api` proxy and isolated test database: synthetic login; locations list; disabled-NLP fallback; report create/list/detail/history/edit; unauthenticated request returned 401. No database credentials, generated password or token were printed. |
| Database and application source | No backend application source, dependency manifest, migration or OpenAPI file was changed. The existing disposable test database was the only database used for the local integration; the development database was not accessed. |

The UI verification covers the implemented student subset only. It is not execution of the full 116-case test inventory, a complete accessibility/contrast audit, usability evaluation, or formal acceptance.

## Documentation and traceability

Updated README, UI design specification, development roadmap and the UI/test execution statuses in the requirements traceability crosswalk. Added `docs/progress/TASK_011_PROGRESS.md`. The planning inventories remain 36 technical requirements, 18 API operations, 10 proposed screens and 116 planned tests. UI-07 through UI-10 and the related admin scenarios remain pending for Task 012; report deletion remains deferred because the backend operation is not implemented.

## Privacy, approval and remaining limitations

- Written NLP privacy/data-flow approval and detection-log retention policy remain pending. NLP was disabled for live integration; no real student data was used.
- The owner-reported instructor approval of the separate NLP container remains without independently verified written evidence.
- Formal Task 011 and prior academic/task acceptance remain pending; automated evidence is not human acceptance.
- No UI is provided for admin report management, locations, detection logs or status transitions. No report delete action or user registration exists.
- No server-side token revocation exists; sign out is client-only. No production API origin, HTTPS host, deployment, CI/CD or production token policy was configured.
- The UI can display sanitized duplicate suggestions but does not inspect another student's private report or implement a “choose existing report” action.

## Commit and publication status

This report was prepared before the authorized local commit. The final Checkpoint 15 response records the resulting commit hash and Git status. No GitHub push is performed by this checkpoint. Public deployment remains unready pending privacy/data-flow and retention approvals, production hosting/security configuration, broader accessibility and usability work, and formal acceptance.
