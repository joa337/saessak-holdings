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
from .scenarios import SCENARIOS

GENERATOR_VERSION = 'saessak_sim 0.1'
DIM_NAMES = {
    'DIM-506': 'Dim_Model_Execution', 'DIM-001': 'Dim_Time', 'DIM-008': 'Dim_Production_LOT', 'DIM-103': 'Dim_Seed_Lot', 'DIM-104': 'Dim_Substrate'}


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
    seeds = pd.DataFrame([dict(seed_lot_key=r['key'], seed_lot_id=r['id'], supplier_key=seed_sup, variety_key=r['var'],
                               tested_germination_rate_pct=r['rate'], received_date=r['received'],
                               expiry_date=(dt.date.fromisoformat(r['received']) + dt.timedelta(days=365)).isoformat(),
                               valid_from=r['received'], valid_to='9999-12-31', is_current=True)
                          for r in sim.seed_lots.values()])
    subs = pd.DataFrame([dict(substrate_key=r['key'], substrate_batch_id=r['id'], substrate_type='Coco peat (PLACEHOLDER, pilot to decide)',
                              supplier_key=sub_sup, received_date=r['received'], valid_from=r['received'], valid_to='9999-12-31', is_current=True)
                         for r in sim.substrates.values()])
    first = sim.date(-sim.W)
    last = sim.date(sim.N + sim.W)
    runs = pd.DataFrame(sim.model_runs, columns=SCHEMA['dim_columns']['DIM-506'][:7])
    return {'DIM-001': time_dimension(M['DIM-001'], first, last), 'DIM-008': lots, 'DIM-506': _stamp(runs, run),
            'DIM-103': _stamp(seeds, run), 'DIM-104': _stamp(subs, run)}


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
                        parameters=json.dumps(params) + ' | ' + s['desc']))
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
            'SUP-005 Scenario': pd.DataFrame(scn), 'SUP-006 Simulation_Run': run_row}


VIEWS = {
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
