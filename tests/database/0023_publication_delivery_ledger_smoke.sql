BEGIN;
DO $$
BEGIN
 IF to_regclass('public.publication_deliveries') IS NULL THEN
  RAISE EXCEPTION 'Publication delivery ledger missing';
 END IF;
 IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public'
  AND table_name='publication_deliveries' AND column_name='payload_fingerprint') THEN
  RAISE EXCEPTION 'Publication idempotency contract missing';
 END IF;
END $$;
ROLLBACK;
