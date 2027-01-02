-- TEST ONLY: the production request of Korea to each farming corporation, rebuilt from the simulator's allocation decisions.
-- In operation Korea writes it and the farming corporation answers with accepted_kg (docs/architecture/19, two companies in Korea).
-- It names no customer, order, price or forecast.
CREATE TABLE olap.fact_production_request AS
 SELECT row_number() OVER (ORDER BY d.decision_id)::bigint production_request_sk, d.date_key, 'VR-'||substr(d.decision_id,11) request_id, 1::smallint version,
  v.variety_key, (d.decision_payload::jsonb->>'harvest_date')::date needed_date, d.decision_value requested_kg, NULL::numeric accepted_kg,
  d.owner_party_key, c.party_key counter_party_key
 FROM olap.fact_ai_decision d JOIN olap.dim_decision_type USING(decision_type_key) JOIN olap.dim_variety v ON v.variety_id=d.decision_payload::jsonb->>'variety'
 JOIN olap.dim_site s ON s.location_key=d.location_key AND s.site_type='Production hub' JOIN olap.dim_party c ON c.legal_entity_key=s.legal_entity_key
 WHERE decision_type_code='ALLOC';
ALTER TABLE olap.fact_production_plan ADD request_id VARCHAR(40);
UPDATE olap.fact_production_plan SET request_id='VR-'||substr(source_decision_id,11) WHERE source_decision_id LIKE 'DEC-ALLOC-%';
