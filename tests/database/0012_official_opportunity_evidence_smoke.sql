-- Migration 0019 schema smoke test
DO $$
BEGIN
 IF to_regclass('public.opportunity_evidence_records') IS NULL THEN RAISE EXCEPTION 'opportunity_evidence_records missing'; END IF;
 IF to_regclass('public.opportunity_verification_assessments') IS NULL THEN RAISE EXCEPTION 'opportunity_verification_assessments missing'; END IF;
 IF to_regclass('public.opportunity_assessment_evidence') IS NULL THEN RAISE EXCEPTION 'opportunity_assessment_evidence missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_opportunity_evidence_immutable' AND NOT tgisinternal) THEN RAISE EXCEPTION 'evidence immutability trigger missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_opportunity_assessments_immutable' AND NOT tgisinternal) THEN RAISE EXCEPTION 'assessment immutability trigger missing'; END IF;
END $$;
