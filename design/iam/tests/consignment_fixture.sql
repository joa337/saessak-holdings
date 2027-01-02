-- Test fixture: goods on consignment, until document 19 fills holder_party_key itself. Used only while that column is not there.
-- Produce stays the farming corporation's (owner) while Saessak Holdings Korea keeps, delivers and sells it (holder).
DO $$ DECLARE t TEXT; farm TEXT := '(SELECT f.parent_party_key FROM olap.dim_party f JOIN olap.dim_site h USING (site_key) WHERE h.site_type = ''Production hub'' AND h.location_key = %s)';
BEGIN
  FOREACH t IN ARRAY ARRAY['fact_inventory','fact_logistics','fact_sales'] LOOP EXECUTE format('ALTER TABLE olap.%I ADD holder_party_key BIGINT', t); END LOOP;
  FOREACH t IN ARRAY ARRAY['inventory|warehouse_key', 'logistics|from_warehouse_key'] LOOP
    EXECUTE format('UPDATE olap.fact_%s x SET holder_party_key = owner_party_key, owner_party_key = %s FROM olap.dim_warehouse w JOIN olap.dim_site s USING (site_key) WHERE w.warehouse_key = x.%s AND s.site_type = ''Logistics center''',
                   split_part(t, '|', 1), format(farm, 's.location_key'), split_part(t, '|', 2));
  END LOOP;
  EXECUTE 'UPDATE olap.fact_sales x SET holder_party_key = k.party_key, owner_party_key = ' || format(farm, 'x.location_key') || ' FROM olap.dim_party k WHERE k.party_type = ''KOREA''';
  -- How much each hub should grow is Korea's decision. It shows demand, so the farming corporation reads the request, not the decision
  UPDATE olap.fact_ai_decision x SET counter_party_key = NULL, owner_party_key = k.party_key
    FROM olap.dim_party k, olap.dim_decision_type d WHERE k.party_type = 'KOREA' AND d.decision_type_key = x.decision_type_key AND d.decision_type_code = 'ALLOC';
END $$;
CREATE TABLE IF NOT EXISTS olap.fact_production_request (production_request_sk BIGINT PRIMARY KEY, date_key INTEGER, variety_key BIGINT, requested_kg NUMERIC, owner_party_key BIGINT, counter_party_key BIGINT);
CREATE TABLE IF NOT EXISTS olap.fact_production_supply (production_supply_sk BIGINT PRIMARY KEY, date_key INTEGER, variety_key BIGINT, planned_kg NUMERIC, produced_kg NUMERIC, quality_grade_key BIGINT, owner_party_key BIGINT, counter_party_key BIGINT);
INSERT INTO olap.fact_production_request SELECT row_number() OVER (), 20270101, 1, 100, k.party_key, a.party_key FROM olap.dim_party k, olap.dim_party a WHERE k.party_type = 'KOREA' AND a.party_type = 'APC';
INSERT INTO olap.fact_production_supply SELECT row_number() OVER (), 20270101, 1, 100, 98, NULL, a.party_key, k.party_key FROM olap.dim_party k, olap.dim_party a WHERE k.party_type = 'KOREA' AND a.party_type = 'APC';
