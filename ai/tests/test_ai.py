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
from saessak_ai.safety import check                  # noqa: E402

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


BASE = dict(complement_pairs={frozenset(('GJ-01', 'NW-01'))}, approved_suppliers={1}, boms={'BOM-1'}, housed=True)
BAD = [('ALLOC', dict(crates=17, capacity_crates=16, crates_per_harvest_unit=1)), ('ALLOC', dict(crates=9, capacity_crates=16, crates_per_harvest_unit=8)),
       ('ENV', dict(setpoint=24, lower_limit=21, upper_limit=23)), ('TRANSFER', {'from': 'GJ-01', 'to': 'PJ-01', 'boxes': 1, 'surplus_boxes': 5}),
       ('TRANSFER', {'from': 'GJ-01', 'to': 'NW-01', 'boxes': 6, 'surplus_boxes': 5}), ('SHIP', dict(lines=[dict(boxes=3, kg_per_box=5, available_kg=10)])),
       ('ROUTE', dict(segregation_group='BREAD', vehicle_use='Fresh')), ('LC_WAVE', dict(segregation_group='BREAD', vehicle_use='Fresh')), ('LC_AMR_TASK', dict(segregation_group='BREAD')),
       ('AMR_INPUT', dict(hours=25)), ('PO_REORDER', dict(supplier_key=None)), ('STORE_REPL', dict(lines=[dict(cover_days=9, shelf_life_days=7)])),
       ('KITCH_PLAN', dict(bom_id='BOM-X')), ('FLOCK_RANGE', dict(range='OPEN')), ('FERT_BATCH', dict(hold_until_quality_pass=False)), ('OPEN_VALVE', {})]


@pytest.mark.parametrize('code,p', BAD)
def test_safety_gate_stops(code, p):
    assert check(code, p, BASE)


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
