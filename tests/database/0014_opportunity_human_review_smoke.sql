-- Migration 0021 opportunity human-review workflow smoke test
DO $$
BEGIN
 IF to_regclass('public.opportunity_review_decisions') IS NULL THEN RAISE EXCEPTION 'opportunity_review_decisions missing'; END IF;
 IF to_regclass('public.opportunity_review_decision_fields') IS NULL THEN RAISE EXCEPTION 'opportunity_review_decision_fields missing'; END IF;
 IF to_regclass('public.opportunity_review_decision_evidence') IS NULL THEN RAISE EXCEPTION 'opportunity_review_decision_evidence missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_opportunity_review_approval_complete' AND NOT tgisinternal) THEN RAISE EXCEPTION 'deferred approval guard missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_validate_opportunity_review_field_evidence' AND NOT tgisinternal) THEN RAISE EXCEPTION 'field evidence scope guard missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_validate_opportunity_review_decision' AND NOT tgisinternal) THEN RAISE EXCEPTION 'reviewer claim guard missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='trg_confirmed_review_field_has_evidence' AND NOT tgisinternal) THEN RAISE EXCEPTION 'confirmed field evidence guard missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='review_tasks' AND column_name='assessment_id') THEN RAISE EXCEPTION 'review task assessment link missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='review_tasks' AND column_name='claim_expires_at') THEN RAISE EXCEPTION 'review claim lease column missing'; END IF;
 IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='review_tasks' AND column_name='claim_token') THEN RAISE EXCEPTION 'review claim token column missing'; END IF;
END $$;
