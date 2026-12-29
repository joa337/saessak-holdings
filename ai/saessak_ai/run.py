"""One daily run: predict, decide, check, write to FACT-017 and FACT-018.

    python -m saessak_ai.run --db saessak_olap.sqlite --models models [--asof 2027-06-20] [--write]

Without --write nothing in the database changes. With --write the run adds its model versions
(DIM-501), its executions (DIM-506), predictions (FACT-017) and decisions (FACT-018). While the
models are in Development every decision is written as Pending, also the types that DIM-504 lets
run without approval. No command leaves this program.
"""
import argparse
import datetime as dt
import json
import sqlite3

import numpy as np
import pandas as pd

from .olap import Olap
from .plan import Planner
from .predict import Models
from .registry import DECISIONS, NAMES, OPT_TARGET, PREDICTIONS, VERSION
from .safety import check_plan


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, np.generic):
        x = x.item()
    return None if isinstance(x, float) and not np.isfinite(x) else x


def band(value, lower, upper):
    """DIM-505 band from the interval width: a narrow interval means high confidence."""
    if lower is None or not np.isfinite(lower) or abs(value) < 1e-9:
        return 'LOW'
    c = 100 * max(0.0, 1 - 2 * (upper - lower) / 2 / 1.645 / abs(value))
    return 'HIGH' if c >= 80 else 'MED' if c >= 60 else 'LOW'


KEYS = {'DEMAND': ['location_key', 'product_key', 'horizon'], 'LC_WORKLOAD': ['location_key', 'wave_key', 'horizon'],
        'INGR_USE': ['location_key', 'warehouse_key', 'material_key', 'horizon'], 'FERT_OUT': ['location_key', 'horizon']}


def daily(db_path, models, asof=None):
    db = Olap(db_path); m = Models(models)
    t = db.T - 1 if asof is None else int(db.day([asof])[0])
    if not 28 <= t < db.T:
        raise SystemExit(f'--asof must be at least 28 days after {db.first.date()} and not after {db.last.date()}')
    pl = Planner(db, m, t)
    P = pl.predict(); D = pl.decide(); ctx = pl.ctx()
    why = check_plan(D, ctx)
    checked = [(c, *r, w) for c, rows in D.items() for r, w in zip(rows, why[c])]
    return db, m, t, P, checked


def write(db, m, t, P, checked):
    d = db.date(t); dk = int(d.strftime('%Y%m%d')); now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    src = db.q('SELECT data_class c, simulation_run_id r FROM Fact_Harvest LIMIT 1').iloc[0]
    tail = dict(data_class=src.c, simulation_run_id=src.r, source_system='SAESSAK-AI', loaded_at=now)
    pt = db.cats('Dim_Prediction_Type', 'prediction_type_key', 'prediction_type_code'); cb = db.cats('Dim_Confidence_Level', 'confidence_level_key', 'confidence_band_code')
    ot = db.cats('Dim_Optimization_Target', 'optimization_target_key', 'optimization_code')
    dty = db.q('SELECT decision_type_key k, decision_type_code c FROM Dim_Decision_Type').set_index('c')
    v2p = db.dim('Dim_Product').dropna(subset=['variety_key']).set_index('variety_key').product_key
    p2v = {p: v for v, p in v2p.items()}
    mk = db.q("SELECT m.market_key, l.location_key FROM Dim_Market m JOIN Dim_Location l ON l.service_area_key = m.service_area_key WHERE m.market_type = 'Service area market'").set_index('location_key').market_key
    con = sqlite3.connect(db.path)
    cur = con.cursor()

    def insert(table, rows):
        if rows:
            c = list(rows[0]); cur.executemany(f"INSERT INTO {table} ({', '.join(c)}) VALUES ({', '.join('?' * len(c))})", [tuple(clean(r[k]) for k in c) for r in rows])

    def nxt(table, key):
        return (cur.execute(f'SELECT MAX({key}) FROM {table}').fetchone()[0] or 0) + 1
    try:
        if cur.execute("SELECT COUNT(*) FROM Dim_Model_Execution WHERE run_id LIKE ?", (f'AI-{dk}-%-{VERSION}',)).fetchone()[0]:
            raise SystemExit(f'A {VERSION} run for {dk} is already in this database; nothing written.')
        meta = {f"{PREDICTIONS[c]['model']}": (c, m.meta[c]) for c in PREDICTIONS}
        have = dict(cur.execute('SELECT model_id, ai_model_key FROM Dim_AI_Model').fetchall())
        data = m.meta['_data']; k = nxt('Dim_AI_Model', 'ai_model_key'); mkey = {}; new = []
        owner = {'MDL-ALLOC': 'DEMAND', 'MDL-TRANSFER': 'DEMAND', 'MDL-ENV': 'YIELD', 'MDL-AMR': 'DEMAND'}
        for name in NAMES:
            mid = f'{name}-{VERSION}'
            if mid not in have:
                c, mt = meta.get(name, (owner.get(name), None))
                alg = 'Planning rules on predictions' if mt is None else {'gradient_boosting': 'Gradient boosting', 'ridge': 'Ridge regression', 'logistic': 'Logistic regression'}.get(mt.get('champion'), 'Same-weekday mean' if mt['status'] == 'SIMPLE_RULE' else 'Not trained')
                new.append(dict(ai_model_key=k, model_id=mid, model_name=NAMES[name], prediction_type_key=pt[c], algorithm=alg, training_data_from=data['training_from'] if mt else None,
                                training_data_to=data['training_to'] if mt else None, training_dataset_id=data['training_run'] if mt else None, model_status='Development', valid_from=str(d.date()), valid_to='9999-12-31', is_current=1, **tail))
                have[mid] = k; k += 1
            mkey[name] = have[mid]
        insert('Dim_AI_Model', new)
        k = nxt('Dim_Model_Execution', 'model_execution_key'); run = {}; rows = []
        for name in NAMES:
            rows.append(dict(model_execution_key=k, run_id=f'AI-{dk}-{name[4:]}-{VERSION}', model_key=mkey[name], run_ts=now, input_cutoff_ts=f'{d.date()}T23:59:59Z', code_version=VERSION, run_status='Success', **tail))
            run[name] = k; k += 1
        insert('Dim_Model_Execution', rows)
        sk = nxt('Fact_AI_Prediction', 'ai_prediction_sk'); rows = []; ref = {}
        for c, T in P.items():
            name = PREDICTIONS[c]['model']
            for r in T.to_dict('records'):
                v = r.get('variety_key'); p = r.get('product_key', v2p.get(v) if v else None)
                ent = '-'.join(str(int(r[x])) for x in ('lot', 'store_key', 'menu_item_key', 'warehouse_key', 'material_key', 'flock_key', 'wave_key', 'zone_key', 'product_key') if x in r and not pd.isna(r[x]))
                rows.append(dict(ai_prediction_sk=sk, date_key=int(db.date(r['target_day']).strftime('%Y%m%d')), run_key=run[name], model_key=mkey[name], prediction_type_key=pt[c],
                                 confidence_band_key=cb[band(r['value'], r['lower'], r['upper'])], location_key=r['location_key'], module_key=r.get('module_key'), lot_key=r.get('lot'),
                                 variety_key=v or p2v.get(p), product_key=p, market_key=mk.get(r['location_key']) if c == 'DEMAND' else None, predicted_value=round(r['value'], 4),
                                 lower_bound=None if pd.isna(r['lower']) else round(r['lower'], 4), upper_bound=None if pd.isna(r['upper']) else round(r['upper'], 4), horizon_days=int(r['horizon']),
                                 feature_snapshot_id=f"{dk}-{c}-{ent or r['location_key']}"[:40], dq_flag_code='OK', **tail))
                if c in KEYS:
                    ref[(c, tuple(int(r[x]) for x in KEYS[c]))] = sk
                sk += 1
        insert('Fact_AI_Prediction', rows); n_p = len(rows)
        sk = nxt('Fact_AI_Decision', 'ai_decision_sk'); rows = []
        for i, (c, l, v, p, rf, mod, why) in enumerate(checked, 1):
            status = 'Rejected' if why else 'Pending'      # these models are in Development: a person decides everything
            pay = dict(p, **({'rejected_because': why} if why else {}))
            rows.append(dict(ai_decision_sk=sk, date_key=int(db.date(t + 1).strftime('%Y%m%d')), decision_ts=f'{d.date()}T23:59:59Z', decision_id=f'DEC-{dk}-V2-{i:06d}', run_key=run[DECISIONS[c]], model_key=mkey[DECISIONS[c]],
                             decision_type_key=dty.k[c], optimization_target_key=ot[OPT_TARGET.get(c, 'COST')], location_key=l, module_key=mod, position_key=None,
                             based_on_prediction_id=ref.get((rf[0], tuple(int(x) for x in rf[1]))) if rf else None, decision_value=float(v), decision_payload=json.dumps(clean(pay)),
                             approval_status=status, approved_by_key=None, execution_ref=None, expected_benefit_usd=None, dq_flag_code='OK', **tail))
            sk += 1
        insert('Fact_AI_Decision', rows)
        con.commit()
    except BaseException:
        con.rollback(); raise
    finally:
        con.close()
    return n_p, len(rows)


def main():
    ap = argparse.ArgumentParser(description='Saessak AI daily run')
    ap.add_argument('--db', required=True); ap.add_argument('--models', default='models'); ap.add_argument('--asof'); ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    db, m, t, P, checked = daily(a.db, a.models, a.asof)
    print(f'Cut-off {db.date(t).date()}   data class {m.meta["_data"]["data_class"]}')
    for c, T in P.items():
        print(f'  predict {c:12s} {len(T):6,d} rows   {m.meta[c]["status"]}')
    for c in PREDICTIONS:
        if c not in P:
            print(f'  predict {c:12s}      -        {m.meta[c]["status"]}: {m.meta[c].get("reason", "")}')
    for c in DECISIONS:
        x = [y for y in checked if y[0] == c]; r = [y for y in x if y[6]]
        print(f'  decide  {c:12s} {len(x):6,d} rows   stopped by the safety gate: {len(r)}' + (f' ({r[0][6]})' if r else ''))
    if a.write:
        print('Written: %d predictions, %d decisions' % write(db, m, t, P, checked))


if __name__ == '__main__':
    main()
