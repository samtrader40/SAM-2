#!/usr/bin/env bash
set -euo pipefail
: "\${SAM_RUNTIME_DB_USER:?SAM_RUNTIME_DB_USER is required}"
: "\${SAM_RUNTIME_DB_PASSWORD:?SAM_RUNTIME_DB_PASSWORD is required}"
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v runtime_user="$SAM_RUNTIME_DB_USER" -v runtime_password="$SAM_RUNTIME_DB_PASSWORD" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', :'runtime_user', :'runtime_password') \gexec
SELECT format('GRANT sam2_runtime TO %I', :'runtime_user') \gexec
SQL
