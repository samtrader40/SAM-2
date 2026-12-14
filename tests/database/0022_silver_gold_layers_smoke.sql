-- Silver/Gold migration smoke test. Run after migrations 0001..0029.
BEGIN;
DO $$
BEGIN
  IF to_regclass('public.silver_observation_records') IS NULL THEN
    RAISE EXCEPTION 'Silver observation table missing';
  END IF;
  IF to_regclass('public.gold_item_snapshots') IS NULL THEN
    RAISE EXCEPTION 'Gold snapshot table missing';
  END IF;
  IF to_regclass('public.gold_items_current') IS NULL THEN
    RAISE EXCEPTION 'Gold current view missing';
  END IF;
  IF (SELECT count(*) FROM information_schema.columns
       WHERE table_schema='public' AND table_name='gold_items_current'
         AND column_name IN ('assessments','facts','evidence_count')) <> 3 THEN
    RAISE EXCEPTION 'Gold projection contract incomplete';
  END IF;
END $$;
ROLLBACK;
