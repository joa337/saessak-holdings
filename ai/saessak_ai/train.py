"""Train every prediction model, choose a champion, test it, export it.

    python -m saessak_ai.train --db <training OLAP> --holdout <second OLAP> --out models

Split by time: train on the earliest target days, choose the model and size the interval on the
next block (validation), report on the last block (test). The holdout database is a separate run
the models never saw (different seed and season); it is scored, and can only hold a model back.
A model is released only if it beats the simple rule on validation and, for series, also on the unseen
run; otherwise the rule stays.
"""
import argparse
import json
import os
import time

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import features as F
from .olap import Olap, series
from .registry import HORIZONS, PREDICTIONS, VERSION

VALID_DAYS, TEST_DAYS = 30, 30
COVER = 0.90


def wape(y, p):
    return float(np.abs(y - p).sum() / max(1e-9, np.abs(y).sum()))


def regressors(n):
    leaf = max(20, min(400, n // 300))
    return {'gradient_boosting': HistGradientBoostingRegressor(max_iter=200, learning_rate=0.06, max_leaf_nodes=15, min_samples_leaf=leaf, l2_regularization=1.0, random_state=0),
            'ridge': make_pipeline(StandardScaler(), Ridge(alpha=10.0))}


def classifiers(n):
    return {'gradient_boosting': HistGradientBoostingClassifier(max_iter=80, learning_rate=0.05, max_leaf_nodes=7, min_samples_leaf=40, l2_regularization=5.0, random_state=0),
            'logistic': make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=2000))}


def conformal(err, q=COVER):
    """Half-width that covers a share q of unseen cases, from validation errors."""
    e = np.sort(np.abs(err)); k = min(len(e) - 1, int(np.ceil((len(e) + 1) * q)) - 1)
    return float(e[k])


def fit_series(db, hold, code, rule_only=False):
    hs = [h for h in HORIZONS[code] if h < db.T - F.LAG_DAYS - VALID_DAYS - TEST_DAYS]
    _, Y = series(db, code)
    if np.nanstd(Y) < 1e-9:
        return None, dict(status='NOT_TRAINABLE', reason=f'every value in the data is {np.nanmean(Y):g}; there is nothing to learn from', constant=float(np.nanmean(Y)))
    a, b = db.T - VALID_DAYS - TEST_DAYS, db.T - TEST_DAYS
    tr, va, te = F.series_set(db, code, hs, 0, a), F.series_set(db, code, hs, a, b), F.series_set(db, code, hs, b, db.T)
    # weight by size so that errors on large flows count as they do in operation
    w = np.sqrt(tr[2] / tr[2].mean())
    tr = (tr[0].astype(np.float32), *tr[1:])    # the exported file works in 32 bits; train on the same numbers
    scores, models = {'simple_rule': wape(va[1], va[3])}, {}
    for n, m in regressors(len(tr[1])).items():
        if n == 'ridge':
            m.fit(tr[0], tr[1] / tr[2], ridge__sample_weight=w)
        else:
            m.fit(tr[0], tr[1] / tr[2], sample_weight=w)
        models[n] = m
        scores[n] = wape(va[1], np.maximum(0, m.predict(va[0])) * va[2])
    best = 'simple_rule' if rule_only else min(scores, key=scores.get)

    def pred(s):
        return s[3] if best == 'simple_rule' else np.maximum(0, models[best].predict(s[0])) * s[2]
    # relative half-width per horizon
    pv = pred(va)
    half = {int(h): conformal(((va[1] - pv) / va[2])[va[4] == h]) for h in hs if (va[4] == h).sum() > 20}

    def score(s):
        if s is None:
            return None
        p = pred(s); r = dict(rows=len(s[1]), wape_model=wape(s[1], p), wape_simple_rule=wape(s[1], s[3]))
        hw = np.array([half.get(int(h), max(half.values())) for h in s[4]]) * s[2]
        r['interval_coverage'] = float(np.mean(np.abs(s[1] - p) <= hw + 1e-9))
        r['by_horizon'] = {int(h): [round(wape(s[1][s[4] == h], p[s[4] == h]), 4), round(wape(s[1][s[4] == h], s[3][s[4] == h]), 4)] for h in np.unique(s[4])}
        return r
    ho = F.series_set(hold, code, hs, 0, hold.T) if hold else None
    if best != 'simple_rule' and ho is not None and wape(ho[1], pred(ho)) >= wape(ho[1], ho[3]):
        m, meta = fit_series(db, hold, code, rule_only=True)      # release gate: a model that loses on the unseen run is not released
        meta['note'] = f'The trained model ({best}) won on validation but lost to the simple rule on the unseen run ({wape(ho[1], pred(ho)):.3f} against {wape(ho[1], ho[3]):.3f}), so the simple rule stays.'
        return m, meta
    return (None if best == 'simple_rule' else models[best]), dict(
        status='TRAINED' if best != 'simple_rule' else 'SIMPLE_RULE', metric='WAPE', champion=best, features=F.SERIES_FEATURES, horizons=hs, half_width=half,
        train_rows=len(tr[1]), validation=scores, test=score(te), holdout=score(ho))


def fit_lot(db, hold, code):
    X, y, g, e = F.lot_set(db, code)
    X = X.astype(np.float32)                    # the exported file works in 32 bits; train on the same numbers
    a, b = db.T - VALID_DAYS - TEST_DAYS, db.T - TEST_DAYS
    # a LOT belongs to a block by harvest day: its label is only known then
    tr, va, te = e < a, (e >= a) & (e < b), e >= b
    H = F.lot_set(hold, code) if hold else None
    meta = dict(status='TRAINED', features=F.LOT_FEATURES, train_rows=int(tr.sum()))
    if code == 'QUALITY':
        rate = {int(v): float(y[tr & (g == v)].mean()) for v in np.unique(g[tr])}
        base = lambda gg: np.array([rate.get(int(v), y[tr].mean()) for v in gg])
        ms = {n: m.fit(X[tr], y[tr]) for n, m in classifiers(tr.sum()).items()}
        val = {'simple_rule': average_precision_score(y[va], base(g[va]))} | {n: average_precision_score(y[va], m.predict_proba(X[va])[:, 1]) for n, m in ms.items()}
        best = max(ms, key=lambda n: val[n])
        sc = lambda X_, y_, g_: dict(rows=len(y_), event_rate=float(y_.mean()), auc_model=float(roc_auc_score(y_, ms[best].predict_proba(X_)[:, 1])),
                                     auc_simple_rule=float(roc_auc_score(y_, base(g_))), brier_model=float(np.mean((ms[best].predict_proba(X_)[:, 1] - y_) ** 2)),
                                     brier_simple_rule=float(np.mean((base(g_) - y_) ** 2)))
        meta |= dict(metric='AUC', simple_rule_table=rate)
    else:
        mean = {int(v): float(y[tr & (g == v)].mean()) for v in np.unique(g[tr])}
        base = lambda gg: np.array([mean.get(int(v), y[tr].mean()) for v in gg])
        # predict the ratio to the variety mean so that small and large crops share one model
        ms = {n: m.fit(X[tr], y[tr] / base(g[tr])) for n, m in regressors(tr.sum()).items()}
        val = {'simple_rule': wape(y[va], base(g[va]))} | {n: wape(y[va], m.predict(X[va]) * base(g[va])) for n, m in ms.items()}
        best = min(ms, key=lambda n: val[n])
        hw = conformal((y[va] - ms[best].predict(X[va]) * base(g[va])) / base(g[va]))

        def sc(X_, y_, g_):
            p = ms[best].predict(X_) * base(g_)
            return dict(rows=len(y_), wape_model=wape(y_, p), wape_simple_rule=wape(y_, base(g_)), interval_coverage=float(np.mean(np.abs(y_ - p) <= hw * base(g_))))
        meta |= dict(metric='WAPE', simple_rule_table=mean, half_width=hw)
    test, ho = sc(X[te], y[te], g[te]), sc(*H[:3]) if H else None
    # release gate: at least 1% better than the simple rule on validation and on the unseen run
    if code == 'QUALITY':
        beat = val[best] > 1.01 * val['simple_rule'] and (ho is None or ho['auc_model'] > 1.01 * ho['auc_simple_rule'])
    else:
        beat = val[best] < 0.99 * val['simple_rule'] and (ho is None or ho['wape_model'] < 0.99 * ho['wape_simple_rule'])
        if not beat:
            base_err = (y[va] - base(g[va])) / base(g[va])
            meta['half_width'] = conformal(base_err)
            meta['note'] = f'The trained model ({best}) was not at least 1% better than the variety mean, so the mean stays: what is left is random plant-to-plant variation.'
            for s_ in (test, ho):
                if s_:
                    s_['wape_model'] = s_['wape_simple_rule']; s_.pop('interval_coverage', None)
    meta |= dict(status='TRAINED' if beat else 'SIMPLE_RULE', champion=best if beat else 'simple_rule', validation={k: float(v) for k, v in val.items()}, test=test, holdout=ho)
    return ms[best] if beat else None, meta


def fit_zone(db, hold):
    X, y, last, t = F.zone_set(db)
    X = X.astype(np.float32)
    b = db.T - TEST_DAYS - VALID_DAYS
    tr, te = t < b, t >= b                      # too few events for a separate validation block; regularisation is fixed in advance
    m = classifiers(tr.sum())['logistic'].fit(X[tr], y[tr])

    def sc(X_, y_, last_):
        if y_.sum() in (0, len(y_)):
            return dict(rows=len(y_), events=int(y_.sum()))
        return dict(rows=len(y_), events=int(y_.sum()), event_rate=float(y_.mean()), auc_model=float(roc_auc_score(y_, m.predict_proba(X_)[:, 1])), auc_simple_rule=float(roc_auc_score(y_, last_)))
    r = dict(status='SIMPLE_RULE', metric='AUC', champion='simple_rule', features=F.ZONE_FEATURES, train_rows=int(tr.sum()), train_events=int(y[tr].sum()), test=sc(X[te], y[te], last[te]))
    if hold:
        H = F.zone_set(hold); r['holdout'] = sc(H[0], H[1], H[2])
    ok = [x for x in (r['test'], r.get('holdout')) if x and 'auc_model' in x]
    if r['train_events'] >= 30 and ok and all(x['auc_model'] > 1.01 * x['auc_simple_rule'] for x in ok):
        r |= dict(status='TRAINED', champion='logistic')
        return m, r
    r['note'] = f"Only {r['train_events']} results above the limit in the training period, and the trained model did not beat the simple rule. The rule stays: zones are ranked by their latest reading as a share of the action limit."
    return None, r


def export(model, n, path, classifier):
    from skl2onnx import to_onnx
    from skl2onnx.common.data_types import FloatTensorType
    opt = {id(model): {'zipmap': False}} if classifier else None
    o = to_onnx(model, initial_types=[('x', FloatTensorType([None, n]))], options=opt, target_opset=17)
    with open(path, 'wb') as f:
        f.write(o.SerializeToString())


def check_export(model, path, X, classifier):
    """The exported file must give the same answers as the trained model."""
    import onnxruntime as rt
    s = rt.InferenceSession(path, providers=['CPUExecutionProvider'])
    out = s.run(None, {'x': X.astype(np.float32)})
    X = X.astype(np.float32)
    p = out[1][:, 1] if classifier else out[0].ravel()
    q = model.predict_proba(X)[:, 1] if classifier else model.predict(X)
    return float(np.abs(p - q).max())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--db', required=True); ap.add_argument('--holdout'); ap.add_argument('--out', default='models'); ap.add_argument('--only')
    a = ap.parse_args()
    db = Olap(a.db); hold = Olap(a.holdout) if a.holdout else None
    os.makedirs(a.out, exist_ok=True)
    run = db.q('SELECT DISTINCT simulation_run_id r, data_class c FROM Fact_Harvest')
    path = os.path.join(a.out, 'metrics.json')
    M = json.load(open(path)) if a.only and os.path.exists(path) else {}
    M['_data'] = dict(version=VERSION, training_run=run.r.iloc[0], data_class=run.c.iloc[0], training_from=str(db.first.date()), training_to=str(db.last.date()),
                      holdout_run=hold.q('SELECT simulation_run_id r FROM Fact_Harvest LIMIT 1').r[0] if hold else None)
    for code, p in PREDICTIONS.items():
        if a.only and code not in a.only.split(','):
            continue
        t0 = time.time()
        model, meta = {'series': lambda: fit_series(db, hold, code), 'lot': lambda: fit_lot(db, hold, code), 'zone': lambda: fit_zone(db, hold)}[p['kind']]()
        meta['model_id'] = f"{p['model']}-{VERSION}"
        if model is not None:
            f = os.path.join(a.out, f"{meta['model_id']}.onnx"); clf = code in ('QUALITY', 'CONTAM'); n = len(meta['features'])
            export(model, n, f, clf)
            X = F.zone_set(db)[0] if code == 'CONTAM' else F.lot_set(db, code)[0][-3000:] if p['kind'] == 'lot' else F.series_set(db, code, meta['horizons'][:2], db.T - 5, db.T)[0]
            meta['file'] = os.path.basename(f); meta['export_max_difference'] = check_export(model, f, X, clf)
        M[code] = meta
        s = {k: {x: (round(v, 4) if isinstance(v, float) else v) for x, v in (meta.get(k) or {}).items() if x != 'by_horizon'} for k in ('validation', 'test', 'holdout')}
        print(f'{code:12s} {meta["status"]:13s} {meta.get("champion", "")}  {s}  export diff {meta.get("export_max_difference")}  {time.time() - t0:.0f} s', flush=True)
        with open(path, 'w') as f:
            json.dump(M, f, indent=1)


if __name__ == '__main__':
    main()
