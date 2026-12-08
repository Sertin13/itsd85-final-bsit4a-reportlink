# ReportLink System Architecture

## 1. Project Overview
ReportLink is an Intelligent Campus Facility Reporting System with Automated Duplicate Detection.
Target users: Students and Administrators. Team size: Two members.
The project owner reports instructor proposal approval; written approval evidence was not supplied for independent verification.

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

## 3. Deployment Topology (Private NLP Container Implemented for Synthetic Tests)
The project owner reports instructor approval for a separate private NLP service container; written approval was not independently verified. The Checkpoint 19 local Compose stack places the backend and NLP service on an internal-only network, publishes no NLP port, and gives the NLP service no database network. PostgreSQL is on a separate internal-only network. Only the frontend Nginx proxy is published, on loopback port 8088; the browser sends API requests through that proxy. The ingress network is not marked internal because Docker Desktop did not forward the published proxy port while it was internal. Consequently the backend has outbound connectivity through the ingress network in this local topology. The local stack uses HTTP and synthetic test data; it is not a production deployment or HTTPS approval. See `ARCHITECTURE_DECISION_REGISTER.md` ADR-01 and `../deployment/LOCAL_DOCKER_COMPOSE.md`.

Two alternatives remain documented:
- **A: In-process.** NLP library runs inside the backend process/container; no NLP network service.
- **B: Private service.** NLP runs in a separate container reachable only by the backend on a private network; it has no direct database access and is not publicly exposed.

The topology implementation is limited to isolated synthetic verification. Formal architecture acceptance and independently reviewed written instructor evidence remain unverified. Real student report processing remains disabled pending ADR-08 privacy/data-flow approval.

Any later deployment requires approved hosting, HTTPS, secret management, retention, resource and monitoring decisions. This local Compose stack is test packaging only, and its environment-file secrets are not a production secret-management solution.

## 4. Architecture Flow
Browser -> Public HTTPS -> Nginx Reverse Proxy
- Nginx -> React Frontend (static assets).
- Browser REST requests through Nginx -> FastAPI Backend.
- FastAPI -> PostgreSQL Database.
- If B is approved: FastAPI -> private NLP container. If A is accepted instead: NLP runs inside the backend process.

The browser never directly accesses PostgreSQL or a separate NLP service.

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

## 8. NLP Integration (Algorithm Implemented; Integration Proposed)
For the implemented private topology, the backend is the only caller of the NLP service. It supplies the new report text and at most 100 eligible candidate texts/IDs/statuses for scoring. The client never calls NLP directly or receives model files/service credentials. The component ranks candidates and the user decides whether to continue. No automatic rejection or merge is permitted. Processing is disabled by default and configuration restricts it to `APP_ENV=test`, a private service URL, and one of the verified disposable test database identities until privacy/data-flow approval is recorded.

The reusable ranking module in `backend/app/nlp/similarity.py` combines title/description with scikit-learn TF-IDF/cosine, filters same-location `pending`/`in_progress` reports, applies an explicit threshold, orders by score descending then report ID ascending, bounds scores 0–1, and caps results at five. The backend validates service responses, redacts foreign report titles, stores only opaque references and candidate IDs/scores, and supports atomic report/history/log association. The provisional `0.70` threshold appears only in synthetic tests and the isolated Compose test stack; it is not an approved or evaluated production value.

On service failure, timeout, or invalid response, the backend records a minimized synthetic test event and returns an unavailable state while report submission remains available. No retention/deletion job is implemented. Real report text, linkable detection logs, public deployment, and evaluation remain blocked by privacy/retention approvals. Actual CPU/memory requirements are unmeasured.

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

The backend implements `/api/health`, authentication, report list/create/read/update/status/history, location CRUD, duplicate checking, and admin detection-log listing. The local API and private NLP boundary have synthetic integration evidence in task reports. Report deletion and other planned routes remain unimplemented; frontend use and production runtime remain unverified.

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

## 12. CI/CD and Deployment Status
`.github/workflows/ci.yml` is configured to run backend lint, format, isolated-PostgreSQL tests and migration drift checks; frontend lint, tests, build and audit; Python dependency audits; a secret scan; and Docker/Compose validation on pull requests and pushes to `main`. Workflow files have not yet been validated by an actual GitHub Actions run. The workflow uses read-only repository permissions and has no deployment job or production secrets. GitHub branch protection and required checks remain repository-owner configuration.

The production Nginx TLS template and operations procedures are in `../deployment/PRODUCTION_DEPLOYMENT_PREPARATION.md`. They are not an active host configuration. Hosting, DNS, TLS issuance/renewal, exact proxy trust, production database role separation, secret custody, backup schedule, monitoring and rollback owners require approval and host-specific verification before deployment. `/api/health` reports database readiness and `APP_VERSION`; commit-identity injection is not yet configured. No automatic deployment occurs. Database backup/restore has a synthetic disposable verification procedure; it does not establish production recoverability or retention approval.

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
Architecture remains proposed where its decision register says approval is pending. The pure NLP ranking algorithm is implemented and unit-tested, but its topology, API integration, privacy/data flow, logging, UI, threshold choice and evaluation remain pending.

Pending: instructor approval and formal acceptance of the detailed ERD, API contracts and proposed role/retention decisions; NLP service-boundary and privacy/data-flow approval; approved threshold and evaluation protocol/dataset; detection-log policy/integration; hosting and HTTPS configuration; self-hosted runner configuration; remaining application implementation and testing.
