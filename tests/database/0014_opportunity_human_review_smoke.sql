-- Migration 0021 opportunity human-review workflow smoke test
DO $$
BEGIN
 IF to_regclass('public.opportunity_review_decisions') IS NULL THEN RAISE EXCEPTION 'opportunity_review_decisions missing'; END IF;
 IF to_regclass('public.opportunity_review_decision_fields') IS NULL THEN RAISE EXCEPTION 'opportunity_review_decision_fields missing'; END IF;
 IF to_regclass('public.opportunity_review_decision_evidence') IS NULL THEN RAISE EXCEPTION 'opportunity_review_decision_evidence missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_opportunity_review_approval_complete' AND NOT tgisinternal) THEN RAISE EXCEPTION 'deferred approval guard missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_validate_opportunity_review_field_evidence' AND NOT tgisinternal) THEN RAISE EXCEPTION 'field evidence scope guard missing'; END IF;
END $$;
