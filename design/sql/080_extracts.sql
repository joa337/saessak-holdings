-- Extracts by party (docs/architecture/19, section 5). Hand-written. Run after 010 to 050.
-- A server calls these, never the raw tables. Each view runs with the rights of the caller (security_invoker), so the row rules of the
-- permission server decide what comes back. Each names its owner, and as_of, the load time of its newest record.
CREATE SCHEMA IF NOT EXISTS serve;

-- ---------- Farming corporation ----------
-- What is asked for and what the plan gives
CREATE OR REPLACE VIEW serve.production_request WITH (security_invoker = true) AS
 SELECT r.owner_party_key, r.counter_party_key, r.date_key, r.request_id, r.request_version, r.location_key, r.variety_key, r.needed_date, r.requested_kg, r.accepted_kg, r.request_status,
        p.planned_crates, p.planned_output_kg, greatest(r.loaded_at, p.loaded_at) AS as_of
 FROM olap.fact_production_request r
 LEFT JOIN (SELECT request_id, sum(planned_crates) planned_crates, sum(planned_output_kg) planned_output_kg, max(loaded_at) loaded_at FROM olap.fact_production_plan GROUP BY 1) p USING (request_id);

-- What was grown, handed over and accepted, and what came back as a quality claim. No customer.
CREATE OR REPLACE VIEW serve.production_day WITH (security_invoker = true) AS
 SELECT s.owner_party_key, s.counter_party_key, s.date_key, s.location_key, s.product_key, sum(s.planned_kg) planned_kg, sum(s.harvested_kg) harvested_kg, sum(s.packed_kg) packed_kg, sum(s.rejected_kg) rejected_kg,
        sum(s.boxes_handed_over) boxes_handed_over, sum(s.boxes_accepted) boxes_accepted, coalesce(sum(q.boxes), 0) boxes_claimed, max(s.loaded_at) as_of
 FROM olap.fact_production_supply s LEFT JOIN (SELECT product_lot_key, sum(quantity_boxes) boxes FROM olap.fact_quality_claim GROUP BY 1) q USING (product_lot_key)
 GROUP BY 1, 2, 3, 4, 5;

-- One line per month, company and kind of line. The amount is seen from the farming corporation: plus what it gets, minus what it pays.
CREATE OR REPLACE VIEW serve.settlement_month WITH (security_invoker = true) AS
 SELECT t.owner_party_key, t.counter_party_key, t.date_key / 100 AS yyyymm, y.transaction_type_code, t.currency_code, sum(t.quantity_kg) quantity_kg,
        sum(CASE WHEN c.legal_entity_key = t.seller_entity_key THEN t.amount_local ELSE -t.amount_local END) amount_local, max(t.loaded_at) as_of
 FROM olap.fact_intercompany_transaction t JOIN olap.dim_transaction_type y USING (transaction_type_key) JOIN olap.dim_party c ON c.party_key = t.counter_party_key
 GROUP BY 1, 2, 3, 4, 5;

-- ---------- Logistics ----------
-- In, out, written off and on hand by warehouse, day and product LOT
CREATE OR REPLACE VIEW serve.warehouse_day WITH (security_invoker = true) AS
 SELECT i.owner_party_key, i.holder_party_key, i.date_key, i.warehouse_key, i.product_key, i.product_lot_key, l.use_by_date, l.release_status,
        sum(i.quantity_kg) FILTER (WHERE movement_type = 'RECEIPT') in_kg, sum(i.quantity_kg) FILTER (WHERE movement_type = 'ISSUE') out_kg,
        sum(i.quantity_kg) FILTER (WHERE movement_type = 'ADJUST') written_off_kg, sum(i.quantity_kg) FILTER (WHERE movement_type = 'SNAPSHOT') on_hand_kg, max(i.loaded_at) as_of
 FROM olap.fact_inventory i LEFT JOIN olap.dim_product_lot l USING (product_lot_key) GROUP BY 1, 2, 3, 4, 5, 6, 7, 8;

-- Every shipment with its trip and its signature. Open = not signed yet.
CREATE OR REPLACE VIEW serve.delivery WITH (security_invoker = true) AS
 SELECT f.owner_party_key, f.holder_party_key, f.counter_party_key, f.date_key, f.shipment_id, f.trip_id, t.vehicle_key, f.order_id, f.order_line_no, f.product_key, f.product_lot_key, f.boxes, f.weight_kg,
        f.dispatch_ts, f.arrival_ts, f.cargo_temp_max_c, r.receipt_id, r.signed_ts, r.sign_method, r.accepted_boxes, r.refused_boxes,
        CASE WHEN r.receipt_id IS NULL THEN 'OPEN' WHEN r.refused_boxes > 0 THEN 'PARTLY' ELSE 'DELIVERED' END delivery_status, greatest(f.loaded_at, r.loaded_at) as_of
 FROM olap.fact_logistics f LEFT JOIN olap.fact_delivery_trip t ON t.trip_id = f.trip_id AND t.date_key = f.date_key LEFT JOIN olap.fact_delivery_receipt r ON r.shipment_id = f.shipment_id;

-- ---------- Sales ----------
-- Stock at the logistics centers that can still be sold, on the last day loaded
CREATE OR REPLACE VIEW serve.stock_for_sale WITH (security_invoker = true) AS
 SELECT i.owner_party_key, i.holder_party_key, i.date_key, i.warehouse_key, i.product_key, i.product_lot_key, l.use_by_date, l.use_by_date - to_date(i.date_key::text, 'YYYYMMDD') AS days_left,
        i.quantity_boxes, i.quantity_kg, i.loaded_at as_of
 FROM olap.fact_inventory i JOIN olap.dim_product_lot l USING (product_lot_key)
 WHERE i.movement_type = 'SNAPSHOT' AND i.date_key = (SELECT max(date_key) FROM olap.fact_inventory WHERE movement_type = 'SNAPSHOT') AND i.quantity_kg > 0
   AND l.release_status = 'RELEASED' AND (l.use_by_date IS NULL OR l.use_by_date > to_date(i.date_key::text, 'YYYYMMDD'));

CREATE OR REPLACE VIEW serve.sales_day WITH (security_invoker = true) AS
 SELECT owner_party_key, holder_party_key, counter_party_key, date_key, location_key, product_key, sale_basis, count(*) sales_lines, sum(quantity) quantity, sum(sales_amount_local) sales_amount_local,
        sum(sales_amount_usd) sales_amount_usd, max(loaded_at) as_of
 FROM olap.fact_sales GROUP BY 1, 2, 3, 4, 5, 6, 7;

-- ---------- Store ----------
CREATE OR REPLACE VIEW serve.store_day WITH (security_invoker = true) AS
 SELECT k.owner_party_key, k.date_key, k.store_key, k.product_key, k.material_key, k.unit, k.opening_qty, k.delivered_qty, k.used_qty, k.waste_qty, k.returned_feed_qty, k.closing_qty, k.loaded_at as_of FROM olap.fact_store_stock k;

CREATE OR REPLACE VIEW serve.store_sales_day WITH (security_invoker = true) AS
 SELECT owner_party_key, holder_party_key, date_key, store_key, menu_item_key, sale_basis, sum(items_sold) items_sold, sum(net_amount_local) net_amount_local, max(loaded_at) as_of FROM olap.fact_pos_sales GROUP BY 1, 2, 3, 4, 5, 6;

-- ---------- Customer and supplier ----------
-- A customer's own orders, deliveries and where the produce was grown. No commission, no other customer, no staff.
CREATE OR REPLACE VIEW serve.customer_order WITH (security_invoker = true) AS
 SELECT o.owner_party_key, o.counter_party_key, o.date_key, o.order_id, o.line_no, o.product_key, o.ordered_qty, o.unit, o.requested_delivery_date, o.order_status,
        f.shipment_id, f.boxes, f.arrival_ts, l.product_lot_id, l.packed_date, l.use_by_date, l.location_key AS grown_at_location_key, greatest(o.loaded_at, f.loaded_at) as_of
 FROM olap.fact_order o LEFT JOIN olap.fact_logistics f ON f.order_id = o.order_id AND f.order_line_no = o.line_no LEFT JOIN olap.dim_product_lot l USING (product_lot_key);

CREATE OR REPLACE VIEW serve.supplier_delivery WITH (security_invoker = true) AS
 SELECT owner_party_key, counter_party_key, date_key, receipt_id, line_no, supplier_key, material_key, supplier_lot_no, received_qty, unit, inspection_result, loaded_at as_of FROM olap.fact_purchase_receipt;

-- ---------- Finance ----------
CREATE OR REPLACE VIEW serve.cost_month WITH (security_invoker = true) AS
 SELECT owner_party_key, legal_entity_key, location_key, date_key / 100 AS yyyymm, account_key, cost_category_key, currency_code, sum(amount_local) amount_local, sum(amount_usd) amount_usd, max(loaded_at) as_of
 FROM olap.fact_cost GROUP BY 1, 2, 3, 4, 5, 6, 7;

-- ---------- One box, from shaft to sale ----------
CREATE OR REPLACE FUNCTION serve.trace_box(p_box VARCHAR) RETURNS TABLE (step INTEGER, what TEXT, at TIMESTAMPTZ, party TEXT, detail TEXT) LANGUAGE sql STABLE AS $$
 WITH s AS (SELECT * FROM olap.fact_box_scan WHERE box_id = p_box)
 SELECT 1, 'Shaft', h.harvest_start_ts, pa.party_id::text, format('%s column %s row %s, LOT %s sown %s, seed lot %s, %s kg in this box', m.module_id, pp.column_no, pp.row_no, l.lot_id, l.sowing_date, sl.seed_lot_id, c.weight_kg)
  FROM olap.fact_box_content c JOIN olap.fact_harvest h ON h.harvest_unit_id = c.harvest_unit_id AND h.date_key = c.date_key JOIN olap.dim_physical_position pp ON pp.physical_position_key = c.position_key
  JOIN olap.dim_module m ON m.module_key = pp.module_key JOIN olap.dim_production_lot l ON l.production_lot_key = c.lot_key JOIN olap.dim_seed_lot sl ON sl.seed_lot_key = l.seed_lot_key
  JOIN olap.dim_party pa ON pa.party_key = c.owner_party_key WHERE c.box_id = p_box
 UNION ALL SELECT CASE s.scan_step WHEN 'PACK' THEN 2 WHEN 'CENTER_IN' THEN 3 WHEN 'LOAD' THEN 4 ELSE 5 END, s.scan_step, s.scan_ts, o.party_id || coalesce(', held by ' || ho.party_id, '') || coalesce(', to ' || c.party_id, ''),
   concat_ws(', ', w.warehouse_id, 'transfer ' || s.transfer_id, 'shipment ' || s.shipment_id, 'trip ' || s.trip_id)
  FROM s JOIN olap.dim_party o ON o.party_key = s.owner_party_key LEFT JOIN olap.dim_party ho ON ho.party_key = s.holder_party_key LEFT JOIN olap.dim_party c ON c.party_key = s.counter_party_key LEFT JOIN olap.dim_warehouse w USING (warehouse_key)
 UNION ALL SELECT 6, 'Signature', r.signed_ts, p.party_id, format('%s, %s accepted, %s refused', r.sign_method, r.accepted_boxes, r.refused_boxes)
  FROM s JOIN olap.fact_delivery_receipt r USING (shipment_id) JOIN olap.dim_party p ON p.party_key = r.signer_party_key WHERE s.scan_step = 'HANDOVER'
 UNION ALL SELECT 7, 'Sale', x.event_ts, o.party_id || ', to ' || c.party_id, format('%s, %s, %s boxes, $%s per box', x.sales_doc_id, x.sale_basis, x.quantity, round(x.sales_amount_usd / nullif(x.quantity, 0), 2))
  FROM s JOIN olap.fact_sales x ON x.order_id = s.order_id AND x.order_line_no = s.order_line_no AND x.shipment_id = s.shipment_id JOIN olap.dim_party o ON o.party_key = x.owner_party_key JOIN olap.dim_party c ON c.party_key = x.counter_party_key
  WHERE s.scan_step = 'HANDOVER'
 ORDER BY 1, 3 $$;

-- Which boxes came from one shaft in a period, and where are they now (recall)
CREATE OR REPLACE FUNCTION serve.boxes_of_shaft(p_position BIGINT, p_from INTEGER, p_to INTEGER) RETURNS TABLE (box_id VARCHAR, product_lot_key BIGINT, last_step VARCHAR, last_ts TIMESTAMPTZ, party VARCHAR) LANGUAGE sql STABLE AS $$
 SELECT DISTINCT ON (c.box_id) c.box_id, c.product_lot_key, s.scan_step, s.scan_ts, p.party_id
 FROM olap.fact_box_content c LEFT JOIN olap.fact_box_scan s ON s.box_id = c.box_id LEFT JOIN olap.dim_party p ON p.party_key = CASE WHEN s.scan_step IN ('HANDOVER','RECEIVE','OPEN') THEN s.counter_party_key ELSE coalesce(s.holder_party_key, s.owner_party_key) END
 WHERE c.position_key = p_position AND c.date_key BETWEEN p_from AND p_to ORDER BY c.box_id, s.scan_ts DESC $$;
