"""Run the Saessak 9-hub synthetic operation simulation.

Examples
  python run_sim.py                                   baseline, 90 days from 2027-01-01
  python run_sim.py --scenario SCN-B1 --days 60
  python run_sim.py --scenario SCN-000,SCN-B1,SCN-S2  several scenarios plus a comparison sheet
  python run_sim.py --scenario all --days 60          all 8 scenarios
  python run_sim.py --list                            list scenarios

Each run writes into results/<run id>/:
  saessak_olap.sqlite  one OLAP database: 88 dimensions + 58 fact tables (reservations, funding, cases, claims and energy stay empty) + support tables
  summary.xlsx         KPIs by hub, daily series, transfers, quality, recipes, validation
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from saessak_sim.engine import Sim                      # noqa: E402
from saessak_sim.report import compare, window_kpis, write_report    # noqa: E402
from saessak_sim.scenarios import SCENARIOS             # noqa: E402
from saessak_sim.validate import reproducibility, run_checks  # noqa: E402
from saessak_sim.writer import write_sqlite             # noqa: E402


def scenario_hubs(sc):
    hubs = set()
    for key in ('row_cap', 'yield_factor', 'heat'):
        hubs |= set(sc.get(key, {}))
    hubs |= {h for h, _ in sc.get('seed_germ', {})}
    hubs |= {m[:5] for m in sc.get('hvac_down', [])}
    hubs |= {a[3:5] + '-01' for a in sc.get('demand_factor', {})}
    return sorted(hubs)


def run_one(args, scn, ai=False):
    t0 = time.time()
    print(f'\n=== {scn}: {SCENARIOS[scn]["name"]} ({"AI" if ai else "rules only"}{", random events" if args.events else ""}) ===')
    sim = Sim(os.path.join(HERE, 'master'), scenario=scn, start=args.start, days=args.days, seed=args.seed, ai=ai, events=args.events, staged=args.staged, boxes=args.boxes)
    print(f'  run id {sim.run_id}; warm-up {sim.W} days (not written), then {args.days} days')
    sim.run(log=print)
    out = os.path.join(args.out, sim.run_id)
    os.makedirs(out, exist_ok=True)
    db = os.path.join(out, 'saessak_olap.sqlite')
    write_sqlite(sim, db)
    rep = reproducibility(os.path.join(HERE, 'master'), scn, args.start, args.seed) if args.check_repro else None
    checks = run_checks(db, rep)
    for _, r in checks.iterrows():
        print(f'  {r.check_id} {r.result:7s} {r.check_name}')
    sc = sim.sc
    info = {'Simulation run': sim.run_id, 'Scenario': f'{scn} {sc["name"]}', 'Scenario description': sc['desc'],
            'Scenario window': (f'day {sc["start"]} to day {sc["start"] + sc["days"] - 1} ({sim.date(sc["start"])} to {sim.date(sc["start"] + sc["days"] - 1)})'
                                if 'start' in sc else 'whole run'),
            'Period': f'{sim.date(0)} to {sim.date(args.days - 1)} ({args.days} days)', 'Random seed': args.seed,
            'Data class': 'SYNTHETIC', 'Database': 'saessak_olap.sqlite',
            'Planning mode': 'AI (step 6 models)' if ai else 'Rules only (+10% safety stock)',
            'Random events': f'On ({len(sim.events)} events)' if args.events else 'Off',
            'Hubs': (f'Staged opening {sim.start.year}: ' + ', '.join(sim.hubs) + (f' (opened this year: {", ".join(sorted(sim.new_hubs))})' if sim.new_hubs else ''))
                    if args.staged else 'All 9 hubs at full volume'}
    k = write_report(db, os.path.join(out, 'summary.xlsx'), info, checks, focus_hubs=scenario_hubs(sc) or None)
    net = k[k.hub_id == 'NETWORK'].iloc[0]
    print(f'  harvest {net.harvest_kg:,.0f} kg | fill rate {net.fill_rate_pct:.2f}% | lost {net.lost_sales_kg:,.0f} kg | '
          f'feed {net.expired_to_feed_kg:,.0f} kg | transfers {net.transfer_in_kg:,.0f} kg | sales ${net.sales_usd:,.0f}')
    print(f'  written to {out} in {time.time() - t0:.0f} s')
    row = {'scenario_id': scn, 'scenario_name': sc['name'], 'mode': 'AI' if ai else 'Rules', 'random_events': bool(args.events), 'run_id': sim.run_id, 'days': args.days}
    for c in ('harvest_kg', 'kg_per_crate', 'ordered_kg', 'sold_kg', 'lost_sales_kg', 'fill_rate_pct', 'expired_to_feed_kg',
              'transfer_in_kg', 'transfer_cost_usd', 'sales_usd', 'cost_usd', 'margin_usd'):
        row[c] = round(float(net[c]), 3)
    row['checks_passed'] = f"{(checks.result == 'PASS').sum()} of {len(checks)}"
    from saessak_sim.finance import entity_pnl
    _, kor, cons, _ = entity_pnl(db, args.days)
    row['consolidated_revenue_usd'] = round(cons['revenue_usd'], 0)
    row['consolidated_ebitda_usd'] = round(cons['ebitda_usd'], 0)
    row['consolidated_profit_before_tax_usd'] = round(cons['profit_before_tax_usd'], 0)
    # scenario hubs inside the scenario window, next to the baseline run of the same period and seed
    hubs = scenario_hubs(sc)
    w0, w1 = (sc['start'], min(args.days, sc['start'] + sc['days']) - 1) if 'start' in sc else (0, args.days - 1)
    d0, d1 = int(sim.date(w0).strftime('%Y%m%d')), int(sim.date(w1).strftime('%Y%m%d'))
    row['window_hubs'] = ', '.join(hubs) if hubs else 'All'
    row['window'] = f'{sim.date(w0)} to {sim.date(w1)}'
    wk = window_kpis(db, hubs, d0, d1)
    base_db = os.path.join(args.out, sim.run_id.replace(scn, 'SCN-000', 1), 'saessak_olap.sqlite')
    bk = window_kpis(base_db, hubs, d0, d1) if os.path.exists(base_db) else {}
    for c in ('harvest_kg', 'ordered_kg', 'sold_kg', 'lost_sales_kg', 'fill_rate_pct', 'transfer_in_kg', 'expired_to_feed_kg'):
        row[f'window_{c}'] = round(wk[c], 2) if wk[c] is not None else None
        if bk:
            row[f'baseline_window_{c}'] = round(bk[c], 2) if bk[c] is not None else None
    return row, db


def main():
    ap = argparse.ArgumentParser(description='Saessak 9-hub synthetic operation simulator (all output is SYNTHETIC).')
    ap.add_argument('--scenario', default='SCN-000', help='scenario ID, comma list, or "all"')
    ap.add_argument('--days', type=int, default=90, help='days to simulate after warm-up (default 90)')
    ap.add_argument('--start', default='2027-01-01', help='first simulated day (default 2027-01-01)')
    ap.add_argument('--seed', type=int, default=1, help='random seed (same seed = same result)')
    ap.add_argument('--out', default=os.path.join(HERE, 'results'), help='output folder')
    ap.add_argument('--check-repro', action='store_true', help='also run validation V-14 (re-runs a 14-day copy twice)')
    ap.add_argument('--no-db', dest='keep_db', action='store_false', help='delete the database after the summary is written (saves disk; a 90-day database is about 500 MB)')
    ap.add_argument('--ai', choices=['off', 'on', 'both'], default='off', help='planning with the step 6 AI models; both = run each scenario twice and compare')
    ap.add_argument('--events', action='store_true', help='random events at set probabilities (module outages, demand spikes, logistics disruptions, weak seed lots)')
    ap.add_argument('--boxes', action='store_true', help='also write every box: what is in it (FACT-050) and its scans (FACT-051); about 80,000 rows a day, so for short runs')
    ap.add_argument('--staged', action='store_true', help='staged opening: only hubs open in the start year run, at that year ramp-up (params.OPENING_YEAR, RAMP_UP)')
    ap.add_argument('--years', help='staged multi-year run, e.g. 2028-2032: each calendar year is one staged run (sets --staged, --start, --days)')
    ap.add_argument('--list', action='store_true', help='list scenarios and exit')
    a = ap.parse_args()
    if a.list:
        for k, v in SCENARIOS.items():
            print(f'{k:8s} {v["name"]:24s} {v["desc"]}')
        return
    scns = list(SCENARIOS) if a.scenario == 'all' else [s.strip() for s in a.scenario.split(',')]
    for s in scns:
        if s not in SCENARIOS:
            sys.exit(f'Unknown scenario {s}. Use --list.')
    modes = {'off': [False], 'on': [True], 'both': [False, True]}[a.ai]
    periods = [(a.start, a.days)]
    if a.years:
        y0, y1 = (int(x) for x in a.years.split('-'))
        a.staged = True
        periods = [(f'{y}-01-01', 366 if (y % 4 == 0 and (y % 100 or y % 400 == 0)) else 365) for y in range(y0, y1 + 1)]
    for a.start, a.days in periods:
        res = [run_one(a, s, ai) for ai in modes for s in scns]
        rows = [r for r, _ in res]
        if not a.keep_db:
            for _, db in res:
                os.remove(db)
        if len(rows) > 1:
            p = os.path.join(a.out, f'scenario_comparison_{a.start.replace("-", "")}_{a.days}d{"_EV" if a.events else ""}{"_ST" if a.staged else ""}_S{a.seed}.xlsx')
            compare(rows, p)
            print(f'\nComparison written to {p}')


if __name__ == '__main__':
    main()
