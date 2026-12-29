"""Data for the public AI Experience page: one hub, 11 days, from a simulation the models never saw.

    python -m saessak_ai.demo --db <holdout OLAP> --tune <tuning OLAP> --models models --out ../assets/aidemo.json --check /tmp/check.json

The page runs the demand model and the same allocation, shipping and safety rules as plan.py and safety.py.
--check writes the answers of this package for the same days, so the page can be compared with them.
Everything in the file is SYNTHETIC: customers, orders, stock, harvests.
"""
import argparse
import json
import os

import numpy as np

from . import features as F
from .browser import trees
from .olap import Olap, panel
from .plan import Planner
from .predict import Models

HUB, FIRST, DAYS = 'GJ-01', 28, 11           # 28 days of history before, 32 days to the CS-02 harvest after
CLASSES = ('SS', 'CS-02')                     # the two modules of this hub


def orders(db, l, ps):
    return panel(db, db.q(f"""SELECT o.date_key, o.product_key, o.customer_key, SUM(o.ordered_qty) y FROM Fact_Order o WHERE o.location_key = {l}
                              AND o.product_key IN ({','.join(map(str, ps))}) GROUP BY 1, 2, 3"""), ['product_key', 'customer_key'], 'y', 0.0)


def half(db, m, l, ps):
    """90% half width as a share of the 28-day mean, for this hub's own series and for its single customers."""
    ent, Y = orders(db, l, ps); hub = np.column_stack([Y[:, (ent.product_key == p).to_numpy()].sum(1) for p in ps])
    out = []
    for A in (hub, Y):
        e = []
        for h in range(1, 8):
            for t in range(F.LAG_DAYS - 1, db.T - h):
                X, s, b = F.series_x(db, 'DEMAND', t, h, None, A); ok = np.isfinite(X).all(1) & np.isfinite(s)
                e.append(np.abs(np.maximum(0, m.raw('DEMAND', X[ok])) - A[t + h][ok] / s[ok]))
        out.append(round(float(np.quantile(np.concatenate(e), 0.9)), 4))
    return out


def main():
    ap = argparse.ArgumentParser()
    for x in ('db', 'tune', 'out', 'check'):
        ap.add_argument('--' + x, required=x != 'check')
    ap.add_argument('--models', default='models'); a = ap.parse_args()
    db = Olap(a.db); m = Models(a.models); D = m.meta['DEMAND']
    l = int(db.q(f"SELECT location_key k FROM Dim_Location WHERE hub_id = '{HUB}'").k[0])
    L = F.lots(db); S = L[(L.location_key == l) & L.module_class.isin(CLASSES)].reset_index(drop=True)
    X = F.lot_x(db, S, (S.s + F.DARK).to_numpy()).astype(np.float32)
    pack = db.q(f"SELECT date_key, product_key, SUM(output_weight_kg) / SUM(input_weight_kg) p FROM Fact_Processing WHERE location_key = {l} GROUP BY 1, 2")
    pack = {(int(t), int(p)): v for t, p, v in zip(db.day(pack.date_key), pack.product_key, pack.p)}
    prod = db.dim('Dim_Product', 'product_key', 'variety_key').dropna().set_index('variety_key').product_key
    vs = sorted(S.variety_key.unique()); cls = S.groupby('variety_key').module_class.first(); cyc = (S.e - S.s).groupby(S.variety_key).first(); ps = [int(prod[v]) for v in vs]
    vid = db.dim('Dim_Variety', 'variety_key', 'variety_id').set_index('variety_key').variety_id
    ent, Y = orders(db, l, ps); cs = sorted(ent.customer_key.unique()); pos = {(p, c): i for i, (p, c) in enumerate(zip(ent.product_key, ent.customer_key))}
    C = db.dim('Dim_Customer', 'customer_key', 'customer_id', 'customer_type').set_index('customer_key')
    num = lambda v: [int(z) for z in v]
    stock, moved, net, check = [], [], [], []
    cap = db.q(f"""SELECT m.module_class k, SUM(m.shaft_count) shafts, MIN(o.crates_per_harvest_unit) unit, MIN(o.shaft_capacity_crates_per_day) c FROM Dim_Module m JOIN Dim_Facility f ON f.facility_key = m.facility_key
                   JOIN Dim_Operating_Rule o ON o.module_class = m.module_class WHERE f.location_key = {l} GROUP BY 1""").set_index('k')
    for t in range(FIRST, db.T):
        if t < FIRST + DAYS:
            P = Planner(db, m, t); P.predict(); P.state(); A = {p['variety_key']: p for h, _, p, _, _ in P.alloc() if h == l and p['module_class'] in CLASSES}
            list(P.transfer()); ship = next(p for h, _, p, _, _ in P.ship() if h == l); boxes = {x['product']: x['boxes'] for x in ship['lines']}
            net.append([round(P._stays(l, p, int(cyc[v]) + 1), 4) for p, v in zip(ps, vs)]); moved.append([float(P.moved.get((l, p), 0)) for p in ps]); st = P.stock
            check.append(dict(t=t, crates=[A[v]['crates'] for v in vs], forecast=[A[v]['forecast_kg'] for v in vs], left=[A[v]['expected_surplus_kg'] for v in vs], buffer=[A[v]['buffer_kg'] for v in vs], y=[A[v]['expected_kg_per_crate'] for v in vs], k=[A[v]['capacity_scaled'] for v in vs], boxes=[boxes.get(f'PRD-{p:03d}-5KG', 0) for p in ps]))
        else:
            st = db.q(f"""SELECT i.product_key p, SUM(i.quantity_kg) kg FROM Fact_Inventory i JOIN Dim_Warehouse w ON w.warehouse_key = i.warehouse_key JOIN Dim_Site s ON s.site_key = w.site_key WHERE i.movement_type = 'SNAPSHOT'
                         AND w.warehouse_type = 'Logistics center' AND w.segregation_group = 'FRESH' AND s.location_key = {l} AND i.date_key = {int(db.date(t).strftime('%Y%m%d'))} GROUP BY 1""").set_index('p').kg
            st = {(l, p): v for p, v in st.items()}
        stock.append([float(st.get((l, p), 0)) for p in ps])
    tab = m.meta['YIELD']['simple_rule_table']
    lots = []
    for i, r in S.iterrows():
        if r.e <= FIRST or r.s > FIRST + DAYS:
            continue
        ok = np.isfinite(X[i, :11]).all()
        lots.append(dict(v=vs.index(r.variety_key), s=int(r.s), e=int(r.e), n=int(r.crate_count), x=[float(str(z)) for z in X[i, :11]] if ok else None,
                         y=round(float(r.yield_kg), 4), p=round(pack[(int(r.e), int(prod[r.variety_key]))], 4)))
    tune = Olap(a.tune)
    out = dict(notice='SYNTHETIC simulation, not a real farm. Customers and orders are invented.', run=db.q('SELECT simulation_run_id r FROM Fact_Order LIMIT 1').r[0], hub=HUB, first_date=str(db.first.date()), first=FIRST, days=DAYS,
               varieties=[vid[v] for v in vs], module=[cls[v] for v in vs], cycle=num(cyc[v] for v in vs), modules={k: dict(shafts=int(cap.shafts[k]), unit=int(cap.unit[k]), capacity=int(cap.shafts[k] * cap.c[k])) for k in CLASSES}, mean=[tab[str(v)] for v in vs], customers=[[C.customer_id[c], C.customer_type[c]] for c in cs],
               orders=[[num(Y[:, pos[(p, c)]]) if (p, c) in pos else None for c in cs] for p in ps], stock=stock, moved=moved, network_left=net, lots=lots,
               buffer=D['half_width'], range={k: half(tune, m, l, [p for v, p in zip(vs, ps) if cls[v] == k]) for k in CLASSES}, demand=trees(os.path.join(a.models, D['file'])))
    with open(a.out, 'w') as f:
        json.dump(out, f, separators=(',', ':'))
    if a.check:
        json.dump(check, open(a.check, 'w'), default=float)
    print(a.out, os.path.getsize(a.out), out['range'], len(lots))


if __name__ == '__main__':
    main()
