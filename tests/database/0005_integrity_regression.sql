-- SAM-2 cross-record integrity regression tests
BEGIN;
DO $$
DECLARE
  src_a uuid;
  src_b uuid;
  run_a uuid;
  obs_a uuid;
  item_a uuid;
  item_b uuid;
  claim_a uuid;
  claim_b uuid;
  evidence_b uuid;
  verification_a uuid;
  verification_b uuid;
  candidate_id uuid;
  decision_id uuid;
  analysis_a uuid;
  rejected boolean;
BEGIN
  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status)
  VALUES
   ('integrity-source-a','Integrity Source A','a.integrity.invalid','test','A','manual','approved','testing'),
   ('integrity-source-b','Integrity Source B','b.integrity.invalid','test','A','manual','approved','testing');

  SELECT id INTO src_a FROM sources WHERE source_key='integrity-source-a';
  SELECT id INTO src_b FROM sources WHERE source_key='integrity-source-b';

  INSERT INTO source_runs(source_id,status) VALUES(src_a,'running') RETURNING id INTO run_a;

  rejected := false;
  BEGIN
    INSERT INTO source_observations(source_id,source_run_id,observed_url,content_fingerprint)
    VALUES(src_b,run_a,'https://b.integrity.invalid/x','wrong-source-run');
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Mismatched observation/source-run pair was accepted'; END IF;

  INSERT INTO source_observations(source_id,observed_url,content_fingerprint)
  VALUES(src_a,'https://a.integrity.invalid/x','integrity-observation-a')
  RETURNING id INTO obs_a;

  INSERT INTO items(public_id,original_title,normalized_title)
  VALUES('INTEGRITY-A','Integrity item A','integrity item a') RETURNING id INTO item_a;
  INSERT INTO items(public_id,original_title,normalized_title)
  VALUES('INTEGRITY-B','Integrity item B','integrity item b') RETURNING id INTO item_b;

  INSERT INTO claims(item_id,claim_key,claim_text) VALUES(item_a,'claim-a','Claim A') RETURNING id INTO claim_a;
  INSERT INTO claims(item_id,claim_key,claim_text) VALUES(item_b,'claim-b','Claim B') RETURNING id INTO claim_b;
  INSERT INTO claim_evidence(claim_id,observation_id,evidence_role)
  VALUES(claim_b,obs_a,'supports') RETURNING id INTO evidence_b;
  INSERT INTO claim_verifications(claim_id,verification_status,method,rationale,verifier_type)
  VALUES(claim_a,'human_verified','human_review','Verified claim A','user')
  RETURNING id INTO verification_a;
  INSERT INTO claim_verifications(claim_id,verification_status,method,rationale,verifier_type)
  VALUES(claim_b,'human_verified','human_review','Verified claim B','user')
  RETURNING id INTO verification_b;

  rejected := false;
  BEGIN
    INSERT INTO claim_verification_evidence(verification_id,claim_evidence_id)
    VALUES(verification_a,evidence_b);
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Cross-claim verification evidence was accepted'; END IF;

  rejected := false;
  BEGIN
    INSERT INTO claim_verifications(claim_id,verification_status,method,rationale,verifier_type,supersedes_verification_id)
    VALUES(claim_a,'human_verified','human_review','Invalid cross-claim supersession','user',
      verification_b);
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Cross-claim verification supersession was accepted'; END IF;

  INSERT INTO duplicate_candidates(item_left_id,item_right_id,candidate_method,status,reviewed_at)
  VALUES(LEAST(item_a,item_b),GREATEST(item_a,item_b),'normalized_title','confirmed_duplicate',now())
  RETURNING id INTO candidate_id;
  INSERT INTO duplicate_decisions(candidate_id,decision,decision_reason,decision_origin)
  VALUES(candidate_id,'confirm_duplicate','Automated suggestion only.','model_suggestion')
  RETURNING id INTO decision_id;

  rejected := false;
  BEGIN
    INSERT INTO item_merge_history(duplicate_candidate_id,source_item_id,target_item_id,decision_id,merge_reason,merged_by)
    VALUES(candidate_id,LEAST(item_a,item_b),GREATEST(item_a,item_b),decision_id,'Should be rejected','model');
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Model-originated merge decision was accepted'; END IF;

  INSERT INTO analysis_runs(item_id,analysis_type,engine_name,input_fingerprint,status)
  VALUES(item_a,'classification','smoke-engine','integrity-input','succeeded')
  RETURNING id INTO analysis_a;

  rejected := false;
  BEGIN
    INSERT INTO item_assessments(item_id,assessment_dimension,score,rationale,assessment_origin,analysis_run_id)
    VALUES(item_b,'relevance',50,'Wrong item association','model',analysis_a);
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Assessment linked to another item analysis was accepted'; END IF;
END $$;
ROLLBACK;
