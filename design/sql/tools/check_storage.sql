-- Checks after a load (docs/architecture/19). Stops at the first error. Run as the owner of the tables:
--   psql -v ON_ERROR_STOP=1 -f design/sql/tools/check_storage.sql
DO $$
DECLARE r RECORD; a NUMERIC; b NUMERIC; n INTEGER := 0;
BEGIN
 -- 1. Every foreign key holds for the rows already loaded
 FOR r IN SELECT conrelid::regclass t, conname FROM pg_constraint WHERE contype = 'f' AND NOT convalidated LOOP
  EXECUTE format('ALTER TABLE %s VALIDATE CONSTRAINT %I', r.t, r.conname); n := n + 1; END LOOP;
 RAISE NOTICE '% foreign keys validated', n;
 -- 2. Each extract adds up to its facts
 FOR r IN SELECT * FROM (VALUES
   ('requested kg', 'SELECT sum(requested_kg) FROM serve.production_request', 'SELECT sum(requested_kg) FROM olap.fact_production_request'),
   ('packed kg', 'SELECT sum(packed_kg) FROM serve.production_day', 'SELECT sum(output_weight_kg) FROM olap.fact_processing'),
   ('settlement', 'SELECT sum(amount_local) FROM serve.settlement_month', 'SELECT sum(CASE WHEN e.entity_type LIKE ''Agri%'' THEN amount_local ELSE -amount_local END) FROM olap.fact_intercompany_transaction t JOIN olap.dim_legal_entity e ON e.legal_entity_key = t.seller_entity_key'),
   ('stock in', 'SELECT sum(in_kg) FROM serve.warehouse_day', 'SELECT sum(quantity_kg) FROM olap.fact_inventory WHERE movement_type = ''RECEIPT'''),
   ('stock out', 'SELECT sum(out_kg) FROM serve.warehouse_day', 'SELECT sum(quantity_kg) FROM olap.fact_inventory WHERE movement_type = ''ISSUE'''),
   ('deliveries', 'SELECT count(*) FROM serve.delivery', 'SELECT count(*) FROM olap.fact_logistics'),
   ('boxes signed', 'SELECT sum(accepted_boxes) FROM serve.delivery', 'SELECT sum(boxes) FROM olap.fact_logistics'),
   ('sales', 'SELECT sum(sales_amount_local) FROM serve.sales_day', 'SELECT sum(sales_amount_local) FROM olap.fact_sales'),
   ('store sales', 'SELECT sum(net_amount_local) FROM serve.store_sales_day', 'SELECT sum(net_amount_local) FROM olap.fact_pos_sales'),
   ('ordered boxes delivered', 'SELECT sum(boxes) FROM serve.customer_order', 'SELECT sum(boxes) FROM olap.fact_logistics WHERE order_id IS NOT NULL'),
   ('cost', 'SELECT sum(amount_usd) FROM serve.cost_month', 'SELECT sum(amount_usd) FROM olap.fact_cost')) v(what, x, y)
 LOOP
  EXECUTE r.x INTO a; EXECUTE r.y INTO b;
  IF abs(coalesce(a, 0) - coalesce(b, 0)) > 0.01 THEN RAISE EXCEPTION '%: extract % but facts %', r.what, a, b; END IF;
  RAISE NOTICE '%: % in both', r.what, a;
 END LOOP;
 -- 3. Sales on consignment belong to the farming corporation that made the product LOT
 SELECT count(*) INTO n FROM olap.fact_sales s JOIN olap.dim_product_lot l USING (product_lot_key) WHERE s.sale_basis = 'CONSIGNMENT' AND s.owner_party_key <> l.producer_party_key;
 IF n > 0 THEN RAISE EXCEPTION '% consigned sales with another owner', n; END IF;
END $$;
