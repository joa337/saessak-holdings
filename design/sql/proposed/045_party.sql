-- PROPOSED, not part of the run order yet (docs/architecture/19-storage-index-extraction.md, step 2).
-- One register of parties, and one owner and one counterparty on every fact row.
-- Two companies operate in Korea. Saessak Holdings Korea: holding company, logistics, sales, food processing and dining.
-- The farming corporation of each hub (type APC): crops, by-products, fertilizer, farm energy, poultry.
-- The businesses of Korea are a division on its sites, not parties of their own.
-- Run after 010 to 040 and after loading. Facts of open pull requests (FACT-041 to 047) are filled when present.
-- A final version comes from the field dictionary; loaders then set the owner on insert.
CREATE TABLE olap.dim_party (
  party_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  party_id VARCHAR(40) NOT NULL UNIQUE, party_type VARCHAR(12) NOT NULL,
  parent_party_key BIGINT REFERENCES olap.dim_party, division VARCHAR(12) CHECK (division IN ('LOGISTICS','SALES','FOOD')),
  legal_entity_key BIGINT UNIQUE, site_key BIGINT UNIQUE, customer_key BIGINT UNIQUE, supplier_key BIGINT UNIQUE);
INSERT INTO olap.dim_party(party_id,party_type,legal_entity_key) SELECT entity_id,CASE entity_type WHEN 'Holding company' THEN 'HOLDINGS' WHEN 'Agricultural production corporation' THEN 'APC' ELSE 'KOREA' END,legal_entity_key FROM olap.dim_legal_entity ORDER BY 3;
UPDATE olap.dim_party p SET parent_party_key=q.party_key FROM olap.dim_legal_entity e JOIN olap.dim_party q ON q.party_id=e.parent_entity_id WHERE p.legal_entity_key=e.legal_entity_key;
-- a store, its site and its "own store" customer row become one party
INSERT INTO olap.dim_party(party_id,party_type,parent_party_key,division,site_key,customer_key)
SELECT coalesce(st.store_id,s.site_id), CASE WHEN st.store_id IS NULL THEN 'SITE' ELSE 'STORE' END, e.party_key,
  CASE s.site_type WHEN 'Logistics center' THEN 'LOGISTICS' WHEN 'Store' THEN 'SALES' WHEN 'Central kitchen' THEN 'FOOD' WHEN 'Bakery' THEN 'FOOD' END, s.site_key, c.customer_key
FROM olap.dim_site s JOIN olap.dim_party e ON e.legal_entity_key=s.legal_entity_key
LEFT JOIN olap.dim_store st ON st.site_key=s.site_key
LEFT JOIN olap.dim_location l ON l.location_key=s.location_key
LEFT JOIN olap.dim_customer c ON c.customer_name = CASE WHEN st.store_id IS NOT NULL THEN 'Own store '||substr(st.store_id,5)
  WHEN s.site_type='Bakery' THEN 'Bakery '||split_part(l.hub_id,'-',1) WHEN s.site_type='Central kitchen' THEN 'Internal kitchen '||split_part(l.hub_id,'-',1) END
ORDER BY s.site_key;
INSERT INTO olap.dim_party(party_id,party_type,customer_key) SELECT customer_id,'CUSTOMER',customer_key FROM olap.dim_customer c WHERE NOT EXISTS(SELECT 1 FROM olap.dim_party p WHERE p.customer_key=c.customer_key);
INSERT INTO olap.dim_party(party_id,party_type,supplier_key) SELECT supplier_id,'SUPPLIER',supplier_key FROM olap.dim_supplier;
-- same_company: false where the path crosses into a company owned by the first one. Korea is both a holding and an operating
-- company, so its own business reads with same_company, and only its holding role reads the farming corporations below it.
CREATE TABLE olap.party_tree AS WITH RECURSIVE t AS (SELECT party_key a,party_key d,true sc FROM olap.dim_party
   UNION ALL SELECT t.a,p.party_key,t.sc AND p.legal_entity_key IS NULL FROM t JOIN olap.dim_party p ON p.parent_party_key=t.d)
  SELECT a ancestor_key,d descendant_key,sc same_company FROM t;
CREATE UNIQUE INDEX ON olap.party_tree(ancestor_key,descendant_key);

DO $$
DECLARE r RECORD; hub TEXT; lc TEXT; ck TEXT; fp TEXT; own TEXT; cp TEXT;
BEGIN
 hub := '(SELECT p.party_key FROM olap.dim_party p JOIN olap.dim_site s USING(site_key) WHERE s.site_type=''Production hub'' AND s.location_key=%s)';
 lc := replace(hub,'Production hub','Logistics center'); ck := replace(hub,'Production hub','Central kitchen'); fp := replace(hub,'Production hub','Fertilizer plant');
 FOR r IN SELECT * FROM (VALUES
  ('fact_production_plan','L',NULL),('fact_environment','L',NULL),('fact_resource_consumption','L','S'),('fact_harvest','L',NULL),('fact_processing','L',NULL),
  ('fact_ai_prediction','PR',NULL),('fact_ai_decision','DE',NULL),('fact_hub_capacity','L',NULL),('fact_bundle_transfer','L',NULL),('fact_material_receipt','L','S'),
  ('fact_material_stock','L',NULL),('fact_sanitation_event','L',NULL),('fact_hygiene_test','L',NULL),('fact_zone_movement','L',NULL),('fact_flock_daily','L',NULL),
  ('fact_production_event','M',NULL),('fact_growth_observation','M',NULL),('fact_control_event','M',NULL),('fact_equipment_status','M',NULL),('fact_quality_inspection','M',NULL),
  ('fact_inventory','W',NULL),('fact_lc_task','W','CT'),('fact_delivery_wave_run','W',NULL),('fact_logistics','WF','CT'),
  ('fact_purchase_receipt','SI','S'),('fact_ingredient_stock','SI',NULL),('fact_kitchen_batch','SI',NULL),('fact_batch_component_use','SI',NULL),('fact_egg_lot','SI',NULL),('fact_fertilizer_batch','SI',NULL),
  ('fact_residue_transfer','SF','ST'),('fact_pos_sales','STO',NULL),('fact_store_stock','STO',NULL),
  ('fact_order','KR','C'),('fact_sales','E','C'),('fact_market_demand','KR','C'),('fact_cost','E',NULL),
  ('fact_intercompany_transaction','IC','IC'),('fact_inter_hub_transfer','TR','TR'),('fact_cross_axis_material_transfer','CA','CA'),
  ('fact_reservation','STO',NULL),('fact_seed_purchase_order','L','S'),('fact_labor_cost','E','CH'),('fact_funding','RE','PA'),('fact_fund_use','E','S'),('fact_asset_balance','E',NULL),('fact_management_account','E',NULL)) v(t,o,c)
 LOOP
  CONTINUE WHEN to_regclass('olap.'||r.t) IS NULL;
  own := CASE r.o WHEN 'L' THEN format(hub,'f.location_key') WHEN 'M' THEN format(hub,'(SELECT fa.location_key FROM olap.dim_module m JOIN olap.dim_facility fa USING(facility_key) WHERE m.module_key=f.module_key)')
   WHEN 'W' THEN '(SELECT p.party_key FROM olap.dim_party p JOIN olap.dim_warehouse w USING(site_key) WHERE w.warehouse_key=f.warehouse_key)'
   WHEN 'WF' THEN '(SELECT p.party_key FROM olap.dim_party p JOIN olap.dim_warehouse w USING(site_key) WHERE w.warehouse_key=f.from_warehouse_key)'
   WHEN 'SI' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.site_key=f.site_key)' WHEN 'SF' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.site_key=f.from_site_key)'
   WHEN 'STO' THEN '(SELECT p.party_key FROM olap.dim_party p JOIN olap.dim_store s USING(site_key) WHERE s.store_key=f.store_key)'
   WHEN 'KR' THEN '(SELECT party_key FROM olap.dim_party WHERE party_type=''KOREA'')' WHEN 'E' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.legal_entity_key=f.legal_entity_key)'
   WHEN 'IC' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.legal_entity_key=f.seller_entity_key)' WHEN 'TR' THEN format(lc,'f.from_location_key') WHEN 'CA' THEN format(hub,'f.origin_location_key')
   WHEN 'RE' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.legal_entity_key=f.receiving_entity_key)'
   -- ALLOC reads demand and stock, so it is Korea's and ends as a production request (048); the farming corporation plans from the request.
   -- any other decision belongs to the party that carries it out, a prediction to the party that plans with it
   WHEN 'DE' THEN format('CASE (SELECT decision_type_code FROM olap.dim_decision_type d WHERE d.decision_type_key=f.decision_type_key) WHEN ''KITCH_PLAN'' THEN %1$s WHEN ''PO_REORDER'' THEN %1$s WHEN ''SHIP'' THEN %2$s WHEN ''TRANSFER'' THEN %2$s WHEN ''STORE_REPL'' THEN %2$s WHEN ''LC_WAVE'' THEN %2$s WHEN ''LC_AMR_TASK'' THEN %2$s WHEN ''ROUTE'' THEN %2$s WHEN ''FERT_BATCH'' THEN %4$s WHEN ''ALLOC'' THEN %5$s ELSE %3$s END',format(ck,'f.location_key'),format(lc,'f.location_key'),format(hub,'f.location_key'),format(fp,'f.location_key'),'(SELECT party_key FROM olap.dim_party WHERE party_type=''KOREA'')')
   WHEN 'PR' THEN format('CASE (SELECT prediction_type_code FROM olap.dim_prediction_type d WHERE d.prediction_type_key=f.prediction_type_key) WHEN ''DEMAND'' THEN %1$s WHEN ''POS_DEMAND'' THEN %1$s WHEN ''INGR_USE'' THEN %2$s WHEN ''LC_WORKLOAD'' THEN %3$s WHEN ''ON_TIME'' THEN %3$s WHEN ''FERT_OUT'' THEN %5$s ELSE %4$s END','(SELECT party_key FROM olap.dim_party WHERE party_type=''KOREA'')',format(ck,'f.location_key'),format(lc,'f.location_key'),format(hub,'f.location_key'),format(fp,'f.location_key')) END;
  cp := CASE r.c WHEN 'S' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.supplier_key=f.supplier_key)' WHEN 'C' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.customer_key=f.customer_key)'
   WHEN 'CT' THEN 'coalesce((SELECT p.party_key FROM olap.dim_party p WHERE p.customer_key=f.customer_key),(SELECT p.party_key FROM olap.dim_party p WHERE p.site_key=f.to_site_key))'
   WHEN 'ST' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.site_key=f.to_site_key)'
   WHEN 'IC' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.legal_entity_key=f.buyer_entity_key)' WHEN 'TR' THEN format(lc,'f.to_location_key') WHEN 'CH' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.legal_entity_key=f.charged_entity_key)' WHEN 'PA' THEN '(SELECT p.party_key FROM olap.dim_party p WHERE p.legal_entity_key=f.paying_entity_key)' WHEN 'CA' THEN format(hub,'f.receiving_location_key') ELSE 'NULL::bigint' END;
  EXECUTE format('ALTER TABLE olap.%I ADD owner_party_key BIGINT, ADD counter_party_key BIGINT',r.t);
  EXECUTE format('UPDATE olap.%I f SET owner_party_key=%s, counter_party_key=%s',r.t,own,cp);
 END LOOP;
END $$;

-- Sale on consignment: after the handover the goods still belong to the farming corporation that grew them, and Korea holds,
-- delivers and sells them. owner = the farming corporation itself (not its hub site), holder = who has the goods or acts for the owner.
-- Deliveries to our own stores, kitchens and bakeries are bought by Korea when they leave the logistics center (proposed with document 18),
-- so those rows, and store stock, are Korea's own.
-- The product LOT names the farm. Rows without one take the farm of the warehouse's own hub, which is wrong for boxes moved between hubs.
CREATE TEMP TABLE c_farm AS SELECT s.location_key,e.party_key farm,l.party_key lc FROM olap.dim_site s JOIN olap.dim_party e ON e.legal_entity_key=s.legal_entity_key
  JOIN olap.dim_site ls ON ls.location_key=s.location_key AND ls.site_type='Logistics center' JOIN olap.dim_party l ON l.site_key=ls.site_key WHERE s.site_type='Production hub';
CREATE TEMP TABLE c_lot AS SELECT d.production_lot_key lot_key,c.farm FROM olap.dim_production_lot d JOIN olap.dim_module m USING(module_key) JOIN olap.dim_facility USING(facility_key) JOIN c_farm c USING(location_key);
CREATE TEMP TABLE c_plot AS SELECT DISTINCT output_product_lot_id product_lot_id,c.farm FROM olap.fact_processing JOIN c_farm c USING(location_key) WHERE output_product_lot_id IS NOT NULL;
CREATE TEMP TABLE c_prod AS SELECT product_key FROM olap.dim_product WHERE product_type IN ('Raw produce','Egg','Fertilizer');
DO $$ DECLARE t TEXT; BEGIN FOREACH t IN ARRAY ARRAY['fact_inventory','fact_logistics','fact_sales','fact_inter_hub_transfer','fact_residue_transfer'] LOOP
  EXECUTE format('ALTER TABLE olap.%I ADD holder_party_key BIGINT',t); END LOOP; END $$;
UPDATE olap.fact_inventory f SET holder_party_key=f.owner_party_key, owner_party_key=coalesce((SELECT farm FROM c_plot WHERE product_lot_id=f.product_lot_id),c.farm)
  FROM olap.dim_warehouse w JOIN olap.dim_site s USING(site_key) JOIN c_farm c USING(location_key) WHERE w.warehouse_key=f.warehouse_key AND s.site_type='Logistics center' AND f.product_key IN (SELECT product_key FROM c_prod);
UPDATE olap.fact_logistics f SET holder_party_key=c.lc, owner_party_key=coalesce((SELECT farm FROM c_lot WHERE lot_key=f.lot_key),c.farm)
  FROM olap.dim_warehouse w JOIN olap.dim_site s USING(site_key) JOIN c_farm c USING(location_key) WHERE w.warehouse_key=f.from_warehouse_key AND f.product_key IN (SELECT product_key FROM c_prod)
  AND NOT EXISTS (SELECT 1 FROM olap.dim_party o WHERE o.party_key=f.counter_party_key AND o.party_type IN ('STORE','SITE'));
UPDATE olap.fact_inter_hub_transfer f SET holder_party_key=f.owner_party_key, owner_party_key=coalesce((SELECT farm FROM c_lot WHERE lot_key=f.lot_key),c.farm) FROM c_farm c WHERE c.location_key=f.from_location_key;
UPDATE olap.fact_residue_transfer f SET holder_party_key=f.owner_party_key, owner_party_key=c.farm FROM olap.dim_site s JOIN c_farm c USING(location_key) WHERE s.site_key=f.to_site_key AND f.residue_type='LEFTOVER_SPROUT';
-- A sales line has no LOT yet. The simulator writes one sales line per shipment line, so the two are paired here by order line and boxes.
WITH s AS (SELECT sales_sk,order_id,order_line_no,row_number() OVER (PARTITION BY order_id,order_line_no ORDER BY quantity,sales_sk) n FROM olap.fact_sales WHERE order_id IS NOT NULL),
     l AS (SELECT owner_party_key,order_id,order_line_no,row_number() OVER (PARTITION BY order_id,order_line_no ORDER BY boxes,logistics_sk) n FROM olap.fact_logistics WHERE lot_key IS NOT NULL)
 UPDATE olap.fact_sales f SET owner_party_key=l.owner_party_key FROM s JOIN l USING(order_id,order_line_no,n) WHERE s.sales_sk=f.sales_sk AND l.owner_party_key IN (SELECT farm FROM c_farm);
UPDATE olap.fact_sales f SET holder_party_key=(SELECT party_key FROM olap.dim_party WHERE party_type='KOREA') WHERE product_key IN (SELECT product_key FROM c_prod)
  AND NOT EXISTS (SELECT 1 FROM olap.dim_party o WHERE o.party_key=f.counter_party_key AND o.party_type IN ('STORE','SITE'));

-- With the finance change (document 18) the record itself says what is consigned: use that in place of the pairing above.
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid='olap.fact_sales'::regclass AND attname='consignor_entity_key') THEN
  UPDATE olap.fact_sales f SET owner_party_key=p.party_key FROM olap.dim_party p WHERE f.sale_basis='CONSIGNMENT' AND p.legal_entity_key=f.consignor_entity_key;
  -- the company on a stock row is the owner of the stock, so boxes moved between hubs keep their farm without a LOT
  UPDATE olap.fact_inventory f SET owner_party_key=p.party_key FROM olap.dim_party p WHERE f.holder_party_key IS NOT NULL AND p.legal_entity_key=f.legal_entity_key AND p.party_type='APC';
  UPDATE olap.fact_inventory f SET owner_party_key=f.holder_party_key, holder_party_key=NULL FROM olap.dim_party p WHERE f.holder_party_key IS NOT NULL AND p.legal_entity_key=f.legal_entity_key AND p.party_type='KOREA';
  -- packed eggs sold in our stores are consigned too: the store holds them
  ALTER TABLE olap.fact_pos_sales ADD holder_party_key BIGINT;
  UPDATE olap.fact_pos_sales f SET holder_party_key=f.owner_party_key, owner_party_key=c.farm FROM olap.dim_store st JOIN olap.dim_site s USING(site_key) JOIN c_farm c USING(location_key) WHERE f.sale_basis='CONSIGNMENT' AND st.store_key=f.store_key;
  -- the settlement is issued by Korea
  UPDATE olap.fact_intercompany_transaction f SET owner_party_key=k.party_key, counter_party_key=CASE WHEN f.owner_party_key=k.party_key THEN f.counter_party_key ELSE f.owner_party_key END FROM olap.dim_party k WHERE k.party_type='KOREA';
 END IF; END $$;

-- Stop if any record has no owner: nobody would see it.
DO $$ DECLARE t TEXT; n BIGINT; BEGIN
 FOR t IN SELECT c.relname FROM pg_class c JOIN pg_attribute a ON a.attrelid=c.oid AND a.attname='owner_party_key' WHERE c.relnamespace='olap'::regnamespace AND c.relkind IN('r','p') AND NOT c.relispartition AND c.relname LIKE 'fact%' LOOP
  EXECUTE format('SELECT count(*) FROM olap.%I WHERE owner_party_key IS NULL',t) INTO n;
  IF n>0 THEN RAISE EXCEPTION '% has % rows without an owner',t,n; END IF;
 END LOOP; END $$;

-- Stop if the record names a company that is neither its owner's nor its holder's.
DO $$ DECLARE t TEXT; n BIGINT; h TEXT; BEGIN
 FOR t IN SELECT c.relname FROM pg_class c JOIN pg_attribute a ON a.attrelid=c.oid AND a.attname='owner_party_key' JOIN pg_attribute e ON e.attrelid=c.oid AND e.attname='legal_entity_key' WHERE c.relnamespace='olap'::regnamespace AND c.relkind IN('r','p') AND NOT c.relispartition AND c.relname LIKE 'fact%' LOOP
  h := CASE WHEN EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=('olap.'||t)::regclass AND attname='holder_party_key') THEN ',f.holder_party_key' ELSE '' END;
  EXECUTE format('SELECT count(*) FROM olap.%I f WHERE NOT EXISTS (SELECT 1 FROM olap.dim_party p LEFT JOIN olap.dim_party q ON q.party_key=p.parent_party_key WHERE p.party_key IN (f.owner_party_key%s) AND coalesce(p.legal_entity_key,q.legal_entity_key)=f.legal_entity_key)',t,h) INTO n;
  IF n>0 THEN RAISE EXCEPTION '% has % rows whose company is neither owner nor holder',t,n; END IF;
 END LOOP; END $$;
