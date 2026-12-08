\set ON_ERROR_STOP on
\getenv runtime_role POSTGRES_APP_USER
\getenv runtime_password POSTGRES_APP_PASSWORD
\getenv bootstrap_role POSTGRES_USER
\getenv database_name POSTGRES_DB

SELECT format(
    'CREATE ROLE %I LOGIN PASSWORD %L NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION',
    :'runtime_role',
    :'runtime_password'
)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'runtime_role')
\gexec

ALTER ROLE :"runtime_role"
    LOGIN PASSWORD :'runtime_password'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION;
ALTER DATABASE :"database_name" OWNER TO :"runtime_role";
ALTER SCHEMA public OWNER TO :"runtime_role";

SELECT format(
    'ALTER %s %I.%I OWNER TO %I',
    CASE c.relkind
        WHEN 'S' THEN 'SEQUENCE'
        WHEN 'v' THEN 'VIEW'
        WHEN 'm' THEN 'MATERIALIZED VIEW'
        ELSE 'TABLE'
    END,
    n.nspname,
    c.relname,
    :'runtime_role'
)
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relkind IN ('r', 'p', 'S', 'v', 'm')
  AND c.relowner = (SELECT oid FROM pg_roles WHERE rolname = :'bootstrap_role')
ORDER BY CASE WHEN c.relkind = 'S' THEN 1 ELSE 0 END, c.relname
\gexec
