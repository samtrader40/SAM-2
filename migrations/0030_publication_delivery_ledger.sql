-- SAM-2 migration 0030: idempotent external publication ledger.
BEGIN;
CREATE TABLE publication_deliveries (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
  platform text NOT NULL CHECK (platform IN ('telegram')),
  destination_ref text NOT NULL CHECK (length(trim(destination_ref))>0),
  external_message_ref text,
  delivery_status text NOT NULL CHECK (delivery_status IN ('sent','failed')),
  payload_fingerprint text NOT NULL CHECK (length(trim(payload_fingerprint))>0),
  delivered_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK ((delivery_status='sent' AND delivered_at IS NOT NULL)
      OR (delivery_status='failed' AND delivered_at IS NULL)),
  UNIQUE(platform,destination_ref,item_id)
);
CREATE INDEX publication_deliveries_recent_idx
  ON publication_deliveries(platform,delivered_at DESC);
COMMENT ON TABLE publication_deliveries IS
  'Idempotency ledger for explicit outbound publishing; never authorizes publication by itself.';
COMMIT;
