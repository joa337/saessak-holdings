import pandas as pd, re, json, glob, os, sys, sqlite3, collections
D='/mnt/project-files/data/Saessak_OLAP_Field_Dictionary_20261220.xlsx'
dd=pd.read_excel(D,'Dimension Dictionary'); fd=pd.read_excel(D,'Fact Dictionary'); ix=pd.read_excel(D,'Index')
sup=pd.read_excel(D,'Support Structures')
issues=collections.defaultdict(list)
def tables(df):
    o={}
    for tid,g in df.groupby('Table ID',sort=False): o[tid]=(g['Table Name'].iloc[0], list(g['Field Name']))
    return o
DIM=tables(dd); FACT=tables(fd); SUP=tables(sup)
ALL={**DIM,**FACT,**SUP}
NAME={v[0]:k for k,v in ALL.items()}
print('dictionary', len(DIM), len(FACT), len(SUP), sum(len(v[1]) for v in ALL.values()))
# 1 dictionary internal
for _,r in ix.iterrows():
    t=r['Table ID']
    if t not in ALL: issues['dictionary'].append(f'Index lists {t} not in sheets')
    elif ALL[t][0]!=r['Table Name']: issues['dictionary'].append(f'Index name {t} {r["Table Name"]} vs {ALL[t][0]}')
    elif pd.notna(r['Field Count']) and int(r['Field Count'])!=len(ALL[t][1]): issues['dictionary'].append(f'Index field count {t} {r["Field Count"]} vs {len(ALL[t][1])}')
for t in ALL:
    if t not in set(ix['Table ID']): issues['dictionary'].append(f'{t} missing from Index')
for t,(n,f) in ALL.items():
    dup=[x for x,c in collections.Counter(f).items() if c>1]
    if dup: issues['dictionary'].append(f'{t} duplicate fields {dup}')
for df in (dd,fd):
    for _,r in df[df['Key Role'].astype(str).str.contains('FK')].iterrows():
        dm=str(r['Dimension'])
        ids=re.findall(r'(?:DIM|FACT|SUP)-\d{3}',dm)
        if not ids: issues['dictionary'].append(f'{r["Table ID"]}.{r["Field Name"]} FK without target ({dm})')
        for i in ids:
            if i not in ALL: issues['dictionary'].append(f'{r["Table ID"]}.{r["Field Name"]} FK to missing {i}')
# 2 SQL
def sqlcols(files):
    o={}
    for f in files:
        s=open(f).read()
        for m in re.finditer(r'CREATE TABLE IF NOT EXISTS (\w+)\.(\w+) \((.*?)\n\)(?: PARTITION[^;]*)?;',s,re.S):
            cols=[l.strip().split()[0] for l in m.group(3).split('\n') if l.strip() and not l.strip().startswith(('CONSTRAINT','PRIMARY','--'))]
            o[m.group(2)]=cols
    return o
S=sqlcols(sorted(glob.glob('/tmp/repo/design/sql/0[1-3]0_*.sql')))
exp={v[0].lower():v[1] for v in ALL.values()}
for t,c in exp.items():
    if t not in S: issues['sql'].append(f'missing table {t}')
    elif S[t]!=c: issues['sql'].append(f'{t} columns differ: extra {set(S[t])-set(c)} missing {set(c)-set(S[t])}')
for t in S:
    if t not in exp and not t.endswith(tuple(f'_{y}' for y in range(2000,2100))) and not re.search(r'_\d{6}$|_default$',t): issues['sql'].append(f'table not in dictionary: {t}')
fk=open('/tmp/repo/design/sql/040_foreign_keys.sql').read()
for m in re.finditer(r'REFERENCES olap\.(\w+)',fk):
    if m.group(1) not in exp: issues['sql'].append(f'FK references unknown {m.group(1)}')
# 3 schema.json
sj=json.load(open('/tmp/repo/simulator/saessak_sim/schema.json'))
for k,v in list(sj['fact_columns'].items())+list(sj['dim_columns'].items()):
    if k not in ALL: issues['simulator schema.json'].append(f'{k} not in dictionary')
    elif v!=ALL[k][1]: issues['simulator schema.json'].append(f'{k} columns differ')
for k in list(DIM)+list(FACT):
    if k not in sj['fact_columns'] and k not in sj['dim_columns']: issues['simulator schema.json'].append(f'{k} missing')
# 4 master CSV + xlsx
for src in ['/tmp/repo/simulator/master','/mnt/project-files/simulator/master']:
    seen=set()
    for f in sorted(glob.glob(src+'/*.csv')):
        b=os.path.basename(f)[:-4]; tid,name=b[:7],b[8:]
        seen.add(tid)
        if tid not in DIM: issues['master '+src].append(f'{b} not a dictionary dimension'); continue
        if DIM[tid][0]!=name: issues['master '+src].append(f'{b} name vs {DIM[tid][0]}')
        cols=list(pd.read_csv(f,nrows=0).columns)
        if cols!=DIM[tid][1]: issues['master '+src].append(f'{tid} columns: extra {set(cols)-set(DIM[tid][1])} missing {set(DIM[tid][1])-set(cols)} order_same={sorted(cols)==sorted(DIM[tid][1])}')
    miss=set(DIM)-seen
    print(src,'csv',len(seen),'missing',sorted(miss))
MX='/mnt/project-files/data/Saessak_Synthetic_Master_Data_20261220.xlsx'
import openpyxl
wb=openpyxl.load_workbook(MX,read_only=True)
shs=[s for s in wb.sheetnames if re.match(r'DIM-\d{3}',s)]
for s in shs:
    tid=s[:7]
    if tid not in DIM: issues['master xlsx'].append(f'sheet {s} not in dictionary'); continue
    hdr=None
    for row in wb[s].iter_rows(max_row=6,values_only=True):
        if row and DIM[tid][1][0] in row: hdr=[c for c in row if c is not None]; break
    if hdr is None: issues['master xlsx'].append(f'{s}: header not found')
    elif hdr!=DIM[tid][1]: issues['master xlsx'].append(f'{s}: columns extra {set(hdr)-set(DIM[tid][1])} missing {set(DIM[tid][1])-set(hdr)}')
print('master xlsx dim sheets',len(shs), 'other sheets', [s for s in wb.sheetnames if s not in shs])
# 5 sqlite
dbs=glob.glob('/tmp/xcheck_run/**/*.sqlite',recursive=True)
if dbs:
    con=sqlite3.connect(dbs[0]); tb=[r[0] for r in con.execute("select name from sqlite_master where type='table'")]
    vw=[r[0] for r in con.execute("select name from sqlite_master where type='view'")]
    byname={}
    for t in tb: byname[t]=[r[1] for r in con.execute(f'pragma table_info("{t}")')]
    for k,(n,c) in {**DIM,**FACT}.items():
        cand=[t for t in tb if t.lower() in (n.lower(),k.lower(),k.replace('-','_').lower()) or t.lower().startswith(k.replace('-','_').lower())]
        if not cand: issues['sqlite'].append(f'missing {k} {n}'); continue
        cc=byname[cand[0]]
        if cc!=c: issues['sqlite'].append(f'{k} ({cand[0]}) extra {set(cc)-set(c)} missing {set(c)-set(cc)}')
        rows=con.execute(f'select count(*) from "{cand[0]}"').fetchone()[0]
        if rows==0: issues['sqlite (empty, info)'].append(f'{k} {n} has 0 rows')
    for v in vw:
        try: con.execute(f'select * from "{v}" limit 1').fetchall()
        except Exception as e: issues['sqlite'].append(f'view {v} fails: {e}')
    print('sqlite tables',len(tb),'views',vw)
else: print('NO sqlite yet')
# 6 text docs: ids and names
def short(n): return re.sub(r'^(Dim|Fact)_','',n).replace('_',' ').lower()
def textcheck(label,text):
    ids=set(re.findall(r'\b(DIM-\d{3}|FACT-\d{3}|SUP-\d{3})\b',text))
    bad=sorted(i for i in ids if i not in ALL and not re.match(r'DIM-6\d\d',i))
    if bad: issues[label].append(f'ids not in dictionary: {bad}')
    # names in table-like context: "| FACT-023 | Fact_X |" or "FACT-023 Bundle Transfer"
    for m in re.finditer(r'\b(DIM-\d{3}|FACT-\d{3})\b\s*[|:·,\-–]?\s*(?:\|\s*)?([A-Z][A-Za-z_ ]{2,40}?)(?=\s*(?:\||\(|\n|:|,|\.|$|<))',text):
        i,nm=m.group(1),m.group(2).strip()
        if i in ALL:
            want=short(ALL[i][0]); got=short(nm)
            if got!=want and not want.startswith(got) and not got.startswith(want) and got not in ('one','the','and','see','plus','also','fact','dim','with','time','for'):
                issues[label+' (name check)'].append(f'{i}: "{nm}" vs dictionary {ALL[i][0]}')
    return ids
doc=open('/tmp/olapdoc_now.txt').read() if os.path.exists('/tmp/olapdoc_now.txt') else ''
if doc: textcheck('OLAP Claude Doc',doc)
for f in sorted(glob.glob('/tmp/repo/docs/architecture/*.md'))+glob.glob('/tmp/repo/design/**/*.md',recursive=True)+glob.glob('/tmp/repo/design/api/**/*.y*ml',recursive=True):
    textcheck('PR '+f.replace('/tmp/repo/',''),open(f).read())
for f in ['/mnt/project-files/data/diagrams/OLAP_Dimension_Map_20261221.html','/tmp/repo/simulator/README.md']:
    t=re.sub('<[^>]+>','\n',open(f).read()); ids=textcheck(os.path.basename(f),t)
    if 'Dimension_Map' in f:
        miss=sorted(set(DIM)|set(FACT)-ids)
        miss=sorted((set(DIM)|set(FACT))-ids)
        if miss: issues['diagram'].append(f'not shown: {miss}')
# 7 generation rules
R='/mnt/project-files/data/Saessak_Synthetic_Generation_Rules_20261220.xlsx'
wb=openpyxl.load_workbook(R,read_only=True)
for s in wb.sheetnames:
    txt='\n'.join(' | '.join(str(c) for c in row if c is not None) for row in wb[s].iter_rows(values_only=True))
    ids=textcheck('rules:'+s,txt)
    if s in ('Fact Rules',):
        miss=sorted(set(FACT)-ids)
        if miss: issues['rules:Fact Rules'].append(f'facts without rule: {miss}')
# simulator code references
code='\n'.join(open(f).read() for f in glob.glob('/tmp/repo/simulator/saessak_sim/*.py'))
used=set(re.findall(r"'((?:DIM|FACT)-\d{3})'",code))
bad=sorted(u for u in used if u not in ALL)
if bad: issues['simulator code'].append(f'ids not in dictionary: {bad}')
nf=sorted(set(FACT)-used)
if nf: issues['simulator code'].append(f'facts never written: {nf}')
print()
for k,v in issues.items():
    print('##',k,len(v))
    for x in v[:40]: print('  ',x)
