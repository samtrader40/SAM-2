-- Migration 0020 official-primary attestation constraint smoke test
DO $$
BEGIN
 IF NOT EXISTS (
  SELECT 1 FROM information_schema.columns
  WHERE table_schema='public' AND table_name='opportunity_evidence_records'
    AND column_name='authority_reviewed_by'
 ) THEN RAISE EXCEPTION 'authority_reviewed_by column missing'; END IF;
 IF NOT EXISTS (
  SELECT 1 FROM pg_constraint
  WHERE conname='opportunity_evidence_official_attestation_check'
 ) THEN RAISE EXCEPTION 'official attestation constraint missing'; END IF;
END $$;
