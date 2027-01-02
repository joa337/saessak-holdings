-- PROPOSED, not part of the run order yet (docs/architecture/20-identity-and-access.md).
-- Saessak identity and access management (IAM): the rules the permission server carries out and the second check in the warehouse.
-- Design: docs/architecture/20-identity-and-access.md. Roles and rights: design/iam/policy/iam_policy.json, loaded by 061_iam_policy_data.sql.
-- Needs: 000 to 050 and 080, with the parties and owners of field dictionary v0.9 (olap.dim_party, olap.party_tree; owner_, holder_ and counter_party_key on the facts).
-- Order: 060, then 061, which ends with SELECT iam.apply_policies(). Call that again after any new table, partition or extract.
--
-- How it works
--   1. A server asks the permission server for a session for a signed-in person, a machine or its own scheduled job.
--   2. iam.open_session() decides: (rights of the person's roles) AND (rights of that server). It returns a random token.
--   3. The server starts each transaction with iam.begin_request(token, purpose). No valid token = no rows.
--   4. Row-level security compares every row's area and party with the session. The token works only for the server it was made for.

CREATE SCHEMA IF NOT EXISTS iam;
REVOKE ALL ON SCHEMA iam FROM PUBLIC;

-- 1. Policy: changed only by a reviewed new version of 061, never on the running system ------------------------------
CREATE TABLE IF NOT EXISTS iam.setting (name VARCHAR(40) PRIMARY KEY, value VARCHAR(200) NOT NULL);
CREATE TABLE IF NOT EXISTS iam.area (area_code VARCHAR(20) PRIMARY KEY, area_name VARCHAR(60) NOT NULL,
    korea_only BOOLEAN NOT NULL DEFAULT FALSE);                          -- customers, orders, deliveries, kitchens, stores: never opened for a farming corporation
CREATE TABLE IF NOT EXISTS iam.area_table (
    table_name NAME PRIMARY KEY,
    area_code  VARCHAR(20) NOT NULL REFERENCES iam.area,
    row_rule   VARCHAR(10) NOT NULL CHECK (row_rule IN ('shared','party','company','customer','country')),
    correctable BOOLEAN NOT NULL DEFAULT TRUE,
    counterparty_reads BOOLEAN NOT NULL DEFAULT TRUE,
    owner_reads_held BOOLEAN NOT NULL DEFAULT TRUE                       -- FALSE: once somebody else holds the goods, the owner no longer reads the row
);
CREATE TABLE IF NOT EXISTS iam.role (
    role_code VARCHAR(40) PRIMARY KEY, role_name VARCHAR(60) NOT NULL,
    scope_kind VARCHAR(12) NOT NULL CHECK (scope_kind IN ('GROUP','COUNTRY','KOREA','COMPANY','APC','SITE','STORE','CUSTOMER')),
    approver_role VARCHAR(40) REFERENCES iam.role DEFERRABLE INITIALLY DEFERRED,
    approver_role_apc VARCHAR(40) REFERENCES iam.role DEFERRABLE INITIALLY DEFERRED   -- when the role is given in a farming corporation
);
CREATE TABLE IF NOT EXISTS iam.role_right (
    role_code VARCHAR(40) REFERENCES iam.role, area_code VARCHAR(20) REFERENCES iam.area,
    right_code CHAR(1) CHECK (right_code IN ('R','A','C','P','V')), PRIMARY KEY (role_code, area_code, right_code)
);
CREATE TABLE IF NOT EXISTS iam.role_decision (
    role_code VARCHAR(40) REFERENCES iam.role, decision_type_code VARCHAR(20),
    right_code CHAR(1) CHECK (right_code IN ('P','V')), PRIMARY KEY (role_code, decision_type_code, right_code)
);
CREATE TABLE IF NOT EXISTS iam.role_conflict (role_a VARCHAR(40), role_b VARCHAR(40), reason VARCHAR(200) NOT NULL, PRIMARY KEY (role_a, role_b)); -- role_b '*' = any other role
CREATE TABLE IF NOT EXISTS iam.server (server_code VARCHAR(30) PRIMARY KEY, server_name VARCHAR(60) NOT NULL, db_login NAME NOT NULL UNIQUE,
    audience VARCHAR(8) NOT NULL DEFAULT 'STAFF' CHECK (audience IN ('STAFF','OUTSIDE','ANY')),
    company_kind VARCHAR(8) CHECK (company_kind IN ('KOREA','APC')));    -- the company the server belongs to; NULL = shared platform
    -- customers never use a staff door, staff never the outside door
CREATE TABLE IF NOT EXISTS iam.hidden_column (server_code VARCHAR(30) REFERENCES iam.server, table_name NAME, column_name NAME, PRIMARY KEY (server_code, table_name, column_name));
CREATE TABLE IF NOT EXISTS iam.extract (extract_name NAME, server_code VARCHAR(30) REFERENCES iam.server, PRIMARY KEY (extract_name, server_code));   -- views and functions of schema serve
CREATE TABLE IF NOT EXISTS iam.server_right (
    server_code VARCHAR(30) REFERENCES iam.server, mode VARCHAR(8) CHECK (mode IN ('PEOPLE','SERVICE')),
    area_code VARCHAR(20) REFERENCES iam.area, right_code CHAR(1), PRIMARY KEY (server_code, mode, area_code, right_code)
);

-- Which roles may sign in to which server. Not listed: refused, even if the role could read something there
CREATE TABLE IF NOT EXISTS iam.server_door (server_code VARCHAR(30) REFERENCES iam.server, role_code VARCHAR(40) REFERENCES iam.role, PRIMARY KEY (server_code, role_code));

-- 2. Identities and assignments: kept by the permission server ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS iam.principal (
    principal_id VARCHAR(12) PRIMARY KEY,                     -- code only; the name stays in the company directory
    kind         VARCHAR(8)  NOT NULL CHECK (kind IN ('PERSON','MACHINE','JOB')),
    directory_id VARCHAR(100) UNIQUE,                         -- account or certificate this principal signs in with
    employee_key BIGINT,                                      -- staff code in DIM-014, used as approver
    home_server  VARCHAR(30) REFERENCES iam.server,           -- a machine or job works through one server only
    status       VARCHAR(8)  NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE','DISABLED')),
    CHECK ((kind = 'PERSON') = (home_server IS NULL))
);
CREATE TABLE IF NOT EXISTS iam.assignment (
    assignment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    principal_id VARCHAR(12) NOT NULL REFERENCES iam.principal,
    role_code    VARCHAR(40) REFERENCES iam.role,             -- NULL for machines and jobs: their rights are the server's SERVICE rights
    party_key    BIGINT NOT NULL REFERENCES olap.dim_party,
    valid_from   TIMESTAMPTZ NOT NULL DEFAULT now(), valid_to TIMESTAMPTZ NOT NULL DEFAULT 'infinity',
    requested_by VARCHAR(12) NOT NULL, approved_by VARCHAR(12) NOT NULL, reason VARCHAR(200) NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_assignment_principal ON iam.assignment (principal_id);
-- Every grant, change and removal of a right, kept at least three years
CREATE TABLE IF NOT EXISTS iam.assignment_history (
    history_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, changed_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    changed_by NAME NOT NULL DEFAULT session_user, action VARCHAR(6) NOT NULL, old_row JSONB, new_row JSONB
);

-- 3. Sessions: one decision, short life ----------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS iam.session (
    session_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    token_hash BYTEA NOT NULL UNIQUE, principal_id VARCHAR(12) NOT NULL REFERENCES iam.principal,
    server_code VARCHAR(30) NOT NULL REFERENCES iam.server, db_login NAME NOT NULL, strong_sign_in BOOLEAN NOT NULL,
    opened_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(), expires_at TIMESTAMPTZ NOT NULL, closed_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_session_principal ON iam.session (principal_id) WHERE closed_at IS NULL;
CREATE TABLE IF NOT EXISTS iam.session_grant (
    session_id BIGINT REFERENCES iam.session ON DELETE CASCADE, area_code VARCHAR(20), right_code CHAR(1), party_key BIGINT,
    with_subsidiaries BOOLEAN NOT NULL,                       -- false: stop at the company, do not go on into the companies it owns
    role_code VARCHAR(40) NOT NULL DEFAULT '-', PRIMARY KEY (session_id, area_code, right_code, party_key, role_code)
);
CREATE TABLE IF NOT EXISTS iam.access_log (
    access_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    event VARCHAR(8) NOT NULL CHECK (event IN ('OPEN','DENIED','REQUEST','CLOSE','DISABLE')),
    session_id BIGINT, principal_id VARCHAR(40), server_code VARCHAR(63), purpose VARCHAR(200), detail VARCHAR(400)
);
CREATE SEQUENCE IF NOT EXISTS iam.audit_id_seq;

-- 4. Checks on giving rights -----------------------------------------------------------------------------------------------
-- The owner of the schema may start the system with the first assignments (bootstrap). The permission server never skips a check.
CREATE OR REPLACE FUNCTION iam.check_assignment() RETURNS TRIGGER LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
DECLARE r iam.role; k TEXT; pt RECORD; c RECORD;
BEGIN
  IF TG_OP = 'UPDATE' THEN  -- a right can be ended early at any time; anything else is a new assignment
    IF NEW.valid_to > OLD.valid_to OR (to_jsonb(NEW) - 'valid_to' - 'reason') <> (to_jsonb(OLD) - 'valid_to' - 'reason') THEN RAISE EXCEPTION 'An assignment can only be ended, not changed or extended'; END IF;
    RETURN NEW;
  END IF;
  SELECT kind INTO k FROM iam.principal WHERE principal_id = NEW.principal_id FOR UPDATE;
  IF (k = 'PERSON') <> (NEW.role_code IS NOT NULL) THEN RAISE EXCEPTION 'A person needs a role; a machine or job takes its server''s rights'; END IF;
  SELECT * INTO pt FROM olap.dim_party WHERE party_key = NEW.party_key;
  IF NEW.role_code IS NOT NULL THEN
    SELECT * INTO r FROM iam.role WHERE role_code = NEW.role_code;
    IF NOT (CASE r.scope_kind
         WHEN 'GROUP'       THEN pt.party_type = 'HOLDINGS'
         WHEN 'COUNTRY'     THEN pt.party_id = (SELECT value FROM iam.setting WHERE name = 'country_party')
         WHEN 'KOREA'       THEN pt.party_type = 'KOREA'
         WHEN 'COMPANY'     THEN pt.party_type IN ('KOREA','APC')
         ELSE pt.party_type = r.scope_kind END)
    THEN RAISE EXCEPTION 'Role % cannot be given for party %', r.role_code, pt.party_id; END IF;
    SELECT x.reason INTO c FROM iam.assignment a JOIN iam.role_conflict x
        ON (x.role_a = NEW.role_code AND (x.role_b = a.role_code OR (x.role_b = '*' AND a.role_code <> NEW.role_code)))
        OR (x.role_a = a.role_code   AND (x.role_b = NEW.role_code OR (x.role_b = '*' AND a.role_code <> NEW.role_code)))
      WHERE a.principal_id = NEW.principal_id AND a.assignment_id <> NEW.assignment_id AND a.valid_to > NEW.valid_from AND a.valid_from < NEW.valid_to LIMIT 1;
    IF FOUND THEN RAISE EXCEPTION 'Roles conflict: %', c.reason; END IF;
    IF r.scope_kind = 'COMPANY' AND EXISTS (SELECT 1 FROM iam.assignment a WHERE a.principal_id = NEW.principal_id AND a.role_code = NEW.role_code AND a.party_key <> NEW.party_key
         AND a.valid_to > NEW.valid_from AND a.valid_from < NEW.valid_to) THEN
      RAISE EXCEPTION 'Roles conflict: the books of two companies are kept by two people'; END IF;
  END IF;
  IF session_user <> (SELECT db_login FROM iam.server WHERE server_code = 'permission') THEN RETURN NEW; END IF;  -- bootstrap by the schema owner
  IF NEW.principal_id IN (NEW.requested_by, NEW.approved_by) OR NEW.requested_by = NEW.approved_by THEN
    RAISE EXCEPTION 'Nobody gives a right to themselves, and asking and approving are two people'; END IF;
  IF NOT EXISTS (SELECT 1 FROM iam.assignment a JOIN iam.principal p USING (principal_id) JOIN olap.party_tree t ON t.ancestor_key = a.party_key
                 WHERE a.principal_id = NEW.approved_by AND p.status = 'ACTIVE' AND now() >= a.valid_from AND now() < a.valid_to
                   AND a.role_code = coalesce(CASE WHEN pt.party_type = 'APC' THEN r.approver_role_apc END, r.approver_role, 'country_executive') AND (t.descendant_key = NEW.party_key OR pt.party_type = 'CUSTOMER')) THEN
    RAISE EXCEPTION 'The approver does not hold the role that may approve this'; END IF;
  RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS check_assignment ON iam.assignment;
CREATE TRIGGER check_assignment BEFORE INSERT OR UPDATE ON iam.assignment FOR EACH ROW EXECUTE FUNCTION iam.check_assignment();

CREATE OR REPLACE FUNCTION iam.after_assignment() RETURNS TRIGGER LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, iam AS $$
BEGIN
  INSERT INTO iam.assignment_history (action, old_row, new_row) VALUES (TG_OP, CASE WHEN TG_OP <> 'INSERT' THEN to_jsonb(OLD) END, CASE WHEN TG_OP <> 'DELETE' THEN to_jsonb(NEW) END);
  IF TG_OP <> 'INSERT' THEN  -- a changed or removed right ends open sessions at once
    UPDATE iam.session SET closed_at = clock_timestamp() WHERE principal_id = OLD.principal_id AND closed_at IS NULL;
  END IF;
  RETURN NULL;
END $$;
DROP TRIGGER IF EXISTS after_assignment ON iam.assignment;
CREATE TRIGGER after_assignment AFTER INSERT OR UPDATE OR DELETE ON iam.assignment FOR EACH ROW EXECUTE FUNCTION iam.after_assignment();

-- 5. What the permission server calls ----------------------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION iam.open_session(p_principal TEXT, p_server TEXT, p_strong BOOLEAN DEFAULT FALSE, p_purpose TEXT DEFAULT NULL)
RETURNS TEXT LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
DECLARE v_p iam.principal; v_s iam.server; v_id BIGINT; v_token TEXT; v_n INTEGER; v_why TEXT;
BEGIN
  SELECT * INTO v_p FROM iam.principal WHERE principal_id = p_principal;
  SELECT * INTO v_s FROM iam.server WHERE server_code = p_server;
  v_why := CASE WHEN v_p.principal_id IS NULL THEN 'unknown principal' WHEN v_p.status <> 'ACTIVE' THEN 'principal disabled'
                WHEN v_s.server_code IS NULL THEN 'unknown server' WHEN v_p.kind <> 'PERSON' AND v_p.home_server <> p_server THEN 'machine bound to another server' END;
  IF v_why IS NULL THEN
    v_token := replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', '');
    INSERT INTO iam.session (token_hash, principal_id, server_code, db_login, strong_sign_in, expires_at)
      VALUES (sha256(convert_to(v_token, 'UTF8')), p_principal, p_server, v_s.db_login, p_strong,
              clock_timestamp() + make_interval(mins => (SELECT value::int FROM iam.setting WHERE name = CASE v_p.kind WHEN 'PERSON' THEN 'session_minutes_person' ELSE 'session_minutes_system' END)))
      RETURNING session_id INTO v_id;
    -- People: the role AND the server must both allow it. Correcting and approving also need a fresh strong sign-in.
    INSERT INTO iam.session_grant (session_id, area_code, right_code, party_key, with_subsidiaries, role_code)
      -- Only country roles reach into the farming corporations; machines and jobs, the AI included, stay in one company, and nobody writes in the books of another company
      SELECT DISTINCT v_id, sr.area_code, sr.right_code, a.party_key,
             coalesce(ro.scope_kind IN ('GROUP','COUNTRY'), FALSE) AND (sr.right_code = 'R' OR sr.area_code NOT IN (SELECT unnest(string_to_array(value, ',')) FROM iam.setting WHERE name = 'own_company_writes')),
             coalesce(a.role_code, '-')
      FROM iam.assignment a
      JOIN olap.dim_party pa ON pa.party_key = a.party_key
      LEFT JOIN olap.dim_party co ON co.party_key = CASE WHEN pa.legal_entity_key IS NULL THEN pa.parent_party_key ELSE pa.party_key END
      LEFT JOIN iam.role ro ON ro.role_code = a.role_code
      LEFT JOIN iam.role_right rr ON rr.role_code = a.role_code
      JOIN iam.server_right sr ON sr.server_code = p_server
       AND CASE WHEN v_p.kind = 'PERSON' THEN sr.mode = 'PEOPLE' AND sr.area_code = rr.area_code AND sr.right_code = rr.right_code ELSE sr.mode = 'SERVICE' END
      WHERE a.principal_id = p_principal AND now() >= a.valid_from AND now() < a.valid_to
        AND (v_p.kind <> 'PERSON' OR EXISTS (SELECT 1 FROM iam.server_door d WHERE d.server_code = p_server AND d.role_code = a.role_code))
        AND (v_p.kind <> 'PERSON' OR v_s.audience = 'ANY' OR (v_s.audience = 'OUTSIDE') = (ro.scope_kind = 'CUSTOMER'))
        -- A server of one company opens only for that company's people and machines, its customers, and the country-wide oversight roles
        AND (co.party_type = 'APC' AND (SELECT korea_only FROM iam.area WHERE area_code = sr.area_code)) IS NOT TRUE
        AND (v_s.company_kind IS NULL OR co.party_type = v_s.company_kind OR ro.scope_kind = 'COUNTRY' OR pa.party_type = 'CUSTOMER')
        AND (v_p.kind <> 'PERSON' OR p_strong OR sr.right_code NOT IN (SELECT unnest(string_to_array(value, ',')) FROM iam.setting WHERE name = 'strong_rights'));
    GET DIAGNOSTICS v_n = ROW_COUNT;
    IF v_n = 0 THEN DELETE FROM iam.session WHERE session_id = v_id; v_why := 'no right on this server'; v_id := NULL; END IF;
  END IF;
  INSERT INTO iam.access_log (event, session_id, principal_id, server_code, purpose, detail)
    VALUES (CASE WHEN v_why IS NULL THEN 'OPEN' ELSE 'DENIED' END, v_id, left(p_principal, 40), left(p_server, 63), left(p_purpose, 200), v_why);
  RETURN CASE WHEN v_why IS NULL THEN v_token END;
END $$;

CREATE OR REPLACE FUNCTION iam.disable_principal(p_principal TEXT, p_reason TEXT) RETURNS VOID LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, iam AS $$
BEGIN
  UPDATE iam.principal SET status = 'DISABLED' WHERE principal_id = p_principal;
  UPDATE iam.session SET closed_at = clock_timestamp() WHERE principal_id = p_principal AND closed_at IS NULL;
  INSERT INTO iam.access_log (event, principal_id, server_code, purpose) VALUES ('DISABLE', left(p_principal, 40), session_user, left(p_reason, 200));
END $$;

-- 6. What the other servers call, and what the row rules use -----------------------------------------------------------------
CREATE OR REPLACE FUNCTION iam.current_session() RETURNS BIGINT LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam AS $$
  SELECT s.session_id FROM iam.session s JOIN iam.principal p USING (principal_id)
  WHERE s.token_hash = sha256(convert_to(current_setting('saessak.token', true), 'UTF8'))
    AND s.db_login = session_user AND s.closed_at IS NULL AND s.expires_at > statement_timestamp() AND p.status = 'ACTIVE'
$$;
-- First statement of every transaction. Returns false (and every table stays empty) if the token is not valid for this server.
CREATE OR REPLACE FUNCTION iam.begin_request(p_token TEXT, p_purpose TEXT, p_reason TEXT DEFAULT NULL) RETURNS BOOLEAN
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, iam AS $$
DECLARE v_id BIGINT;
BEGIN
  PERFORM set_config('saessak.token', coalesce(p_token, ''), true), set_config('saessak.reason', coalesce(p_reason, ''), true);
  v_id := iam.current_session();
  INSERT INTO iam.access_log (event, session_id, principal_id, server_code, purpose, detail)
    SELECT CASE WHEN v_id IS NULL THEN 'DENIED' ELSE 'REQUEST' END, v_id, (SELECT principal_id FROM iam.session WHERE session_id = v_id), session_user, left(p_purpose, 200), CASE WHEN v_id IS NULL THEN 'token not valid for this server' END;
  RETURN v_id IS NOT NULL;
END $$;
CREATE OR REPLACE FUNCTION iam.allowed(p_area TEXT, p_right TEXT) RETURNS BOOLEAN LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam AS $$
  SELECT EXISTS (SELECT 1 FROM iam.session_grant WHERE session_id = iam.current_session() AND area_code = p_area AND right_code = p_right)
$$;
CREATE OR REPLACE FUNCTION iam.allowed_country(p_area TEXT, p_right TEXT) RETURNS BOOLEAN LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
  SELECT EXISTS (SELECT 1 FROM iam.session_grant g JOIN olap.dim_party p USING (party_key) JOIN iam.setting s ON s.name = 'country_party' AND s.value = p.party_id
                 WHERE g.session_id = iam.current_session() AND g.area_code = p_area AND g.right_code = p_right)
$$;
-- The parties of the session for one area and right, with everything below them in the party tree
CREATE OR REPLACE FUNCTION iam.parties(p_area TEXT, p_right TEXT) RETURNS BIGINT[] LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
  SELECT coalesce(array_agg(DISTINCT t.descendant_key), '{}') FROM iam.session_grant g JOIN olap.party_tree t ON t.ancestor_key = g.party_key
  JOIN olap.dim_party d ON d.party_key = t.descendant_key
  WHERE g.session_id = iam.current_session() AND g.area_code = p_area AND g.right_code = p_right
    AND (g.with_subsidiaries OR d.party_key = g.party_key OR (d.parent_party_key = g.party_key AND d.party_type IN ('SITE','STORE')))
$$;
CREATE OR REPLACE FUNCTION iam.customers(p_area TEXT, p_right TEXT) RETURNS BIGINT[] LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
  SELECT coalesce(array_agg(p.customer_key), '{}') FROM olap.dim_party p WHERE p.customer_key IS NOT NULL AND p.party_key = ANY (iam.parties(p_area, p_right))
$$;
CREATE OR REPLACE FUNCTION iam.companies(p_area TEXT, p_right TEXT) RETURNS BIGINT[] LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
  SELECT coalesce(array_agg(p.legal_entity_key), '{}') FROM olap.dim_party p WHERE p.legal_entity_key IS NOT NULL AND p.party_key = ANY (iam.parties(p_area, p_right))
$$;
-- Hubs whose farming corporation is among the parties of the session
CREATE OR REPLACE FUNCTION iam.hub_locations(p_area TEXT, p_right TEXT) RETURNS BIGINT[] LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
  SELECT coalesce(array_agg(DISTINCT s.location_key), '{}') FROM olap.dim_party p JOIN olap.dim_site s USING (site_key) WHERE s.site_type = 'Production hub' AND p.party_key = ANY (iam.parties(p_area, p_right))
$$;
-- May this session propose (P) or approve (V) this kind of decision for this party?
CREATE OR REPLACE FUNCTION iam.may_decide(p_type BIGINT, p_owner BIGINT, p_right TEXT) RETURNS BOOLEAN LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam, olap AS $$
  SELECT p_owner = ANY (iam.parties('ai_output', p_right)) AND EXISTS (SELECT 1 FROM iam.session_grant g JOIN olap.party_tree t ON t.ancestor_key = g.party_key AND t.descendant_key = p_owner
    WHERE g.session_id = iam.current_session() AND g.area_code = 'ai_output' AND g.right_code = p_right
      AND ((g.role_code = '-' AND p_right = 'P') OR EXISTS (SELECT 1 FROM iam.role_decision d JOIN olap.dim_decision_type dt USING (decision_type_code)
            WHERE d.role_code = g.role_code AND d.right_code = p_right AND dt.decision_type_key = p_type)))
$$;
CREATE OR REPLACE FUNCTION iam.my_employee_key() RETURNS BIGINT LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, iam AS $$
  SELECT p.employee_key FROM iam.session s JOIN iam.principal p USING (principal_id) WHERE s.session_id = iam.current_session()
$$;
-- Every correction writes old value, new value, who, when and why. Without a reason it is refused.
CREATE OR REPLACE FUNCTION iam.audit_change() RETURNS TRIGGER LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, iam, meta AS $$
DECLARE v_who TEXT; v_reason TEXT := nullif(current_setting('saessak.reason', true), ''); o JSONB := to_jsonb(OLD); n JSONB := to_jsonb(NEW);
BEGIN
  IF NOT EXISTS (SELECT 1 FROM iam.server WHERE db_login = session_user) THEN RETURN NULL; END IF;  -- migrations by the schema owner
  IF v_reason IS NULL THEN RAISE EXCEPTION 'A correction or approval needs a reason'; END IF;
  IF (o ->> 'owner_party_key') IS DISTINCT FROM (n ->> 'owner_party_key') OR (o ->> 'holder_party_key') IS DISTINCT FROM (n ->> 'holder_party_key') THEN RAISE EXCEPTION 'A correction cannot change whose record it is'; END IF;
  SELECT principal_id INTO v_who FROM iam.session WHERE session_id = iam.current_session();
  INSERT INTO meta.audit_log (audit_id, table_name, record_key, field_name, old_value, new_value, changed_by, changed_ts, reason)
    SELECT nextval('iam.audit_id_seq'), TG_TABLE_NAME, (o ->> TG_ARGV[0])::bigint, e.key, left(o ->> e.key, 400), left(e.value, 400), v_who, clock_timestamp(), left(v_reason, 200)
    FROM jsonb_each_text(n) e WHERE e.value IS DISTINCT FROM o ->> e.key;
  RETURN NULL;
END $$;

-- 7. Put the rules on the tables. Default: closed ------------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION iam.apply_policies() RETURNS TABLE (left_closed TEXT) LANGUAGE plpgsql SET search_path = pg_catalog, iam, olap, meta AS $fn$
DECLARE t RECORD; p RECORD; s RECORD; q TEXT; v_read TEXT; v_row TEXT; v_key NAME; v_has_owner BOOLEAN; v_holder BOOLEAN; priv TEXT;
BEGIN
  -- The logins of the servers
  FOR s IN SELECT db_login FROM iam.server LOOP
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = s.db_login) THEN EXECUTE format('CREATE ROLE %I LOGIN NOINHERIT', s.db_login); END IF;
    EXECUTE format('GRANT USAGE ON SCHEMA iam TO %I', s.db_login);
  END LOOP;
  -- People and machines no longer have groups of their own in the database (050): take those rights away. The holding company's reader stays.
  FOR s IN SELECT rolname FROM pg_roles WHERE rolname LIKE 'grp\_%' AND rolname <> 'grp_global_reader' LOOP
    EXECUTE format('REVOKE ALL ON ALL TABLES IN SCHEMA olap, meta, sec, ingest FROM %I', s.rolname);
    EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA olap, meta REVOKE ALL ON TABLES FROM %I', s.rolname);
  END LOOP;
  REVOKE ALL ON ALL TABLES IN SCHEMA olap, meta FROM PUBLIC;
  GRANT SELECT ON ALL TABLES IN SCHEMA olap, meta TO grp_global_reader;
  FOR p IN SELECT schemaname, tablename, policyname FROM pg_policies WHERE schemaname IN ('olap','meta') LOOP
    EXECUTE format('DROP POLICY %I ON %I.%I', p.policyname, p.schemaname, p.tablename);
  END LOOP;

  FOR t IN SELECT c.oid, n.nspname, c.relname, c.relispartition, a.area_code, a.row_rule, a.correctable, a.counterparty_reads, a.owner_reads_held
           FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace LEFT JOIN iam.area_table a ON a.table_name = c.relname
           WHERE n.nspname IN ('olap','meta') AND c.relkind IN ('r','p') LOOP
    EXECUTE format('ALTER TABLE %I.%I ENABLE ROW LEVEL SECURITY', t.nspname, t.relname);
    FOR s IN SELECT db_login FROM iam.server LOOP EXECUTE format('REVOKE ALL ON %I.%I FROM %I', t.nspname, t.relname, s.db_login); END LOOP;
    EXECUTE format('CREATE POLICY group_read ON %I.%I FOR SELECT TO grp_global_reader USING (true)', t.nspname, t.relname);
    CONTINUE WHEN t.relispartition;                                     -- a partition is reached only through its parent table
    IF t.area_code IS NULL THEN left_closed := t.nspname || '.' || t.relname || ': in no area'; RETURN NEXT; CONTINUE; END IF;
    v_has_owner := EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = t.oid AND attname = 'owner_party_key' AND NOT attisdropped);
    IF t.row_rule = 'party' AND NOT v_has_owner THEN left_closed := t.nspname || '.' || t.relname || ': no owner_party_key'; RETURN NEXT; CONTINUE; END IF;

    -- Goods on consignment: the owner (farming corporation) reads, the holder (Korea) reads and writes. No holder: the owner does both
    v_holder := EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = t.oid AND attname = 'holder_party_key' AND NOT attisdropped);
    v_row := CASE t.row_rule
      WHEN 'shared'   THEN format('(SELECT iam.allowed(%L, ''%%1$s''))', t.area_code)
      WHEN 'country'  THEN format('(SELECT iam.allowed_country(%L, ''%%1$s''))', t.area_code)
      WHEN 'company'  THEN format('legal_entity_key = ANY ((SELECT iam.companies(%L, ''%%1$s''))::bigint[])', t.area_code)
      WHEN 'customer' THEN format('((SELECT iam.allowed_country(%1$L, ''%%1$s'')) OR customer_key = ANY ((SELECT iam.customers(%1$L, ''%%1$s''))::bigint[]))', t.area_code)
      ELSE format('%s = ANY ((SELECT iam.parties(%L, ''%%1$s''))::bigint[])', CASE WHEN v_holder THEN 'coalesce(holder_party_key, owner_party_key)' ELSE 'owner_party_key' END, t.area_code) END;
    v_read := format(v_row, 'R');
    IF t.row_rule = 'party' AND v_holder AND t.owner_reads_held THEN v_read := v_read || format(' OR owner_party_key = ANY ((SELECT iam.parties(%L, ''R''))::bigint[])', t.area_code); END IF;
    IF t.row_rule = 'party' AND t.counterparty_reads AND EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = t.oid AND attname = 'counter_party_key' AND NOT attisdropped) THEN
      v_read := v_read || format(' OR counter_party_key = ANY ((SELECT iam.parties(%L, ''R''))::bigint[])', t.area_code);
    END IF;
    EXECUTE format('CREATE POLICY iam_read ON %I.%I FOR SELECT USING (%s)', t.nspname, t.relname, v_read);
    IF t.relname <> 'fact_ai_decision' THEN
      EXECUTE format('CREATE POLICY iam_add ON %I.%I FOR INSERT WITH CHECK (%s)', t.nspname, t.relname, format(v_row, 'A'));
    END IF;
    IF t.correctable THEN
      EXECUTE format('CREATE POLICY iam_correct ON %1$I.%2$I FOR UPDATE USING (%3$s) WITH CHECK (%3$s)', t.nspname, t.relname, format(v_row, 'C'));
    END IF;
    -- Table rights of each server: only what its people or its own jobs could ever need. Nobody gets DELETE.
    FOR s IN SELECT v.db_login, r.right_code, bool_or(true) FROM iam.server v JOIN iam.server_right r USING (server_code) WHERE r.area_code = t.area_code GROUP BY 1, 2 LOOP
      priv := CASE WHEN s.right_code = 'R' THEN 'SELECT'
                   WHEN s.right_code = 'A' AND t.relname <> 'fact_ai_decision' THEN 'INSERT'
                   WHEN s.right_code = 'P' AND t.relname = 'fact_ai_decision' THEN 'INSERT'
                   WHEN s.right_code = 'C' AND t.correctable THEN 'UPDATE'
                   WHEN s.right_code = 'V' AND t.relname = 'fact_ai_decision' THEN 'UPDATE (approval_status, approved_by_key, execution_ref)'
                   WHEN s.right_code = 'V' AND t.relname = 'fact_management_account' THEN 'UPDATE (close_status, closed_ts)' END;
      IF priv IS NOT NULL THEN
        EXECUTE format('GRANT USAGE ON SCHEMA %I TO %I', t.nspname, s.db_login);
        IF priv = 'SELECT' AND EXISTS (SELECT 1 FROM iam.hidden_column h JOIN iam.server v USING (server_code) WHERE v.db_login = s.db_login AND h.table_name = t.relname) THEN
          SELECT 'SELECT (' || string_agg(quote_ident(a.attname), ', ') || ')' INTO priv FROM pg_attribute a WHERE a.attrelid = t.oid AND a.attnum > 0 AND NOT a.attisdropped
            AND NOT EXISTS (SELECT 1 FROM iam.hidden_column h JOIN iam.server v USING (server_code) WHERE v.db_login = s.db_login AND h.table_name = t.relname AND h.column_name = a.attname);
        END IF;
        EXECUTE format('GRANT %s ON %I.%I TO %I', priv, t.nspname, t.relname, s.db_login);
      END IF;
    END LOOP;
    SELECT a.attname INTO v_key FROM pg_constraint k JOIN pg_attribute a ON a.attrelid = k.conrelid AND a.attnum = k.conkey[1] AND a.atttypid IN (20, 23)
      WHERE k.conrelid = t.oid AND k.contype = 'p';
    EXECUTE format('DROP TRIGGER IF EXISTS iam_audit ON %I.%I', t.nspname, t.relname);
    IF v_key IS NOT NULL AND t.relname <> 'audit_log' THEN
      EXECUTE format('CREATE TRIGGER iam_audit AFTER UPDATE ON %I.%I FOR EACH ROW EXECUTE FUNCTION iam.audit_change(%L)', t.nspname, t.relname, v_key);
    END IF;
  END LOOP;

  -- Extracts (080): each server calls only its own. They run with the caller's rights, so the row rules above decide what comes back
  IF to_regnamespace('serve') IS NOT NULL THEN
    REVOKE ALL ON SCHEMA serve FROM PUBLIC; REVOKE ALL ON ALL TABLES IN SCHEMA serve FROM PUBLIC; REVOKE ALL ON ALL FUNCTIONS IN SCHEMA serve FROM PUBLIC;
    FOR s IN SELECT db_login FROM iam.server LOOP
      EXECUTE format('REVOKE ALL ON ALL TABLES IN SCHEMA serve FROM %1$I; REVOKE ALL ON ALL FUNCTIONS IN SCHEMA serve FROM %1$I', s.db_login);
    END LOOP;
    FOR p IN SELECT c.relname FROM pg_class c WHERE c.relnamespace = 'serve'::regnamespace AND c.relkind IN ('v','m') AND NOT coalesce('security_invoker=true' = ANY (c.reloptions), FALSE) LOOP
      RAISE EXCEPTION 'serve.% does not run with the rights of the caller', p.relname;
    END LOOP;
    FOR s IN SELECT v.db_login, e.extract_name, (SELECT min(f.oid::regprocedure::text) FROM pg_proc f WHERE f.pronamespace = 'serve'::regnamespace AND f.proname = e.extract_name) AS fn
             FROM iam.extract e JOIN iam.server v USING (server_code) LOOP
      EXECUTE format('GRANT USAGE ON SCHEMA serve TO %I', s.db_login);
      IF s.fn IS NOT NULL THEN EXECUTE format('GRANT EXECUTE ON FUNCTION %s TO %I', s.fn, s.db_login);
      ELSIF to_regclass('serve.' || s.extract_name) IS NOT NULL THEN EXECUTE format('GRANT SELECT ON serve.%I TO %I', s.extract_name, s.db_login); END IF;
    END LOOP;
  END IF;

  -- A transfer between hubs moves stock of the logistics centers; the farming corporation at either end still sees it
  IF to_regclass('olap.fact_inter_hub_transfer') IS NOT NULL THEN
    CREATE POLICY iam_read_hub_end ON olap.fact_inter_hub_transfer FOR SELECT
      USING (from_location_key = ANY ((SELECT iam.hub_locations('stock','R'))::bigint[]) OR to_location_key = ANY ((SELECT iam.hub_locations('stock','R'))::bigint[]));
  END IF;

  -- AI decisions: propose only as Pending (or already rejected by a rule), approve only a pending one, in one's own name
  IF EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = 'olap.fact_ai_decision'::regclass AND attname = 'owner_party_key' AND NOT attisdropped) THEN
    CREATE POLICY iam_propose ON olap.fact_ai_decision FOR INSERT
      WITH CHECK (approval_status IN ('Pending','Rejected') AND approved_by_key IS NULL AND execution_ref IS NULL AND iam.may_decide(decision_type_key, owner_party_key, 'P'));
    CREATE POLICY iam_approve ON olap.fact_ai_decision FOR UPDATE
      USING (approval_status = 'Pending' AND iam.may_decide(decision_type_key, owner_party_key, 'V'))
      WITH CHECK (approval_status IN ('Approved','Rejected') AND approved_by_key = (SELECT iam.my_employee_key()) AND iam.may_decide(decision_type_key, owner_party_key, 'V'));
    -- The command server sees approved decisions only
    CREATE POLICY iam_command ON olap.fact_ai_decision AS RESTRICTIVE FOR SELECT TO srv_command USING (approval_status IN ('Approved','Auto-approved'));
  END IF;
  IF EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = to_regclass('olap.fact_management_account') AND attname = 'owner_party_key' AND NOT attisdropped) THEN
    DROP POLICY iam_add ON olap.fact_management_account;
    CREATE POLICY iam_add ON olap.fact_management_account FOR INSERT
      WITH CHECK (close_status = 'OPEN' AND owner_party_key = ANY ((SELECT iam.parties('finance','A'))::bigint[]));
    CREATE POLICY iam_approve ON olap.fact_management_account FOR UPDATE
      USING (close_status = 'OPEN' AND owner_party_key = ANY ((SELECT iam.parties('finance','V'))::bigint[]))
      WITH CHECK (close_status IN ('CLOSED','CORRECTED') AND owner_party_key = ANY ((SELECT iam.parties('finance','V'))::bigint[]));
  END IF;

  -- Functions: everybody may check, only the permission server may decide
  REVOKE ALL ON ALL FUNCTIONS IN SCHEMA iam FROM PUBLIC;
  FOR s IN SELECT db_login, server_code FROM iam.server LOOP
    IF s.server_code = 'permission' THEN
      EXECUTE format('GRANT EXECUTE ON FUNCTION iam.open_session(TEXT, TEXT, BOOLEAN, TEXT), iam.disable_principal(TEXT, TEXT) TO %I', s.db_login);
      EXECUTE format('GRANT SELECT ON ALL TABLES IN SCHEMA iam TO %I', s.db_login);
      EXECUTE format('REVOKE SELECT ON iam.session FROM %I', s.db_login);  -- not even the permission server reads token hashes back
      EXECUTE format('GRANT SELECT (session_id, principal_id, server_code, strong_sign_in, opened_at, expires_at, closed_at) ON iam.session TO %I', s.db_login);
      EXECUTE format('GRANT INSERT ON iam.principal, iam.assignment TO %I', s.db_login);
      EXECUTE format('GRANT UPDATE (valid_to, reason) ON iam.assignment TO %I', s.db_login);
    ELSE
      EXECUTE format('GRANT EXECUTE ON FUNCTION iam.begin_request(TEXT, TEXT, TEXT), iam.current_session(), iam.allowed(TEXT, TEXT), iam.allowed_country(TEXT, TEXT), iam.parties(TEXT, TEXT), iam.customers(TEXT, TEXT), iam.companies(TEXT, TEXT), iam.hub_locations(TEXT, TEXT), iam.may_decide(BIGINT, BIGINT, TEXT), iam.my_employee_key() TO %I', s.db_login);
    END IF;
  END LOOP;
END $fn$;
