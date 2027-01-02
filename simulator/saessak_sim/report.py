"""Results summary: reads the OLAP database and writes an Excel workbook."""
import sqlite3

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from . import params as P
from .finance import pnl_tables


SPROUT = "s.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG')"   # sprout boxes only; fertilizer sales are in Fact_Sales too


def _q(con, sql):
    return pd.read_sql_query(sql, con)


def hub_kpis(con):
    hubs = _q(con, 'SELECT location_key, hub_id, hub_name FROM Dim_Location')
    harv = _q(con, 'SELECT location_key, SUM(net_weight_kg) harvest_kg, SUM(crates_harvested) crates FROM Fact_Harvest GROUP BY 1')
    pack = _q(con, 'SELECT location_key, SUM(output_weight_kg) packed_kg, SUM(waste_kg) packing_waste_kg FROM Fact_Processing GROUP BY 1')
    orders = _q(con, """SELECT substr(m.market_id, 8, 2) hub2, SUM(o.ordered_qty) * 5.0 ordered_kg FROM Fact_Order o
                       JOIN Dim_Market m ON m.market_key = o.market_key GROUP BY 1""")
    sales = _q(con, "SELECT location_key, SUM(quantity) * 5.0 sold_kg, SUM(sales_amount_usd) sales_usd FROM Fact_Sales s WHERE s.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') GROUP BY 1")
    feed = _q(con, """SELECT substr(s.site_id, 6, 2) hub2, SUM(t.quantity_kg) expired_to_feed_kg FROM Fact_Intercompany_Transaction t
                     JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key
                     JOIN Dim_Site s ON s.site_key = t.from_site_key WHERE y.transaction_type_code IN ('FEED', 'RETURN') AND t.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') GROUP BY 1""")
    tin = _q(con, 'SELECT to_location_key location_key, SUM(shipped_boxes) * 5.0 transfer_in_kg FROM Fact_Inter_Hub_Transfer GROUP BY 1')
    tout = _q(con, 'SELECT from_location_key location_key, SUM(shipped_boxes) * 5.0 transfer_out_kg, SUM(transfer_cost_usd) transfer_cost_usd FROM Fact_Inter_Hub_Transfer GROUP BY 1')
    # hub production cost only: store, kitchen, sales and farm labour (layers 4 to 7) is left out
    cost = _q(con, """SELECT c.location_key, SUM(c.amount_usd) cost_usd FROM Fact_Cost c
                      LEFT JOIN Dim_Labor_Cost_Group g ON g.labor_cost_group_key = c.labor_cost_group_key
                      WHERE g.cost_layer IS NULL OR substr(g.cost_layer, 1, 1) IN ('1', '2', '3') GROUP BY 1""")
    df = hubs.copy()
    df['hub2'] = df.hub_id.str[:2]
    for x in (harv, pack, sales, tin, tout, cost):
        df = df.merge(x, on='location_key', how='left')
    for x in (orders, feed):
        df = df.merge(x, on='hub2', how='left')
    df = df.fillna(0)
    df['lost_sales_kg'] = df.ordered_kg - df.sold_kg
    df['fill_rate_pct'] = (100 * df.sold_kg / df.ordered_kg).where(df.ordered_kg > 0)
    df['kg_per_crate'] = (df.harvest_kg / df.crates).where(df.crates > 0)
    df['margin_usd'] = df.sales_usd - df.cost_usd
    cols = ['hub_id', 'hub_name', 'crates', 'harvest_kg', 'kg_per_crate', 'packed_kg', 'packing_waste_kg', 'ordered_kg', 'sold_kg',
            'lost_sales_kg', 'fill_rate_pct', 'expired_to_feed_kg', 'transfer_in_kg', 'transfer_out_kg', 'transfer_cost_usd',
            'sales_usd', 'cost_usd', 'margin_usd']
    df = df[cols]
    tot = df.drop(columns=['hub_id', 'hub_name']).sum()
    tot['kg_per_crate'] = tot.harvest_kg / tot.crates if tot.crates else None
    tot['fill_rate_pct'] = 100 * tot.sold_kg / tot.ordered_kg if tot.ordered_kg else None
    tot['hub_id'] = 'NETWORK'; tot['hub_name'] = 'All 9 hubs'
    return pd.concat([df, tot.to_frame().T[cols]], ignore_index=True)


def daily(con):
    h = _q(con, 'SELECT date_key, SUM(net_weight_kg) harvest_kg FROM Fact_Harvest GROUP BY 1')
    o = _q(con, 'SELECT date_key, SUM(ordered_qty) * 5.0 ordered_kg FROM Fact_Order GROUP BY 1')
    s = _q(con, "SELECT date_key, SUM(quantity) * 5.0 sold_kg, SUM(sales_amount_usd) sales_usd FROM Fact_Sales s WHERE s.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') GROUP BY 1")
    st = _q(con, f"SELECT date_key, SUM(quantity_kg) closing_stock_kg FROM Fact_Inventory s WHERE movement_type = 'SNAPSHOT' AND {SPROUT} GROUP BY 1")
    t = _q(con, 'SELECT date_key, SUM(shipped_boxes) * 5.0 transfer_kg FROM Fact_Inter_Hub_Transfer GROUP BY 1')
    f = _q(con, """SELECT t.date_key, SUM(t.quantity_kg) expired_to_feed_kg FROM Fact_Intercompany_Transaction t
                  JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key WHERE y.transaction_type_code IN ('FEED', 'RETURN') AND t.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') GROUP BY 1""")
    df = h
    for x in (o, s, st, t, f):
        df = df.merge(x, on='date_key', how='outer')
    df = df.fillna(0).sort_values('date_key')
    df['lost_sales_kg'] = df.ordered_kg - df.sold_kg
    df.insert(0, 'date', pd.to_datetime(df.date_key.astype(int).astype(str)).dt.date)
    return df.drop(columns='date_key')


def hub_daily(con, hubs):
    h = _q(con, """SELECT h.date_key, l.hub_id, SUM(h.net_weight_kg) harvest_kg FROM Fact_Harvest h
                  JOIN Dim_Location l ON l.location_key = h.location_key GROUP BY 1, 2""")
    o = _q(con, """SELECT o.date_key, substr(m.market_id, 8, 2) || '-01' hub_id, SUM(o.ordered_qty) * 5.0 ordered_kg FROM Fact_Order o
                  JOIN Dim_Market m ON m.market_key = o.market_key GROUP BY 1, 2""")
    s = _q(con, """SELECT s.date_key, l.hub_id, SUM(s.quantity) * 5.0 sold_kg FROM Fact_Sales s
                  JOIN Dim_Location l ON l.location_key = s.location_key WHERE s.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') GROUP BY 1, 2""")
    df = h.merge(o, on=['date_key', 'hub_id'], how='outer').merge(s, on=['date_key', 'hub_id'], how='outer').fillna(0)
    df = df[df.hub_id.isin(hubs)]
    df['lost_sales_kg'] = df.ordered_kg - df.sold_kg
    df.insert(0, 'date', pd.to_datetime(df.date_key.astype(int).astype(str)).dt.date)
    return df.drop(columns='date_key').sort_values(['hub_id', 'date'])


def quality(con):
    return _q(con, """SELECT l.hub_id, m.module_class, g.grade_code, COUNT(*) lots, ROUND(AVG(q.defect_rate_pct), 2) avg_defect_pct
                     FROM Fact_Quality_Inspection q JOIN Dim_Module m ON m.module_key = q.module_key
                     JOIN Dim_Facility f ON f.facility_key = m.facility_key JOIN Dim_Location l ON l.location_key = f.location_key
                     JOIN Dim_Quality_Grade g ON g.quality_grade_key = q.grade_key
                     GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""")


def recipes(con):
    return _q(con, """SELECT variety_id, recipe_version, COUNT(*) lots, SUM(crates) crates, ROUND(SUM(harvest_kg) / SUM(crates), 3) kg_per_crate,
                     ROUND(AVG(defect_rate_pct), 2) avg_defect_pct
                     FROM v_lot_outcome WHERE variety_id IN ('VAR-001', 'VAR-003') GROUP BY 1, 2 ORDER BY 1, 2""")


def transfers(con):
    return _q(con, """SELECT from_hub, to_hub, transfer_reason, SUM(boxes) boxes, SUM(boxes) * 5.0 kg, ROUND(SUM(cost_usd), 2) cost_usd
                     FROM v_transfers GROUP BY 1, 2, 3 ORDER BY kg DESC""")


def counts(con):
    tm = _q(con, 'SELECT table_id, table_name FROM _Table_Map')
    tm['rows'] = [con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in tm.table_name]
    return tm


def _format(path):
    wb = load_workbook(path)
    hdr = PatternFill('solid', start_color='1F4E79')
    for ws in wb.worksheets:
        start = 1
        for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 30)):
            if row[0].value in ('hub_id', 'date', 'check_id', 'table_id', 'from_hub', 'variety_id', 'Item', 'scenario_id', 'entity', 'year', 'model', 'event', 'item'):
                start = row[0].row
                break
        for c in ws[start]:
            if c.value is not None:
                c.font = Font(name='Arial', bold=True, color='FFFFFF'); c.fill = hdr
                c.alignment = Alignment(wrap_text=True, vertical='top')
        for row in ws.iter_rows():
            for c in row:
                if c.row != start:
                    c.font = Font(name='Arial', bold=c.font.bold)
                if isinstance(c.value, float):
                    c.number_format = '#,##0.00' if abs(c.value) < 100 else '#,##0'
        for i, col in enumerate(ws.columns, 1):
            w = max(len(str(c.value)) if c.value is not None else 0 for c in list(col)[:200])
            ws.column_dimensions[get_column_letter(i)].width = min(60, max(10, w + 2))
        ws.freeze_panes = ws.cell(row=start + 1, column=1)
    wb.save(path)


def floor5(con):
    """FACT-023 by module class: daily AMR groups, frames, finish time of the last placement and groups not placed before the next day's descent."""
    d = _q(con, '''SELECT m.module_class, f.date_key, f.module_key, COUNT(*) AS groups, SUM(f.frame_count) AS frames,
                          MAX(f.placed_ts) AS last_placed, SUM(f.result_code = 'LATE') AS late, AVG(f.wait_min) AS wait_min
                   FROM Fact_Bundle_Transfer f JOIN Dim_Module m USING (module_key) GROUP BY m.module_class, f.date_key, f.module_key''')
    if not len(d):
        return d
    t = pd.to_datetime(d.last_placed.str[:19])
    d['finish_h'] = t.dt.hour + t.dt.minute / 60 + (t.dt.normalize() - pd.to_datetime(d.date_key.astype(str))).dt.days * 24
    g = d.groupby('module_class').agg(module_days=('module_key', 'size'), groups_per_day=('groups', 'mean'), frames_per_day=('frames', 'mean'),
                                       last_placement_hour=('finish_h', 'mean'), late_groups_per_day=('late', 'mean'), wait_min=('wait_min', 'mean')).reset_index()
    g['input_hours'] = g.last_placement_hour - P.INPUT_START_HOUR
    return g


def write_report(db_path, xlsx_path, run_info, checks, focus_hubs=None):
    con = sqlite3.connect(db_path)
    k = hub_kpis(con)
    info = pd.DataFrame([(a, b) for a, b in run_info.items()], columns=['Item', 'Value'])
    net = k[k.hub_id == 'NETWORK'].iloc[0]
    head = pd.DataFrame([
        ('Harvest (kg)', round(net.harvest_kg)), ('Average yield (kg per crate)', round(net.kg_per_crate, 3)),
        ('Ordered (kg)', round(net.ordered_kg)), ('Sold (kg)', round(net.sold_kg)), ('Fill rate (%)', round(net.fill_rate_pct, 2)),
        ('Lost sales (kg)', round(net.lost_sales_kg)), ('Expired, sold as feed (kg)', round(net.expired_to_feed_kg)),
        ('Inter-hub transfers (kg)', round(net.transfer_in_kg)), ('Sales (USD)', round(net.sales_usd)),
        ('Cost (USD)', round(net.cost_usd)), ('Sales minus cost (USD)', round(net.margin_usd)),
        ('Validation', f"{(checks.result == 'PASS').sum()} of {len(checks)} checks passed")], columns=['Item', 'Value'])
    with pd.ExcelWriter(xlsx_path, engine='openpyxl') as xw:
        pd.concat([info, pd.DataFrame([('', '')], columns=['Item', 'Value']), head]).to_excel(xw, sheet_name='Summary', index=False)
        k.round(3).to_excel(xw, sheet_name='Hub KPIs', index=False)
        daily(con).round(2).to_excel(xw, sheet_name='Network Daily', index=False)
        if focus_hubs:
            hub_daily(con, focus_hubs).round(2).to_excel(xw, sheet_name='Scenario Hubs Daily', index=False)
        transfers(con).to_excel(xw, sheet_name='Transfers', index=False)
        quality(con).to_excel(xw, sheet_name='Quality', index=False)
        _q(con, 'SELECT * FROM v_labor_cost_by_layer ORDER BY 1, 2, 3, 4, 5').to_excel(xw, sheet_name='Labour by Layer', index=False)
        recipes(con).to_excel(xw, sheet_name='Recipe Comparison', index=False)
        checks.to_excel(xw, sheet_name='Validation', index=False)
        days = int(str(run_info.get('Period', '(0 days)')).split('(')[-1].split()[0])
        es, el, st, eb = pnl_tables(db_path, days)
        es.round(0).to_excel(xw, sheet_name='Entity P&L', index=False)
        el.round(0).to_excel(xw, sheet_name='P&L Lines', index=False)
        st.round(0).to_excel(xw, sheet_name='Staged Opening', index=False)
        eb.to_excel(xw, sheet_name='P&L Basis', index=False)
        acc = ai_accuracy(con)
        if len(acc):
            acc.to_excel(xw, sheet_name='AI Accuracy', index=False)
        ev = events(con)
        if len(ev):
            ev.round(1).to_excel(xw, sheet_name='Events', index=False)
        f5 = floor5(con)
        if len(f5):
            f5.round(2).to_excel(xw, sheet_name='Floor-5 Input', index=False)
        counts(con).to_excel(xw, sheet_name='Table Rows', index=False)
        notes = pd.DataFrame([
            ('All rows are SYNTHETIC. Parameters marked PLACEHOLDER in saessak_sim/params.py have no project basis yet and need pilot data.',),
            (f'Money: 1 USD = {P.FX_KRW_PER_USD} KRW. Sales use the wholesale price. The producer owns the goods until they are sold; Saessak Holdings Korea keeps a commission of 15% (PLACEHOLDER, from the 85% in the Gongju P&L 2026-11-17).',),
            ('Cost covers production cash cost per crate (SS $4.35 from the unit cost analysis, CS PLACEHOLDER), electricity, water, maintenance and freight.',),
            ('Demand is set at 85% of network capacity and split by service area population (rule P-18), so it is not a market forecast.',),
            ('Seoul delivery-only customers are not simulated in this version.',)], columns=['Note'])
        notes.to_excel(xw, sheet_name='Notes', index=False)
    con.close()
    _format(xlsx_path)
    return k


def window_kpis(db_path, hubs, d0, d1):
    """Totals for the given hubs (all hubs if empty) between date keys d0 and d1 inclusive."""
    con = sqlite3.connect(db_path)
    hf = f"AND l.hub_id IN ({','.join(repr(h) for h in hubs)})" if hubs else ''
    mf = f"AND substr(m.market_id, 8, 2) IN ({','.join(repr(h[:2]) for h in hubs)})" if hubs else ''
    one = lambda sql: con.execute(sql).fetchone()[0] or 0.0
    r = dict(
        harvest_kg=one(f'SELECT SUM(net_weight_kg) FROM Fact_Harvest h JOIN Dim_Location l ON l.location_key = h.location_key WHERE date_key BETWEEN {d0} AND {d1} {hf}'),
        ordered_kg=one(f'SELECT SUM(ordered_qty) * 5.0 FROM Fact_Order o JOIN Dim_Market m ON m.market_key = o.market_key WHERE date_key BETWEEN {d0} AND {d1} {mf}'),
        sold_kg=one(f'SELECT SUM(quantity) * 5.0 FROM Fact_Sales s JOIN Dim_Location l ON l.location_key = s.location_key WHERE date_key BETWEEN {d0} AND {d1} {hf} AND {SPROUT}'),
        transfer_in_kg=one(f'SELECT SUM(shipped_boxes) * 5.0 FROM Fact_Inter_Hub_Transfer t JOIN Dim_Location l ON l.location_key = t.to_location_key WHERE date_key BETWEEN {d0} AND {d1} {hf}'),
        expired_to_feed_kg=one(f"""SELECT SUM(t.quantity_kg) FROM Fact_Intercompany_Transaction t JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key
                                JOIN Dim_Site st ON st.site_key = t.from_site_key JOIN Dim_Location l ON l.location_key = st.location_key
                                WHERE y.transaction_type_code IN ('FEED', 'RETURN') AND t.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') AND date_key BETWEEN {d0} AND {d1} {hf}"""))
    con.close()
    r['lost_sales_kg'] = r['ordered_kg'] - r['sold_kg']
    r['fill_rate_pct'] = 100 * r['sold_kg'] / r['ordered_kg'] if r['ordered_kg'] else None
    return r


def ai_accuracy(con):
    out = []
    d = _q(con, """SELECT p.date_key, p.market_key, p.product_key, p.horizon_days, p.predicted_value pv, p.lower_bound lo, p.upper_bound hi
                   FROM Fact_AI_Prediction p JOIN Dim_Prediction_Type t ON t.prediction_type_key = p.prediction_type_key
                   WHERE t.prediction_type_code = 'DEMAND'""")
    if len(d):
        o = _q(con, 'SELECT date_key, market_key, product_key, SUM(ordered_qty) * 5.0 act FROM Fact_Order GROUP BY 1, 2, 3')
        dd = pd.to_datetime(d.date_key.astype(str)) + pd.to_timedelta(d.horizon_days, unit='D')
        d['target'] = dd.dt.strftime('%Y%m%d').astype(int)
        m = d.merge(o, left_on=['target', 'market_key', 'product_key'], right_on=['date_key', 'market_key', 'product_key'])
        m = m[m.act > 0]
        for hz, g in m.groupby('horizon_days'):
            out.append(dict(model='Demand forecaster', target=f'Daily orders per service area and product, {hz} day(s) ahead', predictions=len(g),
                            mape_pct=round(100 * ((g.pv - g.act).abs() / g.act).mean(), 2),
                            bias_pct=round(100 * (g.pv.sum() / g.act.sum() - 1), 2),
                            interval_coverage_pct=round(100 * ((g.act >= g.lo) & (g.act <= g.hi)).mean(), 1)))
    y = _q(con, """SELECT p.lot_key, t.prediction_type_code typ, p.predicted_value pv, p.lower_bound lo, p.upper_bound hi FROM Fact_AI_Prediction p
                   JOIN Dim_Prediction_Type t ON t.prediction_type_key = p.prediction_type_key WHERE t.prediction_type_code IN ('YIELD', 'QUALITY')""")
    if len(y):
        a = _q(con, 'SELECT lot_key, SUM(net_weight_kg) / SUM(crates_harvested) act FROM Fact_Harvest GROUP BY 1')
        m = y[y.typ == 'YIELD'].merge(a, on='lot_key')
        if len(m):
            out.append(dict(model='LOT yield predictor', target='kg per crate, predicted at the end of the dark stage', predictions=len(m),
                            mape_pct=round(100 * ((m.pv - m.act).abs() / m.act).mean(), 2), bias_pct=round(100 * (m.pv.mean() / m.act.mean() - 1), 2),
                            interval_coverage_pct=round(100 * ((m.act >= m.lo) & (m.act <= m.hi)).mean(), 1)))
        q = _q(con, 'SELECT lot_key, defect_rate_pct act FROM Fact_Quality_Inspection')
        m = y[y.typ == 'QUALITY'].merge(q, on='lot_key')
        if len(m):
            out.append(dict(model='Defect rate predictor', target='Inspection defect rate %, predicted at the end of the dark stage', predictions=len(m),
                            mape_pct=None, bias_pct=round(float((m.pv - m.act).mean()), 3), interval_coverage_pct=round(100 * ((m.act >= m.lo) & (m.act <= m.hi)).mean(), 1),
                            mae_points=round(float((m.pv - m.act).abs().mean()), 3)))
    dec = _q(con, """SELECT t.decision_type_code, a.model_name, t.executor_layer, COUNT(*) n FROM Fact_AI_Decision d
                     JOIN Dim_Decision_Type t ON t.decision_type_key = d.decision_type_key JOIN Dim_AI_Model a ON a.ai_model_key = d.model_key
                     GROUP BY 1, 2, 3""")
    for r in dec.itertuples():
        out.append(dict(model=r.model_name, target=f'{r.decision_type_code} decisions written to Fact_AI_Decision (executed by {r.executor_layer})',
                        predictions=int(r.n)))
    oth = _q(con, """SELECT t.prediction_type_code, a.model_name, COUNT(*) n FROM Fact_AI_Prediction p
                     JOIN Dim_Prediction_Type t ON t.prediction_type_key = p.prediction_type_key JOIN Dim_AI_Model a ON a.ai_model_key = p.model_key
                     WHERE t.domain_area NOT IN ('Production', 'Distribution') OR t.prediction_type_code IN ('ON_TIME') GROUP BY 1, 2""")
    for r in oth.itertuples():
        out.append(dict(model=r.model_name, target=f'{r.prediction_type_code} forecasts written to Fact_AI_Prediction (downstream, accuracy not scored yet)',
                        predictions=int(r.n)))
    return pd.DataFrame(out)


def events(con):
    e = _q(con, 'SELECT entity_type, entity_id, event_name, event_ts, payload FROM Event_Log ORDER BY event_ts')
    if not len(e):
        return e
    import json as _j
    rows = []
    for r in e.itertuples():
        p = _j.loads(r.payload)
        d0 = pd.Timestamp(p['start']); d1 = d0 + pd.Timedelta(days=p['days'] - 1 + (9 if r.entity_type in ('Module HVAC outage', 'Weak seed lot') else 2))
        k0, k1 = int(d0.strftime('%Y%m%d')), int(d1.strftime('%Y%m%d'))
        h2 = p['hub'][:2]
        o = con.execute(f"SELECT SUM(o.ordered_qty) * 5.0 FROM Fact_Order o JOIN Dim_Market m ON m.market_key = o.market_key WHERE o.date_key BETWEEN {k0} AND {k1} AND substr(m.market_id, 8, 2) = '{h2}'").fetchone()[0] or 0
        sd = con.execute(f"SELECT SUM(s.quantity) * 5.0 FROM Fact_Sales s JOIN Dim_Location l ON l.location_key = s.location_key WHERE s.date_key BETWEEN {k0} AND {k1} AND l.hub_id = '{p['hub']}' AND {SPROUT}").fetchone()[0] or 0
        ti = con.execute(f"SELECT SUM(t.shipped_boxes) * 5.0 FROM Fact_Inter_Hub_Transfer t JOIN Dim_Location l ON l.location_key = t.to_location_key WHERE t.date_key BETWEEN {k0} AND {k1} AND l.hub_id = '{p['hub']}'").fetchone()[0] or 0
        rows.append(dict(event=r.entity_type, hub=p['hub'], target=r.entity_id, start=p['start'], days=p['days'], size=p['size'],
                         impact_window=f'{d0.date()} to {d1.date()}', ordered_kg=o, sold_kg=sd, lost_kg=o - sd,
                         fill_rate_pct=round(100 * sd / o, 2) if o else None, transfer_in_kg=ti))
    return pd.DataFrame(rows)


def compare(rows, xlsx_path):
    df = pd.DataFrame(rows)
    with pd.ExcelWriter(xlsx_path, engine='openpyxl') as xw:
        df.to_excel(xw, sheet_name='Scenario Comparison', index=False)
    _format(xlsx_path)
    return df
