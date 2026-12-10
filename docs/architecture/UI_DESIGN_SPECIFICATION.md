# ReportLink UI Design Specification

## 1. Design Objectives

- Clean and minimalist dashboard interface.
- Responsive desktop and mobile layouts.
- Accessible forms and navigation.
- Clear report status indicators.
- Consistent components across all screens.
- Minimal development complexity.

## 2. Proposed Visual Identity

| Element | Value |
|---|---|
| Primary | #176B57 |
| Sidebar | #123B35 |
| Background | #F8FAFC |
| Surface | #FFFFFF |
| Primary text | #17252A |
| Secondary text | #64748B |
| Border | #E2E8F0 |
| Pending | Amber |
| In Progress | Blue |
| Resolved | Green |
| Error | Red |
| Typography | System sans-serif |
| Border radius | 8px |
| Base spacing | 4px |

Status indicators must include readable text.
Color alone must not communicate status.

Verify contrast before finalizing the UI.

## 3. Application Layout

Desktop:
- Left sidebar navigation.
- Main content area.
- Page title and primary actions.
- Responsive cards and tables.

Mobile:
- Final application navigation should collapse or otherwise provide compact access on narrow screens. The current HTML prototype uses a wrapping screen selector; it is not the final application navigation.
- Single-column content.
- Stacked forms and report cards.
- Minimum supported viewport: 360px.

Avoid horizontal page overflow.

## 4. Screen Inventory

| ID | Screen | Route | Access |
|---|---|---|---|
| UI-01 | Login | /login | Public |
| UI-02 | Dashboard | /dashboard | Authenticated |
| UI-03 | Report list | /reports | Authenticated |
| UI-04 | Create report | /reports/new | Student |
| UI-05 | Report details | /reports/:id | Authorized |
| UI-06 | Edit report | /reports/:id/edit | Authorized |
| UI-07 | Admin report queue | /admin/reports | Admin |
| UI-08 | Location list | /locations | Authenticated |
| UI-09 | Location create/edit | /admin/locations/new or /admin/locations/:id/edit | Admin |
| UI-10 | Detection history | /admin/detection-logs | Admin |

## 5. Screen Specifications

### UI-01 Login

Components:
- ReportLink branding.
- Email input.
- Password input.
- Sign-in button.
- Validation and server error messages.
- Loading indicator.

API:
POST /api/v1/auth/login

Successful student login redirects to the dashboard. The Task 011 client holds the access token only in volatile application memory; it does not persist tokens in browser storage, cookies or URLs. A page reload requires sign-in again. Client logout discards local auth state only; the token remains usable until expiry because no server-side logout or revocation operation exists.

### UI-02 Dashboard

Components:
- Total report count.
- Pending report count.
- In-progress report count.
- Resolved report count.
- Recent reports.
- Student-only create report shortcut.

Students see only authorized report statistics.
Administrators see administrative statistics.

Use report list API totals with status filters.
Do not calculate totals from only one paginated page.

### UI-03 Report List

Components:
- Search input.
- Status filter.
- Location filter.
- Category filter and category label.
- Sorting.
- Paginated table or mobile cards.
- View report action.
- Student-only create report action.
- Empty state.

API:
GET /api/v1/reports

### UI-04 Create Report

Access: Student only. Administrators do not create student facility
reports under the proposed role policy; instructor approval remains
pending.

Components:
- Title input.
- Description textarea.
- Location selector.
- Required concern-category selector (eight selectable values).
- Check duplicates button.
- Automated suggestion panel.
- Submit report button.
- Cancel action.

APIs:
GET /api/v1/locations
POST /api/v1/reports/duplicate-check
POST /api/v1/reports

Display validation errors near the relevant fields.

Changes to the report title, description or location
invalidate stale duplicate suggestions.

Run duplicate checking for the current input before
final submission where available.

Users may continue if NLP is unavailable.

### UI-05 Report Details

Components:
- Report title and description.
- Location.
- Concern category, including the legacy `Uncategorized` label where applicable.
- Current status.
- Submission timestamp.
- Status history.
- Authorized edit and delete actions.
- Admin status controls where appropriate.

APIs:
GET /api/v1/reports/{id}
GET /api/v1/reports/{id}/history

### UI-06 Edit Report

Components:
- Prepopulated title.
- Prepopulated description.
- Location selector.
- Category selector; historical uncategorized values remain unchanged unless a selectable category is chosen.
- Save button.
- Cancel button.
- Validation messages.

API:
PATCH /api/v1/reports/{id}

Students cannot edit non-pending reports.

### UI-07 Administrator Report Queue

Components:
- Location groups, each identified by `location_id`.
- Category subgroups and accurate report totals.
- Search, status, category and location filters.
- Paginated location groups and bounded individual category-report pages.
- Individual report detail links.
- Status management.
- Existing permitted report editing and status actions on report detail screens.

APIs:
GET /api/v1/reports/groups
GET /api/v1/reports/groups/{location_id}/categories/{category}
PATCH /api/v1/reports/{id}/status

Only administrators may access the queue.

### UI-08 Location List

Components:
- Building and room list.
- Search.
- Sorting.
- Pagination.
- Administrator-only create, edit and delete actions.

The static prototype shows administrator controls as an admin
preview. Student access is read-only and must hide those controls.
The prototype does not enforce roles.

API:
GET /api/v1/locations

### UI-09 Location Create/Edit

Components:
- Building input.
- Room input.
- Save button.
- Cancel button.
- Validation and conflict messages.

APIs:
POST /api/v1/locations
PATCH /api/v1/locations/{id}

Use a shared form component.

### UI-10 Detection History

Components:
- Detection timestamp.
- Input reference.
- Candidate count.
- Similarity scores.
- Algorithm version.
- Processing latency.
- Outcome.
- Filters and pagination.

API:
GET /api/v1/detection-logs

Administrator-only access.

### Checkpoint 16 implementation evidence

Task 012 implements the administrator screens using the existing React/Vite client and documented REST operations. UI-07 supports report search, status/location filters, pagination, details, permitted field edits, documented status transitions and history. UI-08 is shared: students can read locations, while administrators receive management actions. UI-09 provides administrator location create/edit and deletion with duplicate and referenced-location conflict feedback. UI-10 lists and filters detection logs and renders only minimized candidate identifiers and scores; unexpected response text is not displayed.

The application does not add report deletion, administrator report creation, account management, or an NLP health endpoint. Dashboard counts come from report-list API totals; NLP availability is described only from actual duplicate-check behavior because no health operation is exposed. Five Playwright tests and 19 Vitest tests passed for the recorded scope; formal acceptance and broader accessibility, contrast, desktop and screen-reader checks remain pending.

## 6. Duplicate Detection UI

The suggestion panel must:

- Identify suggestions as automated.
- Display ranked potential duplicates.
- Display similarity scores.
- Show sanitized candidate information.
- Allow authorized report viewing.
- Allow users to review sanitized summaries.
- Allow users to continue submission.

Never expose another student's personal details.

No automatic report rejection or merging.

Unavailable integration message:

Duplicate detection is temporarily unavailable.
You may continue submitting your report.

## 7. Shared UI Components

- Button
- Input
- Textarea
- Select
- StatusBadge
- DataTable
- ReportCard
- Pagination
- SearchBar
- FilterBar
- ConfirmDialog
- Alert
- LoadingIndicator
- EmptyState
- Sidebar
- MobileNavigation

Prefer reusable components over duplicated layouts.

## 8. Accessibility Requirements

- Proper form labels.
- Keyboard navigation.
- Visible focus indicators.
- Semantic HTML.
- Accessible dialog controls.
- Readable text contrast.
- Descriptive error messages.
- Screen reader announcements for dynamic feedback.
- Status text alongside status colors.

## 9. Error and Loading States

Every API-driven screen must handle:

- Initial loading.
- Empty results.
- Successful responses.
- Validation errors.
- Unauthorized access.
- Expired sessions.
- Network failures.
- Unexpected server errors.

For an HTTP 401 caused by an expired session, clear the client authentication state, show a concise Your session expired. Sign in again. message, route to `/login`, and do not render data from the failed protected response. This extends planned `AUTH-05`; it does not add a test ID or change the inventory count.

Disable duplicate submissions while requests are pending.

Use confirmation dialogs before destructive actions.

## 10. Planned Frontend Tests

| ID | Scenario |
|---|---|
| UI-TEST-01 | Valid login |
| UI-TEST-02 | Invalid login |
| UI-TEST-03 | Student dashboard |
| UI-TEST-04 | Report submission |
| UI-TEST-05 | Duplicate suggestions |
| UI-TEST-06 | NLP unavailable fallback |
| UI-TEST-07 | Edit own pending report |
| UI-TEST-08 | Delete own pending report |
| UI-TEST-09 | Student denied admin route |
| UI-TEST-10 | Admin report queue |
| UI-TEST-11 | Admin status update |
| UI-TEST-12 | Location creation |
| UI-TEST-13 | Referenced location deletion conflict |
| UI-TEST-14 | Detection history |
| UI-TEST-15 | Responsive 360px viewport |
| UI-TEST-16 | Keyboard navigation |
| UI-TEST-17 | Server validation errors |
| UI-TEST-18 | Search and pagination |

## 11. Requirements Mapping

- F1: REST-only communication.
- F2: Ten proposed screens.
- F3: Client validation and server errors.
- F4: Desktop and 360px responsive layout.
- F5: Role-based UI.
- F6: Accessibility.
- Q2: Automated frontend tests.
- T6: Responsible machine-generated suggestions.

## 12. Verification Status

This document defines the proposed frontend design.

Visual identity, routes and component conventions
are technical design recommendations.

Checkpoint 15 implements student screens UI-01 through UI-06:
login, dashboard, report list, report creation, report details
with status history, and editing the student's own pending
reports. UI-07 through UI-10 remain outside Task 011 and are
not implemented in the student application. Report deletion is
not exposed because its API remains deferred.

The token is held in memory only. A protected API 401 clears
client authentication, shows the session-expired message and
routes to login; client logout does not revoke the stateless
server token. Admin accounts are not admitted to the student
workspace. Account registration is not implemented.

Frontend component tests and a Playwright Chromium test were
run at 360 CSS pixels; login, dashboard and report form had no
horizontal document overflow, and login fields were reachable
by keyboard. Live local integration used only generated
synthetic data against the disposable PostgreSQL test database.
The NLP endpoint returned its disabled fallback; no real report
or student data was processed.

Formal Task 011 acceptance, contrast verification, usability
testing, written NLP privacy/data-flow approval and real-data
evaluation remain pending. The 18 UI test IDs remain the planned
inventory; only the subset recorded in the traceability crosswalk
has frontend evidence.
