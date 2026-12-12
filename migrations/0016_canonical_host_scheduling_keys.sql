-- SAM-2 migration 0016: canonical and fail-closed host scheduling keys
BEGIN;

CREATE OR REPLACE FUNCTION source_endpoint_host(p_url text) RETURNS text
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE
  v_authority text;
  v_host text;
  v_invalid boolean;
BEGIN
  v_authority := substring(p_url from '^https?://([^/?#]+)');
  IF v_authority IS NULL OR v_authority = '' THEN
    RAISE EXCEPTION 'endpoint URL has no valid host authority';
  END IF;
  IF position('@' in v_authority) > 0 OR left(v_authority,1)='[' THEN
    RAISE EXCEPTION 'endpoint host credentials and IP literals are not allowed';
  END IF;

  v_host := regexp_replace(v_authority, ':[0-9]+$', '');
  v_host := lower(regexp_replace(v_host, '\.$', ''));

  IF length(v_host) > 253
     OR v_host !~ '^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*$'
     OR v_host ~ '^[0-9.]+$'
     OR v_host = 'localhost'
     OR v_host LIKE '%.localhost'
     OR v_host LIKE '%.local'
     OR v_host LIKE '%.internal' THEN
    RAISE EXCEPTION 'endpoint host is not a permitted canonical DNS name';
  END IF;

  SELECT EXISTS (
    SELECT 1 FROM regexp_split_to_table(v_host, '\.') AS parts(label)
    WHERE length(label) > 63
  ) INTO v_invalid;
  IF v_invalid THEN
    RAISE EXCEPTION 'endpoint DNS label exceeds 63 characters';
  END IF;
  RETURN v_host;
END;
$$;

COMMENT ON FUNCTION source_endpoint_host(text) IS
  'Returns a lowercase ASCII DNS A-label without a trailing dot for host-wide scheduling budgets; rejects credentials, IP literals, local names, and malformed hostnames.';

COMMIT;
