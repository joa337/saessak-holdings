-- Test fixture: the records that pass between Saessak Holdings Korea and the farming corporations, one row per hub.
-- Stand-ins for the tables document 19 describes. Each is used only while the real one is not there. No customer, order or price.
DO $$ BEGIN
  IF to_regclass('olap.fact_production_request') IS NULL THEN
    CREATE TABLE olap.fact_production_request (production_request_sk BIGINT PRIMARY KEY, date_key INTEGER, variety_key BIGINT, requested_kg NUMERIC, owner_party_key BIGINT, counter_party_key BIGINT);
    INSERT INTO olap.fact_production_request SELECT row_number() OVER (), 20270101, 1, 100, k.party_key, a.party_key FROM olap.dim_party k, olap.dim_party a WHERE k.party_type = 'KOREA' AND a.party_type = 'APC';
  END IF;
  IF to_regclass('olap.fact_production_supply') IS NULL THEN
    CREATE TABLE olap.fact_production_supply (production_supply_sk BIGINT PRIMARY KEY, date_key INTEGER, variety_key BIGINT, planned_kg NUMERIC, produced_kg NUMERIC, quality_grade_key BIGINT, owner_party_key BIGINT, counter_party_key BIGINT);
    INSERT INTO olap.fact_production_supply SELECT row_number() OVER (), 20270101, 1, 100, 98, NULL, a.party_key, k.party_key FROM olap.dim_party k, olap.dim_party a WHERE k.party_type = 'KOREA' AND a.party_type = 'APC';
  END IF;
  IF to_regclass('olap.fact_quality_claim') IS NULL THEN
    CREATE TABLE olap.fact_quality_claim (quality_claim_sk BIGINT PRIMARY KEY, date_key INTEGER, product_lot_id VARCHAR(40), reason_code VARCHAR(20), refused_boxes INTEGER, returned_boxes INTEGER, owner_party_key BIGINT, counter_party_key BIGINT);
    INSERT INTO olap.fact_quality_claim SELECT row_number() OVER (), 20270101, 'TEST', 'TEMPERATURE', 1, 1, k.party_key, a.party_key FROM olap.dim_party k, olap.dim_party a WHERE k.party_type = 'KOREA' AND a.party_type = 'APC';
  ELSIF NOT EXISTS (SELECT 1 FROM olap.fact_quality_claim) THEN        -- the simulator records no claims yet
    INSERT INTO olap.fact_quality_claim (quality_claim_sk, date_key, claim_id, owner_party_key, counter_party_key)
      SELECT row_number() OVER (), 20270101, 'TEST-' || a.party_id, k.party_key, a.party_key FROM olap.dim_party k, olap.dim_party a WHERE k.party_type = 'KOREA' AND a.party_type = 'APC';
  END IF;
END $$;
