#!/usr/bin/env bash
set -euo pipefail
: "${PGPASSWORD:?PGPASSWORD is required}"
psql -v ON_ERROR_STOP=1 -h "$PGHOST" -U "$PGUSER" -d "$PGDATABASE" \
  -c "SET ROLE sam2_migration; CREATE TABLE IF NOT EXISTS public.sam_schema_migrations (filename text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now());"
for migration in /migrations/*.sql; do
  filename="$(basename "$migration")"
  applied="$(psql -v ON_ERROR_STOP=1 -h "$PGHOST" -U "$PGUSER" -d "$PGDATABASE" -tA -c "SELECT 1 FROM public.sam_schema_migrations WHERE filename='$filename'")"
  if [[ "$applied" == "1" ]]; then
    echo "Already applied: $filename"
    continue
  fi
  echo "Applying: $filename"
  psql -v ON_ERROR_STOP=1 -h "$PGHOST" -U "$PGUSER" -d "$PGDATABASE" -c "SET ROLE sam2_migration" -f "$migration"
  psql -v ON_ERROR_STOP=1 -h "$PGHOST" -U "$PGUSER" -d "$PGDATABASE" \
    -c "SET ROLE sam2_migration; INSERT INTO public.sam_schema_migrations(filename) VALUES ('$filename')"
done
