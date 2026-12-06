# ReportLink Development Instructions

## Objectives
Build the Intelligent Campus Facility Reporting System with Automated Duplicate Detection for ITSD 85. Keep the implementation small, defensible, secure, and manageable for two developers. The repository contains planning documents and a minimal backend foundation; do not imply proposed product features are operational.

## Requirements and status
Use `docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md` as the working index. Priority is: official instructor requirements; instructor-approved proposal (the project owner reports approval; written evidence has not been supplied); current proposal; Project Development Workflow; technical recommendations. Clearly label proposed, mandatory, optional, owner-reported, and unconfirmed items. Do not claim compliance until verified against the source documents.

## Proposed stack
React/Vite, Tailwind CSS; FastAPI; PostgreSQL; SQLAlchemy/Alembic; scikit-learn TF-IDF and cosine similarity; JWT and Argon2; Pytest; Playwright; OpenAPI/Swagger UI; Docker Compose; Nginx; GitHub Actions and a self-hosted runner; HTTPS hosting TBD. Prefer a modular monolith. Use one private NLP service container called by the backend, as proposed to meet guideline T3 (p. 7); confirm the adjustment with the instructor.

## Conventions
Follow roadmap dependencies and keep implementation task-scoped. Owner-authorized independent foundation work may proceed while unrelated task-review milestones remain pending; do not mark those tasks accepted until their own acceptance criteria are evidenced. Read this file, the current checkpoint, prior task report, and relevant planning docs before implementation. Use clear names, validate inputs at boundaries, and document important choices. Do not add dependencies or abstractions without a concrete need.

## Security and privacy
Never commit real secrets, personal data, private reference documents, credentials, or production data. Keep secrets server-side; use least privilege and role checks. Do not expose admin credentials in the browser. No paid services or production infrastructure changes without authorization. Treat public repository content as public.

## Testing
Add focused automated tests for each implemented feature and record exact commands/results. Backend: Pytest. Frontend: Playwright where appropriate. Do not describe compilation as runtime testing, mocks as live integration, or planned tests as passed. Maintain manual checklists when interaction or external setup is needed.

## Documentation
Update the traceability matrix, roadmap, checkpoint, and task report for each substantial task. Record blockers and exact resume instructions. Verify generated/AI-assisted content, citations, diagrams, and evaluation claims against authoritative sources. Never invent metrics, results, or requirements.

## Git restrictions
Do not switch branches, stage, commit, push, merge, discard uncommitted changes, or rewrite history unless explicitly authorized. Preserve existing files and reference documents.

## Checkpoints and acceptance
Checkpoint before work, after milestones, after verification, and before stopping. A task is complete only when its acceptance criteria and required verification are evidenced, documentation is current, and no mandatory requirement remains unaccounted for. Keep unverified work marked pending.

## Scope boundaries
Do not add GPS/maps, chat, image uploads, computer vision, notifications, native apps, chatbots/LLMs, paid AI, automatic duplicate merging, or unnecessary microservices. Do not implement future roadmap tasks early. Duplicate suggestions must remain advisory; users decide whether to continue.
