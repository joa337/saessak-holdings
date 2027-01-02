-- TEST ONLY: builds product LOTs, box contents and box movements from simulated harvest, packing and deliveries.
-- In operation these rows come from the packing station and the box scans (docs/architecture/16 and 19).
-- Box <-> harvest unit link, made by packing in harvest order (TEST DATA built from the synthetic run).
CREATE TABLE olap.dim_product_lot AS
 SELECT row_number() OVER (ORDER BY p.output_product_lot_id)::bigint product_lot_key, p.output_product_lot_id product_lot_id, p.product_key, p.date_key pack_date_key,
   p.location_key, p.boxes_packed, p.output_weight_kg, p.owner_party_key FROM olap.fact_processing p WHERE p.output_product_lot_id IS NOT NULL;
CREATE UNIQUE INDEX ON olap.dim_product_lot(product_lot_key); CREATE UNIQUE INDEX ON olap.dim_product_lot(product_lot_id);
CREATE TEMP TABLE hu AS
 SELECT pl.product_lot_key,pl.boxes_packed,h.harvest_unit_id,h.lot_key,h.position_key,h.date_key,h.owner_party_key,
  sum(h.net_weight_kg) OVER w - h.net_weight_kg lo, sum(h.net_weight_kg) OVER w hi, sum(h.net_weight_kg) OVER (PARTITION BY pl.product_lot_key) tot
 FROM olap.dim_product_lot pl JOIN meta.lot_lineage g ON g.child_lot_id=pl.product_lot_id JOIN olap.dim_production_lot d ON d.lot_id=g.parent_lot_id
 JOIN olap.fact_harvest h ON h.lot_key=d.production_lot_key
 WINDOW w AS (PARTITION BY pl.product_lot_key ORDER BY h.harvest_start_ts,h.harvest_unit_id);
CREATE TABLE olap.fact_box_content AS  -- one row per box and harvest unit in it
 SELECT b box_seq, format('BX-%s-%s',pl.product_lot_id,lpad(b::text,5,'0')) box_id, hu.product_lot_key, hu.harvest_unit_id, hu.lot_key, hu.position_key, hu.date_key,
   round(least(hi/tot*hu.boxes_packed,b)*5-greatest(lo/tot*hu.boxes_packed,b-1)*5,3) weight_kg, hu.owner_party_key
 FROM hu JOIN olap.dim_product_lot pl USING(product_lot_key)
 CROSS JOIN LATERAL generate_series(floor(lo/tot*hu.boxes_packed)::int+1, least(ceil(hi/tot*hu.boxes_packed)::int,hu.boxes_packed)) b
 WHERE least(hi/tot*hu.boxes_packed,b)-greatest(lo/tot*hu.boxes_packed,b-1) > 0.0001;
-- Boxes leave first in, first out, per logistics centre and product, after the opening stock of day 1.
-- Boxes moved on to another hub are left out of this test.
DROP TABLE IF EXISTS olap.fact_box_move;
CREATE TEMP TABLE rc AS SELECT DISTINCT ON (product_lot_id) * FROM olap.fact_inventory WHERE movement_type='RECEIPT' AND product_lot_id IN (SELECT product_lot_id FROM olap.dim_product_lot) ORDER BY product_lot_id,event_ts,quantity_boxes DESC;
CREATE TABLE olap.fact_box_move AS
 WITH opening AS (SELECT warehouse_key,product_key,
    sum(CASE movement_type WHEN 'SNAPSHOT' THEN quantity_boxes WHEN 'RECEIPT' THEN -quantity_boxes WHEN 'ISSUE' THEN quantity_boxes ELSE 0 END) q
    FROM olap.fact_inventory WHERE date_key=(SELECT min(date_key) FROM olap.fact_inventory) GROUP BY 1,2),
 box AS (SELECT pl.product_lot_key,b.box_id,i.warehouse_key,pl.product_key,i.event_ts,coalesce(o.q,0)+row_number() OVER (PARTITION BY i.warehouse_key,pl.product_key ORDER BY i.event_ts,b.box_id) n
   FROM (SELECT DISTINCT product_lot_key,box_id FROM olap.fact_box_content) b JOIN olap.dim_product_lot pl USING(product_lot_key)
   JOIN rc i ON i.product_lot_id=pl.product_lot_id LEFT JOIN opening o ON o.warehouse_key=i.warehouse_key AND o.product_key=pl.product_key),
 ship AS (SELECT l.*,sum(boxes) OVER (PARTITION BY from_warehouse_key,product_key ORDER BY dispatch_ts,logistics_sk) hi FROM olap.fact_logistics l WHERE lot_key IS NOT NULL)
 SELECT 'ISSUE'::varchar(10) movement_type, s.date_key,s.dispatch_ts event_ts,b.box_id,b.product_lot_key,b.product_key,b.warehouse_key,s.shipment_id,s.order_id,s.order_line_no,s.owner_party_key,s.holder_party_key,s.counter_party_key
 FROM ship s JOIN box b ON b.warehouse_key=s.from_warehouse_key AND b.product_key=s.product_key AND b.n>s.hi-s.boxes AND b.n<=s.hi AND b.event_ts<=s.dispatch_ts;
INSERT INTO olap.fact_box_move SELECT 'RECEIPT',i.date_key,i.event_ts,b.box_id,pl.product_lot_key,pl.product_key,i.warehouse_key,NULL,NULL,NULL,i.owner_party_key,i.holder_party_key,NULL
 FROM (SELECT DISTINCT product_lot_key,box_id FROM olap.fact_box_content) b JOIN olap.dim_product_lot pl USING(product_lot_key) JOIN rc i ON i.product_lot_id=pl.product_lot_id;
ANALYZE olap.fact_box_content; ANALYZE olap.fact_box_move;
