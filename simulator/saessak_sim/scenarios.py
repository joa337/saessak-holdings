"""Scenario definitions (Scenarios sheet of the generation rules).

Windows are day offsets from the simulation start date. The planning logic
never sees scenario effects in advance, so shortages and surpluses appear the
way they would in operation.
"""

SCENARIOS = {
    'SCN-000': dict(name='Baseline', desc='Normal operation with random variation only'),
    'SCN-A1': dict(name='Recipe comparison',
                   desc='VAR-001 and VAR-003 shaft groups split across v1.0, v1.1-T (+2 degC) and v1.1-L (+25% PPFD)',
                   recipe_split=['VAR-001', 'VAR-003']),
    'SCN-B1': dict(name='Gongju shortage', start=20, days=30,
                   desc='GJ-01 SS: 25% of rows unavailable and yield -10%; Namwon demand -10% (surplus)',
                   row_cap={'GJ-01': 0.75}, yield_factor={'GJ-01': 0.90}, demand_factor={'SA-NW': 0.90}),
    'SCN-B2': dict(name='Regional demand shift', start=20, days=60,
                   desc='Gongju service area +20% demand, Sangju service area -20%',
                   demand_factor={'SA-GJ': 1.20, 'SA-SJ': 0.80}),
    'SCN-S1': dict(name='Heatwave', start=30, days=14, anchor='07-25',
                   desc='Outside temperature +8 degC at Namwon, Gyeongju and Miryang',
                   heat={'NW-01': 8.0, 'GY-01': 8.0, 'MY-01': 8.0}),
    'SCN-S2': dict(name='Production disruption', start=30, days=5,
                   desc='HVAC failure in all shaft groups of GJ-01-F01-SS-08-01',
                   hvac_down=['GJ-01-F01-SS-08-01']),
    'SCN-S3': dict(name='Quality drop', start=20, days=30,
                   desc='Seed lots of VAR-001 received at GJ-01 in the window test at 75% germination',
                   seed_germ={('GJ-01', 'VAR-001'): 75.0}),
    'SCN-S4': dict(name='Sales surge', start=30, days=7,
                   desc='Miryang service area demand x 1.5',
                   demand_factor={'SA-MY': 1.50}),
}


def resolve(sc, start_date, n_days):
    """Return a copy of the scenario whose window starts on its anchor date (MM-DD) when the run covers it."""
    import datetime as dt
    sc = dict(sc)
    if 'anchor' in sc:
        m, d = map(int, sc['anchor'].split('-'))
        for y in (start_date.year, start_date.year + 1):
            a = dt.date(y, m, d)
            off = (a - start_date).days
            if 0 <= off and off + sc['days'] <= n_days:
                sc['start'] = off
                break
    return sc


def active(sc, t):
    """True when day offset t (0 = start date) is inside the scenario window."""
    if 'start' not in sc:
        return True
    return sc['start'] <= t < sc['start'] + sc['days']
