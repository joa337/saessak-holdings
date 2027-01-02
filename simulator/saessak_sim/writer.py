"""Write a finished simulation into one SQLite OLAP database.

Tables are named by their dictionary names (Dim_Module, Fact_Harvest, ...).
Master dimensions come from the master CSV folder; the dimensions the
simulation creates (time calendar extension, production LOTs, seed lots,
substrate batches) and the support structures (LOT lineage, data quality
flags, scenario, simulation run) are added here.
"""
import datetime as dt
import json
import os
import sqlite3

import pandas as pd

from .engine import SCHEMA
from .parties import party_tree
from .scenarios import SCENARIOS

GENERATOR_VERSION = 'saessak_sim 0.1'
DIM_NAMES = {
    'DIM-506': 'Dim_Model_Execution', 'DIM-001': 'Dim_Time', 'DIM-008': 'Dim_Production_LOT', 'DIM-103': 'Dim_Seed_Lot', 'DIM-104': 'Dim_Substrate', 'DIM-118': 'Dim_Treatment_Batch', 'DIM-123': 'Dim_Flock', 'DIM-124': 'Dim_Product_LOT'}


def _season(m):
    return {12: 'winter', 1: 'winter', 2: 'winter', 3: 'spring', 4: 'spring', 5: 'spring',
            6: 'summer', 7: 'summer', 8: 'summer'}.get(m, 'autumn')


def _stamp(df, run_id):
    df['data_class'] = 'SYNTHETIC'
    df['simulation_run_id'] = run_id
    df['source_system'] = 'SYNTH-SIM'
    df['loaded_at'] = dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    return df


def time_dimension(master, first, last):
    """Keep the master calendar and add any day of the run it does not cover."""
    t = master.copy()
    have = set(t.date_key)
    rows = []
    d = first
    nxt = int(t.time_key.max()) + 1
    while d <= last:
        k = int(d.strftime('%Y%m%d'))
        if k not in have:
            iso = d.isocalendar()
            rows.append(dict(time_key=nxt, date_key=k, calendar_date=d.isoformat(), day_of_week=d.strftime('%a').upper(),
                             iso_week=iso[1], month=d.month, quarter=(d.month - 1) // 3 + 1, year=d.year, fiscal_year=d.year,
                             season=_season(d.month), is_public_holiday=False, data_class='SYNTHETIC',
                             simulation_run_id=t.simulation_run_id.iloc[0], source_system='SYNTH-GEN', loaded_at=t.loaded_at.iloc[0]))
            nxt += 1
        d += dt.timedelta(days=1)
    if rows:
        t = pd.concat([t, pd.DataFrame(rows)], ignore_index=True)
    return t.sort_values('date_key').reset_index(drop=True)


def generated_dimensions(sim):
    M = sim.M
    run = sim.run_id
    seed_sup = int(M['DIM-012'].loc[M['DIM-012'].supplier_category == 'Seed'].iloc[0, 0])
    sub_sup = int(M['DIM-012'].loc[M['DIM-012'].supplier_category == 'Substrate'].iloc[0, 0])
    lots = _stamp(pd.DataFrame(sim.lots), run)
    hy = sim.hy
    mat_name = dict(zip(M['DIM-305'].material_id, M['DIM-305'].material_name))
    seeds = pd.DataFrame([dict(seed_lot_key=r['key'], seed_lot_id=r['id'], supplier_key=hy.lot_attr.get(r['key'], {}).get('supplier', seed_sup),
                               variety_key=r['var'], supplier_lot_no=hy.lot_attr.get(r['key'], {}).get('supplier_lot_no'),
                               tested_germination_rate_pct=r['rate'], thousand_seed_weight_g=hy.lot_attr.get(r['key'], {}).get('tsw'),
                               seed_size_grade=hy.lot_attr.get(r['key'], {}).get('grade'), supplier_pretreated=False, received_date=hy.first_receipt.get(r['key'], r['received']),
                               expiry_date=(dt.date.fromisoformat(hy.first_receipt.get(r['key'], r['received'])) + dt.timedelta(days=365)).isoformat(),
                               valid_from=hy.first_receipt.get(r['key'], r['received']), valid_to='9999-12-31', is_current=True)
                          for r in sim.seed_lots.values()])
    subs = pd.DataFrame([dict(substrate_key=r['key'], substrate_batch_id=r['id'], material_key=sim.k['DIM-305'][r['mat']],
                              substrate_type=mat_name[r['mat']], supplier_key=sub_sup, supplier_batch_no=f"SB-{r['key']:06d}",
                              received_date=r['received'], valid_from=r['received'], valid_to='9999-12-31', is_current=True)
                         for r in sim.substrates.values()])
    batches = pd.DataFrame([dict(treatment_batch_key=b['key'], treatment_batch_id=b['id'], target_type=b['target'], seed_lot_key=b['seed_lot'],
                                 substrate_key=b['sub'], method_key=sim.k['DIM-117'][b['method']], location_key=sim.k['DIM-002'][b['hub']],
                                 treatment_date=b['date']) for b in hy.batches],
                           columns=['treatment_batch_key', 'treatment_batch_id', 'target_type', 'seed_lot_key', 'substrate_key', 'method_key',
                                    'location_key', 'treatment_date'])
    first = sim.date(-sim.W)
    last = sim.date(sim.N + sim.W)
    runs = pd.DataFrame(sim.model_runs, columns=SCHEMA['dim_columns']['DIM-506'][:7])
    out = {'DIM-001': time_dimension(M['DIM-001'], first, last), 'DIM-008': lots, 'DIM-506': _stamp(runs, run),
            'DIM-103': _stamp(seeds, run), 'DIM-104': _stamp(subs, run), 'DIM-118': _stamp(batches, run),
            'DIM-124': _stamp(pd.DataFrame(sim.product_lots), run),
            'DIM-123': _stamp(sim.ds.flock_rows(), run)}
    for tid, df in list(out.items()):
        cols = [c for c in SCHEMA['dim_columns'][tid] if c in df.columns]
        out[tid] = df[cols + [c for c in df.columns if c not in cols]]
    return out


def support_tables(sim, created):
    run = sim.run_id
    lin = pd.DataFrame(sim.lineage)
    lin.insert(0, 'lineage_id', range(1, len(lin) + 1))
    dq = pd.DataFrame([('OK', 'No issue found', False), ('MISSING', 'Value missing', True), ('OUTLIER', 'Outside expected range', True),
                       ('SENSOR_DOUBT', 'Sensor reading doubtful', True), ('ESTIMATED', 'Value estimated, not measured', False)],
                      columns=['dq_flag_code', 'description', 'exclude_from_training'])
    scn = []
    for sid, s in SCENARIOS.items():
        hubs = sorted({x if isinstance(x, str) else x[0] for key in ('row_cap', 'yield_factor', 'heat', 'seed_germ') for x in s.get(key, {})}
                      | {h[:5] for h in s.get('hvac_down', [])} | set(s.get('demand_factor', {})))
        params = {k: (v if not isinstance(v, dict) else {str(a): b for a, b in v.items()}) for k, v in s.items()
                  if k not in ('name', 'desc', 'start', 'days')}
        scn.append(dict(scenario_id=sid, scenario_name=s['name'], scenario_type=('Baseline' if sid == 'SCN-000' else sid[4]),
                        affected_hubs=', '.join(hubs) or 'All', start_offset_days=s.get('start', 0), duration_days=s.get('days'),
                        parameters=json.dumps(dict(params, description=s['desc']))))
    run_row = pd.DataFrame([dict(simulation_run_id=run, scenario_id=sim.sc_id, random_seed=sim.seed, sim_start_date=sim.start.isoformat(),
                                 sim_end_date=sim.date(sim.N - 1).isoformat(), generator_version=GENERATOR_VERSION,
                                 calibration_set='PLACEHOLDER parameters (no pilot data yet)', created_ts=created)])
    mrun = sim.M['DIM-002'].simulation_run_id.iloc[0]
    run_row = pd.concat([run_row, pd.DataFrame([dict(simulation_run_id=mrun, scenario_id=None, random_seed=None, sim_start_date=None,
                                                     sim_end_date=None, generator_version='master_gen.py (step 2 master data)',
                                                     calibration_set='Master data assumptions sheet', created_ts='2026-12-20T04:30:00Z')])])
    evs = pd.DataFrame([dict(event_log_id=i + 1, entity_type=e['type'], entity_id=e['target'], event_name=f"{e['type']} at {e['hub']}",
                             event_ts=sim.ts(e['start'], 0), actor='Random event generator',
                             payload=json.dumps(dict(hub=e['hub'], start=sim.date(e['start']).isoformat(), days=e['days'], size=e['size'])))
                        for i, e in enumerate(sim.events)],
                       columns=['event_log_id', 'entity_type', 'entity_id', 'event_name', 'event_ts', 'actor', 'payload'])
    return {'SUP-004 Event_Log': _stamp(evs, run), 'SUP-001 LOT_Lineage': _stamp(lin, run), 'SUP-003 Data_Quality_Flag': dq,
            'SUP-007 Party_Tree': party_tree(sim.M['DIM-614']), 'SUP-005 Scenario': pd.DataFrame(scn), 'SUP-006 Simulation_Run': run_row}


VIEWS = {
    'v_producer_settlement': '''
        SELECT x.yyyymm, x.entity_id, ROUND(SUM(CASE WHEN x.typ = 'CONS' THEN x.amt ELSE 0 END), 0) AS consigned_sales_local,
               ROUND(SUM(CASE WHEN x.typ IN ('PROD', 'EGG') THEN x.amt ELSE 0 END), 0) AS bought_by_korea_local,
               ROUND(SUM(CASE WHEN x.typ = 'COMM' THEN x.amt ELSE 0 END), 0) AS commission_local,
               ROUND(SUM(CASE WHEN x.typ NOT IN ('CONS', 'PROD', 'EGG', 'COMM') THEN x.amt ELSE 0 END), 0) AS other_local,
               ROUND(SUM(x.amt), 0) AS payout_before_vat_local,
               ROUND(SUM(CASE WHEN x.typ = 'RETURN' THEN x.kg ELSE 0 END), 1) AS unsold_kg
        FROM (SELECT t.date_key / 100 AS yyyymm, e.entity_id, y.transaction_type_code AS typ, t.amount_local AS amt, t.quantity_kg AS kg
              FROM Fact_Intercompany_Transaction t JOIN Dim_Legal_Entity e ON e.legal_entity_key = t.seller_entity_key
              JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key WHERE e.entity_id LIKE 'ENT-APC-%'
              UNION ALL
              SELECT t.date_key / 100, e.entity_id, y.transaction_type_code, -t.amount_local, CASE WHEN y.transaction_type_code = 'RETURN' THEN t.quantity_kg ELSE 0 END
              FROM Fact_Intercompany_Transaction t JOIN Dim_Legal_Entity e ON e.legal_entity_key = t.buyer_entity_key
              JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key WHERE e.entity_id LIKE 'ENT-APC-%') x
        GROUP BY 1, 2''',
    'v_labor_cost_by_layer': '''
        SELECT c.date_key / 100 AS yyyymm, COALESCE(l.hub_id, 'KR') AS hub_id, e.entity_id, g.cost_layer, g.cost_object,
               SUM(c.headcount_fte) AS people, ROUND(SUM(c.amount_usd), 2) AS labor_usd,
               ROUND(SUM(c.amount_usd) / h.kg, 4) AS usd_per_harvested_kg
        FROM Fact_Labor_Cost c JOIN Dim_Labor_Cost_Group g ON g.labor_cost_group_key = c.labor_cost_group_key
        JOIN Dim_Legal_Entity e ON e.legal_entity_key = c.legal_entity_key
        LEFT JOIN Dim_Location l ON l.location_key = c.location_key
        LEFT JOIN (SELECT date_key / 100 AS ym, location_key, SUM(net_weight_kg) AS kg FROM Fact_Harvest GROUP BY 1, 2) h
               ON h.ym = c.date_key / 100 AND h.location_key = c.location_key
        GROUP BY 1, 2, 3, 4, 5''',
    'v_lot_trace': """
        SELECT lot.lot_id, l.hub_id, v.variety_name, lot.sowing_date, sl.seed_lot_id, sl.supplier_lot_no, sl.thousand_seed_weight_g,
               stb.treatment_batch_id AS seed_treatment_batch, sm.method_code AS seed_method, mx.mix_id AS substrate_mix,
               sb.substrate_batch_id, sbt.treatment_batch_id AS substrate_treatment_batch,
               MAX(CASE WHEN hz.defect_code = 'APC' THEN t.result_value END) AS product_apc_log,
               MAX(CASE WHEN hz.hazard_group = 'Pathogen' AND t.is_detected THEN 1 ELSE 0 END) AS pathogen_detected
        FROM Dim_Production_LOT lot
        JOIN Dim_Module m ON m.module_key = lot.module_key JOIN Dim_Facility f ON f.facility_key = m.facility_key
        JOIN Dim_Location l ON l.location_key = f.location_key JOIN Dim_Variety v ON v.variety_key = lot.variety_key
        JOIN Dim_Seed_Lot sl ON sl.seed_lot_key = lot.seed_lot_key
        LEFT JOIN Dim_Treatment_Batch stb ON stb.treatment_batch_key = lot.seed_treatment_batch_key
        LEFT JOIN Dim_Sanitation_Method sm ON sm.sanitation_method_key = stb.method_key
        LEFT JOIN Dim_Substrate_Mix mx ON mx.substrate_mix_key = lot.substrate_mix_key
        LEFT JOIN Dim_Substrate sb ON sb.substrate_key = lot.substrate_key
        LEFT JOIN Dim_Treatment_Batch sbt ON sbt.treatment_batch_key = lot.substrate_treatment_batch_key
        LEFT JOIN Fact_Hygiene_Test t ON t.lot_key = lot.production_lot_key
        LEFT JOIN Dim_Defect_Type hz ON hz.defect_type_key = t.hazard_key
        GROUP BY lot.production_lot_key""",
    'v_seed_lot_cross_check': """
        SELECT sl.seed_lot_id, COUNT(DISTINCT lot.production_lot_key) AS lots_sown, COUNT(DISTINCT lot.module_key) AS modules,
               ROUND(AVG(CASE WHEN hz.defect_code = 'APC' THEN t.result_value END), 2) AS avg_product_apc_log,
               SUM(CASE WHEN t.exceeds_limit THEN 1 ELSE 0 END) AS samples_over_limit
        FROM Dim_Seed_Lot sl JOIN Dim_Production_LOT lot ON lot.seed_lot_key = sl.seed_lot_key
        LEFT JOIN Fact_Hygiene_Test t ON t.lot_key = lot.production_lot_key
        LEFT JOIN Dim_Defect_Type hz ON hz.defect_type_key = t.hazard_key
        GROUP BY sl.seed_lot_id""",
    'v_sanitation_verification': """
        SELECT e.target_type, sm.method_code, COUNT(*) AS after_samples, ROUND(AVG(t.log_reduction), 2) AS avg_log_reduction,
               SUM(CASE WHEN t.exceeds_limit THEN 1 ELSE 0 END) AS after_over_limit,
               SUM(CASE WHEN e.result_code = 'RETREAT' THEN 1 ELSE 0 END) AS retreat_jobs
        FROM Fact_Hygiene_Test t JOIN Fact_Sanitation_Event e ON e.sanitation_event_id = t.sanitation_event_id
        JOIN Dim_Sanitation_Method sm ON sm.sanitation_method_key = e.method_key
        WHERE t.sample_stage = 'AFTER'
        GROUP BY e.target_type, sm.method_code""",
    'v_zone_hygiene_timeline': """
        SELECT t.date_key, l.hub_id, z.zone_id, z.floor_level, z.hygiene_class, t.sample_type, hz.defect_code AS hazard,
               t.result_value, t.exceeds_limit
        FROM Fact_Hygiene_Test t JOIN Dim_Hygiene_Zone z ON z.hygiene_zone_key = t.zone_key
        JOIN Dim_Location l ON l.location_key = t.location_key JOIN Dim_Defect_Type hz ON hz.defect_type_key = t.hazard_key""",
    'v_back_calculated_use': """
        SELECT l.hub_id, s.date_key / 100 AS yyyymm, s.item_type, COALESCE(v.variety_name, mt.material_name) AS item, s.unit,
               ROUND(SUM(s.consumed_qty), 2) AS consumed, SUM(s.crates_sown) AS crates,
               ROUND(SUM(s.consumed_qty) * (CASE WHEN s.item_type = 'SEED' THEN 1000 ELSE 1 END) / SUM(s.crates_sown), 3) AS use_per_crate,
               ROUND(AVG(s.standard_use_per_crate), 3) AS standard_per_crate
        FROM Fact_Material_Stock s JOIN Dim_Location l ON l.location_key = s.location_key
        LEFT JOIN Dim_Variety v ON v.variety_key = s.variety_key LEFT JOIN Dim_Material mt ON mt.material_key = s.material_key
        WHERE s.crates_sown > 0
        GROUP BY l.hub_id, yyyymm, s.item_type, item, s.unit""",
    'v_hub_daily_kpi': """
        SELECT h.date_key, l.hub_id,
               ROUND(SUM(h.net_weight_kg),1) AS harvest_kg, SUM(h.crates_harvested) AS crates,
               ROUND(SUM(h.net_weight_kg)/SUM(h.crates_harvested),3) AS kg_per_crate
        FROM Fact_Harvest h JOIN Dim_Location l ON l.location_key = h.location_key
        GROUP BY h.date_key, l.hub_id""",
    'v_sales_by_hub_product': """
        SELECT s.date_key, l.hub_id, p.product_id, p.product_name, SUM(s.quantity) AS boxes,
               ROUND(SUM(s.sales_amount_usd),2) AS sales_usd
        FROM Fact_Sales s JOIN Dim_Location l ON l.location_key = s.location_key
        JOIN Dim_Product p ON p.product_key = s.product_key
        GROUP BY s.date_key, l.hub_id, p.product_id, p.product_name""",
    'v_transfers': """
        SELECT t.date_key, lf.hub_id AS from_hub, lt.hub_id AS to_hub, p.product_id, t.transfer_reason,
               SUM(t.shipped_boxes) AS boxes, ROUND(SUM(t.transfer_cost_usd),2) AS cost_usd
        FROM Fact_Inter_Hub_Transfer t
        JOIN Dim_Location lf ON lf.location_key = t.from_location_key
        JOIN Dim_Location lt ON lt.location_key = t.to_location_key
        JOIN Dim_Product p ON p.product_key = t.product_key
        GROUP BY t.date_key, lf.hub_id, lt.hub_id, p.product_id, t.transfer_reason""",
    'v_lot_outcome': """
        SELECT lot.lot_id, m.module_id, m.module_class, v.variety_id, r.recipe_version, sl.tested_germination_rate_pct,
               lot.sowing_date, h.date_key AS harvest_date_key, SUM(h.crates_harvested) AS crates,
               ROUND(SUM(h.net_weight_kg),2) AS harvest_kg, ROUND(SUM(h.net_weight_kg)/SUM(h.crates_harvested),3) AS kg_per_crate,
               q.defect_rate_pct, g.grade_code
        FROM Fact_Harvest h
        JOIN Dim_Production_LOT lot ON lot.production_lot_key = h.lot_key
        JOIN Dim_Module m ON m.module_key = lot.module_key
        JOIN Dim_Variety v ON v.variety_key = lot.variety_key
        JOIN Dim_Production_Recipe r ON r.production_recipe_key = lot.recipe_key
        JOIN Dim_Seed_Lot sl ON sl.seed_lot_key = lot.seed_lot_key
        LEFT JOIN Fact_Quality_Inspection q ON q.lot_key = h.lot_key
        LEFT JOIN Dim_Quality_Grade g ON g.quality_grade_key = q.grade_key
        GROUP BY lot.lot_id""",
    'v_store_menu_sales': """
        SELECT p.date_key, st.store_id, st.store_type, mi.menu_item_id, mi.sales_line, p.day_part,
               SUM(p.items_sold) AS items, SUM(p.net_amount_local) AS net_krw, ROUND(SUM(p.net_amount_usd), 2) AS net_usd
        FROM Fact_POS_Sales p JOIN Dim_Store st ON st.store_key = p.store_key JOIN Dim_Menu_Item mi ON mi.menu_item_key = p.menu_item_key
        GROUP BY p.date_key, st.store_id, st.store_type, mi.menu_item_id, mi.sales_line, p.day_part""",
    'v_pos_sprout_demand': """
        WITH pos AS (
            SELECT p.date_key, substr(st.store_id, 5, 2) AS hub, c.product_key, SUM(p.items_sold * c.qty_per_output) AS kg_from_pos
            FROM Fact_POS_Sales p JOIN Dim_Store st ON st.store_key = p.store_key
            JOIN Dim_Menu_Item mi ON mi.menu_item_key = p.menu_item_key
            JOIN Dim_BOM_Component c ON c.bom_key = mi.recipe_bom_key AND c.is_sprout = 1
            GROUP BY 1, 2, 3),
        dlv AS (
            SELECT s.date_key, substr(st.store_id, 5, 2) AS hub, s.product_key, SUM(s.delivered_qty) AS kg_delivered, SUM(s.returned_feed_qty) AS kg_back_to_feed
            FROM Fact_Store_Stock s JOIN Dim_Store st ON st.store_key = s.store_key WHERE s.product_key IS NOT NULL GROUP BY 1, 2, 3)
        SELECT pos.date_key, pos.hub, pr.product_id, ROUND(pos.kg_from_pos, 1) AS kg_from_pos, ROUND(dlv.kg_delivered, 1) AS kg_delivered,
               ROUND(dlv.kg_back_to_feed, 1) AS kg_back_to_feed
        FROM pos JOIN Dim_Product pr ON pr.product_key = pos.product_key
        LEFT JOIN dlv ON dlv.date_key = pos.date_key AND dlv.hub = pos.hub AND dlv.product_key = pos.product_key""",
    'v_bread_trace': """
        SELECT b.batch_id, b.date_key, si.site_id, op.product_id AS product_made, cp.product_id AS component, u.actual_qty, u.unit,
               lot.lot_id AS sprout_lot, sl.seed_lot_id, fl.flock_id
        FROM Fact_Kitchen_Batch b JOIN Dim_Site si ON si.site_key = b.site_key JOIN Dim_Product op ON op.product_key = b.product_key
        JOIN Fact_Batch_Component_Use u ON u.batch_id = b.batch_id
        LEFT JOIN Dim_Product cp ON cp.product_key = u.product_key
        LEFT JOIN Dim_Production_LOT lot ON lot.production_lot_key = u.lot_key LEFT JOIN Dim_Seed_Lot sl ON sl.seed_lot_key = lot.seed_lot_key
        LEFT JOIN Dim_Flock fl ON fl.flock_key = u.flock_key
        WHERE u.product_key IS NOT NULL""",
    'v_egg_flow': """
        SELECT f.date_key, l.hub_id, SUM(f.birds_end) AS birds, SUM(f.eggs_collected + f.floor_eggs) AS eggs_laid,
               ROUND(1.0 * SUM(f.eggs_collected + f.floor_eggs) / NULLIF(SUM(f.birds_end), 0), 3) AS laying_rate,
               SUM(f.sprout_feed_kg) AS sprout_feed_kg, SUM(f.feed_kg) AS feed_kg, e.eggs_to_korea
        FROM Fact_Flock_Daily f JOIN Dim_Location l ON l.location_key = f.location_key
        LEFT JOIN Fact_Egg_Lot e ON e.date_key = f.date_key AND e.location_key = f.location_key
        GROUP BY f.date_key, l.hub_id""",
    'v_resource_loop': """
        SELECT r.date_key / 100 AS yyyymm, l.hub_id, r.residue_type, r.purpose, ROUND(SUM(r.weight_kg), 0) AS kg,
               (SELECT ROUND(SUM(b.output_kg), 0) FROM Fact_Fertilizer_Batch b WHERE b.location_key = r.location_key AND b.date_key / 100 = r.date_key / 100) AS fertilizer_kg
        FROM Fact_Residue_Transfer r JOIN Dim_Location l ON l.location_key = r.location_key
        GROUP BY yyyymm, l.hub_id, r.residue_type, r.purpose""",
    'v_lc_wave_performance': """
        SELECT w.date_key, dw.wave_id, dw.segregation_group, w.planned_stops, w.actual_stops, w.order_lines, w.short_lines, w.fill_rate_pct,
               w.vehicles_used, w.pick_tasks_amr, w.pick_tasks_person, w.pick_end_ts, w.dispatch_ts, dw.dispatch_time AS planned_dispatch,
               w.on_time_pct, w.weight_kg
        FROM Fact_Delivery_Wave_Run w JOIN Dim_Delivery_Wave dw ON dw.delivery_wave_key = w.wave_key""",
    'v_ai_decision_layer': """
        SELECT t.domain_area, t.decision_type_code, t.executor_layer, t.requires_human_approval, t.safety_boundary,
               COUNT(d.decision_id) AS decisions
        FROM Dim_Decision_Type t LEFT JOIN Fact_AI_Decision d ON d.decision_type_key = t.decision_type_key
        GROUP BY t.domain_area, t.decision_type_code, t.executor_layer, t.requires_human_approval, t.safety_boundary""",
    'v_order_fulfilment': """
        SELECT o.date_key AS order_date_key, o.order_id, o.line_no, l.hub_id AS responsible_hub, sc.sales_channel_code,
               o.customer_key, o.product_key, o.ordered_qty, o.unit, o.requested_delivery_date, o.order_status, o.payment_status,
               w.wave_id, w.pick_start_time, w.dispatch_time, w.latest_arrival_time,
               COALESCE(SUM(s.boxes), 0) AS shipped_boxes, MIN(s.dispatch_ts) AS dispatched_at, MAX(s.arrival_ts) AS arrived_at,
               COUNT(DISTINCT s.lot_key) AS lots_used,
               (SELECT COUNT(*) FROM Fact_Sales v WHERE v.order_id = o.order_id AND v.order_line_no = o.line_no) AS sales_lines
        FROM Fact_Order o
        LEFT JOIN Dim_Location l ON l.location_key = o.location_key
        LEFT JOIN Dim_Sales_Channel sc ON sc.sales_channel_key = o.sales_channel_key
        LEFT JOIN Dim_Delivery_Wave w ON w.delivery_wave_key = o.wave_key
        LEFT JOIN Fact_Logistics s ON s.order_id = o.order_id AND s.order_line_no = o.line_no
        GROUP BY o.date_key, o.order_id, o.line_no, l.hub_id, sc.sales_channel_code, o.customer_key, o.product_key, o.ordered_qty, o.unit,
                 o.requested_delivery_date, o.order_status, o.payment_status, w.wave_id, w.pick_start_time, w.dispatch_time, w.latest_arrival_time""",
}


def write_sqlite(sim, path, log=print):
    created = dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    gen = generated_dimensions(sim)
    names = {}
    master_dir_names = {f[:7]: f[8:-4] for f in os.listdir(sim.master_dir) if f.endswith('.csv')}
    for tid, df in sim.M.items():
        if tid in gen:
            continue
        name = master_dir_names[tid]
        df.to_sql(name, con, index=False)
        names[tid] = name
    for tid, df in gen.items():
        name = master_dir_names.get(tid, DIM_NAMES[tid])
        df.to_sql(name, con, index=False)
        names[tid] = name
    counts = {}
    for tid, tab in sim.T.items():
        df = tab.frame(sim.run_id)
        name = SCHEMA['fact_names'][tid]
        df.to_sql(name, con, index=False, chunksize=50000)
        names[tid] = name
        counts[tid] = len(df)
    for label, df in support_tables(sim, created).items():
        tid, name = label.split(' ')
        df.to_sql(name, con, index=False)
        names[tid] = name
    cur = con.cursor()
    idx = [('Fact_Harvest', 'date_key'), ('Fact_Harvest', 'lot_key'), ('Fact_Inventory', 'date_key'), ('Fact_Sales', 'date_key'),
           ('Fact_Production_Event', 'lot_key'), ('Fact_Quality_Inspection', 'lot_key'), ('Fact_Environment', 'module_key')]
    for t, c in idx:
        cur.execute(f'CREATE INDEX IF NOT EXISTS ix_{t}_{c} ON {t}({c})')
    for v, sql in VIEWS.items():
        cur.execute(f'CREATE VIEW {v} AS {sql}')
    pd.DataFrame([(k, v) for k, v in sorted(names.items())], columns=['table_id', 'table_name']).to_sql('_Table_Map', con, index=False)
    con.commit()
    con.close()
    log(f'  database written: {path}')
    return names, counts
