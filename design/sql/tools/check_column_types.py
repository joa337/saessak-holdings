"""List dictionary columns that cannot hold the simulated data. Usage, from the repository root: python design/sql/proposed/check_column_types.py <run>/saessak_olap.sqlite"""
import sqlite3,re,sys
s=sqlite3.connect("file:"+sys.argv[1]+"?mode=ro",uri=True)
names={r[0].lower():r[0] for r in s.execute("select name from sqlite_master where type='table'")}
bad=[];n=0
for f in('010_dimensions','020_facts','030_support'):
    t=open(f'design/sql/{f}.sql').read()
    for m in re.finditer(r"CREATE TABLE IF NOT EXISTS \w+\.(\w+) \((.*?)\n\)",t,re.S):
        if m[1] not in names: continue
        for l in m[2].split('\n'):
            g=re.match(r'\s+(\w+) (VARCHAR\((\d+)\)|BIGINT|INTEGER)',l)
            if not g or g[1]=='CONSTRAINT': continue
            try:
                if g[3]: x=s.execute(f'select max(length("{g[1]}")) from "{names[m[1]]}"').fetchone()[0]; ok=(x or 0)<=int(g[3])
                else: x=s.execute(f'select count(*) from "{names[m[1]]}" where typeof("{g[1]}")=\'text\' and "{g[1]}"!=\'\' and "{g[1]}" glob \'*[A-Za-z]*\'').fetchone()[0]; ok=not x
            except Exception as e: continue
            if not ok: bad.append((m[1],g[1],g[2],x))
for b in bad: print(*b)
print(len(bad),'columns',len({b[0] for b in bad}),'tables', len({b[0] for b in bad if b[0].startswith('dim')}))
