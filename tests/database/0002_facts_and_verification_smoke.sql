-- SAM-2 fact and claim verification integration smoke tests
BEGIN;
DO $$
DECLARE
  source_id uuid;
  observation_id uuid;
  item_id uuid;
  fact_id uuid;
  claim_id uuid;
  claim_evidence_id uuid;
  verification_id uuid;
  rejected boolean := false;
BEGIN
  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status)
  VALUES ('facts-smoke-source','Facts Smoke Source','facts.example.invalid','test','A','manual','approved','testing')
  RETURNING id INTO source_id;

  INSERT INTO source_observations(source_id,observed_url,content_fingerprint,extracted_payload)
  VALUES(source_id,'https://facts.example.invalid/a','facts-smoke-fingerprint','{"fact":"test"}'::jsonb)
  RETURNING id INTO observation_id;

  INSERT INTO items(public_id,original_title,normalized_title)
  VALUES('FACTS-SMOKE-0001','Facts smoke item','facts smoke item')
  RETURNING id INTO item_id;

  INSERT INTO item_facts(item_id,fact_key,value_type,value_text)
  VALUES(item_id,'organizer_name','text','Example University')
  RETURNING id INTO fact_id;

  INSERT INTO fact_evidence(fact_id,observation_id,evidence_role,quoted_text)
  VALUES(fact_id,observation_id,'primary','Example University is the organizer.');

  INSERT INTO claims(item_id,claim_key,claim_text,claim_scope)
  VALUES(item_id,'official_organizer','Example University is the official organizer.','item')
  RETURNING id INTO claim_id;

  INSERT INTO claim_evidence(claim_id,observation_id,evidence_role,quoted_text)
  VALUES(claim_id,observation_id,'supports','Example University is the organizer.')
  RETURNING id INTO claim_evidence_id;

  INSERT INTO claim_verifications(claim_id,verification_status,method,confidence,rationale,verifier_type)
  VALUES(claim_id,'human_verified','human_review',98,'Verified against the primary source.','user')
  RETURNING id INTO verification_id;

  INSERT INTO claim_verification_evidence(verification_id,claim_evidence_id,interpretation)
  VALUES(verification_id,claim_evidence_id,'The quoted source text directly supports the claim.');

  rejected := false;
  BEGIN
    UPDATE claim_verifications SET rationale='tampered' WHERE id=verification_id;
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Verification history update was not rejected'; END IF;

  rejected := false;
  BEGIN
    INSERT INTO item_facts(item_id,fact_key,value_type,value_text,value_number)
    VALUES(item_id,'invalid_fact','text','x',1);
  EXCEPTION WHEN check_violation THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Invalid typed fact payload was not rejected'; END IF;
END $$;
ROLLBACK;
