-- SAM-2 migration 0020: reviewer-attributed official-source authority attestations
BEGIN;
ALTER TABLE opportunity_evidence_records
 ADD COLUMN authority_reviewed_by text,
 ADD COLUMN authority_reviewed_at timestamptz,
 ADD COLUMN authority_review_note text;
ALTER TABLE opportunity_evidence_records
 ADD CONSTRAINT opportunity_evidence_official_attestation_check
 CHECK (
  source_authority <> 'official_primary'
  OR (
   authority_reviewed_by IS NOT NULL AND length(trim(authority_reviewed_by)) > 0
   AND authority_reviewed_at IS NOT NULL
   AND authority_review_note IS NOT NULL AND length(trim(authority_review_note)) > 0
   AND observed_at IS NOT NULL
   AND opportunity_cycle IS NOT NULL
   AND (quoted_text IS NOT NULL OR locator IS NOT NULL)
  )
 );
COMMENT ON COLUMN opportunity_evidence_records.authority_reviewed_by IS
 'Reviewer identity/reference that explicitly attested the source authority; never inferred from source metadata.';
COMMENT ON COLUMN opportunity_evidence_records.authority_review_note IS
 'Reason and basis for classifying this evidence as official primary.';
COMMIT;
