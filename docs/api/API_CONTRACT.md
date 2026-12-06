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

FastAPI normally returns HTTP 422 for request-model/path/query validation errors. To preserve this contract's official-guideline distinction, the future application must register a `RequestValidationError` handler that maps malformed/invalid input to HTTP 400 and the shared JSON envelope, while explicitly raised business-rule transition failures remain HTTP 422. Do not expose raw request bodies, framework internals, filenames, stack traces or secrets in responses/logs. This is design guidance only; no handler exists in the scaffold. See the [FastAPI error handling documentation](https://fastapi.tiangolo.com/tutorial/handling-errors/) for framework behavior.

## 4. Authentication Endpoints

### POST /api/v1/auth/login

Access: Public.

Request:

{
  "email": "student@example.test",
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
    "email": "student@example.test",
    "role": "student"
  }
}

Failure responses:

- 401: Invalid credentials.
- 400: Invalid request fields.
- 429: Login rate limit exceeded.

Passwords are verified using the proposed Argon2id implementation; parameters and library version must be selected and benchmarked before coding.

The example token and password are placeholders,
not actual development or production credentials.

### GET /api/v1/auth/me

Access: Authenticated users.

Successful response: HTTP 200.

{
  "id": 1,
  "name": "Example Student",
  "email": "student@example.test",
  "role": "student"
}

Failure response: HTTP 401.

Public account registration and user role management
are outside the initial MVP. The operation inventory contains no logout route. Until the token lifecycle is decided, client logout can only discard its token; immediate revocation requires server-side state and a future contract addition. See ADR-05.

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
| search | String | Empty |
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

### GET /api/v1/reports/{id}

Access: Report owner or administrator.

Response: HTTP 200 with report information.

Failure:

- 401: Unauthenticated.
- 404: Missing or unauthorized report.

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
- 403: Forbidden operation.
- 404: Missing or inaccessible report.
- 409: Report is no longer editable.
- 400: Invalid input.

### DELETE /api/v1/reports/{id}

Access: Authorized owner or administrator.

Students may delete only their own pending reports.

Success: HTTP 204 with no response body.

Deletion follows the approved database retention
and referential action rules.

### PATCH /api/v1/reports/{id}/status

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

## 6. Location Endpoints

### GET /api/v1/locations

Access: Authenticated users.

Supports:

- page
- page_size
- search
- sort_by
- sort_order

Response: HTTP 200 with paginated location records.

### POST /api/v1/locations

Access: Administrator only.

Request:

{
  "building": "Example Academic Building",
  "room": "Room 101"
}

Response: HTTP 201.
Location header: URI of the created location.

Duplicate building and room combination: HTTP 409.

### GET /api/v1/locations/{id}

Access: Authenticated users.

Response: HTTP 200 with location information.

Missing location: HTTP 404.

### PATCH /api/v1/locations/{id}

Access: Administrator only.

Editable fields:

- building
- room

Response: HTTP 200.

Duplicate combination: HTTP 409.

### DELETE /api/v1/locations/{id}

Access: Administrator only.

Response: HTTP 204.

Referenced locations cannot be deleted.

Existing report dependency: HTTP 409.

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
  "message": "Automated possible duplicate suggestions.",
  "candidates": [
    {
      "report_id": 5,
      "title": "Defective ceiling fan",
      "status": "pending",
      "similarity": 0.87
    }
  ]
}

Candidate scores are illustrative only.

Rules:

- Compare title and description text.
- Compare unresolved reports at the same location.
- Exclude resolved reports.
- Rank candidates by similarity.
- Use a configurable threshold.
- Return a maximum of five candidates initially.
- Record the detection event.
- Never automatically reject or merge reports.
- Return only authorized or sanitized information.

Students cannot retrieve private reports belonging
to others through the normal report detail endpoint.

If a suggestion belongs to another student, the
frontend displays the sanitized suggestion details
without exposing that student's private report.

No-match response: HTTP 200.

{
  "available": true,
  "detection_log_id": 2,
  "message": "No potential duplicate reports found.",
  "candidates": []
}

Fallback response: HTTP 200.

{
  "available": false,
  "detection_log_id": 3,
  "message": "Duplicate detection is unavailable. You may continue submitting your report.",
  "candidates": []
}

A failed NLP call must not prevent report creation.

If the database itself is unavailable, the normal
service-unavailable rules apply.

## 8. Internal NLP Service

The private-service topology is an unresolved proposed alternative, not a selected/approved implementation. If approved, the NLP container is not publicly exposed. See ADR-01.

Proposed internal endpoint:

POST /internal/similarity

The FastAPI backend sends only the text and candidate
identifiers needed for similarity calculation.

The NLP service calculates TF-IDF and cosine similarity.

The backend remains responsible for:

- Authentication.
- Authorization.
- Candidate database retrieval.
- Privacy filtering.
- Detection log persistence.
- Failure handling.

The NLP service does not access PostgreSQL directly.

The frontend never calls this service directly.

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

Detection-log retention and cleanup are governed by the proposed
policy in DATABASE_DESIGN.md. Cleanup is an internal maintenance
operation, not a public API endpoint.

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

This document remains a proposed API contract for the planned `/api/v1` operations. The `GET /api/health` foundation endpoint is implemented and verified separately in Checkpoint 08.

The following decisions are technical proposals:

- Separate auth/me and report status endpoints.
- Pagination defaults and maximum limits.
- Input length limits.
- One-hour example access token lifetime.
- Maximum of five duplicate candidates.
- Optional detection log association during submission.
- Internal NLP endpoint naming.

All examples contain synthetic data.

The backend implements the minimal `GET /api/health` endpoint with PostgreSQL readiness probing. Connected, unavailable and unconfigured states were runtime/integration tested; the endpoint reports configured `APP_VERSION` (`development` locally). Production injection of the deployed commit ID remains unverified. Other contract endpoints remain planned and are not implemented. The static OpenAPI YAML draft describes the planned API; runtime OpenAPI currently exposes the foundation health route only. See `../reports/CHECKPOINT_08_TASK_004_2_DATABASE_IMPLEMENTATION_REPORT.md`.

The project owner reports instructor proposal approval, but written evidence was not independently verified. Formal Task 004.1/004.2 and Task 001–003 acceptance remain pending; those records are not represented as passed here. Feature-specific decisions remain applicable to their dependent features and data collection.
