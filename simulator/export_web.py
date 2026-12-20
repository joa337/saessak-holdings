"""Turn simulation summaries into JSON for the results web page (index.html).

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
    return run


def main(results, web):
    os.makedirs(os.path.join(web, 'runs'), exist_ok=True)
    sets = {}
    for p in sorted(glob.glob(os.path.join(results, '*', 'summary.xlsx'))):
        rid = os.path.basename(os.path.dirname(p))
        m = re.match(r'SIM-(\d{8})-(SCN-[A-Z0-9]+)-S(\d+)', rid)
        if not m:
            continue
        run = read_run(p)
        days = re.search(r'\((\d+) days\)', run['info'].get('Period', '')).group(1)
        key = f'{m.group(1)}_{days}d_S{m.group(3)}'
        sets.setdefault(key, dict(start=m.group(1), days=int(days), seed=int(m.group(3)), scenarios={}))
        sets[key]['scenarios'][m.group(2)] = run
    for key, st in sets.items():
        comp = glob.glob(os.path.join(results, f'scenario_comparison_{key}.xlsx'))
        st['comparison'] = _records(pd.read_excel(comp[0])) if comp else []
        with open(os.path.join(web, 'runs', f'{key}.json'), 'w') as f:
            json.dump(st, f, separators=(',', ':'))
    ip = os.path.join(web, 'index.json')
    idx = json.load(open(ip)) if os.path.exists(ip) else []
    for key, st in sets.items():
        idx = [r for r in idx if r['id'] != key]
        d = st['start']
        idx.append(dict(id=key, label=f'{d[:4]}-{d[4:6]}-{d[6:]}, {st["days"]} days, seed {st["seed"]}',
                        scenarios=sorted(st['scenarios']), file=f'runs/{key}.json'))
    idx.sort(key=lambda r: r['id'])
    json.dump(idx, open(ip, 'w'), indent=1)
    print(f'{len(sets)} run set(s) exported to {web}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
