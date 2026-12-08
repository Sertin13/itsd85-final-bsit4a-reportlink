# Production Deployment Preparation

**Status:** configuration and operating procedure only; no host is provisioned and no deployment is active.

The local `compose.yaml` is intentionally a disposable `APP_ENV=test` stack. Do not expose or reuse it as production. Hosting, DNS, cost limits, runner ownership, privacy and evaluation approvals, detection-log retention, administrator report-creation policy, and formal Task 014/015 acceptance remain unresolved. Production NLP must stay disabled until written privacy/data-flow and evaluation approval is recorded.

## Required deployment topology

Use the production-built frontend and backend with a dedicated edge reverse proxy. Publish only edge TCP ports 80 and 443. Keep PostgreSQL and NLP on private networks with no host port mapping; the NLP service must have no database network. The backend may reach the database and private NLP service only on their required private networks. Use a separate restricted runtime database role and a separate migration role; do not run application queries as the PostgreSQL bootstrap/superuser. The current local Compose role setup is test-only and does not meet this production role separation.

`deploy/nginx/production.conf` is a reviewable Nginx edge template. Before use, replace the example hostname and certificate paths, confirm the frontend's built assets work with the listed Content Security Policy, provide the ACME webroot and certificate mounts, and test the complete configuration on the selected host. The template redirects HTTP to HTTPS, allows TLS 1.2/1.3, disables TLS tickets, configures HSTS and other response headers, limits login requests by the direct peer address, and overwrites forwarding headers instead of trusting client-supplied values. HSTS must only be enabled after the domain is permanently HTTPS-capable. Do not configure HSTS preload without an explicit domain-wide decision.

For a direct-to-host Nginx edge, provision/renew certificates with an approved ACME client (for example, Certbot using the HTTP-01 webroot on port 80). Run renewal on the host scheduler, validate renewed certificates with `nginx -t`, then reload Nginx; alert on renewal failure and expiry. If a CDN or another proxy is introduced, allow traffic only from its published address ranges and configure real-client-IP handling for those exact trusted ranges. Never enable blanket forwarding-header trust.

## Proxy, CORS and request limiting

The API currently does not enable Uvicorn proxy-header trust. Keep it disabled until the host network and exact trusted proxy addresses are fixed and verified. The template overwrites `X-Forwarded-For` at the edge, but the backend currently sees the edge connection address for its process-local failed-login limiter. The Nginx per-client login limit is an additional edge control; deployment remains blocked until a production design avoids a shared proxy-IP limiter causing cross-user throttling and spoofing risks. Do not add broad CORS origins: the production browser should use same-origin `/api/` routing. Verify CORS preflights from the selected origin and ensure other origins receive no permission.

## Secrets and environment

Supply `APP_ENV=production`, a unique random `AUTH_JWT_SECRET` of at least 32 bytes, database connection configuration, database credentials, and deployment version through the approved host secret manager or a protected runtime environment. Do not store production secrets in Git, image layers, build arguments, frontend variables, logs, or a developer `.env` file. Rotate secrets through an approved procedure. Keep `NLP_PROCESSING_ENABLED=false`; do not provide production NLP credentials or a routable public NLP endpoint. Set a release identifier in `APP_VERSION` and verify `/api/health` reports the expected version and database connectivity after each release.

The current settings validate that production has a non-placeholder JWT secret but do not validate the full database-role separation or deployment-version source. Complete these checks before accepting a production configuration. Restrict host access to named operators, patch base images regularly, and retain a record of secret custody without copying secret values into this repository.

## Database backup and restoration

Use encrypted, access-controlled storage with an owner, schedule, retention period, and restore-test schedule approved before collecting real data. A PostgreSQL custom-format archive provides a logical backup of a database snapshot. Point-in-time recovery requires a separate physical backup and WAL archiving strategy. Run `pg_dump` from a trusted host/container using a mode-0600 `PGPASSFILE` or the host secret manager; do not put passwords in command-line arguments, shell history, CI logs, or the backup filename. Encrypt before transfer, verify archive integrity, record the database/schema version, and restrict and expire copies under the approved retention policy.

Example procedure (replace placeholders; use a separately provisioned disposable target for restoration):

```sh
umask 077
BACKUP_FILE="$BACKUP_DIR/reportlink-$(date -u +%Y%m%dT%H%M%SZ).dump"
pg_dump --format=custom --no-owner \
  --host="$SOURCE_HOST" \
  --username="$SOURCE_ROLE" \
  --dbname="$SOURCE_DATABASE" \
  --file="$BACKUP_FILE"
pg_restore --list "$BACKUP_FILE" >/dev/null
createdb --host="$RESTORE_HOST" --username="$RESTORE_ROLE" "$RESTORE_DATABASE"
pg_restore --no-owner --exit-on-error --host="$RESTORE_HOST" --username="$RESTORE_ROLE" --dbname="$RESTORE_DATABASE" "$BACKUP_FILE"
```

Use non-secret host, role and database identifiers for connection arguments. Supply passwords separately through the approved secret manager or a protected PGPASSFILE. Never restore over production as a test. Verify migration revision, representative table counts and application health on the disposable restore target. Record elapsed time, errors, integrity checks and the restore operator. No backup is taken or retained by this repository.

## Health, logging, deployment and rollback

Monitor external HTTPS reachability, certificate expiry, `/healthz`, `/api/health`, container restarts, database capacity, disk use, backup age, and failed backup/restore jobs. The current health route checks database readiness and reports an application version; it is not a full dependency or commit-identity monitor. Keep access/error logs with rotation and restricted access. Do not log request bodies, passwords, bearer tokens, raw report text, or secret-bearing connection strings. Configure Docker/container log rotation and an alerting destination outside the application.

Deployment must be a protected, reviewed release: require pull-request review and passing CI; build immutable images and record digests; make database backup; apply migrations as an explicit release step; roll out the backend/frontend; verify health, version, HTTPS redirects, certificate and smoke flows; retain the previous image digest and a tested rollback procedure. Do not automatically deploy unreviewed commits. Avoid automatic schema downgrade: restore/redeploy or use a forward corrective migration according to the reviewed recovery plan. No production deployment workflow is included until host, runner, permissions, secret custody and rollback are approved.

## Deployment checklist (not evidence of completion)

- [ ] Owner, instructor/institution, host and no-cost/resource constraints approved.
- [ ] DNS and public HTTPS endpoint assigned; ACME challenge and renewal alerts tested.
- [ ] Exact trusted proxy topology, backend client-IP behavior and shared rate-limiting strategy validated.
- [ ] Production/migration database roles separated and least privilege reviewed.
- [ ] Secrets provisioned outside GitHub build logs and images; rotation owner documented.
- [ ] Privacy/data-flow, evaluation, retention, backup expiry and report-creation decisions recorded.
- [ ] NLP remains disabled until approvals and approved evaluation dataset/protocol exist.
- [ ] Encrypted backups, disposable restoration drill, monitoring and incident/rollback owners assigned.
- [ ] Protected branch, required checks and named reviewers configured by repository owner.
- [ ] Public security review, responsive/accessibility completion and formal task acceptance completed.
