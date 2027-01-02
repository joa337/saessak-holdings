import pandas as pd, json, html
x='design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx'
d=pd.read_excel(x,'Dimension Dictionary'); f=pd.read_excel(x,'Fact Dictionary')
pk={g['Field Name'].iloc[0]:t for t,g in d.groupby('Table ID',sort=False)}
pk['date_key']='DIM-001'; pk['lot_key']='DIM-008'; pk['input_lot_key']='DIM-008'; pk['position_key']='DIM-005'
pk['recipe_key']='DIM-102'; pk['process_key']='DIM-101'; pk['parameter_key']='DIM-201'; pk['setpoint_key']='DIM-202'
pk['grade_key']='DIM-302'; pk['inspector_key']='DIM-014'; pk['processing_op_key']='DIM-401'; pk['operating_profile_key']='DIM-110'
pk['model_key']='DIM-501'; pk['run_key']='DIM-506'; pk['from_location_key']='DIM-002'; pk['to_location_key']='DIM-002'
pk['seller_entity_key']='DIM-606'; pk['buyer_entity_key']='DIM-606'; pk['from_axis_key']='DIM-601'; pk['to_axis_key']='DIM-601'
pk['from_warehouse_key']='DIM-403'; pk['to_site_key']='DIM-607'; pk['harvest_spec_key']='DIM-115'; pk['confidence_band_key']='DIM-505'; pk['lift_equipment_key']='DIM-015'; pk['method_key']='DIM-117'; pk['zone_key']='DIM-121'; pk['from_zone_key']='DIM-121'; pk['to_zone_key']='DIM-121'; pk['hazard_key']='DIM-303'; pk['mix_key']='DIM-119'; pk['requester_key']='DIM-014'; pk['approver_key']='DIM-014'; pk['owner_party_key']='DIM-614'; pk['holder_party_key']='DIM-614'; pk['counter_party_key']='DIM-614'; pk['charged_entity_key']='DIM-606'; pk['receiving_entity_key']='DIM-606'; pk['paying_entity_key']='DIM-606'
DN={t:g['Table Name'].iloc[0].replace('Dim_','').replace('_',' ') for t,g in d.groupby('Table ID',sort=False)}
FN={t:g['Table Name'].iloc[0].replace('Fact_','').replace('_',' ') for t,g in f.groupby('Table ID',sort=False)}
FL={t:sorted({r for r in g['Dimension'] if isinstance(r,str) and r.startswith('DIM-')}) for t,g in f.groupby('Table ID',sort=False)}
GROUPS=[('0','Core','Time, place, crop, product, people'),('1','Production operations','Process, recipe, LOT inputs, 8·3·2·1 rules, sanitation, substrate mix, hygiene zones, poultry houses, flocks, product LOT'),
 ('2','Environment, control','Parameters, setpoints, sensors, alarms'),('3','Quality and resources','Grades, defects, materials, energy, cost, labour cost groups'),
 ('4','Distribution and sales','Processing, warehouse, transport, channels, price, menu, recipes, supply agreements, storage locations, delivery waves'),('5','AI','Models, predictions, decisions, runs'),
 ('6','Network and entities','Axis, service area, hub grade, legal entity, site, store, funding stage, asset, account, party')]
g_of=lambda t: t[4]
dims=sorted(DN)
STAGES=[('Plan and grow',['FACT-001','FACT-002','FACT-023','FACT-003','FACT-056','FACT-009']),('Environment and equipment',['FACT-004','FACT-005','FACT-007']),
 ('Quality and processing',['FACT-008','FACT-010']),('Resources and cost',['FACT-006','FACT-057','FACT-015','FACT-043']),('Funding, assets, accounts',['FACT-044','FACT-045','FACT-046','FACT-047']),
 ('Stock, delivery and sales',['FACT-011','FACT-012','FACT-013','FACT-014','FACT-016']),('AI',['FACT-017','FACT-018']),
 ('Network and group',['FACT-019','FACT-020','FACT-021','FACT-022']),
 ('Seed, substrate and hygiene',['FACT-042','FACT-024','FACT-025','FACT-026','FACT-027','FACT-028']),
 ('Purchasing, kitchen, stores',['FACT-029','FACT-030','FACT-031','FACT-032','FACT-033','FACT-034','FACT-041']),
 ('Logistics center',['FACT-039','FACT-040']),
 ('Requests and supply',['FACT-048','FACT-049','FACT-055']),('Box, trip, signature, return',['FACT-050','FACT-051','FACT-058','FACT-053','FACT-052','FACT-054']),
 ('Poultry and resource loop',['FACT-035','FACT-036','FACT-037','FACT-038'])]
NF=len(FN)
E=html.escape
# ---------- overview SVG: dimension groups around the fact core ----------
W=1200
gx=[(20,20),(320,20),(620,20),(920,20),(20,0),(320,0),(920,0)]
cols={g[0]:[t for t in dims if g_of(t)==g[0]] for g in GROUPS}
lh=17
def gbox(x,y,code,name,items,w=260):
    h=46+lh*len(items)+8
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="gb"/>'
    s+=f'<text x="{x+14}" y="{y+22}" class="gt">{E(name)}</text><text x="{x+w-14}" y="{y+22}" class="gc" text-anchor="end">DIM-{code}xx · {len(items)}</text>'
    for i,t in enumerate(items):
        s+=f'<text x="{x+14}" y="{y+44+i*lh}" class="it"><tspan class="id">{t[4:]}</tspan>  {E(DN[t])}</text>'
    return s,h
parts=[];hs={}
order=['0','1','2','3','6','4','5']
# top row: 0,1,2,3 ; bottom row: 6,4,5 ; fact core in middle band
top=['0','1','2','3']; bot=['6','4','5']
name={g[0]:g[1] for g in GROUPS}
y0=20; tops=[]
for i,c in enumerate(top):
    s,h=gbox(20+i*295,y0,c,name[c],cols[c],270); parts.append(s); tops.append(h)
ymid=y0+max(tops)+40
# fact core
fh=36+len(STAGES)*20+22*0
core_w=W-40
core_h=30+ sum(1 for _ in STAGES)*22+10
cx=20; cy=ymid
fs=f'<rect x="{cx}" y="{cy}" width="{core_w}" height="{core_h}" rx="8" class="fb"/>'
fs+=f'<text x="{cx+16}" y="{cy+24}" class="ft">{NF} Facts – what happened, measured (grain: one row per event, reading or day)</text>'
for i,(st,fl) in enumerate(STAGES):
    yy=cy+50+i*22
    fs+=f'<text x="{cx+16}" y="{yy}" class="fst">{E(st)}</text>'
    fs+=f'<text x="{cx+230}" y="{yy}" class="fi">'+'   '.join(f'<tspan class="id">{t[5:]}</tspan> {E(FN[t])}' for t in fl)+'</text>'
parts.append(fs)
yb=cy+core_h+40; bh=[]
for i,c in enumerate(bot):
    w=380
    s,h=gbox(20+i*393,yb,c,name[c],cols[c],w); parts.append(s); bh.append(h)
H=yb+max(bh)+20
# connectors: each group box to the fact core, labelled with facts using it
use={c:sum(1 for t in FL if any(g_of(dd)==c for dd in FL[t])) for c in name}
con=''
for i,c in enumerate(top):
    x=20+i*295+135; con+=f'<line x1="{x}" y1="{y0+tops[i]}" x2="{x}" y2="{cy}" class="ln" marker-end="url(#a)"/><text x="{x+8}" y="{y0+tops[i]+24}" class="ll">used by {use[c]} facts</text>'
for i,c in enumerate(bot):
    x=20+i*393+190; con+=f'<line x1="{x}" y1="{yb}" x2="{x}" y2="{cy+core_h}" class="ln" marker-end="url(#a)"/><text x="{x+8}" y="{cy+core_h+24}" class="ll">used by {use[c]} facts</text>'
svg1=f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{len(dims)} dimensions in seven groups around {NF} facts"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>{con}{"".join(parts)}</svg>'

# ---------- hierarchy SVG ----------
def node(x,y,t,w=150,hl=False,label=None):
    lab=label or DN[t]
    return f'<rect x="{x}" y="{y}" width="{w}" height="46" rx="6" class="{"nh" if hl else "nb"}"/><text x="{x+w/2}" y="{y+19}" text-anchor="middle" class="nt">{E(lab)}</text><text x="{x+w/2}" y="{y+36}" text-anchor="middle" class="nid">{t}</text>'
def arr(x1,y1,x2,y2,lab=None,ly=-6):
    s=f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="ln" marker-end="url(#b)"/>'
    if lab: s+=f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2+ly}" text-anchor="middle" class="ll">{E(lab)}</text>'
    return s
p=[]
NW=150
# row 1: physical chain
chain=[('DIM-601',None),('DIM-602',None),('DIM-002','Hub (location)'),('DIM-003',None),('DIM-004',None),('DIM-005','Shaft position')]
X=[10+i*200 for i in range(len(chain))]; Y=40
p.append(f'<text x="10" y="24" class="rt">Where: physical hierarchy (country → axis → service area → hub → facility → module → shaft)</text>')
for i,(t,l) in enumerate(chain):
    p.append(node(X[i],Y,t,NW,True,l))
    if i: p.append(arr(X[i-1]+NW,Y+23,X[i]-2,Y+23,'contains',-6))
# side links under chain
p.append(node(X[2],Y+90,'DIM-604',NW)); p.append(arr(X[2]+75,Y+88,X[2]+75,Y+48,'grade (A–D)',-0))
p.append(node(X[1],Y+90,'DIM-603',NW)); p.append(arr(X[1]+75,Y+48,X[1]+75,Y+88,'delivery lines',0))
p.append(node(X[0],Y+90,'DIM-605',NW,label='Hub relationship')); 
p.append(node(X[3],Y+90,'DIM-606',NW)); p.append(arr(X[3]+75,Y+88,X[3]+75,Y+48,'owns',0))
p.append(node(X[4],Y+90,'DIM-015',NW)); p.append(arr(X[4]+75,Y+48,X[4]+75,Y+88,'has',0))
p.append(node(X[5],Y+90,'DIM-204',NW)); p.append(arr(X[4]+NW,Y+113,X[5]-2,Y+113,'sensors',-6))
p.append(node(X[3],Y+175,'DIM-607',NW)); p.append(arr(X[3]+75,Y+136,X[3]+75,Y+173,'',0)); p.append(f'<text x="{X[3]+82}" y="{Y+160}" class="ll">sites</text>')
p.append(node(X[2],Y+175,'DIM-608',NW)); p.append(arr(X[3]-2,Y+198,X[2]+NW+2,Y+198,'stores',-6))
p.append(node(X[4],Y+175,'DIM-403',NW)); p.append(arr(X[3]+NW+2,Y+198,X[4]-2,Y+198,'warehouses',-6))
# row 2: crop chain
Y2=Y+290
p.append(f'<text x="10" y="{Y2-16}" class="rt">What: crop and production hierarchy (crop → variety → LOT → product → sale)</text>')
cc=[('DIM-006',None),('DIM-007',None),('DIM-008','Production LOT'),('DIM-010',None),('DIM-409',None),('DIM-406',None)]
for i,(t,l) in enumerate(cc):
    p.append(node(X[i],Y2,t,NW,True,l))
labs=['has','sown as','becomes','priced','sold via']
for i in range(1,len(cc)): p.append(arr(X[i-1]+NW,Y2+23,X[i]-2,Y2+23,labs[i-1],-6))
colsub={0:['DIM-112','DIM-110'],1:['DIM-102','DIM-114'],2:['DIM-103','DIM-104','DIM-012'],3:['DIM-115','DIM-301','DIM-402'],4:['DIM-116','DIM-113','DIM-111']}
for ci,ts in colsub.items():
    for j,t in enumerate(ts): p.append(node(X[ci],Y2+90+j*60,t,NW))
p.append(arr(X[0]+75,Y2+48,X[0]+75,Y2+88,'',0)); p.append(f'<text x="{X[0]+82}" y="{Y2+72}" class="ll">size, profile</text>')
p.append(arr(X[1]+75,Y2+48,X[1]+75,Y2+88,'',0)); p.append(f'<text x="{X[1]+82}" y="{Y2+72}" class="ll">recipe, cycle</text>')
p.append(arr(X[2]+75,Y2+48,X[2]+75,Y2+88,'',0)); p.append(f'<text x="{X[2]+82}" y="{Y2+72}" class="ll">inputs</text>')
p.append(arr(X[3]+75,Y2+48,X[3]+75,Y2+88,'',0)); p.append(f'<text x="{X[3]+82}" y="{Y2+72}" class="ll">spec, standard</text>')
p.append(arr(X[2]+75,Y2+208,X[2]+75,Y2+198,'',0)); p.append(f'<text x="{X[2]+82}" y="{Y2+206}" class="ll">supplies</text>')
p.append(f'<polyline points="{X[2]+NW-10},{Y2+46} {X[2]+NW-10},{Y2+60} {X[4]+120},{Y2+60} {X[4]+120},{Y2+87}" class="ln" marker-end="url(#b)"/>')
p.append(f'<text x="{X[4]+125}" y="{Y2+78}" class="ll">follows 8·3·2·1 rule</text>')
p.append(arr(X[4]+75,Y2+136,X[4]+75,Y2+148,'',0)); p.append(arr(X[4]+75,Y2+196,X[4]+75,Y2+208,'',0))
p.append(f'<text x="{X[4]+NW+10}" y="{Y2+176}" class="ll">rule = shaft</text><text x="{X[4]+NW+10}" y="{Y2+192}" class="ll">configuration ×</text><text x="{X[4]+NW+10}" y="{Y2+208}" class="ll">harvest config.</text>')
H2=Y2+280

svg2=f'<svg viewBox="0 0 {X[-1]+NW+90} {H2}" role="img" aria-label="Physical hierarchy from axis to shaft, and crop hierarchy from crop to sale"><defs><marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>{"".join(p)}</svg>'

# ---------- matrix ----------
gcode=[g[0] for g in GROUPS]
rows=''
for st,fl in STAGES:
    rows+=f'<tr class="sg"><td colspan="{len(gcode)+2}">{E(st)}</td></tr>'
    for t in fl:
        cells=''
        for c in gcode:
            ds=[dd for dd in FL[t] if g_of(dd)==c]
            cells+=f'<td class="m" title="{E(", ".join(DN[z] for z in ds))}">'+(f'<b>{len(ds)}</b>' if ds else '')+'</td>'
        rows+=f'<tr><td class="fid">{t}</td><td>{E(FN[t])}</td>{cells}</tr>'
head='<tr><th>Fact</th><th>Name</th>'+''.join(f'<th>{c}xx<br><span>{E(n)}</span></th>' for c,n,_ in GROUPS)+'</tr>'
json.dump(dict(svg1=svg1,svg2=svg2,matrix=f'<table><thead>{head}</thead><tbody>{rows}</tbody></table>',ndims=len(dims),nfacts=NF),open('/tmp/md/parts.json','w'))
print(len(dims), use)
