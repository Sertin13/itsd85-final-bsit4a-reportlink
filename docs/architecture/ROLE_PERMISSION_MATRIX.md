# ReportLink Role and Permission Matrix

## 1. User Roles

The system supports two roles:

- student
- admin

All protected endpoints require a valid JWT.
Authorization must be enforced by the backend.

## 2. Permission Matrix

| Action | Student | Admin |
|---|---|---|
| Login | Allowed | Allowed |
| View own profile | Allowed | Allowed |
| View own reports | Allowed | Allowed |
| View all reports | Denied | Allowed |
| Create student facility report | Allowed | Proposed deny; approval pending (DEC-07) |
| Edit own pending report | Allowed | Not applicable; admins use the admin edit permission below |
| Delete own pending report | Allowed | Not applicable; admins use the admin delete permission below |
| Edit other reports | Denied | Allowed |
| Delete other reports | Denied | Allowed |
| Change report status | Denied | Allowed |
| View own report history | Allowed | Allowed |
| View all report history | Denied | Allowed |
| View locations | Allowed | Allowed |
| Create location | Denied | Allowed |
| Edit location | Denied | Allowed |
| Delete location | Denied | Allowed with constraints |
| Check duplicate reports | Allowed | Allowed |
| View detection logs | Denied | Allowed |
| Change user roles | Denied | Outside MVP |

## 3. Student Authorization

Students can access their own reports.

Students may edit or delete a report only when:

- The authenticated user owns the report.
- The report status is pending.

Students cannot directly change report status.

Students cannot create, edit or delete locations.

Students cannot access administrative detection logs.

Duplicate suggestions may contain sanitized information
about reports owned by other users.

Suggested reports must not expose names, email addresses,
private descriptions or administrative metadata.

## 4. Administrator Authorization

Administrators can:

- View all reports.
- Review and manage existing reports.
- Do not create student-submitted facility reports in the proposed design.
- Change report status.
- Review report history.
- Create, edit and delete locations.
- Review detection logs.
- Detection-log retention follows the unapproved proposal in `DATABASE_DESIGN.md`; no public cleanup operation is provided.

Locations referenced by existing reports cannot be deleted.

Administrative endpoints must verify the authenticated role.

## 5. Authentication Rules

- Passwords are stored using a modern adaptive password hash; Argon2id is the proposed selection, not an instructor-mandated algorithm. Tune and record parameters on target hardware before implementation.
- Successful login returns a signed JWT access token. Validate the fixed allowed algorithm and token integrity, expiry, and configured issuer/audience claims. Keep signing keys server-side and out of logs/client source.
- The draft login response says `expires_in: 3600`; this is a proposed one-hour access-token lifetime, not an approved policy.
- The API inventory has no logout endpoint. The Task 011 frontend keeps the access token in volatile application memory and client logout discards local state only; it does not immediately revoke the stateless token. Server-side revocation/session state and a logout operation remain a separate policy decision. Do not claim immediate logout revocation.
- Invalid credentials return HTTP 401.
- Expired or invalid tokens return HTTP 401.
- Authenticated users without permission receive HTTP 403.
- Unauthorized private resources may return HTTP 404
  to prevent resource enumeration.

Never return password hashes in API responses.

Never trust a role or user ID supplied by the client.

The backend determines identity from verified authentication.

## 6. Account Provisioning

Public registration is outside the initial MVP.

Development accounts will be created using synthetic seed data.

Production account provisioning requires approval.

Default passwords must not be used in public deployment.

User role changes are not exposed as public API operations.

The proposal assigns report submission to students and report
review/management to administrators. The proposed decision is that
administrators manage existing reports but do not create student
facility reports. This access rule requires instructor approval.

## 7. Planned Authorization Tests

| ID | Scenario | Expected result |
|---|---|---|
| AUTH-01 | Valid student login | Success |
| AUTH-02 | Valid admin login | Success |
| AUTH-03 | Invalid password | HTTP 401 |
| AUTH-04 | Missing token | HTTP 401 |
| AUTH-05 | Expired token on protected API call | HTTP 401; client clears local authentication state, shows a session-expired message and routes to login without rendering protected response data |
| AUTH-06 | Student accesses own report | Success |
| AUTH-07 | Student accesses another private report | HTTP 404 |
| AUTH-08 | Student edits own pending report | Success |
| AUTH-09 | Student edits own resolved report | Denied |
| AUTH-10 | Student deletes another report | Denied |
| AUTH-11 | Student changes report status | Denied |
| AUTH-12 | Student creates location | HTTP 403 |
| AUTH-13 | Admin creates location | Success |
| AUTH-14 | Admin deletes referenced location | HTTP 409 |
| AUTH-15 | Student views detection logs | HTTP 403 |
| AUTH-16 | Admin views detection logs | Success |
| AUTH-17 | Duplicate suggestions expose private data | Test fails |
| AUTH-18 | Client attempts role escalation | Denied |
| AUTH-19 | Password hash exposed in response | Test fails |
| AUTH-20 | Admin changes report status | Success |
| AUTH-21 | Admin attempts to create a student facility report | HTTP 403; no report or history record |

## 8. Requirements Mapping

- F5: Role-based user interface.
- B3: Authentication and password hashing.
- B4: Server-side authorization.
- Q1: API success and failure tests.
- Q4: Security and access control.
- T6: Responsible use and human confirmation.

## 9. Verification Status

This document contains proposed authorization rules. Task 005 implements login, current-user identity, and a reusable role dependency. Checkpoint 10 adds tested student ownership filtering for list/read/update, administrator list/read/update access, and a provisional student-only report-create rule. The latter is not approved policy; admin-create denial must not be presented as an accepted requirement. Report deletion remains unimplemented until its policy is resolved. AUTH-01 through AUTH-04, AUTH-18, AUTH-19, and the applicable report authorization scenarios have backend evidence. Task 008 implements and tests AUTH-11 and AUTH-20 for report status changes; students can read their own history while administrators can read all report history. Checkpoint 15 adds the student frontend session-expiry clearing, message and redirect behavior for AUTH-05; full-screen testing and formal acceptance remain pending. Other scenarios remain planned for their dependent routes/features. See Checkpoints 09, 09.1, 10, 12, and 15.

Account provisioning and the proposed administrator report-creation
restriction remain subject to approval.
