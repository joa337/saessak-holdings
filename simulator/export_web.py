"""Turn simulation summaries into JSON for the results web page (simulation/index.html).

  python simulator/export_web.py <results folder> <web data folder>

Reads every <run id>/summary.xlsx and scenario_comparison_*.xlsx in the results
folder, writes one JSON file per run set (same start, days and seed) to
<web data folder>/runs/, and adds it to <web data folder>/index.json.
"""
import glob
import json
import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from saessak_sim import valuation  # noqa: E402


def _records(df):
    df = df.copy()
    for c in df.columns:
        if str(df[c].dtype).startswith('datetime'):
            df[c] = df[c].dt.strftime('%Y-%m-%d')
    df = df.astype(object).where(pd.notna(df), None)
    return df.to_dict(orient='records')


def _cols(df):
    """Column-wise arrays: smaller than records for long daily tables."""
    df = df.copy()
    for c in df.columns:
        if str(df[c].dtype).startswith('datetime'):
            df[c] = df[c].dt.strftime('%Y-%m-%d')
        elif df[c].dtype == object:
            df[c] = df[c].astype(str)
    out = {}
    for c in df.columns:
        v = df[c].tolist()
        out[c] = [round(x, 1) if isinstance(x, float) else x for x in v]
    return out


def read_run(path):
    x = pd.ExcelFile(path)
    s = pd.read_excel(x, 'Summary')
    info = {str(r.Item): (None if pd.isna(r.Value) else str(r.Value)) for r in s.itertuples() if str(r.Item) not in ('', 'nan')}
    run = dict(info=info,
               hubs=_records(pd.read_excel(x, 'Hub KPIs').round(3)),
               daily=_cols(pd.read_excel(x, 'Network Daily')),
               transfers=_records(pd.read_excel(x, 'Transfers').head(30)),
               quality=_records(pd.read_excel(x, 'Quality')),
               recipes=_records(pd.read_excel(x, 'Recipe Comparison')),
               checks=_records(pd.read_excel(x, 'Validation')))
    if 'Scenario Hubs Daily' in x.sheet_names:
        run['hub_daily'] = _cols(pd.read_excel(x, 'Scenario Hubs Daily'))
    for sheet, key in (('Entity P&L', 'entity_pnl'), ('P&L Lines', 'pnl_lines'), ('Staged Opening', 'staged'), ('P&L Basis', 'pnl_basis'),
                       ('AI Accuracy', 'ai_accuracy'), ('Events', 'events'), ('Floor-5 Input', 'floor5')):
        if sheet in x.sheet_names:
            run[key] = _records(pd.read_excel(x, sheet))
    return run


def main(results, web):
    os.makedirs(os.path.join(web, 'runs'), exist_ok=True)
    sets = {}
    for p in sorted(glob.glob(os.path.join(results, '*', 'summary.xlsx'))):
        rid = os.path.basename(os.path.dirname(p))
        m = re.match(r'SIM-(\d{8})-(SCN-[A-Z0-9]+)(-AI)?(-EV)?(-ST)?-S(\d+)$', rid)
        if not m:
            continue
        run = read_run(p)
        days = re.search(r'\((\d+) days\)', run['info'].get('Period', '')).group(1)
        ev = bool(m.group(4))
        stg = bool(m.group(5))
        key = f'{m.group(1)}_{days}d{"_EV" if ev else ""}{"_ST" if stg else ""}_S{m.group(6)}'
        sets.setdefault(key, dict(start=m.group(1), days=int(days), seed=int(m.group(6)), events=ev, staged=stg, scenarios={}))
        run['mode'] = 'AI' if m.group(3) else 'Rules'
        sets[key]['scenarios'][m.group(2) + (m.group(3) or '')] = run
    for key, st in sets.items():
        comp = glob.glob(os.path.join(results, f'scenario_comparison_{key}.xlsx'))
        old = os.path.join(web, 'runs', f'{key}.json')
        if os.path.exists(old):     # keep runs of the same set published earlier (for example the other planning mode)
            prev = json.load(open(old))
            for sid, r in prev.get('scenarios', {}).items():
                st['scenarios'].setdefault(sid, r)
            pc = prev.get('comparison', [])
        else:
            pc = []
        new = _records(pd.read_excel(comp[0])) if comp else []
        ids = {(r.get('scenario_id'), r.get('mode', 'Rules')) for r in new}
        st['comparison'] = [r for r in pc if (r.get('scenario_id'), r.get('mode', 'Rules')) not in ids] + new
        with open(os.path.join(web, 'runs', f'{key}.json'), 'w') as f:
            json.dump(st, f, separators=(',', ':'))
    ip = os.path.join(web, 'index.json')
    idx = json.load(open(ip)) if os.path.exists(ip) else []
    for key, st in sets.items():
        idx = [r for r in idx if r['id'] != key]
        d = st['start']
        lab = (f'{d[:4]} staged opening ({st["days"]} days)' if st.get('staged') else f'{d[:4]}-{d[4:6]}-{d[6:]}, {st["days"]} days, all 9 hubs')
        idx.append(dict(id=key, label=f'{lab}, seed {st["seed"]}{", random events" if st["events"] else ""}', staged=bool(st.get('staged')),
                        scenarios=sorted(st['scenarios']), file=f'runs/{key}.json'))
    idx.sort(key=lambda r: r['id'])
    json.dump(idx, open(ip, 'w'), indent=1)
    multiyear(web, idx)
    print(f'{len(sets)} run set(s) exported to {web}')


def ops(run):
    """Operations of one staged year: monthly network totals, harvest by hub, transfers, AI accuracy."""
    d = pd.DataFrame(run['daily'])
    d['month'] = d['date'].astype(str).str[:7]
    m = d.groupby('month')[['harvest_kg', 'ordered_kg', 'sold_kg', 'lost_sales_kg', 'expired_to_feed_kg', 'transfer_kg']].sum()
    net = next((h for h in run['hubs'] if h.get('hub_id') == 'NETWORK'), {})
    return dict(months=list(m.index), monthly={c: [round(v / 1000, 1) for v in m[c]] for c in m.columns},
                hubs={h['hub_id']: dict(name=h.get('hub_name'), harvest_t=round((h.get('harvest_kg') or 0) / 1000, 1),
                                        fill=h.get('fill_rate_pct'), transfer_in_t=round((h.get('transfer_in_kg') or 0) / 1000, 1))
                      for h in run['hubs'] if h.get('hub_id') != 'NETWORK' and (h.get('harvest_kg') or 0) > 0},
                transfers=run.get('transfers', [])[:10],
                transfer_kg=net.get('transfer_in_kg'), transfer_cost_usd=net.get('transfer_cost_usd'),
                accuracy=run.get('ai_accuracy', []))


def join_ops(rows):
    out = dict(months=[], monthly={}, hubs={}, years=[], transfers={}, transfer_totals=[], accuracy=[])
    for x in rows:
        o, y = x['_ops'], x['year']
        out['years'].append(y)
        out['months'] += o['months']
        for c, v in o['monthly'].items():
            out['monthly'].setdefault(c, []).extend(v)
        for h, v in o['hubs'].items():
            e = out['hubs'].setdefault(h, dict(name=v['name'], harvest_t={}, fill={}))
            e['harvest_t'][y] = v['harvest_t']; e['fill'][y] = v['fill']
        out['transfers'][y] = o['transfers']
        out['transfer_totals'].append(dict(year=y, transfer_t=round((o['transfer_kg'] or 0) / 1000, 1), cost_usd=o['transfer_cost_usd']))
        for a in o['accuracy']:
            out['accuracy'].append(dict(a, year=y))
    return out


def multiyear(web, idx):
    """Join the staged yearly sets (same seed and events setting) into one multi-year series per planning mode."""
    series = {}
    for r in idx:
        if not r.get('staged'):
            continue
        st = json.load(open(os.path.join(web, r['file'])))
        sk = f'{"EV_" if st["events"] else ""}S{st["seed"]}'
        s = series.setdefault(sk, dict(id=sk, label=f'Seed {st["seed"]}{", random events" if st["events"] else ""}', rows=[]))
        for sid, run in st['scenarios'].items():
            if not sid.startswith('SCN-000') or not run.get('staged'):
                continue
            row = dict(run['staged'][0], mode=run['mode'], set=r['id'])
            row['_ops'] = ops(run)
            net = next((h for h in run['hubs'] if h.get('hub_id') == 'NETWORK'), {})
            for c in ('harvest_kg', 'fill_rate_pct', 'lost_sales_kg', 'expired_to_feed_kg', 'transfer_in_kg'):
                row[c] = net.get(c)
            s['rows'].append(row)
    for s in series.values():
        for mode in ('Rules', 'AI'):
            rows = sorted([x for x in s['rows'] if x['mode'] == mode], key=lambda x: x['year'])
            if rows and rows[0]['year'] - 1 not in [x['year'] for x in rows]:
                rows.insert(0, dict(year=rows[0]['year'] - 1, mode=mode, hubs_operating='–', hubs_opened='–',
                                    hubs_under_construction=rows[0]['hubs_opened'], capex_usd=rows[0]['opening_hubs_capex_usd'],
                                    consolidated_revenue_usd=0, consolidated_ebitda_usd=0, consolidated_profit_before_tax_usd=0,
                                    cash_flow_usd=-rows[0]['opening_hubs_capex_usd']))
            cum = 0.0
            for x in rows:
                cum += x['cash_flow_usd']
                x['cumulative_cash_usd'] = cum
            s[mode + '_ops'] = join_ops([x for x in rows if '_ops' in x])
            if rows:
                s[mode + '_value'] = valuation.layer(rows, os.path.join(HERE, 'master'))
                s['value_basis'] = valuation.BASIS
            for x in rows:
                x.pop('_ops', None)
            s[mode] = rows
        del s['rows']
    json.dump(sorted(series.values(), key=lambda s: s['id']), open(os.path.join(web, 'multiyear.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
