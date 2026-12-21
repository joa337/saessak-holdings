"""Build simulator/saessak_sim/schema.json from the field dictionary workbook."""
import json, sys
import pandas as pd
src = sys.argv[1] if len(sys.argv) > 1 else 'design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx'
out = sys.argv[2] if len(sys.argv) > 2 else 'simulator/saessak_sim/schema.json'
fd = pd.read_excel(src, 'Fact Dictionary'); dd = pd.read_excel(src, 'Dimension Dictionary')
fc, fn, fk = {}, {}, {}
for t, g in fd.groupby('Table ID', sort=False):
    fc[t] = list(g['Field Name']); fn[t] = g['Table Name'].iloc[0]
    fk[t] = {r['Field Name']: r['Dimension'] for _, r in g.iterrows() if str(r['Key Role']) == 'FK'}
dc = {t: list(g['Field Name']) for t, g in dd.groupby('Table ID', sort=False)}
for t, g in dd.groupby('Table ID', sort=False):
    fk[t] = {r['Field Name']: r['Dimension'] for _, r in g.iterrows() if str(r['Key Role']) == 'FK'}
json.dump(dict(fact_columns=fc, fact_names=fn, dim_columns=dc, fk=fk), open(out, 'w'), indent=1)
print(len(fc), 'facts', len(dc), 'dimensions')
