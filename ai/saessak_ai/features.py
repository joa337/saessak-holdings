"""Features. The one rule: nothing dated after the cut-off day may enter (DIM-506 input_cutoff_ts)."""
import numpy as np
import pandas as pd

from .olap import series

LAG_DAYS = 28
SERIES_FEATURES = ['horizon', 'target_weekday', 'last', 'mean_3', 'mean_7', 'mean_14', 'same_weekday', 'same_weekday_last', 'trend', 'cv', 'flock_age_weeks']


# ------------------------------------------------------------------ series (demand, store, kitchen, poultry, fertilizer, logistics)
def series_x(db, code, t, h, ent=None, Y=None):
    """Features for every entity, standing at the end of day t and predicting day t + h.

    Everything is divided by the entity's own 28-day mean, so one model serves all hubs,
    including a hub that opens later. Returns X, scale, baseline (in original units).
    """
    if Y is None:
        ent, Y = series(db, code)
    H = Y[t - LAG_DAYS + 1:t + 1]                       # only days <= t
    with np.errstate(all='ignore'):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            m = np.nanmean(H, 0); sd = np.nanstd(H, 0)
            m3 = np.nanmean(H[-3:], 0); m7 = np.nanmean(H[-7:], 0); m14 = np.nanmean(H[-14:], 0)
            last = H[-1]
            same = [t + h - 7 * k for k in range(1, 12) if t + h - 7 * k <= t and t + h - 7 * k > t - LAG_DAYS]
            sw = np.nanmean(Y[same], 0); sl = Y[same[0]]
    scale = np.where(m > 1e-6, m, np.nan)
    n = Y.shape[1]
    extra = np.zeros(n)
    if code == 'EGG_LAY':                               # flock age is known in advance
        hatch = db.dim('Dim_Flock', 'flock_key', 'hatch_date').set_index('flock_key').hatch_date
        extra = (t + h - db.day(ent.flock_key.map(hatch))) / 7.0
    X = np.column_stack([np.full(n, h, float), np.full(n, db.weekday(t + h), float), last / scale, m3 / scale, m7 / scale, m14 / scale,
                         sw / scale, sl / scale, (m7 - m14) / scale, sd / scale, extra])
    base = m7 if code == 'EGG_LAY' else sw              # the simple rule a planner would use by hand
    return X, scale, base


def series_set(db, code, horizons, t0, t1, step=1, cap=250_000, seed=0):
    """Training or test rows whose TARGET day lies in [t0, t1)."""
    ent, Y = series(db, code)
    out = []
    for h in horizons:
        for tt in range(max(t0, LAG_DAYS - 1 + h), t1, step):
            X, s, b = series_x(db, code, tt - h, h, ent, Y)
            y = Y[tt]
            ok = np.isfinite(y) & np.isfinite(s) & np.isfinite(X).all(1) & np.isfinite(b)
            out.append((X[ok], y[ok], s[ok], b[ok], np.full(ok.sum(), h)))
    if not out:
        return None
    X, y, s, b, hh = (np.concatenate(z) for z in zip(*out))
    if len(y) > cap:
        i = np.random.default_rng(seed).choice(len(y), cap, replace=False)
        X, y, s, b, hh = X[i], y[i], s[i], b[i], hh[i]
    return X, y, s, b, hh


# ------------------------------------------------------------------ LOT (yield, quality, growth)
LOT_FEATURES = ['cycle_days', 'module_class', 'variety', 'recipe', 'germination_seed_test', 'germination_observed', 'seed_weight_g',
                'dark_temp', 'dark_temp_max', 'dark_rh', 'dark_rh_max', 'light_temp', 'light_temp_max', 'light_rh', 'light_ppfd', 'light_co2']
DARK = 3


def _environment(db):
    """FACT-004 as arrays [module, shaft group, day] for dark (floors 5, 4) and light (floors 3, 2, 1) stages."""
    if 'env' in db._cache:
        return db._cache['env']
    f = db.q("""SELECT f.module_key m, s.shaft_group_id g, f.date_key, p.parameter_code p, CASE WHEN s.growth_stage_key <= 2 THEN 0 ELSE 1 END st, AVG(f.actual_value) v
                FROM Fact_Environment f JOIN Dim_Control_Segment s ON s.control_segment_key = f.segment_key
                JOIN Dim_Environmental_Parameter p ON p.environmental_parameter_key = f.parameter_key GROUP BY 1, 2, 3, 4, 5""")
    g = f.g.str[3:].astype(int).to_numpy()
    M, G = int(f.m.max()) + 1, int(g.max()) + 1
    env = {}
    t = db.day(f.date_key)
    for (p, st), i in f.groupby(['p', 'st']).indices.items():
        A = np.full((M, G, db.T), np.nan)
        A[f.m.to_numpy()[i], g[i], t[i]] = f.v.to_numpy()[i]
        env[(p, st)] = A
    db._cache['env'] = env
    return env


def lots(db):
    """One row per LOT with sowing day, harvest day, labels (NaN until measured) and the shaft groups it stands in."""
    if 'lots' in db._cache:
        return db._cache['lots']
    L = db.q("""SELECT l.production_lot_key lot, l.module_key, l.variety_key, l.recipe_key, l.sowing_date, l.planned_harvest_date, l.crate_count,
                       m.module_class, f.location_key, r.recipe_version, sl.tested_germination_rate_pct germ_test, sl.thousand_seed_weight_g tsw, v.standard_tsw_g std_tsw
                FROM Dim_Production_LOT l JOIN Dim_Module m ON m.module_key = l.module_key JOIN Dim_Facility f ON f.facility_key = m.facility_key
                JOIN Dim_Production_Recipe r ON r.production_recipe_key = l.recipe_key JOIN Dim_Variety v ON v.variety_key = l.variety_key LEFT JOIN Dim_Seed_Lot sl ON sl.seed_lot_key = l.seed_lot_key""")
    # seed weight of the LOT's seed lot; where the lot was not weighed, the variety standard (DIM-007)
    L['tsw'] = L.tsw.fillna(L.std_tsw)
    L['s'] = db.day(L.sowing_date); L['e'] = db.day(L.planned_harvest_date)
    hv = db.q("SELECT lot_key lot, SUM(net_weight_kg) kg, SUM(crates_harvested) crates FROM Fact_Harvest GROUP BY 1")
    L = L.merge(hv, on='lot', how='left')
    L['yield_kg'] = L.kg / L.crates
    q = db.q("""SELECT q.lot_key lot, MAX(CASE WHEN g.grade_code = 'A' THEN 0 ELSE 1 END) below_a FROM Fact_Quality_Inspection q
                JOIN Dim_Quality_Grade g ON g.quality_grade_key = q.grade_key GROUP BY 1""")
    L = L.merge(q, on='lot', how='left')
    o = db.q("""SELECT lot_key lot, MAX(CASE WHEN days_after_sowing = 3 THEN germination_rate_pct END) germ_obs, MAX(canopy_height_mm) height
                FROM Fact_Growth_Observation GROUP BY 1""")
    L = L.merge(o, on='lot', how='left')
    P = db.q("""SELECT e.lot_key lot, p.shaft_group_id g, SUM(e.crate_count) n FROM Fact_Production_Event e JOIN Dim_Physical_Position p ON p.physical_position_key = e.position_key
                JOIN Dim_Production_Process c ON c.production_process_key = e.process_key WHERE c.process_code = 'SOW' GROUP BY 1, 2""")
    P['g'] = P.g.str[3:].astype(int)
    db._cache['lots'] = L
    db._cache['lot_groups'] = P
    return L


def lot_x(db, L, cutoff):
    """LOT features. cutoff = array: last day whose sensor data may be used (light-stage features stay empty before day 4)."""
    env = _environment(db)
    P = db._cache['lot_groups']
    L = L.reset_index(drop=True)
    j = P.merge(L[['lot', 'module_key', 's']].assign(i=np.arange(len(L)), c=np.asarray(cutoff)), on='lot')
    m, g, s, c, w, i = (j[x].to_numpy() for x in ('module_key', 'g', 's', 'c', 'n', 'i'))

    def agg(p, st, a, b):
        """Crate-weighted mean and maximum over days [a, b) of one parameter."""
        A = env[(p, st)]
        tot = np.zeros(len(L)); wt = np.zeros(len(L)); mx = np.full(len(L), -np.inf)
        for d in range(int((b - a).max(initial=0))):
            day = a + d
            ok = (day < b) & (day >= 0) & (day < db.T)
            v = np.full(len(day), np.nan)
            v[ok] = A[m[ok], g[ok], day[ok]]
            f = np.isfinite(v)
            np.add.at(tot, i[f], (v * w)[f]); np.add.at(wt, i[f], w[f]); np.maximum.at(mx, i[f], v[f])
        with np.errstate(all='ignore'):
            return np.where(wt > 0, tot / wt, np.nan), np.where(np.isfinite(mx), mx, np.nan)

    dark_end = np.minimum(s + DARK, c + 1)
    dt, dtm = agg('TEMP', 0, s, dark_end); dr, drm = agg('RH', 0, s, dark_end)
    ls = s + DARK; le = np.minimum(c + 1, db.T)
    le = np.where(c > s + DARK, le, ls)                 # nothing from the light stage at the early cut-off
    lt, ltm = agg('TEMP', 1, ls, le); lr, _ = agg('RH', 1, ls, le); lp, _ = agg('PPFD', 1, ls, le); lc, _ = agg('CO2', 1, ls, le)
    cls = L.module_class.map({'SS': 0, 'CS-03': 1, 'CS-02': 2, 'CS-01': 3}).to_numpy(float)
    ver = L.recipe_version.map({'v1.0': 0, 'v1.1-T': 1, 'v1.1-L': 2}).fillna(0).to_numpy(float)
    X = np.column_stack([L.e - L.s, cls, L.variety_key, ver, L.germ_test, L.germ_obs, L.tsw, dt, dtm, dr, drm, lt, ltm, lr, lp, lc]).astype(float)
    return X


def lot_set(db, code):
    """X, y, group (variety), harvest day for LOTs with a full record."""
    L = lots(db)
    lab = {'YIELD': 'yield_kg', 'QUALITY': 'below_a', 'GROWTH': 'height'}[code]
    L = L[(L.s >= 0) & (L.e < db.T) & L[lab].notna() & L.germ_obs.notna()]
    cut = (L.e - 3 if code == 'GROWTH' else L.s + DARK).to_numpy()
    X = lot_x(db, L, cut)
    if code != 'GROWTH':
        X[:, 11:] = 0.0                                 # light stage not seen yet
    ok = np.isfinite(X).all(1)
    return X[ok], L[lab].to_numpy(float)[ok], L.variety_key.to_numpy()[ok], L.e.to_numpy()[ok]


# ------------------------------------------------------------------ hygiene zones (contamination)
ACTION_LIMIT = {'YM': 5.0, 'SPORE': 500.0, 'GNAT': 20.0, 'PEST': 10.0}      # PLACEHOLDER, used while DIM-303 action_limit is empty (same as simulator params)
ZONE_FEATURES = ['floor', 'cleanliness', 'exceed_28d', 'load_last', 'load_mean_28d', 'load_slope', 'facility_exceed_28d', 'facility_load',
                 'floor_above_load', 'door_breach_7d']


def _zones(db):
    if 'zones' in db._cache:
        return db._cache['zones']
    z = db.dim('Dim_Hygiene_Zone').sort_values('hygiene_zone_key').reset_index(drop=True)
    pos = {k: i for i, k in enumerate(z.hygiene_zone_key)}
    f = db.q("""SELECT f.date_key, f.zone_key, f.exceeds_limit, d.defect_code hz, f.result_value v, d.action_limit lim FROM Fact_Hygiene_Test f
                JOIN Dim_Defect_Type d ON d.defect_type_key = f.hazard_key WHERE f.zone_key IS NOT NULL AND f.sample_type IN ('AIR', 'PEST_TRAP', 'SURFACE_SWAB') AND f.sample_stage = 'ROUTINE'""")
    E = np.zeros((db.T, len(z))); R = np.full((db.T, len(z)), np.nan); tested = np.zeros((db.T, len(z)), bool)
    lim = f.lim.astype(float).fillna(f.hz.map(ACTION_LIMIT))
    f['r'] = np.where(f.hz == 'SPORE', np.log10(f.v.fillna(0) + 1) / np.log10(lim + 1), f.v.fillna(0) / lim)      # 1.0 = at the action limit
    t = db.day(f.date_key); i = f.zone_key.astype(int).map(pos).to_numpy()
    np.maximum.at(E, (t, i), f.exceeds_limit.to_numpy(float)); tested[t, i] = True
    R0 = np.full(R.shape, -np.inf); np.maximum.at(R0, (t, i), f.r.fillna(0).to_numpy(float)); R[tested] = R0[tested]
    b = db.q("SELECT date_key, to_zone_key z, COUNT(*) n FROM Fact_Zone_Movement WHERE result_code = 'BREACH' GROUP BY 1, 2")
    B = np.zeros((db.T, len(z))); B[db.day(b.date_key), b.z.map(pos)] = b.n
    db._cache['zones'] = (z, E, R, tested, B)
    return db._cache['zones']


def zone_x(db, t):
    z, E, R, tested, B = _zones(db)
    w = slice(max(0, t - 27), t + 1)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        mean = np.nanmean(R[w], 0)
    last = np.full(len(z), np.nan); first = np.full(len(z), np.nan)
    for d in range(w.start, t + 1):
        last = np.where(tested[d], R[d], last); first = np.where(np.isnan(first) & tested[d], R[d], first)
    fac = z.facility_key.to_numpy(); ex = E[w].sum(0)
    F = {k: ex[fac == k].sum() for k in set(fac)}; FL = {k: np.nanmean(np.nan_to_num(last)[fac == k]) for k in set(fac)}
    fl = z.floor_level.to_numpy(float)
    above = np.array([np.nan_to_num(last)[(fac == a) & (fl == b + 1)].max(initial=0) for a, b in zip(fac, fl)])
    X = np.column_stack([fl, z.hygiene_class.map({'CLEAN': 2, 'INTERMEDIATE': 1, 'DIRTY': 0}).to_numpy(float), ex, last, mean, last - first,
                         [F[k] for k in fac], [FL[k] for k in fac], above, B[max(0, t - 6):t + 1].sum(0)])
    return z, X


def zone_set(db):
    z, E, R, tested, B = _zones(db)
    out = []
    for t in range(LAG_DAYS - 1, db.T - 7, 7):          # weekly, so the 7-day label windows do not overlap
        _, X = zone_x(db, t)
        has = tested[t + 1:t + 8].any(0); y = E[t + 1:t + 8].max(0)
        ok = has & np.isfinite(X).all(1)
        out.append((X[ok], y[ok], X[ok, 3], np.full(ok.sum(), t + 7)))
    return tuple(np.concatenate(a) for a in zip(*out))
