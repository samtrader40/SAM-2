-- SAM-2 migration 0018: durable opportunity intake orchestration queue
BEGIN;

CREATE TABLE opportunity_intake_jobs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  observation_id uuid NOT NULL UNIQUE REFERENCES source_observations(id) ON DELETE RESTRICT,
  status text NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending','processing','retry','completed','partial','skipped','failed')),
  attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
  available_at timestamptz NOT NULL DEFAULT now(),
  lease_owner text,
  lease_expires_at timestamptz,
  last_error_code text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  completed_at timestamptz,
  CHECK ((status='processing' AND lease_owner IS NOT NULL AND lease_expires_at IS NOT NULL)
      OR (status<>'processing' AND lease_owner IS NULL AND lease_expires_at IS NULL))
);

CREATE INDEX opportunity_intake_jobs_ready_idx
  ON opportunity_intake_jobs(available_at,created_at)
  WHERE status IN ('pending','retry');
CREATE INDEX opportunity_intake_jobs_expired_lease_idx
  ON opportunity_intake_jobs(lease_expires_at)
  WHERE status='processing';

COMMENT ON TABLE opportunity_intake_jobs IS
  'Independent retryable queue for candidate intake from already-captured observations. Does not collect sources or publish content.';

COMMIT;
