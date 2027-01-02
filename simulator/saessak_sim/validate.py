"""Validation checks V-01 to V-18 (Validation sheet of the generation rules).

Each check returns (id, name, passed, detail). They run on the SQLite database,
so the same checks can later run on real data loaded into the same tables.
"""
import sqlite3

import pandas as pd

from .engine import SCHEMA
from . import params as P


def _q(con, sql):
    return pd.read_sql_query(sql, con)


def run_checks(db_path, repro=None):
    con = sqlite3.connect(db_path)
    names = dict(_q(con, 'SELECT table_id, table_name FROM _Table_Map').values)
    out = []

    def add(cid, name, bad, detail):
        out.append((cid, name, 'PASS' if bad == 0 else 'FAIL', detail))

    # V-01 harvest unit size
    r = _q(con, """SELECT COUNT(*) n FROM Fact_Harvest h JOIN Dim_Operating_Rule o ON o.operating_rule_key = h.operating_rule_key
                   WHERE h.crates_harvested <> o.crates_per_harvest_unit""").n[0]
    tot = _q(con, 'SELECT COUNT(*) n FROM Fact_Harvest').n[0]
    add('V-01', 'Harvest unit size', r, f'{r} of {tot:,} harvest rows differ from crates_per_harvest_unit')

    # V-02 shaft capacity
    r = _q(con, """SELECT COUNT(*) n FROM (SELECT h.date_key, h.position_key, COUNT(*) c, MAX(o.harvest_steps_per_day) lim
                   FROM Fact_Harvest h JOIN Dim_Operating_Rule o ON o.operating_rule_key = h.operating_rule_key
                   GROUP BY h.date_key, h.position_key) WHERE c > lim""").n[0]
    add('V-02', 'Shaft capacity', r, f'{r} shaft-days with more harvest units than harvest_steps_per_day')

    # V-03 module class match
    r = _q(con, """SELECT COUNT(*) n FROM Dim_Production_LOT l JOIN Dim_Module m ON m.module_key = l.module_key
                   JOIN Dim_Crop_Operating_Profile p ON p.crop_operating_profile_key = l.operating_profile_key
                   WHERE m.module_class <> p.module_class""").n[0]
    nl = _q(con, 'SELECT COUNT(*) n FROM Dim_Production_LOT').n[0]
    add('V-03', 'Module class match', r, f'{r} of {nl:,} LOTs in a module of the wrong class')

    # V-04 module and LOT separate
    r = _q(con, """SELECT COUNT(*) n FROM Dim_Production_LOT l LEFT JOIN Dim_Module m ON m.module_key = l.module_key
                   WHERE m.module_key IS NULL OR instr(l.lot_id, m.module_id) > 0""").n[0]
    add('V-04', 'Module and LOT kept separate', r, f'{r} LOTs without one module or with the module ID inside the LOT ID')

    # V-05 mass balance per hub and day
    h = _q(con, 'SELECT date_key, location_key, SUM(net_weight_kg) kg, COUNT(*) n FROM Fact_Harvest GROUP BY 1, 2')
    p = _q(con, 'SELECT date_key, location_key, SUM(input_weight_kg) inp, SUM(output_weight_kg) outp, SUM(waste_kg) w FROM Fact_Processing GROUP BY 1, 2')
    mb = h.merge(p, on=['date_key', 'location_key'], how='outer').fillna(0)
    tol = 0.0005 * mb.n + 0.01   # each harvest row is rounded to 1 g
    bad = int(((mb.kg - mb.inp).abs() > tol).sum() + ((mb.inp - mb.outp - mb.w).abs() > 0.05).sum())
    add('V-05', 'Mass balance', bad, f'{len(mb):,} hub-days: harvest kg = packing input = packed + waste (tolerance: 0.5 g rounding per harvest row); {bad} out of balance')

    # V-06 stock balance per warehouse, product, day
    inv = _q(con, 'SELECT date_key, warehouse_key, product_key, movement_type, SUM(quantity_boxes) q FROM Fact_Inventory GROUP BY 1, 2, 3, 4')
    pv = inv.pivot_table(index=['warehouse_key', 'product_key', 'date_key'], columns='movement_type', values='q', aggfunc='sum').fillna(0).reset_index()
    for c in ('RECEIPT', 'ISSUE', 'ADJUST', 'SNAPSHOT'):
        if c not in pv:
            pv[c] = 0
    pv = pv.sort_values(['warehouse_key', 'product_key', 'date_key'])
    pv['open'] = pv.groupby(['warehouse_key', 'product_key']).SNAPSHOT.shift(1)
    chk = pv.dropna(subset=['open'])
    diff = (chk.open + chk.RECEIPT - chk.ISSUE - chk.ADJUST - chk.SNAPSHOT).abs()
    bad = int((diff > 0).sum())
    add('V-06', 'Stock balance', bad, f'{len(chk):,} warehouse-product-days checked (opening + receipts - issues - adjustments = closing); {bad} off')

    # V-07 lineage closed
    r = _q(con, """SELECT COUNT(*) n FROM Fact_Processing p WHERE p.output_product_lot_id NOT IN
                   (SELECT s.child_lot_id FROM LOT_Lineage s JOIN Dim_Production_LOT l ON l.lot_id = s.parent_lot_id)""").n[0]
    npl = _q(con, 'SELECT COUNT(*) n FROM Fact_Processing').n[0]
    add('V-07', 'LOT lineage closed', r, f'{r} of {npl:,} product LOTs without a link to a production LOT')

    # V-08 value classes
    bad = []
    for tid, cols in SCHEMA['fact_columns'].items():
        for c in cols:
            if ('setpoint' in c and c != 'setpoint_key') or c.startswith('target_value'):
                bad.append(f'{tid}.{c}')
            if c.startswith('predicted_') and tid != 'FACT-017':
                bad.append(f'{tid}.{c}')
            if c.startswith('decision_') and not c.endswith(('_id', '_key')) and tid != 'FACT-018':
                bad.append(f'{tid}.{c}')
    add('V-08', 'Value classes not mixed', len(bad), 'setpoints only in Dim_Environmental_Setpoint, predictions only in FACT-017, decisions only in FACT-018' + (f'; found {bad}' if bad else ''))

    # V-09 physical limits
    r = _q(con, """SELECT COUNT(*) n FROM Fact_Environment e JOIN Dim_Environmental_Parameter p ON p.environmental_parameter_key = e.parameter_key
                   WHERE e.actual_value < p.physical_min OR e.actual_value > p.physical_max""").n[0]
    ne = _q(con, 'SELECT COUNT(*) n FROM Fact_Environment').n[0]
    add('V-09', 'Physical limits', r, f'{r} of {ne:,} environment readings outside physical range')

    # V-10 synthetic flag
    runs = set(_q(con, 'SELECT simulation_run_id FROM Simulation_Run').simulation_run_id)
    bad = 0; checked = 0
    for tid, t in names.items():
        cols = [c[1] for c in con.execute(f'PRAGMA table_info({t})')]
        if 'data_class' not in cols:
            continue
        checked += 1
        n = con.execute(f"SELECT COUNT(*) FROM {t} WHERE data_class <> 'SYNTHETIC' OR simulation_run_id IS NULL").fetchone()[0]
        ids = {x[0] for x in con.execute(f'SELECT DISTINCT simulation_run_id FROM {t}')}
        bad += n + len(ids - runs)
    add('V-10', 'Synthetic flag', bad, f'{checked} tables checked: every row SYNTHETIC with a run ID listed in Simulation_Run')

    # V-11 keys resolve
    misses = []
    nfk = 0
    for tid, fks in SCHEMA['fk'].items():
        t = names.get(tid)
        if t is None:
            continue
        cols = [c[1] for c in con.execute(f'PRAGMA table_info({t})')]
        if not con.execute(f'SELECT 1 FROM {t} LIMIT 1').fetchone():
            continue
        for f, ref in fks.items():
            rt = names.get(ref)
            if f not in cols or rt is None or rt == t:
                continue
            rcols = [c[1] for c in con.execute(f'PRAGMA table_info({rt})')]
            if ref == 'FACT-018':
                rk = 'decision_id'
            elif f == 'date_key' and ref == 'DIM-001':
                rk = 'date_key'
            elif f in ('dq_flag_code', 'simulation_run_id'):
                rk = f
            else:
                rk = rcols[0]
            nfk += 1
            n = con.execute(f'SELECT COUNT(*) FROM {t} WHERE {f} IS NOT NULL AND {f} NOT IN (SELECT {rk} FROM {rt})').fetchone()[0]
            if n:
                misses.append(f'{t}.{f}: {n}')
    add('V-11', 'Keys resolve', len(misses), f'{nfk} foreign keys checked' + (f'; unresolved: {misses[:8]}' if misses else '; all resolve'))

    # V-12 sales within stock
    s = _q(con, """SELECT s.date_key, l.hub_id, s.product_key, SUM(s.quantity) q FROM Fact_Sales s
                   JOIN Dim_Location l ON l.location_key = s.location_key GROUP BY 1, 2, 3""")
    w = _q(con, 'SELECT warehouse_key, warehouse_id FROM Dim_Warehouse')
    pv2 = pv.merge(w[~w.warehouse_id.str.endswith('-SHIP')], on='warehouse_key')     # sales leave the logistics center, not the shipping warehouse
    pv2['hub2'] = pv2.warehouse_id.str[3:5]
    s['hub2'] = s.hub_id.str[:2]
    m = s.merge(pv2, on=['date_key', 'hub2', 'product_key'], how='left').dropna(subset=['open'])
    bad = int((m.q > m.open + m.RECEIPT + 1e-9).sum())
    add('V-12', 'Sales within stock', bad, f'{len(m):,} hub-product-days: sales <= opening stock + receipts; {bad} over')

    # V-13 money consistent
    fx = P.FX_KRW_PER_USD
    bad = 0
    for t, loc, usd in (('Fact_Sales', 'sales_amount_local', 'sales_amount_usd'), ('Fact_Cost', 'amount_local', 'amount_usd'),
                        ('Fact_Intercompany_Transaction', 'amount_local', 'amount_usd')):
        bad += con.execute(f'SELECT COUNT(*) FROM {t} WHERE ABS({loc} / {fx} - {usd}) > 0.01 + 0.5 / {fx}').fetchone()[0]
    r = con.execute('''SELECT (SELECT COALESCE(SUM(amount_usd), 0) FROM Fact_Labor_Cost),
                       (SELECT COALESCE(SUM(amount_usd), 0) FROM Fact_Cost WHERE labor_cost_group_key IS NOT NULL)''').fetchone()
    bad += abs(r[0] - r[1]) > 0.01
    # consignment: what customers paid for consigned goods = what is credited to the producers; commission = its rate
    r = con.execute('''SELECT (SELECT COALESCE(SUM(sales_amount_local), 0) FROM Fact_Sales WHERE sale_basis = 'CONSIGNMENT')
                       + (SELECT COALESCE(SUM(net_amount_local), 0) FROM Fact_POS_Sales WHERE sale_basis = 'CONSIGNMENT'),
                       (SELECT COALESCE(SUM(t.amount_local), 0) FROM Fact_Intercompany_Transaction t JOIN Dim_Transaction_Type y
                        ON y.transaction_type_key = t.transaction_type_key WHERE y.transaction_type_code = 'CONS')''').fetchone()
    bad += abs(r[0] - r[1]) > 0.5
    r = con.execute('''SELECT SUM(CASE WHEN y.transaction_type_code = 'COMM' THEN t.amount_local ELSE 0 END),
                       SUM(CASE WHEN y.transaction_type_code = 'CONS' THEN t.amount_local * t.commission_rate_pct / 100.0 ELSE 0 END), COUNT(*)
                       FROM Fact_Intercompany_Transaction t JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key''').fetchone()
    bad += r[2] > 0 and abs(r[0] - r[1]) > r[2]   # each line is rounded to 1 KRW
    add('V-13', 'Money consistent', bad, f'amount_usd = amount_local / {fx} KRW per USD within rounding, in Sales, Cost and Intercompany; labour entries in Cost = Labor_Cost; consigned sales = amounts credited to producers, commission = its rate; {bad} off')

    # V-15 one owner on every fact row, and the company a row names is its owner's or its holder's
    bad = 0; rows = 0
    company = """SELECT p.party_key, COALESCE(p.legal_entity_key, q.legal_entity_key) ent FROM Dim_Party p LEFT JOIN Dim_Party q ON q.party_key = p.parent_party_key"""
    for tid in SCHEMA['fact_columns']:
        t = names[tid]; cols = SCHEMA['fact_columns'][tid]
        n, no = con.execute(f'SELECT COUNT(*), COALESCE(SUM(owner_party_key IS NULL), 0) FROM {t}').fetchone()
        rows += n; bad += no
        if 'legal_entity_key' in cols:
            hold = 'f.holder_party_key' if 'holder_party_key' in cols else 'NULL'
            bad += con.execute(f"""WITH c AS ({company}) SELECT COUNT(*) FROM {t} f LEFT JOIN c a ON a.party_key = f.owner_party_key LEFT JOIN c b ON b.party_key = {hold}
                                   WHERE f.legal_entity_key IS NOT NULL AND f.legal_entity_key <> COALESCE(a.ent, -1) AND f.legal_entity_key <> COALESCE(b.ent, -1)""").fetchone()[0]
    add('V-15', 'One owner on every row', bad, f'{rows:,} fact rows: owner filled, and a named company is the owner or the holder; {bad} wrong')

    # V-16 each product LOT balances in each warehouse, handover counts agree, and every sale pays the farming corporation that made its LOT
    lot = _q(con, 'SELECT warehouse_key, product_lot_key, date_key, movement_type, SUM(quantity_kg) q FROM Fact_Inventory WHERE product_lot_key IS NOT NULL GROUP BY 1, 2, 3, 4')
    lp = lot.pivot_table(index=['warehouse_key', 'product_lot_key', 'date_key'], columns='movement_type', values='q', aggfunc='sum').reindex(columns=['RECEIPT', 'ISSUE', 'ADJUST', 'SNAPSHOT']).fillna(0).reset_index()
    lp['bal'] = lp.RECEIPT - lp.ISSUE - lp.ADJUST
    g = lp.sort_values('date_key').groupby(['warehouse_key', 'product_lot_key'])
    first, last = int(lp.date_key.min()), int(lp.date_key.max())
    tot = g.agg(bal=('bal', 'sum'), rec=('RECEIPT', 'sum'), d0=('date_key', 'min'), d1=('date_key', 'max'), end=('SNAPSHOT', 'last')).reset_index()
    made = _q(con, 'SELECT product_lot_key, packed_date FROM Dim_Product_LOT'); made['made'] = made.packed_date.str.replace('-', '').astype(int)
    inside = tot.merge(made, on='product_lot_key'); inside = inside[inside.made >= first]      # LOTs made during the run; older stock has no opening row
    bad = int(((inside.bal - inside.end.where(inside.d1 == last, 0)).abs() > 0.15).sum())
    nolot = con.execute("SELECT COUNT(*) FROM Fact_Inventory WHERE product_lot_key IS NULL AND quantity_kg > 0").fetchone()[0]
    hand = con.execute("""SELECT COUNT(*) FROM Fact_Production_Supply s JOIN Dim_Product_LOT l ON l.product_lot_key = s.product_lot_key
                          WHERE s.boxes_handed_over <> s.boxes_accepted OR s.boxes_handed_over <> l.quantity_packed""").fetchone()[0]
    pay = con.execute("""SELECT COUNT(*) FROM Fact_Sales s LEFT JOIN Dim_Product_LOT l ON l.product_lot_key = s.product_lot_key
                         WHERE l.product_lot_key IS NULL OR (s.sale_basis = 'CONSIGNMENT' AND s.owner_party_key <> l.producer_party_key)""").fetchone()[0]
    add('V-16', 'Product LOT closed', bad + nolot + hand + pay, f'{len(inside):,} LOT-warehouse balances, {bad} off; {nolot} stock rows without a LOT; {hand} handovers that differ; {pay} sales whose owner is not the maker of the LOT')

    # V-17 a delivery ends with a signature, and the request leads to the plan
    sig = con.execute("""SELECT COUNT(*) FROM Fact_Logistics f LEFT JOIN Fact_Delivery_Receipt r ON r.shipment_id = f.shipment_id
                         WHERE r.receipt_id IS NULL OR COALESCE(r.accepted_boxes, 0) + COALESCE(r.refused_boxes, 0) <> COALESCE(f.boxes, 0)""").fetchone()[0]
    trip = con.execute("""SELECT COUNT(*) FROM Fact_Logistics f LEFT JOIN Fact_Delivery_Trip t ON t.trip_id = f.trip_id WHERE f.wave_key IS NOT NULL AND t.trip_id IS NULL""").fetchone()[0]
    req = con.execute("""SELECT COUNT(*) FROM Fact_Production_Plan p LEFT JOIN Fact_Production_Request r ON r.request_id = p.request_id WHERE r.request_id IS NULL""").fetchone()[0]
    add('V-17', 'Request and signature', sig + trip + req, f'{sig} shipments without a full signature; {trip} shipments of a wave without a trip; {req} plan lines without a request')

    # V-18 boxes lead to their shafts
    nb = con.execute('SELECT COUNT(DISTINCT box_id) FROM Fact_Box_Content').fetchone()[0]
    if not nb:
        out.append(('V-18', 'Box trace', 'SKIPPED', 'run with --boxes to write box content and scans'))
    else:
        w5 = con.execute('SELECT COUNT(*) FROM (SELECT box_id, SUM(weight_kg) w FROM Fact_Box_Content GROUP BY 1) WHERE ABS(w - 5) > 0.02').fetchone()[0]
        unit = con.execute('SELECT COUNT(*) FROM Fact_Box_Content c LEFT JOIN Fact_Harvest h ON h.harvest_unit_id = c.harvest_unit_id AND h.position_key = c.position_key WHERE h.harvest_sk IS NULL').fetchone()[0]
        twice = con.execute("SELECT COUNT(*) FROM (SELECT box_id FROM Fact_Box_Scan WHERE scan_step = 'HANDOVER' GROUP BY 1 HAVING COUNT(*) > 1)").fetchone()[0]
        cnt = con.execute("""SELECT COUNT(*) FROM (SELECT f.shipment_id, f.boxes, COUNT(b.box_id) n FROM Fact_Logistics f LEFT JOIN Fact_Box_Scan b ON b.shipment_id = f.shipment_id AND b.scan_step = 'HANDOVER'
                             WHERE f.order_id IS NOT NULL GROUP BY 1, 2) WHERE n <> boxes""").fetchone()[0]
        lost = con.execute("""SELECT COUNT(*) FROM Fact_Box_Scan b JOIN Dim_Product_LOT l ON l.product_lot_key = b.product_lot_key LEFT JOIN (SELECT DISTINCT box_id FROM Fact_Box_Content) c ON c.box_id = b.box_id
                              WHERE b.scan_step = 'HANDOVER' AND c.box_id IS NULL AND CAST(REPLACE(l.packed_date, '-', '') AS INTEGER) >= ?""", (first,)).fetchone()[0]
        add('V-18', 'Box trace', w5 + unit + twice + cnt + lost, f'{nb:,} boxes: {w5} not 5 kg; {unit} content rows without their harvest unit; {twice} boxes delivered twice; {cnt} shipments whose scans differ from the boxes; {lost} delivered boxes without content')

    # V-14 reproducible
    if repro is None:
        out.append(('V-14', 'Reproducible', 'SKIPPED', 'run with --check-repro to re-run a short copy twice and compare'))
    else:
        ok, detail = repro
        add('V-14', 'Reproducible', 0 if ok else 1, detail)
    con.close()
    return pd.DataFrame(out, columns=['check_id', 'check_name', 'result', 'detail'])


def reproducibility(master_dir, scenario, start, seed, days=14):
    from .engine import Sim

    def fp():
        s = Sim(master_dir, scenario=scenario, start=start, days=days, seed=seed).run(log=lambda x: None)
        res = {}
        for tid, t in s.T.items():
            df = t.frame(s.run_id).drop(columns=['loaded_at'])
            num = df.select_dtypes('number').sum().round(6)
            res[tid] = (len(df), tuple(num.values))
        return res
    a, b = fp(), fp()
    same = a == b
    return same, f'{days}-day copy run twice with seed {seed}: ' + ('identical row counts and totals in all ' + str(len(a)) + ' facts' if same else 'DIFFERENT results')
