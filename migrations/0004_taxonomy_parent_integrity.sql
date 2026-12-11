-- SAM-2 migration 0004: enforce taxonomy parent version and node-type integrity
BEGIN;

ALTER TABLE taxonomy_nodes
  ADD CONSTRAINT fk_taxonomy_parent_same_version
  FOREIGN KEY (taxonomy_version_id, parent_node_id)
  REFERENCES taxonomy_nodes(taxonomy_version_id, id)
  ON DELETE RESTRICT;

CREATE FUNCTION validate_taxonomy_node_parent() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  parent_type text;
BEGIN
  IF NEW.parent_node_id IS NULL THEN
    IF NEW.node_type IN ('opportunity_subtype','subtopic') THEN
      RAISE EXCEPTION 'Node type % requires a parent', NEW.node_type;
    END IF;
    RETURN NEW;
  END IF;

  SELECT node_type INTO parent_type
  FROM taxonomy_nodes
  WHERE id=NEW.parent_node_id
    AND taxonomy_version_id=NEW.taxonomy_version_id;

  IF parent_type IS NULL THEN
    RAISE EXCEPTION 'Parent node must exist in the same taxonomy version';
  END IF;

  IF NEW.node_type='opportunity_subtype' AND parent_type <> 'item_type' THEN
    RAISE EXCEPTION 'Opportunity subtype parent must be an item type';
  END IF;
  IF NEW.node_type='subtopic' AND parent_type <> 'topic_domain' THEN
    RAISE EXCEPTION 'Subtopic parent must be a topic domain';
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_taxonomy_node_parent
BEFORE INSERT OR UPDATE OF taxonomy_version_id,node_type,parent_node_id
ON taxonomy_nodes
FOR EACH ROW EXECUTE FUNCTION validate_taxonomy_node_parent();

COMMIT;
