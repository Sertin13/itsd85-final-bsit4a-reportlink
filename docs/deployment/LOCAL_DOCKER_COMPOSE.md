# Local Docker Compose Stack

This Compose project is for isolated synthetic development and testing. It is not production deployment configuration and does not enable HTTPS, production NLP, account registration, backups, or monitoring.

## Services and network boundaries

The stack contains PostgreSQL, a one-shot Alembic migration service, the FastAPI backend, the private NLP service, and an unprivileged Nginx container serving the production-built React frontend and proxying `/api/` requests.

Only the Nginx proxy publishes a host port, bound to loopback at `127.0.0.1:8088`. The frontend and backend share the ingress network. PostgreSQL is on a separate internal-only network, and NLP is on a different internal-only network shared only with the backend. The NLP service has no database network and no published port. The ingress network is not Docker `internal`: Docker Desktop did not forward the loopback port while that network was internal. The backend therefore has outbound connectivity through the ingress network in this local topology; production egress controls remain a deployment decision.

PostgreSQL uses a named volume so local test records survive container recreation. The configured runtime role is distinct from the bootstrap role and has no superuser, role-creation, database-creation, or replication privileges. The database is marked as disposable test data. Do not point this Compose project at a development or production database.

## Start the local stack

1. Copy `deploy/.env.example` to an ignored local environment file, for example `backend/.env.local`.
2. Replace every `replace-with-...` value with distinct random secrets. Keep the file private. Confirm Git ignores it with `git check-ignore backend/.env.local`.
3. From the repository root, build and start the stack:

   ```powershell
   docker compose --env-file backend/.env.local -p reportlink-local up --build -d
   ```

4. Open `http://127.0.0.1:8088`. The API and Swagger UI are available through the proxy at `/api/health` and `/api/docs`.

The local image tags, placeholder defaults and HTTP listener are for development only. Do not expose this listener to a public interface. `NLP_PROCESSING_ENABLED` defaults to `false`; the project owner must not enable it for real student reports until the documented privacy/data-flow and evaluation approvals are complete.

## Synthetic browser test fixture

The optional `compose.e2e.yaml` overlay mounts the test-only seeder into the backend. It refuses to write unless `APP_ENV=test`, explicit seeding is enabled, the test/default URLs agree, the database name/role/marker/owner/privileges verify, and Alembic is at the current head. The seed uses synthetic `example.com` identities, synthetic report text, and random passwords.

Only when running the isolated browser test, set these values in the ignored local environment file: `REPORTLINK_E2E_SEED_ENABLED=true`, a separate random `REPORTLINK_E2E_PASSWORD`, an eight-character hexadecimal `REPORTLINK_E2E_SUFFIX`, and a unique synthetic `REPORTLINK_E2E_REPORT_TITLE`. The tracked template leaves seeding disabled. Run:

```powershell
docker compose --env-file backend/.env.local -p reportlink-local -f compose.yaml -f compose.e2e.yaml run --rm backend python /app/e2e_seed.py
```

The seeder prints only database row identifiers. Supply the resulting synthetic account identities to Playwright through process environment variables; do not place credentials in source files, reports, or screenshots. The project’s end-to-end test can exercise either NLP fallback or an explicitly enabled synthetic NLP request against the private service.

## Stop and retain local test data

Stop and remove this project's containers and networks without deleting the database volume:

```powershell
docker compose --env-file backend/.env.local -p reportlink-local down
```

Do not use `docker compose down -v` unless the disposable volume has been explicitly reviewed and may be erased. This guide does not provide database backup/restore or a retention policy.

## Production work remains separate

No public host, DNS, TLS certificate, reverse-proxy TLS configuration, external secret manager, CI/CD runner, backup/restore procedure, monitoring plan, or public security review is supplied here. The local HTTP/loopback verification does not satisfy production deployment or formal academic acceptance.
