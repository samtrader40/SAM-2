-- SAM-2 migration 0029: governed Silver records and Gold read model
-- Silver retains normalized observation-level records; Gold is a read-only
-- canonical-item projection. No source activation or publication is performed.
BEGIN;

CREATE TABLE silver_observation_records (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    observation_id uuid NOT NULL UNIQUE
      REFERENCES source_observations(id) ON DELETE RESTRICT,
    source_id uuid NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
    schema_version text NOT NULL,
    normalization_version text NOT NULL,
    normalized_payload jsonb NOT NULL,
    quality_state text NOT NULL
      CHECK (quality_state IN ('accepted','needs_review','rejected')),
    quality_issues jsonb NOT NULL DEFAULT '[]'::jsonb,
    content_fingerprint text NOT NULL,
    normalized_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (jsonb_typeof(normalized_payload)='object'),
    CHECK (jsonb_typeof(quality_issues)='array'),
    CHECK (length(trim(schema_version))>0),
    CHECK (length(trim(normalization_version))>0),
    CHECK (length(trim(content_fingerprint))>0)
);
CREATE INDEX silver_observation_quality_idx
  ON silver_observation_records(quality_state,normalized_at DESC);
CREATE INDEX silver_observation_source_idx
  ON silver_observation_records(source_id,normalized_at DESC);

CREATE TABLE gold_item_snapshots (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    snapshot_version integer NOT NULL CHECK (snapshot_version>0),
    projection_version text NOT NULL,
    record_payload jsonb NOT NULL,
    evidence_count integer NOT NULL CHECK (evidence_count>=0),
    has_official_primary_evidence boolean NOT NULL DEFAULT false,
    review_state text NOT NULL
      CHECK (review_state IN ('not_required','pending','approved','rejected','unknown')),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(item_id,snapshot_version),
    CHECK (jsonb_typeof(record_payload)='object'),
    CHECK (length(trim(projection_version))>0)
);
CREATE INDEX gold_item_snapshots_item_time_idx
  ON gold_item_snapshots(item_id,created_at DESC);
CREATE INDEX gold_item_snapshots_review_idx
  ON gold_item_snapshots(review_state,created_at DESC);

-- Latest canonical projection. Assessment dimensions remain separate JSON keys;
-- no aggregate score is manufactured. Only linked source evidence is counted.
CREATE VIEW gold_items_current AS
WITH evidence AS (
  SELECT io.item_id,
         count(DISTINCT io.observation_id)::integer AS evidence_count,
         bool_or(io.evidence_role='primary' AND s.authority_tier='A') AS has_official_primary_evidence
    FROM item_observations io
    JOIN source_observations o ON o.id=io.observation_id
    JOIN sources s ON s.id=o.source_id
   GROUP BY io.item_id
), latest_assessments AS (
  SELECT DISTINCT ON (a.item_id,a.assessment_dimension)
         a.item_id,a.assessment_dimension,a.score,a.assessment_status,
         a.rationale,a.assessment_origin,a.assessed_at
    FROM item_assessments a
   ORDER BY a.item_id,a.assessment_dimension,a.assessed_at DESC,a.id DESC
), assessment_json AS (
  SELECT item_id,
         jsonb_object_agg(assessment_dimension,
           jsonb_build_object('score',score,'status',assessment_status,
             'rationale',rationale,'origin',assessment_origin,'assessed_at',assessed_at)
         ) AS assessments
    FROM latest_assessments GROUP BY item_id
), facts AS (
  SELECT item_id,
         jsonb_object_agg(fact_key,
           CASE value_type
             WHEN 'text' THEN to_jsonb(value_text)
             WHEN 'number' THEN to_jsonb(value_number)
             WHEN 'boolean' THEN to_jsonb(value_boolean)
             WHEN 'date' THEN to_jsonb(value_date)
             WHEN 'datetime' THEN to_jsonb(value_datetime)
             ELSE COALESCE(value_json,to_jsonb(value_text))
           END
         ) AS facts
    FROM item_facts GROUP BY item_id
)
SELECT i.id AS item_id,i.public_id,i.original_title,i.original_language,
       i.normalized_title,i.arabic_title,i.arabic_summary,i.publisher_name,
       i.lifecycle_state,i.first_seen_at,i.last_seen_at,i.updated_at,
       COALESCE(e.evidence_count,0) AS evidence_count,
       COALESCE(e.has_official_primary_evidence,false) AS has_official_primary_evidence,
       COALESCE(a.assessments,'{}'::jsonb) AS assessments,
       COALESCE(f.facts,'{}'::jsonb) AS facts
  FROM items i
  LEFT JOIN evidence e ON e.item_id=i.id
  LEFT JOIN assessment_json a ON a.item_id=i.id
  LEFT JOIN facts f ON f.item_id=i.id;

COMMENT ON TABLE silver_observation_records IS
  'Versioned normalized observation layer; source observations remain immutable provenance.';
COMMENT ON TABLE gold_item_snapshots IS
  'Append-only versioned canonical output snapshots; publication is a separate gated process.';
COMMENT ON VIEW gold_items_current IS
  'Read-only canonical item projection with independent assessments and provenance counts.';

COMMIT;
