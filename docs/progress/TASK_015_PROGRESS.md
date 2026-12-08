# Task 015 — Docker and Reverse-Proxy Packaging Progress

**Status:** Local synthetic packaging is implemented and technically verified. Formal task acceptance and any production deployment remain pending.

## Scope completed in Checkpoint 19

- Added a Docker Compose stack for PostgreSQL, a one-shot Alembic migration service, FastAPI, the private NLP service, and an unprivileged Nginx frontend/reverse proxy.
- Added a multi-stage frontend image that produces the React/Vite build and serves it with Nginx. `/api/` is proxied to the backend and client-side routes fall back to the SPA entry point.
- Added a backend image that includes the migrations and Alembic configuration, and rebuilt the updated NLP dependency image.
- Bound the only host port to the proxy at `127.0.0.1:8088`. Backend, PostgreSQL and NLP have no host-published ports. PostgreSQL and NLP use separate Docker-internal networks; NLP is not attached to the database network.
- Added health checks and startup ordering, a persistent PostgreSQL volume, a separate least-privilege runtime database role, and a tracked placeholder-only environment template. The optional E2E overlay is the only layer that mounts the synthetic account seeder and test code.
- Kept the base NLP setting default-off. The local synthetic runtime was explicitly enabled only for the isolated NLP integration pass; the application rejects NLP processing outside `APP_ENV=test` and a verified disposable database.
- Updated the test database guard to permit the exact Compose test hostname/port only when both `REPORTLINK_DOCKER_TEST_NETWORK=true` and `APP_ENV=test` are set. Database identity, marker, ownership and role privileges remain verified before fixture writes.

## Verification evidence

See [`CHECKPOINT_19_DOCKER_PACKAGING_REPORT.md`](../reports/CHECKPOINT_19_DOCKER_PACKAGING_REPORT.md) for exact commands and results. Checkpoint 19 built all four images, started the unique local stack, verified all services healthy, exercised the UI and API through the proxy, ran Playwright with both NLP fallback and synthetic private-service modes, verified the Alembic head and no drift, and recreated the database/backend containers without removing the named volume. The synthetic counts (12 accounts and 9 associated reports) were unchanged after recreation.

The proxy network cannot be marked Docker `internal` on the tested Docker Desktop host because its published loopback port was unreachable when configured that way. The ingress network therefore contains only frontend and backend but permits outbound connectivity for the backend. The PostgreSQL and NLP networks remain internal-only. This local topology limitation must be reviewed before any production design is approved.

## Acceptance and deployment gates

- Technical local packaging evidence is recorded; no public deployment was performed.
- Formal Task 014 and Task 015 acceptance have not been claimed.
- Instructor written evidence for the owner-reported private NLP topology decision remains unverified.
- Privacy/data-flow, detection-log retention, evaluation protocol/dataset, and real-report NLP approvals remain outstanding. Production NLP remains disabled.
- Hosting, DNS, HTTPS/TLS, production secret management, CI/CD runner, backups/restore, monitoring, outbound egress, branch protection and repository owner settings remain unresolved.
- The current stack is a synthetic test configuration, not an approved production deployment profile.

## Resume instructions

1. Obtain and record the required academic acceptance and outstanding privacy/retention/evaluation decisions.
2. Review the local network egress limitation and select approved hosting, TLS, secret management, backup, monitoring and CI/CD arrangements.
3. Keep public deployment work in Task 016; do not repurpose the synthetic test Compose stack for production without a separate reviewed configuration.
