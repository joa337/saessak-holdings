-- Saessak national data platform: database roles, grants and row-level security.
-- Roles are NOLOGIN groups. People and services log in through IAM database authentication
-- (rds_iam) as login roles that are members of one group. See docs/architecture/08-access-control.md.

-- 1. Group roles --------------------------------------------------------------------------
DO $$
DECLARE r TEXT;
BEGIN
  FOREACH r IN ARRAY ARRAY[
    'grp_global_reader',      -- Saessak Holdings (UK): reads every table, every hub. Data sovereignty role.
    'grp_country_executive',  -- Country executives: read everything in this country
    'grp_finance',            -- Finance team: reads everything in this country, enters the finance facts
    'grp_production_director',-- Production and quality directors: read and correct production and quality facts
    'grp_hub_manager',        -- Hub manager: production and quality facts of their own hub(s) only
    'grp_sales_manager',      -- Sales business: orders, sales, logistics, inventory, demand, prices
    'grp_ingest_service',     -- Ingest API and loaders: insert only
    'grp_ai_service',         -- AI pipeline: read all, add predictions and proposals; can never approve
    'grp_approval_service',   -- Approval step of the platform: records a person's answer on a proposal; cannot create one
    'grp_auditor'             -- Internal or external auditor: read all plus audit log
  ] LOOP
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
      EXECUTE format('CREATE ROLE %I NOLOGIN', r);
    END IF;
  END LOOP;
END $$;

-- 2. Hub scope for row-level security ------------------------------------------------------
CREATE TABLE IF NOT EXISTS sec.user_hub_scope (
    login_role   NAME        NOT NULL,   -- database login role (one per person or service)
    hub_id       VARCHAR(8)  NOT NULL,   -- e.g. GJ-01
    granted_by   VARCHAR(40) NOT NULL,
    granted_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT pk_user_hub_scope PRIMARY KEY (login_role, hub_id)
);

-- Location keys (all SCD versions) the current user may see. Roles outside grp_hub_manager see all.
CREATE OR REPLACE FUNCTION sec.visible_location_keys()
RETURNS SETOF BIGINT
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, olap, sec AS $$
  SELECT l.location_key
  FROM olap.dim_location l
  WHERE NOT pg_has_role(session_user, 'grp_hub_manager', 'MEMBER')
     OR l.hub_id IN (SELECT s.hub_id FROM sec.user_hub_scope s WHERE s.login_role = session_user)
$$;

CREATE OR REPLACE FUNCTION sec.visible_module_keys()
RETURNS SETOF BIGINT
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, olap, sec AS $$
  SELECT m.module_key
  FROM olap.dim_module m
  JOIN olap.dim_facility f ON f.facility_key = m.facility_key
  WHERE f.location_key IN (SELECT sec.visible_location_keys())
$$;

-- 3. Grants --------------------------------------------------------------------------------
GRANT USAGE ON SCHEMA olap, meta TO grp_global_reader, grp_country_executive, grp_finance, grp_production_director,
  grp_hub_manager, grp_sales_manager, grp_ai_service, grp_approval_service, grp_auditor, grp_ingest_service;
GRANT USAGE ON SCHEMA ingest TO grp_ingest_service;
GRANT USAGE ON SCHEMA sec TO grp_hub_manager;

-- Read everything
GRANT SELECT ON ALL TABLES IN SCHEMA olap, meta TO grp_global_reader, grp_country_executive, grp_finance, grp_ai_service, grp_auditor;
ALTER DEFAULT PRIVILEGES IN SCHEMA olap, meta GRANT SELECT ON TABLES TO grp_global_reader, grp_country_executive, grp_finance, grp_ai_service, grp_auditor;

-- Finance team: enters labour cost, funding, fund use, assets and the monthly close (docs/architecture/18-finance-and-accounting.md).
-- A close is never changed: a correction is a new row with a higher close_version, so management accounts are insert-only.
GRANT INSERT, UPDATE ON olap.fact_labor_cost, olap.fact_funding, olap.fact_fund_use, olap.fact_asset_balance,
  olap.dim_labor_cost_group, olap.dim_funding_stage, olap.dim_asset, olap.dim_account TO grp_finance;
GRANT INSERT ON olap.fact_management_account TO grp_finance;

-- Ingest: insert only, never update or delete history
GRANT INSERT ON ALL TABLES IN SCHEMA olap, meta TO grp_ingest_service;
GRANT INSERT, SELECT, UPDATE ON ingest.batch TO grp_ingest_service;

-- AI service writes its own outputs only. A decision is insert-only for it, so AI cannot approve its own proposal
GRANT INSERT, UPDATE ON olap.fact_ai_prediction, olap.dim_ai_model, olap.dim_model_execution TO grp_ai_service;
REVOKE UPDATE ON olap.fact_ai_decision FROM grp_ai_service;
GRANT INSERT ON olap.fact_ai_decision TO grp_ai_service;

-- AI does not read investor funding, the use of funds or the monthly accounts
REVOKE SELECT ON olap.fact_funding, olap.fact_fund_use, olap.fact_management_account FROM grp_ai_service;

-- Approval step: reads proposals and sets the answer, who gave it and the plan reference; nothing else
GRANT SELECT ON olap.fact_ai_decision TO grp_approval_service;
GRANT UPDATE (approval_status, approved_by_key, execution_ref) ON olap.fact_ai_decision TO grp_approval_service;

-- Production and quality directors: all dimensions, production and quality facts, corrections allowed (audited)
GRANT SELECT ON ALL TABLES IN SCHEMA olap TO grp_production_director;
GRANT UPDATE ON olap.fact_production_plan, olap.fact_production_event, olap.fact_growth_observation,
  olap.fact_quality_inspection, olap.fact_harvest, olap.dim_production_recipe, olap.dim_environmental_setpoint,
  olap.dim_quality_standard TO grp_production_director;
REVOKE SELECT ON olap.fact_intercompany_transaction, olap.fact_cost, olap.fact_labor_cost, olap.fact_funding, olap.fact_fund_use,
  olap.fact_asset_balance, olap.fact_management_account FROM grp_production_director;

-- Sales manager: sales side only
GRANT SELECT ON ALL TABLES IN SCHEMA olap TO grp_sales_manager;
REVOKE SELECT ON olap.fact_environment, olap.fact_control_event, olap.fact_equipment_status,
  olap.fact_growth_observation, olap.fact_intercompany_transaction, olap.fact_cost, olap.fact_labor_cost, olap.fact_funding, olap.fact_fund_use,
  olap.fact_asset_balance, olap.fact_management_account FROM grp_sales_manager;

-- Hub manager: dimensions plus production-side facts, filtered by RLS below
GRANT SELECT ON ALL TABLES IN SCHEMA olap TO grp_hub_manager;
REVOKE SELECT ON olap.fact_order, olap.fact_reservation, olap.fact_sales, olap.fact_market_demand, olap.fact_logistics,
  olap.fact_inventory, olap.fact_intercompany_transaction, olap.fact_cost, olap.fact_labor_cost, olap.fact_funding, olap.fact_fund_use,
  olap.fact_asset_balance, olap.fact_management_account FROM grp_hub_manager;
GRANT SELECT ON sec.user_hub_scope TO grp_hub_manager;

-- Audit log is append-only for everyone except the auditor's read
REVOKE UPDATE, DELETE ON meta.audit_log FROM PUBLIC;

-- 4. Row-level security: hub managers see only their hubs ------------------------------------
-- Policies are permissive for every role except grp_hub_manager, so other groups are unaffected.
DO $$
DECLARE t TEXT; col TEXT; fn TEXT;
BEGIN
  FOR t, col, fn IN VALUES
    ('fact_production_plan',      'location_key', 'visible_location_keys'),
    ('fact_environment',          'location_key', 'visible_location_keys'),
    ('fact_resource_consumption', 'location_key', 'visible_location_keys'),
    ('fact_harvest',              'location_key', 'visible_location_keys'),
    ('fact_processing',           'location_key', 'visible_location_keys'),
    ('fact_ai_prediction',        'location_key', 'visible_location_keys'),
    ('fact_ai_decision',          'location_key', 'visible_location_keys'),
    ('fact_hub_capacity',         'location_key', 'visible_location_keys'),
    ('fact_production_event',     'module_key',   'visible_module_keys'),
    ('fact_growth_observation',   'module_key',   'visible_module_keys'),
    ('fact_control_event',        'module_key',   'visible_module_keys'),
    ('fact_equipment_status',     'module_key',   'visible_module_keys'),
    ('fact_quality_inspection',   'module_key',   'visible_module_keys')
  LOOP
    EXECUTE format('ALTER TABLE olap.%I ENABLE ROW LEVEL SECURITY', t);
    EXECUTE format('DROP POLICY IF EXISTS hub_scope ON olap.%I', t);
    EXECUTE format(
      'CREATE POLICY hub_scope ON olap.%I FOR SELECT USING (%I IN (SELECT sec.%I()))', t, col, fn);
    EXECUTE format('DROP POLICY IF EXISTS write_all ON olap.%I', t);
    EXECUTE format(
      'CREATE POLICY write_all ON olap.%I FOR ALL TO grp_ingest_service, grp_ai_service, grp_production_director USING (true) WITH CHECK (true)', t);
  END LOOP;
END $$;

-- AI decisions: proposing and approving are two roles (docs/architecture/15-mcp-and-control-boundary.md, rules 2 and 4)
DROP POLICY IF EXISTS write_all ON olap.fact_ai_decision;
CREATE POLICY write_all ON olap.fact_ai_decision FOR ALL TO grp_ingest_service, grp_production_director USING (true) WITH CHECK (true);
DROP POLICY IF EXISTS ai_read ON olap.fact_ai_decision;
CREATE POLICY ai_read ON olap.fact_ai_decision FOR SELECT TO grp_ai_service USING (true);
DROP POLICY IF EXISTS ai_propose ON olap.fact_ai_decision;
CREATE POLICY ai_propose ON olap.fact_ai_decision FOR INSERT TO grp_ai_service
  WITH CHECK (approval_status IN ('Pending', 'Rejected') AND approved_by_key IS NULL AND execution_ref IS NULL);
DROP POLICY IF EXISTS approve ON olap.fact_ai_decision;
CREATE POLICY approve ON olap.fact_ai_decision FOR ALL TO grp_approval_service USING (true) WITH CHECK (true);

-- Inter-hub transfers: a hub manager sees a transfer if either end is their hub
ALTER TABLE olap.fact_inter_hub_transfer ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS hub_scope ON olap.fact_inter_hub_transfer;
CREATE POLICY hub_scope ON olap.fact_inter_hub_transfer FOR SELECT
  USING (from_location_key IN (SELECT sec.visible_location_keys())
      OR to_location_key   IN (SELECT sec.visible_location_keys()));
DROP POLICY IF EXISTS write_all ON olap.fact_inter_hub_transfer;
CREATE POLICY write_all ON olap.fact_inter_hub_transfer FOR ALL TO grp_ingest_service, grp_ai_service
  USING (true) WITH CHECK (true);

-- 5. Example login roles (IAM database authentication) -------------------------------------
-- CREATE ROLE "uk_board_reader" LOGIN IN ROLE grp_global_reader;     GRANT rds_iam TO "uk_board_reader";
-- CREATE ROLE "kr_hub_gj01_manager" LOGIN IN ROLE grp_hub_manager;   GRANT rds_iam TO "kr_hub_gj01_manager";
-- INSERT INTO sec.user_hub_scope (login_role, hub_id, granted_by) VALUES ('kr_hub_gj01_manager', 'GJ-01', 'kr_country_admin');
