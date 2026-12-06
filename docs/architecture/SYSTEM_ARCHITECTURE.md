# ReportLink System Architecture

## 1. Project Overview
ReportLink is an Intelligent Campus Facility Reporting System with Automated Duplicate Detection.
Target users: Students and Administrators. Team size: Two members.
Instructor approval: Pending confirmation.

## 2. Technology Stack
| Component | Technology |
|---|---|
| Frontend | React + Vite |
| Styling | Tailwind CSS |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| NLP | Scikit-learn |
| Algorithm | TF-IDF and cosine similarity |
| Authentication | JWT and Argon2 |
| Backend Testing | Pytest |
| Frontend Testing | Playwright |
| Backend Linting | Ruff |
| Frontend Linting | ESLint |
| API Documentation | Swagger and OpenAPI 3 |
| Reverse Proxy | Nginx |
| Containerization | Docker Compose |
| CI/CD | GitHub Actions |
| Deployment | Self-hosted Linux runner |
| HTTPS | Hosting to be confirmed |

## 3. Docker Services
- frontend: React production application.
- backend: FastAPI REST API.
- database: PostgreSQL with persistent named volume.
- nlp: Internal duplicate detection service.
- proxy: Nginx reverse proxy.

An optional tunnel service provides public HTTPS. Only the proxy publishes an application port; other services communicate internally.

## 4. Architecture Flow
Browser -> Public HTTPS -> Nginx Reverse Proxy
- Nginx -> React Frontend (static assets).
- Browser REST requests through Nginx -> FastAPI Backend.
- FastAPI -> PostgreSQL Database.
- FastAPI -> Internal NLP Service.

The browser never directly accesses PostgreSQL or the NLP service.

## 5. Backend Modules
- Authentication and authorization.
- Report CRUD.
- Location CRUD.
- Report status and history.
- NLP duplicate detection.
- Detection logs.
- Health monitoring.
- Request and error logging.

## 6. Database Entities
- Users: id, name, email, password_hash, role, created_at, updated_at.
- Locations: id, building, room, created_at, updated_at; building and room are unique as a combination.
- Reports: id, user_id, location_id, title, description, status, created_at, updated_at.
- ReportHistory: id, report_id, changed_by, nullable previous_status, status, timestamp.
- DetectionLogs: id, user_id, nullable report_id, input_reference, output, nullable score, version, threshold, outcome, nullable processing_ms, timestamp.

## 7. Database Relationships
- Users to Reports: one-to-many.
- Locations to Reports: one-to-many.
- Reports to ReportHistory: one-to-many.
- Users to ReportHistory: one-to-many through changed_by.
- Users to DetectionLogs: one-to-many.
- Reports to DetectionLogs: one-to-many with optional report reference.

Field definitions and proposed constraints are detailed in `DATABASE_DESIGN.md`; they remain subject to Task 002 approval.

## 8. NLP Integration
The backend retrieves unresolved reports at the same location. The internal NLP service uses TF-IDF and cosine similarity to rank potential duplicate reports. Users review suggestions and decide whether to continue submitting a report. The system never automatically rejects or merges reports. Detection results are logged in PostgreSQL. If NLP fails, display a clear message and allow manual submission. No paid AI service or GPU is required.

## 9. NLP Evaluation
- 60 labeled report pairs: 20 development and 40 held-out test pairs.
- No report overlap between development and test sets.
- Measure precision, recall, F1-score and latency.
- Compare with exact-text matching.
- Target F1-score >= 0.75 and median latency <= 1 second.

These are proposed targets, not actual results.

## 10. REST API
| Method | Endpoint |
|---|---|
| POST | /api/v1/auth/login |
| GET | /api/v1/auth/me |
| GET | /api/v1/reports |
| POST | /api/v1/reports |
| GET | /api/v1/reports/{id} |
| PATCH | /api/v1/reports/{id} |
| DELETE | /api/v1/reports/{id} |
| GET | /api/v1/locations |
| POST | /api/v1/locations |
| GET | /api/v1/locations/{id} |
| PATCH | /api/v1/locations/{id} |
| DELETE | /api/v1/locations/{id} |
| POST | /api/v1/reports/duplicate-check |
| GET | /api/v1/reports/{id}/history |
| GET | /api/v1/detection-logs |
| GET | /api/health |
| GET | /api/docs |

List endpoints support search, filtering, sorting and pagination. Follow REST status codes, consistent JSON errors and UTC timestamps. The business API routes are proposed; the framework-generated documentation routes are provided by FastAPI.

The repository currently contains the minimal `/api/health` scaffold and FastAPI's generated documentation routes; none has been runtime-tested. All business API routes in this table remain proposed and unimplemented.

## 11. Security
- Argon2 password hashing and JWT authentication.
- Server-side role and ownership checks.
- Input validation on every write endpoint.
- Restricted CORS and login rate limiting.
- SQL injection and XSS protection.
- Environment variables for credentials.
- No credentials or tokens in logs.
- HTTPS public access.
- Private reference documents excluded from Git.

Students submit reports and may edit or delete their own pending reports. The proposed policy is that administrators review/manage existing reports and locations but do not create student-submitted facility reports; instructor approval remains pending. Referenced locations cannot be deleted while dependencies exist. Duplicate suggestions must not expose unauthorized personal data.

Detection-log retention is proposed through final grading with deletion or irreversible anonymization within 30 days afterward; backup expiry and written approval for extensions are defined in `DATABASE_DESIGN.md`. This policy is unapproved and unimplemented.

## 12. CI/CD
Pull requests must run frontend and backend linting and tests. The main branch requires reviewed pull requests and passing checks. Merges into main trigger automated Docker deployment, database migrations and health verification. The health endpoint must report the deployed commit ID and database connectivity. Introduce CI during Week 2 and first deployment during Weeks 3-4. Database backup and restore must be tested by the Weeks 5-6 milestone.

## 13. Scope Exclusions
- GPS and maps.
- Image uploads.
- Chat and messaging.
- Push notifications.
- Native mobile applications.
- Large language models.
- Paid AI services.
- Automatic duplicate merging.

## 14. Source References
- ITSD85 Final Project Requirements and Guidelines.
- ReportLink Proposal.
- Project Development Workflow.

## 15. Verification Status
Architecture is proposed, not implemented. A separate NLP container is a conservative design choice aligned with guideline T3; instructor confirmation of that adjustment remains pending.

Pending: instructor approval and formal acceptance of the detailed ERD, API contracts and proposed role/retention decisions; runtime dependency verification, hosting and HTTPS configuration, self-hosted runner configuration, application implementation and testing.
