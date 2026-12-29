"""Run: SAESSAK_DB=<simulated OLAP database> python -m pytest ai/tests"""
import json
import os
import shutil
import sqlite3
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__)); AI = os.path.dirname(HERE)
sys.path[:0] = [AI, os.path.join(os.path.dirname(AI), 'simulator')]
from saessak_ai import features as F, registry as R  # noqa: E402
from saessak_ai.olap import Olap, series             # noqa: E402
from saessak_ai.run import daily, write              # noqa: E402
from saessak_ai.safety import check, check_plan      # noqa: E402

DB = os.environ.get('SAESSAK_DB'); MODELS = os.path.join(AI, 'models')
need_db = pytest.mark.skipif(not DB, reason='SAESSAK_DB not set')


@pytest.fixture(scope='module')
def db():
    return Olap(DB)


@need_db
@pytest.mark.parametrize('code', list(R.HORIZONS))
def test_series_features_ignore_the_future(db, code):
    ent, Y = series(db, code); t, h = 35, R.HORIZONS[code][-1]
    Z = Y.copy(); Z[t + 1:] = 1e9
    a, b = F.series_x(db, code, t, h, ent, Y), F.series_x(db, code, t, h, ent, Z)
    for x, y in zip(a, b):
        np.testing.assert_array_equal(x, y)


@need_db
def test_lot_features_ignore_the_future(db):
    L = F.lots(db); t = 30
    L = L[(L.s >= 0) & (L.s + 3 <= t) & (L.e > t)]; cut = np.full(len(L), t)
    a = F.lot_x(db, L, cut)
    env = F._environment(db); keep = {k: v.copy() for k, v in env.items()}
    try:
        for v in env.values():
            v[:, :, t + 1:] = 1e9
        np.testing.assert_array_equal(a, F.lot_x(db, L, cut))
    finally:
        db._cache['env'] = keep


@need_db
def test_zone_features_ignore_the_future(db):
    t = 35; a = F.zone_x(db, t)[1]
    z, E, Q, tested, B = F._zones(db)
    db._cache['zones'] = (z, *[np.where(np.arange(db.T)[:, None] > t, 1, x) for x in (E, Q, tested.astype(bool), B)])
    try:
        np.testing.assert_array_equal(a, F.zone_x(db, t)[1])
    finally:
        db._cache['zones'] = (z, E, Q, tested, B)


BASE = dict(complement_pairs={frozenset(('GJ-01', 'NW-01'))}, approved_suppliers={1}, boms={'BOM-1'}, housed=True, capacity={(1, 'SS'): 16.0}, unit={'SS': 8}, variety_class={1: 'SS', 2: 'SS'},
            module_recipe={'M1': 1}, setpoint_limits={(1, 3, 'TEMP'): (21.0, 23.0)}, box_kg={'P1': 5.0}, spare_kg={('GJ-01', 'P1'): 25.0}, available_kg={(1, 'P1'): 10.0},
            waves={'W-F': ('FRESH', 'Fresh'), 'W-B': ('BREAD', 'Bread')}, amr_rows=5, amr_cycle_min=8.0, store_use={(1, 'P1'): (1.0, 0.0)}, shelf_life={'P1': 7.0})
A = lambda n, v=1: dict(module_class='SS', variety_key=v, crates=n)
S = lambda x, **k: dict(module='M1', stage_key=3, parameter='TEMP', setpoint=x, **k)
M = lambda n, to='NW-01', **k: {'from': 'GJ-01', 'to': to, 'product': 'P1', 'boxes': n, **k}
W = lambda w, g, v, **k: dict(wave=w, segregation_group=g, vehicle_use=v, lines=1, kg=1.0)
GOOD = [('ALLOC', A(16)), ('ENV', S(23)), ('TRANSFER', M(5)), ('SHIP', dict(lines=[dict(product='P1', boxes=2)])), ('ROUTE', W('W-B', 'BREAD', 'Bread')), ('LC_WAVE', W('W-F', 'FRESH', 'Fresh')),
        ('LC_AMR_TASK', W('W-F', 'FRESH', 'Fresh')), ('AMR_INPUT', dict(order=[dict(shafts=900)])), ('PO_REORDER', dict(supplier_key=1, qty=1.0)), ('STORE_REPL', dict(store_key=1, lines=[dict(item='P1', qty=7.0)])),
        ('KITCH_PLAN', dict(bom_id='BOM-1', qty=1.0)), ('FLOCK_RANGE', dict(range='HOUSED')), ('FERT_BATCH', dict(hold_until_quality_pass=True, output_kg=1.0))]
BAD = [('ALLOC', A(24)), ('ALLOC', A(9)), ('ALLOC', A(-8)), ('ALLOC', A(float('nan'))), ('ALLOC', dict(A(24), capacity_crates=1e9)), ('ALLOC', A(8, v=9)), ('ENV', S(24)), ('ENV', S(40, lower_limit=0, upper_limit=99)),
       ('ENV', dict(S(22), module='M9')), ('TRANSFER', M(1, to='PJ-01')), ('TRANSFER', M(6)), ('TRANSFER', M(6, surplus_boxes=99)), ('SHIP', dict(lines=[dict(product='P1', boxes=3, kg_per_box=5, available_kg=999)])),
       ('SHIP', dict(lines=[dict(product='P1', boxes=2), dict(product='P1', boxes=1)])), ('SHIP', dict(lines=[dict(product='P1', boxes=-1)])), ('ROUTE', W('W-B', 'BREAD', 'Fresh')), ('LC_WAVE', W('W-B', 'FRESH', 'Fresh')),
       ('LC_AMR_TASK', W('W-B', 'BREAD', 'Bread')), ('AMR_INPUT', dict(order=[dict(shafts=901)], hours=1)), ('PO_REORDER', dict(supplier_key=None, qty=1.0)),
       ('STORE_REPL', dict(store_key=1, lines=[dict(item='P1', qty=9.0, cover_days=1, shelf_life_days=99)])), ('KITCH_PLAN', dict(bom_id='BOM-X', qty=1.0)), ('FLOCK_RANGE', dict(range='OPEN')),
       ('FERT_BATCH', dict(hold_until_quality_pass=False, output_kg=1.0)), ('OPEN_VALVE', {})]


@pytest.mark.parametrize('code,p', BAD)
def test_safety_gate_stops(code, p):
    """Several of these state a wider limit in the proposal itself; the gate must not believe it."""
    assert check(code, p, BASE, 1)


@pytest.mark.parametrize('code,p', GOOD)
def test_safety_gate_lets_through(code, p):
    assert check(code, p, BASE, 1) == ''


def test_safety_gate_adds_up_shared_limits():
    day = lambda *n: check_plan({'ALLOC': [(1, x, A(x, v)) for v, x in enumerate(n, 1)]}, BASE)['ALLOC']
    assert day(8, 8) == ['', ''] and all(day(16, 8))
    assert all(check_plan({'TRANSFER': [(1, 3, M(3)), (1, 3, M(3))]}, BASE)['TRANSFER'])


@need_db
def test_edited_plan_is_stopped_with_real_limits(db):
    from saessak_ai.plan import Planner
    from saessak_ai.predict import Models
    P = Planner(db, Models(MODELS), 35); P.predict(); D = P.decide(); ctx = P.ctx()
    assert not any(any(w) for w in check_plan(D, ctx).values())                 # what the planners propose passes
    hub, cls = D['ALLOC'][0][0], D['ALLOC'][0][2]['module_class']; cap = ctx['capacity'][(hub, cls)]; u = ctx['unit'][cls]
    rows = [r for r in D['ALLOC'] if r[0] == hub and r[2]['module_class'] == cls]; n = int(cap * .75) // u * u
    assert all(check_plan({'ALLOC': [(hub, n, dict(r[2], crates=n, capacity_crates=1e9)) for r in rows]}, ctx)['ALLOC'])


@need_db
def test_environment_rule_leaves_noise_alone(db):
    """Deviations that do not last must not move a setpoint; the ones that do are corrected only by the share that lasts."""
    from saessak_ai.plan import ENV_MIN_LASTS, Planner
    from saessak_ai.predict import Models
    P = Planner(db, Models(MODELS), 35); rows = [r[2] for r in P.env()]
    assert all(ENV_MIN_LASTS <= p['share_that_lasts'] <= 1 and p['lower_limit'] <= p['setpoint'] <= p['upper_limit'] for p in rows)
    W, X = P._climate(); rng = np.random.default_rng(0); half = ((W.upper_limit - W.lower_limit) / 2).to_numpy()[:, None]
    P._climate = lambda: (W, W.target_value.to_numpy()[:, None] + rng.normal(0, .8, X.shape) * half)
    assert not list(P.env())                                                    # pure day-to-day noise


def test_every_decision_type_has_a_gate():
    assert {c for c, _ in BAD} - {'OPEN_VALVE'} == set(R.DECISIONS)


@need_db
def test_daily_run_writes_valid_rows(tmp_path):
    p = tmp_path / 'olap.sqlite'; shutil.copy(DB, p)
    schema = json.load(open(os.path.join(os.path.dirname(AI), 'simulator', 'saessak_sim', 'schema.json')))
    db, m, t, P, D = daily(str(p), MODELS)
    n = write(db, m, t, P, D); con = sqlite3.connect(p); one = lambda q: con.execute(q).fetchone()[0]
    assert (one('SELECT COUNT(*) FROM Fact_AI_Prediction'), one('SELECT COUNT(*) FROM Fact_AI_Decision')) == n
    assert one('SELECT COUNT(DISTINCT decision_type_key) FROM Fact_AI_Decision') == 13
    assert one('SELECT COUNT(DISTINCT prediction_type_key) FROM Fact_AI_Prediction') == 10       # ON_TIME cannot be trained yet
    assert one("SELECT COUNT(*) FROM Fact_AI_Decision WHERE approval_status NOT IN ('Pending', 'Rejected')") == 0
    assert one('SELECT COUNT(*) FROM (SELECT decision_id FROM Fact_AI_Decision GROUP BY 1 HAVING COUNT(*) > 1)') == 0
    assert one('SELECT COUNT(*) FROM Fact_AI_Prediction WHERE lower_bound > predicted_value OR upper_bound < predicted_value') == 0
    assert one('SELECT MAX(LENGTH(decision_id)) FROM Fact_AI_Decision') <= 40 and one('SELECT MAX(LENGTH(feature_snapshot_id)) FROM Fact_AI_Prediction') <= 40
    assert one('SELECT COUNT(*) FROM Fact_Control_Event WHERE decision_id IS NOT NULL') == 0     # nothing reaches a controller
    for f in ('FACT-017', 'FACT-018'):
        assert [r[1] for r in con.execute(f"PRAGMA table_info({schema['fact_names'][f]})")] == schema['fact_columns'][f]
    from saessak_sim.validate import run_checks
    c = run_checks(str(p))
    assert set(c.result) <= {'PASS', 'SKIPPED'}, c[c.result == 'FAIL']
    with pytest.raises(SystemExit):
        write(db, m, t, P, D)                                                                    # the same day is never written twice


def test_every_type_is_explained():
    from saessak_ai.explain import DECISION, PREDICTION, SIMPLE
    from saessak_ai.registry import DECISIONS, PREDICTIONS
    assert set(DECISION) == set(DECISIONS) and set(PREDICTION) == set(PREDICTIONS)
    assert {d for p in PREDICTION.values() for d in p['used_by']} <= set(DECISIONS)
    meta = json.load(open(os.path.join(MODELS, 'metrics.json')))
    assert {c for c in PREDICTIONS if meta[c]['status'] == 'SIMPLE_RULE'} == set(SIMPLE)
