-- SAM-2 migration 0003: separate immutable observation evidence from mutable processing state
BEGIN;

DROP TRIGGER IF EXISTS trg_observations_immutable ON source_observations;

CREATE FUNCTION protect_observation_evidence() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.id IS DISTINCT FROM OLD.id
       OR NEW.source_id IS DISTINCT FROM OLD.source_id
       OR NEW.source_run_id IS DISTINCT FROM OLD.source_run_id
       OR NEW.observed_url IS DISTINCT FROM OLD.observed_url
       OR NEW.canonical_url IS DISTINCT FROM OLD.canonical_url
       OR NEW.retrieved_at IS DISTINCT FROM OLD.retrieved_at
       OR NEW.source_published_at_text IS DISTINCT FROM OLD.source_published_at_text
       OR NEW.source_updated_at_text IS DISTINCT FROM OLD.source_updated_at_text
       OR NEW.http_status IS DISTINCT FROM OLD.http_status
       OR NEW.content_type IS DISTINCT FROM OLD.content_type
       OR NEW.content_fingerprint IS DISTINCT FROM OLD.content_fingerprint
       OR NEW.parser_version IS DISTINCT FROM OLD.parser_version
       OR NEW.extracted_payload IS DISTINCT FROM OLD.extracted_payload
       OR NEW.permitted_evidence_ref IS DISTINCT FROM OLD.permitted_evidence_ref
       OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
        RAISE EXCEPTION 'Captured observation evidence is immutable; create a new observation';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_observations_evidence_protected
BEFORE UPDATE ON source_observations
FOR EACH ROW EXECUTE FUNCTION protect_observation_evidence();

CREATE TRIGGER trg_observations_no_delete
BEFORE DELETE ON source_observations
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

COMMIT;
