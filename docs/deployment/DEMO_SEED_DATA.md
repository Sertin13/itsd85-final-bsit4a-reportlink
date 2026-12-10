# Local Synthetic Demo Seed Data

This optional seeder creates synthetic local demonstration data in the isolated `reportlink-demo` Docker project. It is not an application startup hook and is not suitable for production, evaluation data, or real student reports.

## Seed contents

- 11 target accounts: one administrator and ten students.
- 19 catalog locations across campus buildings.
- 100 reports with eight facility categories and valid status histories: 40 Pending, 35 In Progress, and 25 Resolved.
- A deliberate same-location/category cluster at IT Building, Room 3 for exercising location/category grouping. The reports have different synthetic student owners.

The database initially contained two accounts matching the target account emails. The seeder reused those rows and preserved their existing names and password hashes. It created nine additional student accounts. Their generated passwords are kept only in the access-restricted local password map under `%LOCALAPPDATA%\ReportLink\demo\demo-seed-passwords.json`; that file is outside the repository and must not be shared or committed. The account password map contains no administrator password because the existing administrator account was reused. Student login emails are the synthetic `student.b@example.com` through `student.j@example.com`; the existing `admin@example.com` and `student@example.com` credentials were not changed.

## Safety controls

The module is invoked explicitly with `python -m app.seed_demo`; it is never imported by normal application startup. It requires `APP_ENV=development`, `REPORTLINK_DEMO_SEED_ENABLED=true`, NLP disabled, the exact demo host/database/application role, a private database address, required database privileges, and the current Alembic head. It checks the target before writing and has a `--verify-only` mode that performs no writes and needs no account passwords. Seeding runs in one transaction under a PostgreSQL advisory lock, creates records only, and does not reset or delete data. Existing matching accounts are role-checked and left untouched. A conflicting seed marker or incomplete seed shape fails closed.

Do not place passwords in command arguments or terminal history. For a trusted local demo container, verify first:

```powershell
docker exec -e APP_ENV=development -e REPORTLINK_DEMO_SEED_ENABLED=true reportlink-demo-backend-1 python -m app.seed_demo --verify-only
```

Then pass the protected local password map through standard input (the file is not displayed):

```powershell
$passwordFile = Join-Path $env:LOCALAPPDATA 'ReportLink\demo\demo-seed-passwords.json'
Get-Content -Raw $passwordFile | docker exec -i -e APP_ENV=development -e REPORTLINK_DEMO_SEED_ENABLED=true reportlink-demo-backend-1 python -m app.seed_demo --passwords-stdin
Remove-Variable passwordFile
```

The seed command prints created/existing row counts and a generic success/failure summary. It does not print database URLs, passwords, SQLAlchemy exception details, or report contents. Repeat execution is idempotent for the defined seed marker set and reports no new records.

## Verification record

Checkpoint implementation verification used the isolated `reportlink-demo` database and synthetic content. The first invocation created nine accounts, 17 locations, and 100 reports; two accounts and two locations were reused. A second invocation created zero accounts, locations, or reports. Aggregate totals after seeding were 11 users (one administrator, ten students), 20 locations (including the three preserved pre-existing rows), 103 reports (including three preserved pre-existing rows), 188 history rows (including three pre-existing rows), and zero detection logs. The 100 seeded reports had the declared status/category distribution, 10 owners, 19 distinct seeded locations, and no future timestamps. The three original reports and their data were preserved.

See [Demo seeder implementation report](../reports/DEMO_SEEDER_IMPLEMENTATION_REPORT.md) for exact automated checks, security-scanning scope, and remaining limitations. This implementation evidence does not establish formal D2 acceptance or change the status of planned application test cases.
