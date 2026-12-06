# Project Scope

**Status:** Proposed scope aligned with the supplied proposal (pp. 1-3) and guideline technical requirements (pp. 6-7). Instructor approval remains unconfirmed.

## Purpose and users
ReportLink is intended for campus students reporting facility issues and administrators coordinating response. It is a two-member academic project; favor an explainable, testable implementation.

## Included proposed capabilities

- Student and administrator roles, secure authentication, and role-based authorization.
- Report create/read/update/delete operations, report status tracking, and a history of changes.
- Location create/read/update/delete operations.
- Search, filtering, sorting, and pagination.
- Responsive frontend with Login, Dashboard, Report List, Create Report, Report Details, Edit Report, Administrator Report Queue, Location List, Location Create/Edit, and Detection History screens.
- NLP duplicate suggestions: compare new report text with unresolved reports at the same location using scikit-learn TF-IDF and cosine similarity; return ranked candidates and scores, let students open an existing report or continue, record detection results, and handle failures gracefully. Never auto-reject or merge.
- Proposed data entities: Users, Locations, Reports, ReportHistory, DetectionLogs.

## Excluded
GPS/geolocation, maps, chat/messaging, image uploads, computer vision, push notifications, native mobile apps, chatbots, LLMs, paid AI services, automatic merging, and unnecessary microservices.

## Constraints and open questions

- Approval of the proposal is unconfirmed; official requirements take precedence.
- Final fields, retention rules, threshold, hosting and pilot building require confirmation. Reports use Pending, In Progress and Resolved. Students submit reports and may edit/delete their own pending reports. Administrators manage existing reports and locations but do not create student-submitted facility reports in the proposed role design; instructor approval is pending. Referenced locations cannot be deleted while dependencies remain.
- The current proposal describes NLP running locally in the backend. The system architecture instead proposes one private NLP container, called only by the backend, to use the own-container option under guideline T3. This is a proposal/architecture discrepancy and requires instructor confirmation before Task 002 acceptance; no other microservices are planned.
- No accuracy, latency, usability, or other result is asserted.
- No feature implementation is authorized by this scope document; follow the roadmap task gates.

## Acceptance boundary
Scope is accepted only after Task 001 validates the guideline requirements and confirms proposal approval or records required changes. Task 002 then settles architecture, ERD, and API contracts.

## Evaluation and privacy
Use 60 labeled pairs: 20 development pairs for threshold tuning and 40 held-out pairs, without report overlap. Compare precision, recall, F1 and processing time against exact-text matching. Targets: F1 >= 0.75 and median latency <= 1 second (not measured; proposed and subject to approval). Log a non-reversible input reference, candidate IDs, scores, algorithm version, time, user and outcome. Label suggestions as automated; expose only sanitized authorized summaries. Use synthetic or consented data. Proposed detection-log retention: keep minimum linkable data through evaluation and final grading, purge or irreversibly anonymize within 30 calendar days after final grades, and expire backups within 30 days of primary deletion; any extension requires written instructor/institution approval. This policy is unapproved. Validate the problem with a prospective facility representative and confirm the limited pilot. Recruit at least five target users for UAT with written consent, anonymized results, SUS and ISO/IEC 25010 instruments. Source: proposal sections 3-7, pp. 1-3.