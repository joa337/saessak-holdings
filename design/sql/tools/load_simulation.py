"""Load a simulator database into PostgreSQL (test only). Usage: PGDATABASE=... python load_simulation.py <run>/saessak_olap.sqlite"""
import sqlite3,subprocess,csv,io,sys,os
env=dict(os.environ)
s=sqlite3.connect('file:'+sys.argv[1]+'?mode=ro',uri=True)
q=lambda x:subprocess.run(['psql','-Atc',x],env=env,capture_output=True,text=True).stdout.split('\n')
pg={}
for l in q("select table_schema||'.'||table_name,column_name,data_type from information_schema.columns where table_schema in('olap','meta')"):
    if l: a,b,c=l.split('|'); pg.setdefault(a.split('.')[1],(a,{}))[1][b]=c
for (t,) in s.execute("select name from sqlite_master where type='table'").fetchall():
    k=t.lower()
    if k not in pg: print('skip',t); continue
    full,cols=pg[k]
    sc=[r[1] for r in s.execute(f'pragma table_info("{t}")')]
    use=[c for c in sc if c.lower() in cols]
    miss=[c for c in sc if c.lower() not in cols]
    if miss: print(t,'extra',miss)
    buf=io.StringIO(); w=csv.writer(buf)
    for r in s.execute('select %s from "%s"'%(','.join(f'"{c}"' for c in use),t)):
        o=[]
        for c,v in zip(use,r):
            ty=cols[c.lower()]
            if v is None or v=='' : o.append(None)
            elif ty=='boolean': o.append('t' if v in(1,'1','True','true','Y',True) else 'f')
            elif ty in('bigint','integer') and isinstance(v,float): o.append(int(v))
            else: o.append(v)
        w.writerow(o)
    p=subprocess.run(['psql','-c',f"copy {full} ({','.join(c.lower() for c in use)}) from stdin csv"],env=env,input=buf.getvalue(),capture_output=True,text=True)
    if p.returncode: print(t,p.stderr[:300])
