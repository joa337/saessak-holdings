-- PROPOSED (docs/architecture/19-storage-index-extraction.md, steps 3 to 5). Run after 045 and 046.
-- One box, from shaft to accounting, in one call. Runs with the caller's row rules (security invoker).
CREATE INDEX IF NOT EXISTS ix_box_content_box ON olap.fact_box_content(box_id);
CREATE INDEX IF NOT EXISTS ix_box_content_shaft ON olap.fact_box_content(position_key,date_key);
CREATE INDEX IF NOT EXISTS ix_box_move_box ON olap.fact_box_move(box_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_harvest_unit ON olap.fact_harvest(harvest_unit_id);
CREATE INDEX IF NOT EXISTS ix_sales_order ON olap.fact_sales(order_id,order_line_no);
CREATE INDEX IF NOT EXISTS ix_logistics_order ON olap.fact_logistics(order_id,order_line_no);
-- Handover to Korea: give each intercompany line of the simulator (written as a sale) its product LOT (same day, seller, product and boxes)
ALTER TABLE olap.fact_intercompany_transaction ADD IF NOT EXISTS product_lot_key BIGINT;
UPDATE olap.fact_intercompany_transaction t SET product_lot_key=pl.product_lot_key FROM olap.dim_product_lot pl JOIN olap.dim_party s ON s.party_key=pl.owner_party_key, olap.dim_party e
 WHERE e.party_key=s.parent_party_key AND t.owner_party_key=e.party_key AND t.date_key=pl.pack_date_key AND t.product_key=pl.product_key AND t.quantity_boxes=pl.boxes_packed;
CREATE OR REPLACE FUNCTION olap.trace_box(b text) RETURNS TABLE(step int,what text,at timestamptz,party text,detail text) LANGUAGE sql STABLE AS $$
 SELECT 1,'Shaft',h.harvest_start_ts,pa.party_id,format('%s, shaft column %s row %s, LOT %s, sown %s, seed lot %s, %s kg in this box',pp.module_key,pp.column_no,pp.row_no,l.lot_id,l.sowing_date,s.seed_lot_id,round(c.weight_kg,2))
  FROM olap.fact_box_content c JOIN olap.dim_physical_position pp ON pp.physical_position_key=c.position_key JOIN olap.dim_production_lot l ON l.production_lot_key=c.lot_key JOIN olap.dim_seed_lot s USING(seed_lot_key) JOIN olap.fact_harvest h ON h.harvest_unit_id=c.harvest_unit_id JOIN olap.dim_party pa ON pa.party_key=c.owner_party_key WHERE c.box_id=b
 UNION ALL SELECT 2,'Handover',NULL,e.party_id||' > '||k.party_id,format('%s line %s: %s boxes, still owned by the farming corporation',t.invoice_id,t.line_no,t.quantity_boxes)
  FROM (SELECT DISTINCT product_lot_key FROM olap.fact_box_content WHERE box_id=b) x JOIN olap.fact_intercompany_transaction t USING(product_lot_key) JOIN olap.dim_party e ON e.party_key=t.owner_party_key JOIN olap.dim_party k ON k.party_key=t.counter_party_key
 UNION ALL SELECT CASE movement_type WHEN 'RECEIPT' THEN 3 ELSE 4 END,'Warehouse '||lower(movement_type),m.event_ts,o.party_id||coalesce(', held by '||h.party_id,'')||coalesce(' > '||c.party_id,''),coalesce(m.shipment_id,w.warehouse_id)
  FROM olap.fact_box_move m JOIN olap.dim_party o ON o.party_key=m.owner_party_key LEFT JOIN olap.dim_party h ON h.party_key=m.holder_party_key LEFT JOIN olap.dim_party c ON c.party_key=m.counter_party_key AND movement_type='ISSUE' JOIN olap.dim_warehouse w USING(warehouse_key) WHERE m.box_id=b
 UNION ALL SELECT 5,'Delivery',g.arrival_ts,c.party_id,format('order %s line %s, cargo max %s C',g.order_id,g.order_line_no,g.cargo_temp_max_c)
  FROM olap.fact_box_move m JOIN olap.fact_logistics g ON g.order_id=m.order_id AND g.order_line_no=m.order_line_no AND g.shipment_id=m.shipment_id JOIN olap.dim_party c ON c.party_key=g.counter_party_key WHERE m.box_id=b AND m.movement_type='ISSUE'
 UNION ALL SELECT 6,'Sale',s.event_ts,c.party_id,format('%s line %s: %s boxes, $%s per box',s.sales_doc_id,s.line_no,s.quantity,round(s.sales_amount_usd/nullif(s.quantity,0),2))
  FROM olap.fact_box_move m JOIN olap.fact_sales s ON s.order_id=m.order_id AND s.order_line_no=m.order_line_no JOIN olap.dim_party c ON c.party_key=s.counter_party_key WHERE m.box_id=b AND m.movement_type='ISSUE'
 ORDER BY 1,3 $$;

-- Party access path: every fact that is filtered by owner and day. Replaces the single-column date index there.
DO $$ DECLARE t TEXT; BEGIN
 FOR t IN SELECT c.relname FROM pg_class c JOIN pg_attribute a ON a.attrelid=c.oid AND a.attname='owner_party_key' JOIN pg_attribute d ON d.attrelid=c.oid AND d.attname='date_key' WHERE c.relnamespace='olap'::regnamespace AND c.relkind IN('r','p') AND NOT c.relispartition AND c.relname LIKE 'fact%' LOOP
  EXECUTE format('CREATE INDEX ON olap.%I (owner_party_key,date_key)',t);
  IF EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=('olap.'||t)::regclass AND attname='counter_party_key') THEN
   EXECUTE format('CREATE INDEX ON olap.%I (counter_party_key,date_key) WHERE counter_party_key IS NOT NULL',t); END IF;
  IF EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=('olap.'||t)::regclass AND attname='holder_party_key') THEN
   EXECUTE format('CREATE INDEX ON olap.%I (holder_party_key,date_key) WHERE holder_party_key IS NOT NULL',t); END IF;
 END LOOP; END $$;
