# ReportLink REST API Contract

## 1. General Conventions

- API version: v1.
- Base path: /api/v1.
- Request format: application/json.
- Response format: application/json.
- Authentication: Bearer JWT.
- Database identifiers: positive integers.
- Timestamps: UTC ISO 8601.
- Backend framework: FastAPI.
- API documentation: /api/docs.
- OpenAPI specification: /api/openapi.json.

All protected requests require:

Authorization: Bearer ACCESS_TOKEN

The backend determines the authenticated identity
and role from verified authentication.

Never trust user_id or role supplied by clients.

## 2. Standard Response Codes

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Resource deleted |
| 400 | Invalid input |
| 401 | Missing or invalid authentication |
| 403 | Insufficient permission |
| 404 | Resource not found or not accessible |
| 409 | Resource conflict |
| 422 | Validation failed on a business rule |
| 429 | Rate limit exceeded |
| 500 | Unexpected internal server error |
| 503 | Service unavailable |

## 3. Standard Error Format

Example JSON response:

{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request contains invalid data.",
    "details": []
  }
}

Validation details may identify invalid fields.

Never expose database credentials, password hashes,
authentication tokens or stack traces.

FastAPI normally returns HTTP 422 for request-model/path/query validation errors. The backend now registers a `RequestValidationError` handler that maps malformed/invalid request fields to HTTP 400 and the shared JSON envelope; explicitly raised business-rule transition failures remain HTTP 422. This behavior is implemented and covered by foundation tests. Do not expose raw request bodies, framework internals, filenames, stack traces or secrets in responses/logs. See the [FastAPI error handling documentation](https://fastapi.tiangolo.com/tutorial/handling-errors/) for framework behavior.

## 4. Authentication Endpoints

### POST /api/v1/auth/login

Access: Public.

Request:

{
  "email": "student@example.com",
  "password": "example-password"
}

Successful response: HTTP 200.

{
  "access_token": "example-token",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": 1,
    "name": "Example Student",
    "email": "student@example.com",
    "role": "student"
  }
}

Failure responses:

- 401: Invalid credentials.
- 400: Invalid request fields.
- 429: Login rate limit exceeded.
- 503: Authentication database or signing configuration unavailable.

Passwords are verified using Argon2id v19 through the pinned `argon2-cffi` dependency, with explicit parameters: 65,536 KiB memory, 3 iterations, parallelism 4, 16-byte salt, and 32-byte hash. Login passwords accept 1–1,024 characters to bound input work; this is a technical input limit, not a password composition policy. These are implementation decisions pending formal academic acceptance.

The implementation uses a fixed HS256 access token signed with a server-side secret of at least 32 bytes. Tokens include `sub`, `iat`, `nbf`, `exp`, `iss`, `aud`, and `token_use=access`; they omit role and email. The default lifetime is 3600 seconds, matching this draft example, and remains a proposed value pending formal review. Production settings reject a missing, short, or obvious placeholder key. No default signing secret is supplied.

Login failure responses for unknown accounts, wrong passwords, malformed stored hashes, and invalid account roles use the same HTTP 401 envelope. Request validation returns HTTP 400. A provisional process-local limiter reserves each attempt atomically before database lookup and password hashing; it allows 10 failed attempts per source address per 60 seconds by default and returns 429 with `Retry-After`. Success clears that source address's failure window. Expired state is pruned during limiter operations. It does not trust forwarded headers, does not lock accounts, and is not sufficient as the only multi-worker/proxy production control. Configure an approved shared edge limiter before production.

The example token and password are placeholders,
not actual development or production credentials.

### GET /api/v1/auth/me

Access: Authenticated users.

Successful response: HTTP 200.

{
  "id": 1,
  "name": "Example Student",
  "email": "student@example.com",
  "role": "student"
}

Failure responses: HTTP 401 for missing/invalid credentials and HTTP 503 when required authentication/database configuration is unavailable.

Public account registration and user role management
are outside the initial MVP. The operation inventory contains no logout route. The current stateless token can only be discarded by a client; it remains usable until expiry and there is no immediate server-side revocation. The one-hour default and this limitation remain subject to formal token-lifecycle review. See ADR-05.

## 5. Report Endpoints

### GET /api/v1/reports

Access: Student and administrator.

Students receive only their authorized reports.
Administrators may view all reports.

Supported query parameters:

| Parameter | Type | Default |
|---|---|---|
| page | Integer | 1 |
| page_size | Integer | 20 |
| search | String (maximum 2000 characters) | Empty |
| status | String | All |
| location_id | Integer | All |
| sort_by | String | created_at |
| sort_order | String | desc |

Maximum page_size: 100.

Allowed sort fields:

- created_at
- updated_at
- title
- status

Response: HTTP 200.

{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 0,
  "total_pages": 0
}

Invalid query parameters return HTTP 400.

Requests for a page beyond the last result return an empty `items` array while
preserving the authorization-scoped `total` and `total_pages` values.

### POST /api/v1/reports

Access: Authenticated students only. The proposed design denies
administrator creation of student-submitted facility reports;
instructor approval is pending.

Request:

{
  "title": "Broken classroom fan",
  "description": "The ceiling fan is not working.",
  "location_id": 1,
  "detection_log_id": null
}

detection_log_id is optional.

When supplied, `detection_log_id` must identify an unassociated log owned by the authenticated student. Missing or inaccessible logs return HTTP 404; an already-associated log returns HTTP 409. The report, initial history entry and log association commit atomically.

Successful response: HTTP 201.
Location header: URI of the created report.

{
  "id": 1,
  "user_id": 1,
  "location_id": 1,
  "title": "Broken classroom fan",
  "description": "The ceiling fan is not working.",
  "status": "pending",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}

Rules:

- Assign ownership from the authenticated user.
- Assign pending status automatically.
- Validate the location.
- Create initial status history.
- Never require a successful NLP result.
- Never reject a report merely because it resembles
  another report.
- Associate an optional detection log only when
  it belongs to the authenticated user and matches
  the submitted input.

An administrator receives HTTP 403 for this operation under
the proposed role policy.

This denial remains provisional and unapproved. Other failures are HTTP 400
(invalid input/location or deferred non-null detection-log link), HTTP 401
(missing/invalid authentication), HTTP 503 (database/service unavailable),
or a sanitized HTTP 500 for unexpected errors.

### GET /api/v1/reports/{id}

Access: Report owner or administrator.

Response: HTTP 200 with report information.

Failure:

- 400: Invalid report identifier.
- 401: Unauthenticated.
- 404: Missing or unauthorized report.
- 503: Report service unavailable.
- 500: Sanitized unexpected server error.

### PATCH /api/v1/reports/{id}

Access: Authorized owner or administrator.

Editable fields:

- title
- description
- location_id

Example request:

{
  "title": "Defective ceiling fan"
}

Students may edit only their own pending reports.

Status and ownership cannot be changed through
this endpoint.

Unexpected request fields must be rejected.

Response: HTTP 200 with the updated report.

Failures:

- 401: Unauthenticated.
- 404: Missing or inaccessible report.
- 409: Report is no longer editable.
- 400: Invalid input.
- 503: Report service unavailable.
- 500: Sanitized unexpected server error.

Omitted fields remain unchanged. Explicit null values and an empty patch are invalid; ownership, status, timestamps, and detection metadata are not editable.

### DELETE /api/v1/reports/{id}

**Implementation status:** Deferred; no DELETE route is currently exposed. The actor policy, hard-delete behavior, ReportHistory cascade, and DetectionLogs retention/detachment require a recorded project decision before implementation. This contract entry remains proposed.

Access: Authorized owner or administrator.

Students may delete only their own pending reports.

Success: HTTP 204 with no response body.

Deletion follows the approved database retention
and referential action rules.

### PATCH /api/v1/reports/{id}/status

**Implementation status:** Implemented with PostgreSQL integration tests; see `docs/progress/TASK_008_PROGRESS.md`. This implementation follows the documented transition design, which remains subject to formal academic review.

Access: Administrator only.

Request:

{
  "status": "in_progress"
}

Successful response: HTTP 200.

Validate transitions against REPORT_STATUS_RULES.md.

Create status history in the same transaction
as the status update.

Requesting the existing status must not create
duplicate history.

Invalid transition: HTTP 422, because it fails a business-rule validation.

Invalid status value: HTTP 400.

### GET /api/v1/reports/{id}/history

**Implementation status:** Implemented with PostgreSQL authorization and response-shape tests; see `docs/progress/TASK_008_PROGRESS.md`.

Access: Report owner or administrator.

Response: HTTP 200.

{
  "items": [
    {
      "id": 1,
      "report_id": 1,
      "previous_status": null,
      "status": "pending",
      "timestamp": "2026-01-01T00:00:00Z"
    }
  ]
}

Do not expose unnecessary staff personal information
in student responses.

History records are read-only through the API.
Entries are ordered by timestamp ascending, then history identifier ascending. The response omits the internal `changed_by` identifier and other staff identity information.

## 6. Location Endpoints

### GET /api/v1/locations

Access: Authenticated users.

Supports:

- page
- page_size
- search
- sort_by
- sort_order

`page` defaults to 1; `page_size` defaults to 20 and is limited to 100. `search` matches building or room text and is limited to 200 characters. `sort_by` accepts `building`, `room`, `created_at`, or `updated_at`; `sort_order` accepts `asc` or `desc`. Results use a deterministic ID tie-breaker. A page beyond the last result returns an empty `items` array with the scoped total metadata.

Response: HTTP 200 with paginated location records. Invalid query parameters return HTTP 400.

### POST /api/v1/locations

Access: Administrator only.

Request:

{
  "building": "Example Academic Building",
  "room": "Room 101"
}

Response: HTTP 201.
Location header: URI of the created location.

Building and room are required, trimmed, and limited to 150 and 100 characters respectively. Whitespace-only values are invalid. The pair comparison remains case-sensitive as specified by the database design. Duplicate trimmed building/room combinations return HTTP 409; invalid fields return HTTP 400.

### GET /api/v1/locations/{id}

Access: Authenticated users.

Response: HTTP 200 with location information.

Missing location: HTTP 404.
Invalid or out-of-range identifiers return HTTP 400.

### PATCH /api/v1/locations/{id}

Access: Administrator only.

Editable fields:

- building
- room

Response: HTTP 200.

Duplicate combination: HTTP 409.
Building and room are individually optional but cannot be null or blank when supplied. An empty patch or unsupported fields return HTTP 400. Updating a location preserves its identifier and existing report references; reports display the current location label because no location-history snapshot is designed.

### DELETE /api/v1/locations/{id}

Access: Administrator only.

Response: HTTP 204.

Referenced locations cannot be deleted.

Existing report dependency: HTTP 409.
Invalid or out-of-range identifiers return HTTP 400; a nonexistent location returns HTTP 404. The endpoint checks report references and the database restrictive foreign key remains the final guard against a concurrent report insertion. Reports and their history are never deleted by location deletion.

## 7. Duplicate Detection Endpoint

### POST /api/v1/reports/duplicate-check

Access: Authenticated users.

Request:

{
  "title": "Broken classroom fan",
  "description": "The ceiling fan stopped working.",
  "location_id": 1
}

Successful response: HTTP 200.

{
  "available": true,
  "detection_log_id": 1,
  "message": "Duplicate suggestions are advisory; report submission remains available.",
  "candidates": [
    {
      "report_id": 5,
      "title": "Defective ceiling fan",
      "status": "pending",
      "similarity": 0.87
    }
  ]
}

Candidate scores are generated by TF-IDF/cosine similarity. The numeric `0.70` threshold is used only in synthetic tests and the isolated test Compose stack; it is not an approved or evaluated production value. Processing is disabled by default and settings allow it only for a private service in `APP_ENV=test` with one of the verified disposable test database identities, until written privacy/data-flow approval exists.

Rules:

- Compare title and description text.
- Compare unresolved reports at the same location.
- Exclude resolved reports.
- Rank candidates by similarity.
- Use an explicitly configured threshold; `0.70` is limited to synthetic tests.
- Select at most 100 same-location unresolved candidates for scoring.
- Return a maximum of five candidates.
- Record the detection event.
- Never automatically reject or merge reports.
- Return only authorized or sanitized information.
- Return another student's candidate with the generic title `Potentially similar report`; do not return owner identity, email or description.

Students cannot retrieve private reports belonging
to others through the normal report detail endpoint.

If a suggestion belongs to another student, the
frontend displays the sanitized suggestion details
without exposing that student's private report.

No-match response: HTTP 200.

{
  "available": true,
  "detection_log_id": 2,
  "message": "Duplicate suggestions are advisory; report submission remains available.",
  "candidates": []
}

Fallback response: HTTP 200.

{
  "available": false,
  "detection_log_id": 3,
  "message": "Duplicate checking is unavailable; report submission remains available.",
  "candidates": []
}

A failed NLP call must not prevent report creation. Failure logs retain an opaque random reference, outcome, threshold, algorithm version and elapsed time without storing submitted report text.

When processing is disabled by default, the route returns `available: false`,
`detection_log_id: null`, and no candidates without calling NLP or recording a
linkable event. In the synthetic test environment, enabled processing records
timeouts, service failures and malformed responses in minimized logs.

If the database itself is unavailable, the normal
service-unavailable rules apply.

## 8. Internal NLP Service

The project owner reports instructor approval of the private-service topology; written evidence was not independently verified. A local synthetic-test implementation has no published NLP port. Real-data processing remains disabled pending ADR-08 privacy/data-flow approval. See ADR-01.

Proposed internal endpoint:

POST /internal/similarity

The FastAPI backend sends the submitted title and description, plus at most 100 eligible candidate IDs, titles, descriptions and statuses. No user identifier or credential is sent.

The NLP service calculates TF-IDF and cosine similarity.

The backend uses a bounded timeout (default two seconds, maximum ten seconds).
The private service accepts no more than 100 candidates and returns at most five.

The backend remains responsible for:

- Authentication.
- Authorization.
- Candidate database retrieval.
- Privacy filtering.
- Detection log persistence.
- Failure handling.

The NLP service does not access PostgreSQL directly.

The frontend never calls this service directly.

The backend validates that returned candidates were eligible, are unique, meet the configured threshold, have scores from 0 through 1 and follow deterministic ranking order; it caps results at five.

## 9. Detection Log Endpoint

### GET /api/v1/detection-logs

Access: Administrator only.

Supports pagination and filtering.

Possible filters:

- user_id
- outcome
- report_id
- date_from
- date_to

Response: HTTP 200.

Return detection metadata:

- id
- user_id
- report_id
- input_reference
- candidate IDs and scores
- algorithm version
- threshold
- outcome
- processing_ms
- timestamp

No direct client creation, editing or deletion
of detection logs is permitted.

Detection-log retention and cleanup remain governed by the proposed
policy in DATABASE_DESIGN.md. No cleanup job is implemented and no
real-data logging is enabled until privacy/data-flow and retention
decisions are recorded. Cleanup is not a public API endpoint.

## 10. Health Endpoint

### GET /api/health

Access: Public.

Healthy response: HTTP 200.

{
  "status": "healthy",
  "version": "example-commit-id",
  "database": "connected"
}

Database unavailable: HTTP 503.

{
  "status": "unhealthy",
  "version": "example-commit-id",
  "database": "unavailable"
}

When database configuration is absent, HTTP 503 uses
`"database": "not_configured"`; an unreachable configured
database uses `"database": "unavailable"`.

The version value must reflect the deployed commit.

Never expose credentials or connection strings.

## 11. API Documentation

- Swagger UI: /api/docs.
- OpenAPI JSON: /api/openapi.json.
- ReDoc: /api/redoc.
- OpenAPI YAML draft: docs/api/openapi.yaml.

### GET /api/docs

Access: Public.

Response: HTTP 200 with the Swagger UI HTML document.

This documentation route is listed in the OpenAPI draft.
`/api/openapi.json` and `/api/redoc` are framework-generated
documentation delivery routes, not functional resource
operations in this contract.

## 12. Input Validation

| Field | Rule |
|---|---|
| name | 1-150 characters |
| email | Valid format, maximum 254 characters |
| title | 5-150 characters |
| description | 10-2000 characters |
| building | 1-150 characters |
| room | 1-100 characters |
| role | student or admin |
| status | pending, in_progress or resolved |
| page | Integer, minimum 1 |
| page_size | Integer, between 1 and 100 |
| similarity | Number, between 0 and 1 |

Trim surrounding whitespace.

Reject unexpected write fields.

Validate allowed sorting fields.

Client validation does not replace server validation.

## 13. Planned Endpoint Tests

| ID | Endpoint | Success and failure coverage |
|---|---|---|
| API-01 | POST auth/login | Valid and invalid credentials |
| API-02 | GET auth/me | Valid and missing token |
| API-03 | GET reports | Authorized list and invalid query |
| API-04 | POST reports | Valid submission and invalid location |
| API-05 | GET reports/{id} | Owner access and unauthorized access |
| API-06 | PATCH reports/{id} | Valid edit and forbidden edit |
| API-07 | DELETE reports/{id} | Valid deletion and forbidden deletion |
| API-08 | PATCH reports/{id}/status | Valid transition and invalid transition |
| API-09 | GET reports/{id}/history | Authorized history and denied access |
| API-10 | POST reports/duplicate-check | Suggestions, no match and fallback |
| API-11 | GET locations | Valid list and invalid query |
| API-12 | POST locations | Valid creation and duplicate location |
| API-13 | GET locations/{id} | Existing and missing location |
| API-14 | PATCH locations/{id} | Valid update and role denial |
| API-15 | DELETE locations/{id} | Valid deletion and dependency conflict |
| API-16 | GET detection-logs | Admin access and student denial |
| API-17 | GET api/health | Connected and disconnected database |
| API-18 | GET /api/docs | Documentation availability and rejection of unsupported methods |

Each scenario must be implemented as actual
automated tests during development.

Target backend line coverage: at least 60 percent.

## 14. Requirements Mapping

- F1: REST-only frontend integration.
- F3: Validation and visible errors.
- B1: REST conventions.
- B2: Report and location CRUD.
- B3: Authentication.
- B4: Server-side authorization.
- B5: Server validation and error format.
- B6: Pagination, filtering and sorting.
- B7: OpenAPI documentation.
- B8: Health and version endpoint.
- B9: Safe request and error logging.
- Q1: API success and failure testing.
- T2: REST-based technology access.
- T3: Internal NLP container and graceful fallback.
- T4: Detection traceability.
- T6: Human confirmation and privacy safeguards.

## 15. Verification Status

This document retains the original proposed inventory of 18 API operations; the owner-directed concern-grouping revision below adds two supplemental public operations, so the runtime schema now contains those additional operations without changing the baseline inventory. Static OpenAPI entries are not proof that routes are implemented. The health, authentication, report list/create/read/update, location, status/history, duplicate-check and admin detection-log operations are implemented. Report deletion remains deferred pending deletion and retention decisions. A non-null `detection_log_id` is accepted only when it belongs to the authenticated student and is not yet associated. Real-data NLP and persistent linkable logging remain disabled pending written privacy/data-flow and retention approval.

The following decisions are technical proposals:

- Separate auth/me and report status endpoints.
- Pagination defaults and maximum limits.
- Input length limits.
- One-hour example access token lifetime.
- Maximum of five duplicate candidates.
- Optional detection log association during submission.
- Internal NLP endpoint naming.

All examples contain synthetic data.

The backend implements `GET /api/health`, Task 005 authentication, Task 006 report list/create/read/update, Task 007 locations, Task 008 status/history, and Checkpoint 14 duplicate-check and admin detection-log operations. The private NLP service exposes `POST /internal/similarity` only on its internal Docker network. Synthetic integration tests cover filtering, privacy sanitization, failure fallback and atomic association. The static OpenAPI file is generated from the backend routes; it does not expose the internal NLP operation as a public API. Other planned API operations, frontend, retention cleanup and real-data evaluation remain incomplete. Production injection of the deployed commit ID remains unverified. See the Task 004.2, Checkpoint 09, Checkpoint 10, Checkpoint 12, Checkpoint 13, and Checkpoint 14 reports.

The project owner reports instructor proposal approval, but written evidence was not independently verified. Formal Task 004.1/004.2 and Task 001–003 acceptance remain pending; those records are not represented as passed here. Feature-specific decisions remain applicable to their dependent features and data collection.

## Owner-directed concern grouping revision (proposed; acceptance pending)

The report create body now requires `category` from `appliance`, `electrical`,
`plumbing`, `furniture`, `facility`, `connectivity`, `sanitation`, or `others`.
Omitted, null, and unsupported values receive the standardized validation
response (HTTP 400). `PATCH /api/v1/reports/{id}` may update category using the
same selectable values; `GET /api/v1/reports` accepts the optional category
filter, including `uncategorized` for legacy records. Existing API clients that
create reports must send category after this revision.

Two administrator-only summary operations support grouped report management:

- `GET /api/v1/reports/groups` returns paginated location groups, aggregate
  report counts, and category counts. Search, status and category filters are
  applied before totals and counts; groups are identified by `location_id`,
  not display names. Group summaries omit report text and reporter identity.
- `GET /api/v1/reports/groups/{location_id}/categories/{category}` returns a
  bounded page of individual reports with reporter display name, title, status
  and timestamps. It omits report descriptions and detection-log fields.

Student access to either operation is denied server-side. Both endpoints use
the existing report records and do not change NLP matching, report ownership,
history, or status behavior. The owner-directed category/grouping revision is
not an official proposal requirement and remains subject to formal review and
acceptance.
