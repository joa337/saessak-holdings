import pandas as pd, random, datetime as dt, json, os
random.seed(20261220)
DICT='design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx'
dd=pd.read_excel(DICT,'Dimension Dictionary')
COLS={t:list(g['Field Name']) for t,g in dd.groupby('Table ID',sort=False)}
TNAME=dict(zip(dd['Table ID'],dd['Table Name']))
RUN='MD-SYN-20261220-01'; NOW='2026-12-20T04:30:00Z'
T={}      # table id -> list of row dicts
K={}      # table id -> natural id -> key
ASSUME=[] # (table, field, value/rule, basis)
def A(t,f,v,b): ASSUME.append((t,f,v,b))
def add(tid, nk, **kw):
    rows=T.setdefault(tid,[]); K.setdefault(tid,{})
    key=len(rows)+1
    pk=COLS[tid][0]; r={pk:key}; r.update(kw)
    nkf=COLS[tid][1]; r[nkf]=nk
    rows.append(r); K[tid][nk]=key; return key
def k(tid,nk): return K[tid][nk]

# ---------- network ----------
for ax,name,seq in [('AX-W','West axis','PJ-01, HS-01, GJ-01, NW-01'),('AX-E','East axis','PC-01, YJ-01, SJ-01, GY-01, MY-01')]:
    add('DIM-601',ax,axis_name=name,hub_sequence=seq)
for g,mn,mx,s in [('A',1700000,2300000,1),('B',3400000,4600000,2),('C',5100000,6900000,3),('D',6800000,9200000,4)]:
    add('DIM-604',g,population_min=mn,population_max=mx,module_sets=s)
HUBS=[ # id,name,axis,province,city,lat,lon,grade,pop,status,cities,lines,basis
 ('PJ-01','Paju','AX-W','Gyeonggi-do','Paju',37.760,126.780,'C',5120000,'planned','Paju, Goyang, Gimpo, Bucheon, Gwangmyeong, Incheon Seo-gu, Bupyeong, Michuhol, Gyeyang, Dong-gu, Ganghwa',['Goyang, Paju','Gimpo, Incheon Seo-gu, Ganghwa','Bucheon, Gwangmyeong','Incheon Bupyeong, Gyeyang, Michuhol, Dong-gu'],'PROJ'),
 ('HS-01','Hwaseong','AX-W','Gyeonggi-do','Hwaseong',37.199,126.831,'C',6540000,'planned','Hwaseong, Suwon, Pyeongtaek, Anyang, Gunpo, Osan, Uiwang, Anseong, Gwacheon, Siheung, Ansan, Incheon Yeonsu, Namdong, Jung-gu (incl. airport), Ongjin',['Suwon, Hwaseong, Osan','Pyeongtaek, Anseong','Anyang, Gunpo, Uiwang, Gwacheon','Ansan, Siheung','Incheon Yeonsu, Namdong, Jung-gu, Ongjin'],'PROJ'),
 ('GJ-01','Gongju','AX-W','Chungcheongnam-do','Gongju',36.446,127.119,'A',2040000,'planned','Gongju, Sejong, Daejeon, Nonsan',['Daejeon','Sejong','Nonsan'],'PROJ'),
 ('NW-01','Namwon','AX-W','Jeonbuk-do','Namwon',35.416,127.390,'C',5600000,'planned','Gwangju, Jeonnam, Jeonju, Iksan, Wanju, Gimje, Gunsan, south Jeonbuk, Jinju, Sacheon, Tongyeong, Geoje, Geochang',['Gwangju, Jeonnam','Jeonju area, Gunsan','South Jeonbuk','West Gyeongnam'],'PROJ'),
 ('PC-01','Pocheon','AX-E','Gyeonggi-do','Pocheon',37.895,127.200,'A',2010000,'planned','Uijeongbu, Namyangju, Yangju, Guri, Dongducheon, Gapyeong, Yeoncheon, Pocheon',['Pocheon, Yangju, Uijeongbu','Dongducheon, Yeoncheon','Namyangju, Guri, Gapyeong'],'PROJ'),
 ('YJ-01','North Yeoju','AX-E','Gyeonggi-do','Yeoju',37.298,127.637,'B',3840000,'planned','Yongin, Seongnam, Hanam, Gwangju (Gyeonggi), Icheon, Yeoju, Yangpyeong, Wonju, Chuncheon',['Yongin','Seongnam, Hanam, Gwangju','Icheon, Yeoju, Yangpyeong','Wonju','Chuncheon'],'PROJ'),
 ('SJ-01','Sangju','AX-E','Gyeongsangbuk-do','Sangju',36.411,128.159,'A',2100000,'planned','Sangju, Gumi, Gimcheon, Andong, Yeongju, Mungyeong, Yecheon, Uiseong, Cheongju, Chungju, Jecheon',['Cheongju','Chungju','Sangju area'],'PROJ'),
 ('GY-01','Gyeongju','AX-E','Gyeongsangbuk-do','Gyeongju',35.856,129.225,'A',1910000,'planned','Gyeongju, Ulsan, Pohang, Yeongcheon',['Ulsan','Pohang','Yeongcheon'],'PROJ'),
 ('MY-01','Miryang','AX-E','Gyeongsangnam-do','Miryang',35.504,128.746,'D',7600000,'planned','Busan, Daegu, Changwon, Gimhae, Yangsan, Haman',['Busan','Daegu','Changwon, Gimhae, Yangsan, Haman'],'PROJ'),
]
A('DIM-002/602','population, grade, cities','PJ-01 C 5.12M, HS-01 C 6.54M, PC-01 A 2.01M, YJ-01 B 3.84M (19 units, 380 SS rows in total)','Integrated Operating Plan section 9 (sent 2026-11-17), resident registration Oct 2026; delivery-line grouping is a SYNTHETIC placeholder')
A('DIM-602','population','GJ 2.04M, NW 5.6M, GY 1.91M, MY 7.6M','Project hub layout notes (2026-11-10), resident registration Oct 2026')
A('DIM-602','population, Sangju','SJ 2.23M (was 2.1M until 2027-01-01)','Integrated Operating Plan section 9 (sent 2026-11-17), resident registration Oct 2026')
A('DIM-002','latitude, longitude','Approximate city centre of the hub city','Rule; real site coordinates to follow site selection')
for h in HUBS:
    hid,nm,ax,prov,city,lat,lon,gr,pop,st,cities,lines,basis=h
    sa='SA-'+hid[:2]
    add('DIM-602',sa,service_area_name=f'{nm} service area',supplying_hub_id=hid,axis_key=k('DIM-601',ax),cities=cities,population=pop,population_ref_date='2026-10-31')
    add('DIM-002',hid,hub_name=nm,country_code='KOR',province=prov,city=city,axis_key=k('DIM-601',ax),service_area_key=k('DIM-602',sa),hub_grade_key=k('DIM-604',gr),latitude=lat,longitude=lon,hub_status=st)
    for i,l in enumerate(lines,1):
        add('DIM-603',f'{sa}-DL{i}',service_area_key=k('DIM-602',sa),line_no=i,cities_served=l,route_km=None)
    add('DIM-408',f'MKT-{sa}',service_area_key=k('DIM-602',sa),market_type='Service area market',population=pop,population_ref_date='2026-10-31')
add('DIM-408','MKT-SEOUL',service_area_key=None,market_type='Delivery-only market',population=None,population_ref_date=None)
A('DIM-603','route_km','Left empty','Set in step 3 from road distances')
for a,b in [('GJ-01','NW-01'),('GY-01','MY-01'),('SJ-01','YJ-01')]:
    add('DIM-605',f'REL-{a[:2]}{a[3:]}-{b[:2]}{b[3:]}',hub_a_key=k('DIM-002',a),hub_b_key=k('DIM-002',b),relationship_type='Volume complement')
A('DIM-605','SJ-01 to YJ-01','Sangju complement = North Yeoju (Gangwon side)','Project notes: Sangju linked to the Gangwon-side hub, North Yeoju')

# ---------- entities, sites ----------
add('DIM-606','ENT-UK-HOLD',entity_name='Saessak Holdings',entity_type='Holding company',country_code='GBR',parent_entity_id=None,parent_ownership_pct=None,functional_currency='GBP')
add('DIM-606','ENT-KR',entity_name='Saessak Holdings Korea',entity_type='Operating company (incl. sales business)',country_code='KOR',parent_entity_id='ENT-UK-HOLD',parent_ownership_pct=100,functional_currency='KRW')
for h in HUBS:
    add('DIM-606',f'ENT-APC-{h[0][:2]}',entity_name=f'Agricultural Production Corporation {h[1]}',entity_type='Agricultural production corporation',country_code='KOR',parent_entity_id='ENT-KR',parent_ownership_pct=90,functional_currency='KRW')
A('DIM-606','Agricultural Production Corporation','One per hub, Korea 90% / farmers 10%','Ownership from project notes; one corporation per hub is a SYNTHETIC assumption')
SITE_TYPES=[('PROD','Production hub','APC'),('SHIP','Shipping warehouse','APC'),('LC','Logistics center','KR'),('CK','Central kitchen','KR'),('BK','Bakery','KR'),('OFF','Office','KR')]
for h in HUBS:
    hc=h[0][:2]
    for code,typ,own in SITE_TYPES:
        ent=f'ENT-APC-{hc}' if own=='APC' else 'ENT-KR'
        add('DIM-607',f'SITE-{h[0].replace("-","")}-{code}',site_type=typ,legal_entity_key=k('DIM-606',ent),location_key=k('DIM-002',h[0]),parcel_id=None,site_area_m2=None)
A('DIM-607','sites','Each hub: production, shipping warehouse (APC parcel); logistics center, central kitchen, bakery, office (Korea parcel)','Project notes: each entity owns its own parcel')

# ---------- facilities, modules, positions ----------
SS_C,SS_R,CS_C,CS_R=20,20,16,10
A('DIM-004','SS module size','20 columns x 20 rows = 400 shafts per set','Project SS unit cost basis (2026-12-17)')
A('DIM-004','CS module size','16 columns x 10 rows = 160 shafts per set','Project hub layout notes (2026-11-10); may be outdated')
A('DIM-005','shaft group','2 rows per shaft group (SS 10 groups of 40 shafts, CS 5 groups of 32)','SYNTHETIC assumption')
gsets={'A':1,'B':2,'C':3,'D':4}
ZR=random.Random(4242)
ZONES=[ # code, name, function, floor, hygiene class, gowning
 ('RCV','Material receipt and store','Receipt',1,'INTERMEDIATE',False),
 ('PRE','Seed and substrate pre-treatment','Pre-treatment',1,'INTERMEDIATE',True),
 ('SOW','Sowing and crate fixing','Sowing',1,'CLEAN',True),
 ('F5','Floor 5 input (dark)','Growing',5,'CLEAN',True),
 ('F4','Floor 4 dark germination','Growing',4,'CLEAN',True),
 ('F3','Floor 3 greening','Growing',3,'CLEAN',True),
 ('F2','Floor 2 growing','Growing',2,'CLEAN',True),
 ('HARV','Floor 1 harvest','Harvest',1,'CLEAN',True),
 ('PACK','Packing','Packing',1,'CLEAN',True),
 ('WASH','Crate and frame washing','Washing',1,'DIRTY',False),
 ('WASTE','Spent substrate and waste','Waste',1,'DIRTY',False)]
A('DIM-121','zones','11 zones per production building: receipt, pre-treatment, sowing, floors 5 to 2, harvest, packing (clean), washing and waste (dirty)','SYNTHETIC layout following the shaft design floors; zone plan to be set in design')
SERIAL={}
A('DIM-004','CS module class per set','Set 1 CS-02, set 2 CS-03, set 3 CS-01, set 4 CS-02 (so grade A hubs run CS-02 only; Namwon and Miryang run all three)','SYNTHETIC placeholder for the CS class mix by hub')
A('DIM-004','module ID','Hub-facility-family-tiers per harvest-serial, for example GJ-01-F01-SS-08-01, GJ-01-F01-CS-02-01','Follows the SS / CS-03 / CS-02 / CS-01 classification (2026-12-20)')
for h in HUBS:
    hid=h[0]; hc=hid[:2]; sets=gsets[h[7]]
    fac=f'{hid}-F01'
    add('DIM-003',fac,location_key=k('DIM-002',hid),legal_entity_key=k('DIM-606',f'ENT-APC-{hc}'),building_name='Production building 1',building_use='Production',floor_count=5,gross_floor_area_m2=None,commissioning_date=None)
    for zc,zn,zf,fl,cl,gw in ZONES:
        add('DIM-121',f'{fac}-Z-{zc}',facility_key=k('DIM-003',fac),zone_name=zn,zone_function=zf,floor_level=fl,hygiene_class=cl,gowning_required=gw)
    for s in range(1,sets+1):
        cs_class=['CS-02','CS-03','CS-01','CS-02'][s-1]
        for mt,cols,rows,cls in (('SS',SS_C,SS_R,'SS'),('CS',CS_C,CS_R,cs_class)):
            nn='08' if cls=='SS' else cls[3:]
            ser=SERIAL.setdefault((fac,cls),0)+1; SERIAL[(fac,cls)]=ser
            mid=f'{fac}-{mt}-{nn}-{ser:02d}'
            tiers={'SS':72,'CS-03':63,'CS-02':62,'CS-01':61}[cls]
            mk=add('DIM-004',mid,facility_key=k('DIM-003',fac),module_type=mt,module_class=cls,module_serial=f'{nn}-{ser:02d}',column_count=cols,row_count=rows,shaft_count=cols*rows,tiers_per_shaft=tiers,module_status='planned')
            n=0
            for r in range(1,rows+1):
                for c in range(1,cols+1):
                    n+=1
                    add('DIM-005',f'{mid}-C{c:02d}-R{r:02d}',module_key=mk,column_no=c,row_no=r,shaft_id=f'SH-{n:04d}',shaft_group_id=f'SG-{(r+1)//2:02d}',lid_barcode=f'{mid}|C{c:02d}|R{r:02d}',tier_definition=str(tiers))

# ---------- crops, profiles ----------
for code,nm,tph,dens in [('8',"Microgreens / SS",8,'High density'),('3','Small Salad',3,'Medium density'),('2','Leafy Greens / CS',2,'Standard density'),('1','Large Crop',1,'Per-plant space')]:
    add('DIM-111',code,tiers_per_harvest=tph,configuration_name=nm,density_class=dens)
for code,nm in [('MICRO','Micro'),('SMALL','Small'),('STANDARD','Standard'),('LARGE','Large')]:
    add('DIM-112',code,size_class_name=nm,typical_max_height_mm=None)
PROF=[('MICRO','Microgreens','8','MICRO','SS',9,3),('SMALL_SALAD','Small salad','3','SMALL','CS-03',21,3),('LEAFY','Leafy greens','2','STANDARD','CS-02',31,3),('LARGE','Large crop','1','LARGE','CS-01',61,3)]
CLASS_OF={p[0]:p[4] for p in PROF}
A('DIM-114','cycle_days, dark_days','Microgreens 9 days (3 dark); small salad 21; leafy 31; large 61 (3 dark each)','Project plan: microgreens from the shaft design (9 days, 72 tiers); CS cycles of 21, 31 and 61 days (2026-11-24, 2026-12-19), still under study. Dark days of CS crops are SYNTHETIC placeholders')
A('DIM-110','module_class','SS = 8-tier only; CS-03 small salad, CS-02 leafy greens, CS-01 large crop','Project decision (2026-12-20)')
for code,nm,hc,sc,mts,cyc,dark in PROF:
    add('DIM-110',code,operating_profile_name=nm,harvest_configuration_key=k('DIM-111',hc),crop_size_class_key=k('DIM-112',sc),module_class=mts)
    tph=int(hc); tiers=tph*cyc
    add('DIM-113',f'SHC-{tiers}T-H{hc}',harvest_configuration_key=k('DIM-111',hc),tiers_per_shaft=tiers,tier_pitch_mm=250 if hc=='8' else None,crate_type='A' if hc=='8' else 'B',dark_tiers=dark*tph,irrigated_blocks='alternate 8-tier blocks after dark zone; none on floor 1' if hc=='8' else None)
A('DIM-113','tiers_per_shaft','Tiers = tiers per harvest x cycle days (one harvest step per day)','Rule; gives 72 tiers for microgreens as in the shaft design')
A('DIM-113','tier_pitch_mm','250 mm for microgreens; others empty','Project shaft design (25 cm per tier); others to set in design')
CROPS=[ # crop id, name, category, profile, module type, varieties
 ('CROP-001','Radish microgreens','Microgreens','MICRO','SS',['Red radish','Daikon radish']),
 ('CROP-002','Broccoli microgreens','Microgreens','MICRO','SS',['Broccoli']),
 ('CROP-003','Pea shoots','Microgreens','MICRO','SS',['Green pea']),
 ('CROP-004','Sunflower microgreens','Microgreens','MICRO','SS',['Black oil sunflower']),
 ('CROP-005','Red cabbage microgreens','Microgreens','MICRO','SS',['Red cabbage']),
 ('CROP-006','Buckwheat microgreens','Microgreens','MICRO','SS',['Buckwheat']),
 ('CROP-007','Baby leaf mix','Small salad','SMALL_SALAD','SS',['Baby leaf mix']),
 ('CROP-008','Arugula','Small salad','SMALL_SALAD','SS',['Wild arugula','Salad arugula']),
 ('CROP-009','Mizuna','Small salad','SMALL_SALAD','SS',['Green mizuna']),
 ('CROP-010','Leaf lettuce','Leafy greens','LEAFY','CS',['Green leaf lettuce','Red leaf lettuce']),
 ('CROP-011','Romaine','Leafy greens','LEAFY','CS',['Romaine']),
 ('CROP-012','Kale','Leafy greens','LEAFY','CS',['Curly kale']),
 ('CROP-013','Butterhead lettuce','Large crop','LARGE','CS',['Butterhead whole head']),
 ('CROP-014','Pak choi','Large crop','LARGE','CS',['Large pak choi']),
]
A('DIM-006/007','crops and varieties','14 crops, 17 varieties across the four profiles, plus 3 cereal sprouts that are not simulated yet','SYNTHETIC list for simulation; real line-up to come from the pilot and sales plan')
seedrate={'MICRO':(60,180),'SMALL_SALAD':(15,30),'LEAFY':(None,None),'LARGE':(None,None)}
A('DIM-007','seed_rate_g_per_crate','Microgreens 60-180 g, small salad 15-30 g; leafy and large empty (transplanted plants)','SYNTHETIC placeholder')
vn=0
prof_cycle={p[0]:(p[5],p[6]) for p in PROF}
for cid,nm,cat,prof,mt,vars_ in CROPS:
    add('DIM-006',cid,crop_name=nm,crop_category=cat,module_class=CLASS_OF[prof])
    for v in vars_:
        vn+=1; vid=f'VAR-{vn:03d}'; cyc,dark=prof_cycle[prof]
        lo,hi=seedrate[prof]; sr=round(random.uniform(lo,hi),0) if lo else None
        vk=add('DIM-007',vid,crop_key=k('DIM-006',cid),variety_name=v,variety_code=f'SYN-{vn:03d}',standard_cycle_days=cyc,standard_dark_days=dark,seed_rate_g_per_crate=sr,operating_profile_key=k('DIM-110',prof),growth_cycle_key=None)
        gc=add('DIM-114',f'GC-{vid}-{cyc}D',variety_key=vk,operating_profile_key=k('DIM-110',prof),cycle_days=cyc,dark_days=dark,harvests_per_day=1)
        T['DIM-007'][-1]['growth_cycle_key']=gc

# operating rules (DIM-116): profile x harvest configuration x shaft configuration x module type
SHC={p[0]:f"SHC-{int(p[2])*p[5]}T-H{p[2]}" for p in PROF}
OR=[('MICRO','SS',True,'Project decision: SS = 8-tier harvest only; 72 tiers, 9 days, 250 mm pitch'),
    ('SMALL_SALAD','CS-03',True,'Project decision (2026-12-20): CS-03 = 3-tier harvest; 21-day cycle under study'),
    ('LEAFY','CS-02',True,'Project decision (2026-12-20): CS-02 = 2-tier harvest; 31-day cycle, 62 tiers, under study'),
    ('LARGE','CS-01',True,'Project decision (2026-12-20): CS-01 = 1-tier harvest; 61-day cycle under study')]
for prof,mt,ok,basis in OR:
    p=[x for x in PROF if x[0]==prof][0]; tph=int(p[2])
    add('DIM-116',f"OR-{mt.replace('-','')}-H{p[2]}",operating_profile_key=k('DIM-110',prof),harvest_configuration_key=k('DIM-111',p[2]),shaft_configuration_key=k('DIM-113',SHC[prof]),module_class=mt,crates_per_harvest_unit=tph,harvest_steps_per_day=1,shaft_capacity_crates_per_day=tph,min_tier_pitch_mm=250 if prof=='MICRO' else None,max_plant_height_mm=100 if prof=='MICRO' else None,changeover_days=None,is_allowed=ok,rule_basis=basis)
A('DIM-116','max_plant_height_mm','100 mm for microgreens; others empty','Project shaft design note (microgreens stay under 10 cm)')
A('DIM-116','changeover_days','Empty','Set when shaft set-up change procedure is designed')

# ---------- growth stages, process, status ----------
for code,nm,seq,light,fl in [('SOW','Sowing and first dark day',1,'Dark',5),('DARK','Dark germination',2,'Dark',4),('GREEN','Greening',3,'Light',3),('GROW','Growing',4,'Light',2),('DRY','Pre-harvest drying',5,'Light',1)]:
    add('DIM-009',code,stage_name=nm,sequence_no=seq,light_condition=light,floor_level=fl)
A('DIM-009','stages and floors','Floor 5 sowing, 4 dark, 3 greening, 2 greening/growing, 1 drying and harvest','Project shaft design notes (2026-11-02, 11-04)')
for i,(c,n) in enumerate([('RECV','Seed and substrate receipt'),('DISF','Seed disinfection and substrate sterilization'),('SOAK','Seed soaking'),('SEED','Seed input'),('SOW','Sowing'),('FIX','Fixing crate on stacking frame'),('FLIFT','Inter-floor lift to floor 5'),('STACK','Stacking into bundle on floor 5'),('AMR','AMR transfer of 5 bundles'),('LOAD','Placement into shaft'),('GERM','Germination'),('DESC','Descent step'),('HARV','Harvest')],1):
    add('DIM-101',c,process_name=n,sequence_no=i)
for c,n,t in [('WAIT','Waiting',False),('RUN','In progress',False),('DONE','Completed',True),('STOP','Stopped',True)]:
    add('DIM-106',c,status_name=n,is_terminal=t)
for c,n,cat in [('SEEDW','Seed weighing','Automated'),('SOWM','Sowing machine run','Automated'),('FIX','Crate fixing on stacking frame','Automated'),('FLIFT','Inter-floor lift run','Automated'),('STACK','Bundle stacking','Automated'),('AMRT','AMR transfer and placement','Automated'),('LOAD','Crate loading','Automated'),('LIFT','Lift descent','Automated'),('INSP','Visual inspection','Manual'),('HARV','Harvest cutting','Semi-automated'),('WASH','Crate washing','Automated'),('FWASH','Stacking frame washing','Automated'),('RCVI','Receipt inspection','Manual'),('SDIS','Seed disinfection','Semi-automated'),('SOAK','Seed soaking','Semi-automated'),('SSTER','Substrate sterilization','Automated'),('SANI','Surface sanitation','Manual'),('SAMP','Hygiene sampling','Manual'),('PACK','Packing','Semi-automated')]:
    add('DIM-105',c,operation_name=n,operation_category=cat,standard_minutes=None)
for c,n in [('CUT-M','Machine cut'),('CUT-H','Hand cut'),('WHOLE','Whole plant with root')]:
    add('DIM-107',c,method_name=n,cut_height_mm=None)

# ---------- environment ----------
for c,n,u,mn,mx in [('TEMP','Air temperature','degC',-10,50),('RH','Relative humidity','%',0,100),('CO2','CO2 concentration','ppm',300,3000),('PPFD','Photosynthetic photon flux density','umol/m2/s',0,1500),('WTEMP','Irrigation water temperature','degC',0,40),('W-PH','Water pH','pH',0,14),('W-EC','Water electrical conductivity','dS/m',0,10),('W-FCL','Water free chlorine','mg/L',0,10),('W-TURB','Water turbidity','NTU',0,100),('A-PM25','Particulate matter 2.5','ug/m3',0,1000)]:
    add('DIM-201',c,parameter_name=n,standard_unit=u,physical_min=mn,physical_max=mx)
for c,n in [('AUTO','Automatic'),('MANUAL','Manual'),('AI','AI control')]: add('DIM-203',c,control_mode_name=n)
for c,n,sev,p in [('TEMP-HIGH','Temperature above limit','Warning','TEMP'),('TEMP-LOW','Temperature below limit','Warning','TEMP'),('RH-HIGH','Humidity above limit','Warning','RH'),('CO2-HIGH','CO2 above limit','Warning','CO2'),('LIGHT-FAIL','Lighting failure','Critical','PPFD'),('LIFT-FAIL','Lift failure','Critical',None),('SENSOR-LOST','Sensor signal lost','Warning',None)]:
    add('DIM-206',c,alarm_name=n,severity=sev,parameter_key=k('DIM-201',p) if p else None)
for c,n,pl,d in [('PM-07','Weekly check',True,7),('PM-30','Monthly preventive check',True,30),('PM-180','Half-year overhaul',True,180),('CAL','Sensor calibration',True,90),('FLT-CHG','Air filter change',True,90),('PIPE-FL','Pipe and nozzle flushing',True,7),('REPAIR','Unplanned repair',False,None)]:
    add('DIM-207',c,maintenance_name=n,is_planned=pl,standard_interval_days=d)

# recipes and setpoints
SP={ # profile -> stage -> (temp, rh, co2, ppfd)
 'MICRO':{'SOW':(22,90,None,0),'DARK':(22,90,None,0),'GREEN':(20,70,800,150),'GROW':(20,65,800,200),'DRY':(19,55,800,150)},
 'SMALL_SALAD':{'SOW':(21,85,None,0),'DARK':(21,85,None,0),'GREEN':(20,70,900,200),'GROW':(20,65,900,250),'DRY':(19,60,900,200)},
 'LEAFY':{'SOW':(21,80,None,0),'DARK':(21,80,None,0),'GREEN':(21,70,1000,250),'GROW':(20,65,1000,300),'DRY':(19,60,1000,250)},
 'LARGE':{'SOW':(21,80,None,0),'DARK':(21,80,None,0),'GREEN':(21,70,1000,250),'GROW':(20,65,1000,350),'DRY':(19,60,1000,300)},
}
A('DIM-202','setpoints','Temperature 19-22 degC, humidity 55-90%, CO2 800-1,000 ppm (light stages), PPFD 0 (dark) to 350 umol/m2/s; tolerance +/-1 degC, +/-5%, +/-100 ppm, +/-10%','SYNTHETIC starting values from common indoor-farm ranges; to replace with pilot recipes')
VARIANTS=[('v1.0','Baseline',0,1.0)]
SIM_A=[('v1.1-T','Warmer +2 degC',2,1.0),('v1.1-L','Light +25%',0,1.25)]
A('DIM-102','recipe variants','VAR-001 and VAR-003 also get v1.1-T (+2 degC) and v1.1-L (+25% PPFD) for Simulation A','SYNTHETIC test design')
tol={'TEMP':1,'RH':5,'CO2':100,'PPFD':None}
for v in T['DIM-007']:
    vid=v['variety_id']; prof=[p for p,(pk) in K['DIM-110'].items() if pk==v['operating_profile_key']][0]
    cyc=v['standard_cycle_days']; tph=int([p for p in PROF if p[0]==prof][0][2])
    for ver,desc,dT,fL in VARIANTS+(SIM_A if vid in ('VAR-001','VAR-003') else []):
        rk=add('DIM-102',f'RCP-{vid}-{ver}',recipe_version=ver,variety_key=k('DIM-007',vid),cycle_days=cyc,dark_tiers=3*tph,irrigation_pattern='on-off-on-off by 8-tier block; none on floor 1' if prof=='MICRO' else 'by stage',approved_by_key=None,effective_from='2027-01-01')
        for st,(t,rh,co2,pp) in SP[prof].items():
            for par,val in (('TEMP',t+dT),('RH',rh),('CO2',co2),('PPFD',round(pp*fL) if pp else 0)):
                if val is None: continue
                tl=tol[par] if tol[par] is not None else round(val*0.1)
                add('DIM-202',f'SP-{vid}-{ver}-{st}-{par}',recipe_key=rk,growth_stage_key=k('DIM-009',st),parameter_key=k('DIM-201',par),target_value=val,lower_limit=val-tl,upper_limit=val+tl)

# ---------- quality, resources, cost ----------
for c,n,r,s in [('A','Premium',1,True),('B','Standard',2,True),('C','Processing grade',3,True),('X','Feed use only',4,False)]:
    add('DIM-302',c,grade_name=n,grade_rank=r,is_sellable=s)
for c,n,cat,sev in [('MOLD','Mould','Disease','Critical'),('ROT','Root rot','Disease','Critical'),('YELL','Yellowing','Discoloration','Minor'),('BROWN','Browning','Discoloration','Major'),('LEGGY','Stretched growth','Physical','Minor'),('DAMAGE','Mechanical damage','Physical','Major'),('FOREIGN','Foreign matter','Foreign matter','Critical')]:
    add('DIM-303',c,defect_name=n,defect_category=cat,severity=sev,hazard_group='Produce defect',action_limit=None,limit_unit=None)
for c,n,cat,sev,grp,lim,u in [('APC','Aerobic plate count','Microbial','Major','Indicator organism',None,'log CFU/g'),
                              ('YM','Yeast and mould','Microbial','Major','Indicator organism',None,'log CFU/g'),
                              ('ECOLI','Escherichia coli','Microbial','Critical','Indicator organism',None,'log CFU/g'),
                              ('SALM','Salmonella','Pathogen','Critical','Pathogen',None,'detected'),
                              ('LIST','Listeria monocytogenes','Pathogen','Critical','Pathogen',None,'detected'),
                              ('SPORE','Airborne mould spores','Microbial','Major','Airborne',None,'CFU/m3'),
                              ('GNAT','Fungus gnat','Pest','Major','Pest',None,'count'),
                              ('PEST','Other insects','Pest','Minor','Pest',None,'count')]:
    add('DIM-303',c,defect_name=n,defect_category=cat,severity=sev,hazard_group=grp,action_limit=lim,limit_unit=u)
A('DIM-303','action_limit','Empty for all hazards; the simulator uses PLACEHOLDER limits (APC 7, yeast and mould 5, E. coli 2 log CFU/g; spores 500 CFU/m3; gnats 20 per trap; any pathogen detected)','Quality director to set; pathogens are zero-tolerance in practice')
for c,n,u in [('WATER','Water','m3'),('SEED','Seed','kg'),('ELEC','Electricity','kWh'),('SUBSTR','Substrate','kg'),('PACK','Packaging','each')]:
    add('DIM-304',c,resource_name=n,standard_unit=u)
for c,n,ren in [('ELEC-GRID','Grid electricity',False),('ELEC-PV','On-site solar',True)]:
    add('DIM-306',c,energy_name=n,standard_unit='kWh',is_renewable=ren)
for c,n,g,dct in [('LAB-DIR','Direct labour','Labour',True),('LAB-IND','Indirect labour','Labour',False),('MAT-SEED','Seed','Materials',True),('MAT-SUB','Substrate','Materials',True),('MAT-PACK','Packaging','Materials',True),('ENE-ELEC','Electricity','Energy',True),('ENE-WATER','Water','Energy',True),('LOG-FRT','Freight','Logistics',True),('OVH-MAINT','Maintenance','Overhead',False),('OVH-DEP','Depreciation','Overhead',False),('OVH-ADM','Administration','Overhead',False)]:
    add('DIM-307',c,cost_category_name=n,cost_group=g,is_direct=dct)
for c,n in [('SORT','Sorting'),('WASH','Washing'),('PACK','Packing'),('PROC','Processing')]:
    add('DIM-401',c,processing_op_name=n,standard_minutes=None)
# suppliers
for i,(cat,cc) in enumerate([('Seed','KOR'),('Seed','NLD'),('Seed','USA'),('Substrate','KOR'),('Packaging','KOR'),('Energy','KOR'),('Equipment','KOR'),('Equipment','KOR'),('Logistics','KOR')],1):
    add('DIM-012',f'SUP-{i:04d}',supplier_name=f'Synthetic supplier {i}',supplier_category=cat,country_code=cc,certification=None)
A('DIM-012','suppliers','9 placeholder suppliers','SYNTHETIC; no real company names')
for c,n,cat,sup in [('MAT-CRATE-A','Growing crate type A','Crate','SUP-0007'),('MAT-CRATE-B','Growing crate type B (deeper)','Crate','SUP-0007'),('MAT-BOX-5KG','5 kg paper box','Box','SUP-0005'),('MAT-LABEL','Barcode label','Label','SUP-0005'),('MAT-CLEAN','Cleaning agent','Cleaning','SUP-0005')]:
    add('DIM-305',c,material_name=n,material_category=cat,specification=None,supplier_key=k('DIM-012',sup))
for c,n,cat,sup,spec in [('MAT-COCO','Coco peat','Substrate','SUP-0004','Buffered, low EC'),('MAT-PERL','Perlite','Substrate','SUP-0004','2-5 mm'),('MAT-PEAT','Peat moss','Substrate','SUP-0004','Fine, limed'),
                         ('MAT-CAOCL','Calcium hypochlorite','Disinfectant','SUP-0005',None),('MAT-NAOCL','Sodium hypochlorite solution','Disinfectant','SUP-0005',None),
                         ('MAT-H2O2','Hydrogen peroxide','Disinfectant','SUP-0005',None),('MAT-PAA','Peracetic acid','Disinfectant','SUP-0005',None)]:
    add('DIM-305',c,material_name=n,material_category=cat,specification=spec,supplier_key=k('DIM-012',sup))
SM=[ # code, name, target, category, agent, ppm, temp, min, rinse, dry, soak, basis
 ('SD-NONE','No seed treatment','SEED','None',None,None,None,None,False,False,0,'Option for seed already treated by the supplier'),
 ('SD-CAOCL','Seed hypochlorite soak','SEED','Chemical','MAT-CAOCL',20000,None,15,True,False,0,'Concentration from US FDA sprout seed guidance (20,000 ppm calcium hypochlorite); time PLACEHOLDER; quality director to confirm'),
 ('SD-CAOCL-SK','Seed hypochlorite soak + soaking','SEED','Chemical','MAT-CAOCL',20000,None,15,True,False,360,'As SD-CAOCL; soaking for large seeds PLACEHOLDER'),
 ('SD-HOTW','Seed hot water treatment','SEED','Thermal',None,None,50,20,False,True,0,'PLACEHOLDER; quality director to set'),
 ('SD-H2O2','Seed hydrogen peroxide soak','SEED','Chemical','MAT-H2O2',None,None,None,True,False,0,'PLACEHOLDER; quality director to set'),
 ('SB-NONE','No substrate treatment','SUBSTRATE','None',None,None,None,None,False,False,None,'Option for substrate sterilized by the supplier'),
 ('SB-STEAM','Substrate steam sterilization','SUBSTRATE','Thermal',None,None,70,30,False,False,None,'PLACEHOLDER; quality director to set'),
 ('WT-CHLOR','Water chlorination','WATER','Chemical','MAT-NAOCL',None,None,None,False,False,None,'Residual chlorine target PLACEHOLDER'),
 ('WT-UV','Water UV treatment','WATER','Physical',None,None,None,None,False,False,None,'PLACEHOLDER'),
 ('CR-WASH','Crate wash, sanitize and dry','CRATE','Chemical','MAT-PAA',None,None,None,True,True,None,'Automatic washer (project notes 2026-11-06); agent and dose PLACEHOLDER'),
 ('FR-WASH','Stacking frame wash, sanitize and dry','FRAME','Chemical','MAT-PAA',None,None,None,True,True,None,'High-pressure washing (project notes 2026-11-06); agent and dose PLACEHOLDER'),
 ('SF-DAILY','Daily surface cleaning and sanitizing','SURFACE','Chemical','MAT-NAOCL',None,None,None,True,False,None,'PLACEHOLDER'),
 ('PP-FLUSH','Pipe and nozzle flushing','PIPE','Chemical','MAT-H2O2',None,None,None,True,False,None,'Biofilm control; agent, dose and interval PLACEHOLDER'),
 ('AR-FILTER','Air filter replacement','AIR','Filtration',None,None,None,None,False,False,None,'Interval PLACEHOLDER'),
 ('WS-POULTRY','Spent substrate to the poultry farm','WASTE','Disposal',None,None,None,None,False,False,None,'Project plan: spent substrate goes to the hub poultry farm'),
 ('WS-DISPOSE','Contaminated substrate and residue disposal','WASTE','Disposal',None,None,None,None,False,False,None,'Contaminated material is not sent to the poultry farm (PLACEHOLDER rule)')]
for c,n,tg,cat,ag,ppm,tc,mn,ri,dr,sk,b in SM:
    add('DIM-117',c,method_name=n,target_type=tg,method_category=cat,agent_material_key=k('DIM-305',ag) if ag else None,standard_concentration_ppm=ppm,standard_temp_c=tc,standard_duration_min=mn,rinse_required=ri,dry_required=dr,standard_soak_min=sk,method_basis=b)
A('DIM-117','sanitation methods','One selectable list for seed, substrate, water, crate, frame, surface, pipe, air and waste; standard values mostly PLACEHOLDER','Quality director (Ilya) to set methods and values; seed hypochlorite concentration from US FDA sprout guidance')
MIXES=[ # id, name, type, class, depth, litres, nutrient, sterilization, basis, components
 ('MIX-SS-20','Microgreens 20 mm','SS','SS',20,12.0,False,'SB-NONE','Depth from project notes (20 and 30 mm); 600 x 1,000 mm crate',[('MAT-COCO',100)]),
 ('MIX-SS-30','Microgreens 30 mm (large seeds)','SS','SS',30,18.0,False,'SB-NONE','Depth from project notes (20 and 30 mm); 600 x 1,000 mm crate',[('MAT-COCO',100)]),
 ('MIX-CS03-90','Small salad 90 mm','CS','CS-03',90,54.0,True,'SB-STEAM','Depth 90 mm, 54 L per crate and nutrient at sowing from project notes; peat moss 80 / perlite 20 is a PLACEHOLDER given by the CEO (2026-12-21)',[('MAT-PEAT',80),('MAT-PERL',20)]),
 ('MIX-CS02-90','Leafy greens 90 mm','CS','CS-02',90,54.0,True,'SB-STEAM','Depth 90 mm, 54 L per crate and nutrient at sowing from project notes; peat moss 80 / perlite 20 is a PLACEHOLDER given by the CEO (2026-12-21)',[('MAT-PEAT',80),('MAT-PERL',20)]),
 ('MIX-CS01-90','Large crop 90 mm','CS','CS-01',90,54.0,True,'SB-STEAM','Depth 90 mm, 54 L per crate and nutrient at sowing from project notes; peat moss 80 / perlite 20 is a PLACEHOLDER given by the CEO (2026-12-21)',[('MAT-PEAT',80),('MAT-PERL',20)])]
for mid_,n,mt,mc,dpt,lt,nu,stz,b,comp in MIXES:
    mk_=add('DIM-119',mid_,mix_name=n,module_type=mt,module_class=mc,depth_mm=dpt,volume_l_per_crate=lt,nutrient_preloaded=nu,sterilization_method_key=k('DIM-117',stz),mix_basis=b)
    for mat,sh in comp:
        add('DIM-120',f"{mid_}-{mat[4:]}",mix_key=mk_,material_key=k('DIM-305',mat),share_pct=sh)
A('DIM-120','share_pct','SS 100% coco peat; CS peat moss 80 / perlite 20','CS: PLACEHOLDER given by the CEO (2026-12-21). SS: PLACEHOLDER (coco peat or bed soil left to the production and quality directors after the pilot). Actual mix can be back-calculated from stock')
TSW={'Red radish':10,'Daikon radish':12,'Broccoli':4,'Green pea':200,'Black oil sunflower':60,'Red cabbage':4,'Buckwheat':25,'Baby leaf mix':2,'Wild arugula':0.3,'Salad arugula':2,'Green mizuna':1.7,'Green leaf lettuce':1,'Red leaf lettuce':1,'Romaine':1,'Curly kale':3.5,'Butterhead whole head':1,'Large pak choi':3}
PROF_OF={v:None for v in TSW}
for v in T['DIM-007']:
    tsw=TSW[v['variety_name']]; v['standard_tsw_g']=tsw
    prof=[p for p,kk in K['DIM-110'].items() if kk==v['operating_profile_key']][0]
    if prof=='MICRO':
        v['default_seed_method_key']=k('DIM-117','SD-CAOCL-SK' if tsw>=20 else 'SD-CAOCL'); v['default_substrate_mix_key']=k('DIM-119','MIX-SS-30' if tsw>=20 else 'MIX-SS-20')
    else:
        cls=CLASS_OF[prof]
        v['default_seed_method_key']=k('DIM-117','SD-CAOCL') if v['seed_rate_g_per_crate'] else None
        v['default_substrate_mix_key']=k('DIM-119',f"MIX-{cls.replace('-','')}-90")
A('DIM-007','standard_tsw_g','Typical thousand-seed weights by crop (radish 10 g, broccoli 4 g, pea 200 g, sunflower 60 g, lettuce 1 g ...)','PLACEHOLDER; replace with the supplier certificate of each seed lot')
A('DIM-007','default seed method and mix','Seeds of 20 g or more per thousand: soaking and 30 mm substrate; others 20 mm; CS varieties use the 90 mm mix of their module class','SYNTHETIC rule')
add('DIM-402','PKG-5KG',packaging_type='5 kg paper box by variety',net_weight_kg=5.0,material_key=k('DIM-305','MAT-BOX-5KG'),is_returnable=False)
A('DIM-402','packaging','All production shipments in 5 kg paper boxes by variety, not collected back','Project hub notes (2026-11-10)')
# products, quality standards
for v in T['DIM-007']:
    vid=v['variety_id']; pid=f'PRD-{vid[4:]}-5KG'
    pk=add('DIM-010',pid,product_name=f"{v['variety_name']} 5 kg box",crop_key=v['crop_key'],variety_key=k('DIM-007',vid),product_type='Raw produce',packaging_key=k('DIM-402','PKG-5KG'),net_weight_kg=5.0,producing_site_type='Production hub',shelf_life_days=7,temperature_zone='CHILLED')
    add('DIM-301',f'QS-{vid[4:]}-v1',product_key=pk,min_weight_g_per_crate=None,max_defect_rate_pct=2.0,target_height_mm=None,shelf_life_days=7)
A('DIM-301','max_defect_rate_pct, shelf_life_days','2% and 7 days for all products','SYNTHETIC placeholder')
# harvest spec
for prof,form,meth in [('MICRO','Cut greens','CUT-M'),('SMALL_SALAD','Cut baby leaves','CUT-M'),('LEAFY','Cut leaves or head','CUT-H'),('LARGE','Whole head','WHOLE')]:
    add('DIM-115',f'HS-{prof}',operating_profile_key=k('DIM-110',prof),harvest_method_key=k('DIM-107',meth),product_form=form,target_unit_weight_g=1300 if prof=='MICRO' else None,product_key=None)
A('DIM-115','target_unit_weight_g','1,300 g per crate for microgreens; others empty','Project SS unit cost basis (1.3 kg per crate, to verify in pilot)')

# prices
FX=1350
A('DIM-409','exchange rate','1,350 KRW per USD','Project SS unit cost analysis (2026-12-17)')
A('DIM-409','intercompany price','Microgreens 7,500 KRW/kg (USD 5.56); small salad 10,000, leafy 8,000, large 6,500 KRW/kg; feed-use 300 KRW/kg','Microgreens from the SS unit cost analysis; all others SYNTHETIC placeholders')
pkg={'MICRO':7500,'SMALL_SALAD':10000,'LEAFY':8000,'LARGE':6500}
for p in T['DIM-010']:
    v=[x for x in T['DIM-007'] if x['DIM-007' and 'dim_variety_key' in x and 'dim_variety_key' or 'variety_id']==p['variety_key'] or x[COLS['DIM-007'][0]]==p['variety_key']][0]
    prof=[q for q,kk in K['DIM-110'].items() if kk==v['operating_profile_key']][0]
    for typ,perkg in (('Intercompany',pkg[prof]),('Feed-use',300)):
        add('DIM-409',f"PR-{p['product_id']}-{typ[:4].upper()}-2027",product_key=p[COLS['DIM-010'][0]],price_type=typ,unit_price_local=perkg*5,currency_code='KRW',unit_price_usd=round(perkg*5/FX,4),effective_from='2027-01-01')
# business codes
for c,n in [('DIRECT','Direct delivery'),('VIA-LC','Via logistics center'),('OTHER','Other')]: add('DIM-405',c,distribution_channel_name=n)
for c,n in [('STORE','Own store'),('CANTEEN','Canteen'),('REST','Restaurant'),('DELIV','Delivery-only market'),('INTERNAL','Internal (kitchen, bakery)')]: add('DIM-406',c,sales_channel_name=n)
for c,n in [('STD','Standard'),('STAND','Standing order'),('URG','Urgent'),('IC','Intercompany')]: add('DIM-407',c,order_type_name=n)
for c,n in [('PROD','Produce bought for own use'),('FEED','Feed-use sale between producers'),('MAT','Material transfer'),('SVC','Service charge')]: add('DIM-610',c,transaction_type_name=n)
for c,n,o in [('RM-HANWOO','Hanwoo beef','YJ-01'),('RM-KIMCHI','Kimchi','NW-01'),('RM-CHILI','Chili powder','SJ-01'),('RM-SALMON','Salmon','HS-01')]:
    add('DIM-609',c,material_name=n,origin_location_key=k('DIM-002',o),standard_unit='kg')
A('DIM-609','RM-SALMON origin','HS-01 (Incheon side)','Project notes leave the salmon receiving hub open; placeholder')

# ---------- org, people, stores, customers, warehouses, vehicles ----------
A('DIM-608','stores','One store per 400,000 people in each service area (rounded, at least 2); 1 in 4 is a bread store','SYNTHETIC rule')
A('DIM-013','customers','One canteen or restaurant customer per 100,000 people per service area; 20 delivery customers in Seoul','SYNTHETIC rule')
A('DIM-014','employees','Per module set: production 12, quality 3, maintenance 3, shipping 4, logistics 6; plus 6 per store','SYNTHETIC rule; replace with labour plans per hub')
st_n=0; cu_n=0; em_n=0
for h in HUBS:
    hid=h[0]; hc=hid[:2]; sa='SA-'+hc; sets=gsets[h[7]]; pop=h[8]
    lines=[x for x in K['DIM-603'] if x.startswith(sa+'-')]
    units=[('PROD','Production team',f'ENT-APC-{hc}',12),('QUAL','Quality team',f'ENT-APC-{hc}',3),('MAINT','Maintenance team',f'ENT-APC-{hc}',3),('SHIP','Shipping team',f'ENT-APC-{hc}',4),('LOG','Logistics team','ENT-KR',6),('STORE','Store operations','ENT-KR',0)]
    nstore=max(2,round(pop/400000))
    for code,nm,ent,per in units:
        ok=add('DIM-011',f'ORG-{hc}-{code}',legal_entity_key=k('DIM-606',ent),unit_name=f'{h[1]} {nm.lower()}',unit_type='Team',parent_org_unit_id=None,location_key=k('DIM-002',hid))
        cnt=per*sets if code!='STORE' else 6*nstore
        role={'PROD':'Operator','QUAL':'Inspector','MAINT':'Technician','SHIP':'Shipping operator','LOG':'Driver','STORE':'Store staff'}[code]
        for i in range(cnt):
            em_n+=1
            hz={'PROD':ZR.choice(['SOW','F5','F4','F3','F2','HARV','PRE']),'QUAL':'PRE','MAINT':'F2','SHIP':'PACK'}.get(code)
            add('DIM-014',f'EMP-{em_n:05d}',org_unit_key=ok,job_role=role,home_zone_key=k('DIM-121',f'{hid}-F01-Z-{hz}') if hz else None,skill_level=random.choice(['L1','L1','L2','L2','L3']),employment_type=random.choice(['Full-time']*4+['Part-time']))
    for i in range(nstore):
        st_n+=1; typ='Premium' if i%5==4 else 'Everyday'
        sk=add('DIM-607',f'SITE-STR-{st_n:03d}',site_type='Store',legal_entity_key=k('DIM-606','ENT-KR'),location_key=k('DIM-002',hid),parcel_id=None,site_area_m2=None)
        add('DIM-608',f'STR-{hc}-{i+1:03d}',site_key=sk,service_area_key=k('DIM-602',sa),store_type=typ,has_bread_counter=(typ=='Everyday'),seats=60 if typ=='Premium' else 40,opening_date=None)
        cu_n+=1
        add('DIM-013',f'CUS-{cu_n:06d}',customer_name=f'Own store {hc}-{i+1:03d}',customer_type='Own store',is_internal=True,service_area_key=k('DIM-602',sa),delivery_line_key=k('DIM-603',lines[i%len(lines)]),contract_start_date=None)
    for kind in ('Internal kitchen','Bakery'):
        cu_n+=1
        add('DIM-013',f'CUS-{cu_n:06d}',customer_name=f'{kind} {hc}',customer_type=kind,is_internal=True,service_area_key=k('DIM-602',sa),delivery_line_key=k('DIM-603',lines[0]),contract_start_date=None)
    for i in range(round(pop/100000)):
        cu_n+=1; t=random.choice(['Canteen','Canteen','Restaurant'])
        add('DIM-013',f'CUS-{cu_n:06d}',customer_name=f'{t} {hc}-{i+1:03d}',customer_type=t,is_internal=False,service_area_key=k('DIM-602',sa),delivery_line_key=k('DIM-603',random.choice(lines)),contract_start_date=None)
    # warehouses
    add('DIM-403',f'WH-{hc}-SHIP',site_key=k('DIM-607',f'SITE-{hid.replace("-","")}-SHIP'),legal_entity_key=k('DIM-606',f'ENT-APC-{hc}'),warehouse_type='Shipping warehouse',temperature_zone='Chilled',capacity_pallets=None)
    add('DIM-403',f'WH-{hc}-LC',site_key=k('DIM-607',f'SITE-{hid.replace("-","")}-LC'),legal_entity_key=k('DIM-606','ENT-KR'),warehouse_type='Logistics center',temperature_zone='Chilled',capacity_pallets=None)
    add('DIM-403',f'WH-{hc}-LC-BREAD',site_key=k('DIM-607',f'SITE-{hid.replace("-","")}-LC'),legal_entity_key=k('DIM-606','ENT-KR'),warehouse_type='Logistics center',temperature_zone='Bread',capacity_pallets=None)
    for i in range(len(lines)):
        add('DIM-404',f'VH-{hc}-{i+1:02d}',vehicle_type='1-ton refrigerated truck',is_refrigerated=True,dedicated_use='Fresh',capacity_kg=1000,legal_entity_key=k('DIM-606','ENT-KR'))
    add('DIM-404',f'VH-{hc}-B1',vehicle_type='1-ton van',is_refrigerated=False,dedicated_use='Bread',capacity_kg=1000,legal_entity_key=k('DIM-606','ENT-KR'))
    add('DIM-404',f'VH-{hc}-T1',vehicle_type='5-ton refrigerated truck',is_refrigerated=True,dedicated_use='Fresh',capacity_kg=5000,legal_entity_key=k('DIM-606','ENT-KR'))
for i in range(20):
    cu_n+=1
    add('DIM-013',f'CUS-{cu_n:06d}',customer_name=f'Seoul delivery customer {i+1:03d}',customer_type=random.choice(['Canteen','Restaurant']),is_internal=False,service_area_key=None,delivery_line_key=None,contract_start_date=None)
A('DIM-404','vehicles','One 1-ton refrigerated truck per delivery line, one bread van and one 5-ton truck (inter-hub) per hub','SYNTHETIC rule; fresh and bread never share a vehicle (project notes)')

# ---------- equipment, sensors, control devices ----------
FLOOR_SHARE=[8,16,16,16,16]
FLOORS=[ # floor, growth stage, HVAC, lighting, irrigation
 (5,'SOW',False,False,False),(4,'DARK',False,False,True),(3,'GREEN',True,True,True),(2,'GROW',True,True,True),(1,'DRY',True,False,False)]
A('DIM-016','control segments','Floor x shaft group in every module; floor 3 of SS split into two 8-tier blocks for light timing. SS tiers by floor 8/16/16/16/16 (72); CS in the same proportion','Shaft design notes 2026-11-02, 11-06 (floor 3 controlled per 8 tiers); CS split PLACEHOLDER')
A('DIM-016','served flags','HVAC on floors 1-3 (floors 4-5 need almost none); lighting on floors 3 and 2; nozzles or mist on floors 4, 3, 2 (bottom 8 tiers); floor 5 watered at sowing, floor 1 kept dry','Shaft design notes 2026-11-04, 11-06, 11-14')
eq_n=0
for m in T['DIM-004']:
    mid=m['module_id']; mk=m[COLS['DIM-004'][0]]; fk_=m['facility_key']; hc=mid[:2]
    groups=sorted({p['shaft_group_id'] for p in T['DIM-005'] if p['module_key']==mk})
    def eq(typ,suffix,kw):
        global eq_n; eq_n+=1
        return add('DIM-015',f'EQ-{mid}-{suffix}',equipment_type=typ,manufacturer=None,model=None,facility_key=fk_,module_key=mk,install_date=None,rated_power_kw=kw)
    eq('Lift','LIFT',None); eq('Mist system','MIST',None)
    for i in range(1,4): eq('Inter-floor lift',f'FLIFT-{i}',None)
    eq('Stacking station','STACK',None)
    eq('Crate washer','CWASH',None); eq('Stacking frame washer','FWASH',None)
    for f_ in range(1,6): eq('Pipe and nozzle section',f'PIPE-F{f_}',None)
    for i in range(1,6): eq('AMR',f'AMR-{i}',None)
    tiers=m['tiers_per_shaft']; ss=m['module_type']=='SS'
    # floor split of the shaft tiers (SS from the shaft design: 5F 8, 4F 16, 3F 16, 2F 16, 1F 16; CS in the same proportion, PLACEHOLDER)
    cut=[0]; acc=0
    for fr in FLOOR_SHARE:
        acc+=fr; cut.append(round(tiers*acc/72))
    for g in groups:
        pos=[p for p in T['DIM-005'] if p['module_key']==mk and p['shaft_group_id']==g][0][COLS['DIM-005'][0]]
        for fi,(fl,stg,hv,li,ir) in enumerate(FLOORS):
            t0,t1=cut[fi]+1,cut[fi+1]
            blocks=[(1,t0,t0+7),(2,t0+8,t1)] if (fl==3 and ss) else [(1,t0,t1)]
            for b,a,z in blocks:
                code=f'L{fl}B{b}'
                sk=add('DIM-016',f'{mid}-{code}-{g.replace("-","")}',module_key=mk,floor_level=fl,tier_block_no=b,tier_from=a,tier_to=z,shaft_group_id=g,growth_stage_key=k('DIM-009',stg),hvac_served=hv,lighting_served=li,irrigation_served=ir)
                for typ,dev,on in (('HVAC','HVAC',hv),('LED lighting','Lighting',li),('Nozzle set','Nozzle',ir)):
                    if on:
                        ek=eq(typ,f'{code}-{g}-{dev[:4].upper()}',None)
                        add('DIM-205',f'CD-{mid}-{code}-{g}-{dev[:4].upper()}',equipment_key=ek,device_type=dev,segment_key=sk,controlled_zone=f'{code}-{g}')
                for par in ('TEMP','RH','CO2','PPFD'):
                    ek=eq('Sensor',f'{code}-{g}-S-{par}',None)
                    add('DIM-204',f'SN-{mid}-{code}-{g}-{par}',equipment_key=ek,parameter_key=k('DIM-201',par),position_key=pos,segment_key=sk,accuracy={'TEMP':0.2,'RH':2,'CO2':50,'PPFD':5}[par],sampling_interval_s=60,last_calibration_date=None,calibration_status='Valid')
for fa in T['DIM-003']:
    fid=fa['facility_id']; fkk=fa[COLS['DIM-003'][0]]
    for typ,suf,n in [('Seed disinfection tank','SDT',1),('Substrate steam sterilizer','SST',1),('Water storage tank','WTK',2),('Water chlorinator','WCL',1),('Air handling unit filter','AHUF',5)]:
        for i in range(1,n+1):
            add('DIM-015',f'EQ-{fid}-{suf}-{i}',equipment_type=typ,manufacturer=None,model=None,facility_key=fkk,module_key=None,install_date=None,rated_power_kw=None)
A('DIM-015','hygiene equipment','Per facility: seed disinfection tank, substrate steam sterilizer, 2 water tanks, chlorinator, 5 air filter units (one per floor); per module: crate washer, frame washer, 5 pipe and nozzle sections (one per floor)','SYNTHETIC rule; set in design')
A('DIM-204','sensors','4 sensors (temperature, humidity, CO2, PPFD) per shaft group, 60 s sampling; accuracy 0.2 degC, 2%, 50 ppm, 5 umol','SYNTHETIC rule')
A('DIM-015','rated_power_kw','Left empty','Set from equipment specifications in design')
A('DIM-015','floor-5 input equipment','Per module: 3 inter-floor lifts (one spare), 1 stacking station, 11 AMRs (autonomous mobile robots): AMR-1 to 5 and AMR-6 to 10 work in battery rotation, AMR-11 is the spare (CEO 2026-12-21)','Project notes 2026-11-06 and 11-16 (Gongju, 1 unit); per module for CS and multi-unit hubs is a PLACEHOLDER')
A('DIM-101','floor-5 input flow','Fix crate on frame (floor 1) -> inter-floor lift -> stack into a bundle of the tiers per harvest (SS 8, CS-03 3, CS-02 2, CS-01 1) -> 5 bundles = rows 1-5 (6-10, ...) of one column -> 5 AMRs place them at the same time -> return','Project notes 2026-11-06; confirmed 2026-12-21')

# ---------- AI ----------
fd=pd.read_excel(DICT,'Fact Dictionary'); FID={(r['Table ID'],r['Field Name']):r['Field ID'] for _,r in fd.iterrows()}
for c,n,tf,h in [('YIELD','Yield',FID[('FACT-009','net_weight_kg')],9),('QUALITY','Quality grade',FID[('FACT-008','grade_key')],9),('DEMAND','Demand',FID[('FACT-016','actual_demand_qty')],14),('GROWTH','Growth',FID[('FACT-003','canopy_height_mm')],3),('CONTAM','Contamination risk',FID[('FACT-027','exceeds_limit')],7)]:
    add('DIM-502',c,prediction_type_name=n,target_field_id=tf,standard_horizon_days=h)
for c,n,d in [('QUALITY','Quality','MAX'),('COST','Cost','MIN'),('OUTPUT','Output','MAX'),('ENERGY','Energy','MIN'),('LOSTSALES','Lost sales','MIN')]:
    add('DIM-503',c,optimization_name=n,direction=d)
for c,n,ap in [('ALLOC','Production allocation',True),('ENV','Environment adjustment',False),('SHIP','Shipment plan',True),('TRANSFER','Inter-hub transfer',True)]:
    add('DIM-504',c,decision_type_name=n,requires_human_approval=ap)
for c,lo,hi in [('LOW',0,60),('MED',60,80),('HIGH',80,100)]:
    add('DIM-505',c,lower_bound_pct=lo,upper_bound_pct=hi)
for c,n,pt,alg in [('MDL-YIELD-v0.1','LOT yield predictor','YIELD','Gradient boosting'),('MDL-QUAL-v0.1','Quality grade classifier','QUALITY','Gradient boosting'),('MDL-DEMAND-v0.1','Demand forecaster','DEMAND','Time-series model'),('MDL-GROWTH-v0.1','Growth curve model','GROWTH','Mixed-effects model')]:
    add('DIM-501',c,model_name=n,prediction_type_key=k('DIM-502',pt),algorithm=alg,training_data_from=None,training_data_to=None,training_dataset_id=None,model_status='Development')

# ---------- time ----------
FIXED={(1,1),(3,1),(5,5),(6,6),(8,15),(10,3),(10,9),(12,25)}
d=dt.date(2026,12,1)
while d<=dt.date(2027,12,31):
    q=(d.month-1)//3+1
    add('DIM-001',int(d.strftime('%Y%m%d')),calendar_date=d.isoformat(),day_of_week=d.strftime('%a').upper(),iso_week=d.isocalendar()[1],month=d.month,quarter=q,year=d.year,fiscal_year=d.year,season=['winter','winter','spring','spring','spring','summer','summer','summer','autumn','autumn','autumn','winter'][d.month-1],is_public_holiday=(d.month,d.day) in FIXED)
    d+=dt.timedelta(days=1)
A('DIM-001','is_public_holiday','Fixed-date Korean holidays only','Lunar holidays (Seollal, Buddha\'s Birthday, Chuseok) and substitute days still to add')


# ---------- Korea purchasing, central kitchen and bakery, stores, poultry, fertilizer (2026-12-21) ----------
XR=random.Random(7171)   # own stream: earlier master rows keep their values
for r in T['DIM-305']:
    r.setdefault('storage_zone','FARM' if r['material_category'] in ('Substrate',) else 'DRY'); r.setdefault('regional_material_key',None); r.setdefault('purchase_unit','kg' if r['material_category']=='Substrate' else 'each')
SUPX=[('SUP-0010','Synthetic meat supplier','Meat'),('SUP-0011','Synthetic seafood supplier','Seafood'),('SUP-0012','Synthetic rice mill','Grain'),('SUP-0013','Synthetic flour mill','Grain'),
      ('SUP-0014','Synthetic dry goods supplier','Dry goods'),('SUP-0015','Synthetic dairy supplier','Dairy'),('SUP-0016','Synthetic feed mill','Feed'),('SUP-0017','Synthetic hatchery','Chicks'),('SUP-0018','Synthetic bag supplier','Packaging')]
for c,n,cat in SUPX: add('DIM-012',c,supplier_name=n,supplier_category=cat,country_code='KOR',certification=None)
for h in HUBS: add('DIM-012',f'SUP-FARM-{h[0][:2]}',supplier_name=f'Local farms {h[1]} (direct)',supplier_category='Farm direct',country_code='KOR',certification=None)
A('DIM-012','direct farm suppliers','One grouped direct-farm supplier per hub; meat, seafood, grain, dry goods, dairy, feed, hatchery, bags','Project notes 2026-11-16: buy from producers directly, not through distributors or wholesale markets; names SYNTHETIC')
ING=[ # code, name, category, zone, unit, supplier, regional
 ('ING-RICE','Rice','Food ingredient','DRY','kg','SUP-0012',None),('ING-FLOUR-W','Wheat flour','Food ingredient','DRY','kg','SUP-0013',None),('ING-FLOUR-B','Barley flour','Food ingredient','DRY','kg','SUP-0013',None),
 ('ING-OAT','Oat flakes','Food ingredient','DRY','kg','SUP-0013',None),('ING-YEAST','Yeast','Food ingredient','CHILLED','kg','SUP-0014',None),('ING-BUTTER','Butter','Food ingredient','CHILLED','kg','SUP-0015',None),
 ('ING-MILK','Milk','Food ingredient','CHILLED','L','SUP-0015',None),('ING-BEEF','Hanwoo beef','Food ingredient','MEAT','kg','SUP-0010','RM-HANWOO'),('ING-PORK','Pork','Food ingredient','MEAT','kg','SUP-0010',None),
 ('ING-SALMON','Salmon','Food ingredient','SEAFOOD','kg','SUP-0011','RM-SALMON'),('ING-SNAIL','River snail','Food ingredient','SEAFOOD','kg','SUP-0011',None),('ING-TUNA','Canned tuna','Food ingredient','DRY','kg','SUP-0014',None),
 ('ING-SPAM','Canned ham','Food ingredient','DRY','kg','SUP-0014',None),('ING-TOFU','Soft tofu','Food ingredient','CHILLED','kg','SUP-0014',None),('ING-CABBAGE','Napa cabbage','Food ingredient','LEAFY','kg','FARM',None),
 ('ING-CHILI','Chili powder','Food ingredient','DRY','kg','FARM','RM-CHILI'),('ING-GARLIC','Garlic','Food ingredient','LEAFY','kg','FARM',None),('ING-GOCHU','Gochujang base','Food ingredient','DRY','kg','SUP-0014',None),
 ('ING-DOEN','Doenjang','Food ingredient','DRY','kg','SUP-0014',None),('ING-SOY','Soy sauce','Food ingredient','DRY','L','SUP-0014',None),('ING-VINEGAR','Vinegar','Food ingredient','DRY','L','SUP-0014',None),
 ('ING-SESOIL','Sesame oil','Food ingredient','DRY','L','SUP-0014',None),('ING-OIL','Cooking oil','Food ingredient','DRY','L','SUP-0014',None),('ING-SUGAR','Sugar','Food ingredient','DRY','kg','SUP-0014',None),
 ('ING-COFFEE','Coffee beans','Food ingredient','DRY','kg','SUP-0014',None),
 ('FEED-LAYER','Layer feed','Poultry feed','FARM','kg','SUP-0016',None),('CHICK-DOC','Day-old chick','Chick','FARM','each','SUP-0017',None),('BAG-FERT-20','Fertilizer bag 20 kg','Packaging','DRY','each','SUP-0018',None)]
for c,n,cat,z,u,sp,rm in ING:
    add('DIM-305',c,material_name=n,material_category=cat,specification=None,supplier_key=k('DIM-012',sp) if sp!='FARM' else k('DIM-012','SUP-FARM-GJ'),storage_zone=z,regional_material_key=k('DIM-609',rm) if rm else None,purchase_unit=u)
A('DIM-305','storage_zone','Meat, seafood, sprouts, leafy greens, fruit kept apart','Project notes 2026-11-16 (separate store rooms)')
for r in T['DIM-010']: r.setdefault('producing_site_type','Production hub'); r.setdefault('shelf_life_days',7); r.setdefault('temperature_zone','CHILLED')
PRODX=[ # id, name, type, site type, unit weight, shelf, zone
 ('PRD-EGG','Hansaedam egg (each)','Egg','Poultry farm',0.06,28,'CHILLED'),('PRD-FERT-20KG','Hansaedam fertilizer 20 kg bag','Fertilizer','Fertilizer plant',20.0,365,'AMBIENT'),
 ('PRD-KIM-CAB','Cabbage kimchi (kg)','Kitchen product','Central kitchen',1.0,21,'CHILLED'),('PRD-SAU-GOCHU','Gochujang sauce (kg)','Kitchen product','Central kitchen',1.0,14,'CHILLED'),
 ('PRD-SAU-CHO','Chojang sauce (kg)','Kitchen product','Central kitchen',1.0,14,'CHILLED'),('PRD-SAU-SOY','Soy sauce dressing (kg)','Kitchen product','Central kitchen',1.0,14,'CHILLED'),
 ('PRD-SAU-DOEN','Snail doenjang (kg)','Kitchen product','Central kitchen',1.0,10,'CHILLED'),('PRD-DRS-SALAD','Salad dressing (kg)','Kitchen product','Central kitchen',1.0,14,'CHILLED'),
 ('PRD-BRD-BARLEY','Sprout barley bread (loaf)','Bakery product','Bakery',0.4,2,'AMBIENT'),('PRD-BRD-WHEAT','Sprout wheat bread (loaf)','Bakery product','Bakery',0.4,2,'AMBIENT'),('PRD-BRD-OAT','Sprout oat bread (loaf)','Bakery product','Bakery',0.4,2,'AMBIENT')]
for pid,n,typ,st,w,sl,z in PRODX:
    add('DIM-010',pid,product_name=n,crop_key=None,variety_key=None,product_type=typ,packaging_key=None,net_weight_kg=w,producing_site_type=st,shelf_life_days=sl,temperature_zone=z)
add('DIM-409','PR-PRD-EGG-INTE-2027',product_key=k('DIM-010','PRD-EGG'),price_type='Intercompany',unit_price_local=250,currency_code='KRW',unit_price_usd=round(250/FX,4),effective_from='2027-01-01')
add('DIM-409','PR-PRD-FERT-20KG-CUST-2027',product_key=k('DIM-010','PRD-FERT-20KG'),price_type='Customer',unit_price_local=3300,currency_code='KRW',unit_price_usd=round(3300/FX,4),effective_from='2027-01-01')
A('DIM-409','egg and fertilizer price','Egg 250 KRW each to Korea (PLACEHOLDER); fertilizer 3,300 KRW per 20 kg bag, below the 4,400 KRW reference','Egg: no project figure; fertilizer: CEO (2026-11-16)')
for c,n in [('KIMCHI','Kimchi making'),('SAUCE','Sauce making'),('BAKE','Baking'),('GRIND','Sprout washing and grinding for dough'),('EGG-GRADE','Egg grading'),('FERT-MIX','Fertilizer mixing and curing'),('FERT-BAG','Fertilizer bagging')]:
    add('DIM-401',c,processing_op_name=n,standard_minutes=None)
add('DIM-405','BREAD-DED',distribution_channel_name='Dedicated bread route (kept apart from fresh produce)')
add('DIM-406','FARM',sales_channel_name='Farm (fertilizer)')
add('DIM-406','ONLINE',sales_channel_name='Online (homepage)')
add('DIM-610','EGG',transaction_type_name='Eggs bought for own use')
add('DIM-117','HS-HOUSE',method_name='Poultry house turnover',target_type='HOUSE',method_category='Physical',agent_material_key=None,standard_concentration_ppm=None,standard_temp_c=None,standard_duration_min=2880,rinse_required=False,dry_required=False,standard_soak_min=0,method_basis='CEO (2026-11-22): day 1 manure out, day 2 new bedding')
RING=[10,9,8,7,6,1,2,3,4,5]   # direction to confirm (PLACEHOLDER)
for h in HUBS:
    hid=h[0]; hc=hid[:2]; hs=hid.replace('-','')
    pf=add('DIM-607',f'SITE-{hs}-PF',site_type='Poultry farm',legal_entity_key=k('DIM-606',f'ENT-APC-{hc}'),location_key=k('DIM-002',hid),parcel_id=None,site_area_m2=None)
    fp=add('DIM-607',f'SITE-{hs}-FP',site_type='Fertilizer plant',legal_entity_key=k('DIM-606',f'ENT-APC-{hc}'),location_key=k('DIM-002',hid),parcel_id=None,site_area_m2=None)
    for code,site,ent,typ,zone in [('CK',f'SITE-{hs}-CK','ENT-KR','Central kitchen','Chilled'),('CK-DRY',f'SITE-{hs}-CK','ENT-KR','Central kitchen','Ambient'),('BK',f'SITE-{hs}-BK','ENT-KR','Bakery','Ambient'),
                                   ('LC-ING',f'SITE-{hs}-LC','ENT-KR','Logistics center','Chilled'),('EGG',f'SITE-{hs}-PF',f'ENT-APC-{hc}','Egg room','Chilled'),('FEED',f'SITE-{hs}-PF',f'ENT-APC-{hc}','Feed store','Ambient'),('FERT',f'SITE-{hs}-FP',f'ENT-APC-{hc}','Fertilizer store','Ambient')]:
        add('DIM-403',f'WH-{hc}-{code}',site_key=k('DIM-607',site),legal_entity_key=k('DIM-606',ent),warehouse_type=typ,temperature_zone=zone,capacity_pallets=None)
    units=gsets[h[7]]
    for rng_ in range(1,units+1):
        for no in range(1,11):
            nxt=RING[(RING.index(no)+1)%10]
            add('DIM-122',f'{hid}-PH-R{rng_}-{no:02d}',site_key=pf,location_key=k('DIM-002',hid),house_no=no,ring_next_house_no=nxt,house_role='LAYING',capacity_birds=3500,width_m=20,has_range=True,
                house_basis='CEO notes 2026-11-22/24: 10-house ring, 20 m wide; 31,500 birds per hub unit in 9 houses, one house empty for turnover (capacity derived)')
    add('DIM-013',f'CUS-FARM-{hc}',customer_name=f'Local farms {h[1]} (fertilizer buyers)',customer_type='Farm',is_internal=False,service_area_key=k('DIM-602','SA-'+hc),delivery_line_key=None,contract_start_date=None)
A('DIM-122','houses','One 10-house ring per hub unit (A 1, B 2, C 3, D 4), 3,500 birds in 9 houses = 31,500 per unit; ring direction PLACEHOLDER','CEO notes (2026-11-22/24) and hub unit basis (2026-12-20)')
# menu, recipes
def prd(p): return k('DIM-010',p)
def vp(v): return k('DIM-010',f'PRD-{v}-5KG')
MENU=[ # id, name, line, category, price, basis, components [(type, id, qty, unit, sprout)]
 ('MN-EV-BIB','Sprout bibimbap','EVERYDAY','Bibimbap',5000,'CEO (2026-11-09)',[('M','ING-RICE',0.20,'kg'),('P','001',0.02,'kg'),('P','003',0.02,'kg'),('P','004',0.02,'kg'),('P','005',0.02,'kg'),('X','PRD-EGG',1,'each'),('X','PRD-SAU-SOY',0.03,'kg'),('X','PRD-KIM-CAB',0.05,'kg')]),
 ('MN-EV-TOP-PORK','Topping: pork','EVERYDAY','Topping',2000,'PLACEHOLDER',[('M','ING-PORK',0.08,'kg')]),
 ('MN-EV-TOP-SPAM','Topping: canned ham','EVERYDAY','Topping',1500,'PLACEHOLDER',[('M','ING-SPAM',0.05,'kg')]),
 ('MN-EV-TOP-TUNA','Topping: tuna','EVERYDAY','Topping',1500,'PLACEHOLDER',[('M','ING-TUNA',0.05,'kg')]),
 ('MN-EV-TOP-TOFU','Topping: soft tofu','EVERYDAY','Topping',1500,'PLACEHOLDER',[('M','ING-TOFU',0.15,'kg')]),
 ('MN-PR-BIB-BEEF','Sprout bibimbap with Hanwoo beef tartare','PREMIUM','Bibimbap',15000,'PLACEHOLDER',[('M','ING-RICE',0.20,'kg'),('P','001',0.025,'kg'),('P','003',0.025,'kg'),('P','004',0.025,'kg'),('P','006',0.025,'kg'),('M','ING-BEEF',0.08,'kg'),('X','PRD-SAU-GOCHU',0.03,'kg'),('X','PRD-EGG',1,'each'),('X','PRD-KIM-CAB',0.05,'kg')]),
 ('MN-PR-BIB-SALMON','Sprout bibimbap with salmon','PREMIUM','Bibimbap',14000,'PLACEHOLDER',[('M','ING-RICE',0.20,'kg'),('P','001',0.025,'kg'),('P','003',0.025,'kg'),('P','004',0.025,'kg'),('P','006',0.025,'kg'),('M','ING-SALMON',0.08,'kg'),('X','PRD-SAU-CHO',0.03,'kg'),('X','PRD-KIM-CAB',0.05,'kg')]),
 ('MN-PR-BIB-DOEN','Sprout bibimbap with snail doenjang','PREMIUM','Bibimbap',11000,'PLACEHOLDER',[('M','ING-RICE',0.20,'kg'),('P','002',0.03,'kg'),('P','004',0.03,'kg'),('P','007',0.03,'kg'),('X','PRD-SAU-DOEN',0.05,'kg'),('X','PRD-KIM-CAB',0.05,'kg')]),
 ('MN-PR-SALAD','Sprout salad (side)','PREMIUM','Salad',4000,'CEO (2026-11-09)',[('P','008',0.04,'kg'),('P','009',0.02,'kg'),('P','006',0.02,'kg'),('X','PRD-DRS-SALAD',0.02,'kg')]),
 ('MN-BR-BARLEY','Sprout barley bread','BREAD','Bread',4500,'PLACEHOLDER',[('X','PRD-BRD-BARLEY',1,'each')]),
 ('MN-BR-WHEAT','Sprout wheat bread','BREAD','Bread',4500,'PLACEHOLDER',[('X','PRD-BRD-WHEAT',1,'each')]),
 ('MN-BR-OAT','Sprout oat bread','BREAD','Bread',4500,'PLACEHOLDER',[('X','PRD-BRD-OAT',1,'each')]),
 ('MN-BR-EGG-SAND','Egg and sprout salad sandwich','BREAD','Bread',6500,'PLACEHOLDER',[('X','PRD-BRD-WHEAT',0.5,'each'),('X','PRD-EGG',2,'each'),('P','003',0.03,'kg'),('X','PRD-DRS-SALAD',0.01,'kg')]),
 ('MN-CAFE-COFFEE','Coffee','CAFE','Drink',3000,'PLACEHOLDER',[('M','ING-COFFEE',0.018,'kg')]),
 ('MN-EGG-RETAIL','Hansaedam Egg 10-pack (only when eggs are left over)','EGG','Retail egg',5000,'PLACEHOLDER',[('X','PRD-EGG',10,'each')]),
 ('MN-BF-HANWOO','Buffet special: Hanwoo','BUFFET','Buffet cover',45000,'PLACEHOLDER',[('P','008',0.08,'kg'),('M','ING-BEEF',0.25,'kg')]),
 ('MN-BF-SASHIMI','Buffet special: sashimi','BUFFET','Buffet cover',45000,'PLACEHOLDER',[('P','008',0.08,'kg'),('M','ING-SALMON',0.25,'kg')]),
 ('MN-BF-VEGAN','Buffet special: vegan','BUFFET','Buffet cover',35000,'PLACEHOLDER',[('P','008',0.12,'kg'),('M','ING-TOFU',0.2,'kg')]),
]
KITCH=[ # bom id, product, site type, op, out qty, out unit, yield, components
 ('BOM-KIM-CAB','PRD-KIM-CAB','Central kitchen','KIMCHI',10,'kg',90,[('M','ING-CABBAGE',11,'kg'),('M','ING-CHILI',0.4,'kg'),('M','ING-GARLIC',0.3,'kg'),('P','002',0.5,'kg')]),
 ('BOM-SAU-GOCHU','PRD-SAU-GOCHU','Central kitchen','SAUCE',10,'kg',98,[('M','ING-GOCHU',7,'kg'),('M','ING-SUGAR',1,'kg'),('M','ING-VINEGAR',1,'L'),('M','ING-SESOIL',0.5,'L')]),
 ('BOM-SAU-CHO','PRD-SAU-CHO','Central kitchen','SAUCE',10,'kg',98,[('M','ING-GOCHU',5,'kg'),('M','ING-VINEGAR',3,'L'),('M','ING-SUGAR',2,'kg')]),
 ('BOM-SAU-SOY','PRD-SAU-SOY','Central kitchen','SAUCE',10,'kg',98,[('M','ING-SOY',6,'L'),('M','ING-SESOIL',1,'L'),('M','ING-SUGAR',1,'kg'),('M','ING-GARLIC',0.5,'kg')]),
 ('BOM-SAU-DOEN','PRD-SAU-DOEN','Central kitchen','SAUCE',10,'kg',97,[('M','ING-DOEN',6,'kg'),('M','ING-SNAIL',2,'kg'),('M','ING-GARLIC',0.5,'kg')]),
 ('BOM-DRS-SALAD','PRD-DRS-SALAD','Central kitchen','SAUCE',10,'kg',98,[('M','ING-OIL',5,'L'),('M','ING-VINEGAR',3,'L'),('M','ING-SUGAR',1,'kg')]),
 ('BOM-BRD-BARLEY','PRD-BRD-BARLEY','Bakery','BAKE',20,'each',97,[('M','ING-FLOUR-B',5,'kg'),('M','ING-FLOUR-W',3,'kg'),('M','ING-YEAST',0.1,'kg'),('M','ING-BUTTER',0.5,'kg'),('M','ING-MILK',2,'L'),('X','PRD-EGG',10,'each'),('P','007',0.8,'kg')]),
 ('BOM-BRD-WHEAT','PRD-BRD-WHEAT','Bakery','BAKE',20,'each',97,[('M','ING-FLOUR-W',8,'kg'),('M','ING-YEAST',0.1,'kg'),('M','ING-BUTTER',0.5,'kg'),('M','ING-MILK',2,'L'),('X','PRD-EGG',10,'each'),('P','007',0.8,'kg')]),
 ('BOM-BRD-OAT','PRD-BRD-OAT','Bakery','BAKE',20,'each',97,[('M','ING-OAT',3,'kg'),('M','ING-FLOUR-W',5,'kg'),('M','ING-YEAST',0.1,'kg'),('M','ING-BUTTER',0.5,'kg'),('M','ING-MILK',2,'L'),('X','PRD-EGG',10,'each'),('P','007',0.8,'kg')]),
]
def comps(bom,cl):
    for i,(t,cid,q,u) in enumerate(cl,1):
        if t=='M': add('DIM-412',f'{bom}-{i:02d}',bom_key=k('DIM-411',bom),component_type='MATERIAL',product_key=None,material_key=k('DIM-305',cid),qty_per_output=q,component_unit=u,is_sprout=False)
        else:
            pk_=vp(cid) if t=='P' else prd(cid)
            add('DIM-412',f'{bom}-{i:02d}',bom_key=k('DIM-411',bom),component_type='PRODUCT',product_key=pk_,material_key=None,qty_per_output=q,component_unit=u,is_sprout=(t=='P'))
for bid,pid,st,op,oq,ou,y,cl in KITCH:
    add('DIM-411',bid,output_type='KITCHEN_PRODUCT',output_product_key=prd(pid),producing_site_type=st,output_qty=oq,output_unit=ou,standard_yield_pct=y,bom_basis='PLACEHOLDER quantities')
    comps(bid,cl)
for mid,n,line,cat,price,basis,cl in MENU:
    b=add('DIM-411','BOM-'+mid,output_type='MENU_ITEM',output_product_key=None,producing_site_type='Store',output_qty=1,output_unit='portion',standard_yield_pct=100,bom_basis='PLACEHOLDER quantities; sprouts served generously')
    comps('BOM-'+mid,cl)
    add('DIM-410',mid,menu_item_name=n,sales_line=line,menu_category=cat,list_price_local=price,recipe_bom_key=b,is_event_item=False,price_basis=basis)
A('DIM-410/411/412','menu, recipes','Everyday sprout bibimbap 5,000 KRW and premium sprout salad 4,000 KRW from the CEO (2026-11-09); all other prices and every recipe quantity PLACEHOLDER; bread sprouts use buckwheat until barley, wheat and oat sprouts are production varieties','Store formats are a draft for the food director')
# direct supply agreements for canteens and restaurants
for r in T['DIM-013']:
    if r['customer_type'] in ('Canteen','Restaurant'):
        add('DIM-413','AGR-'+r['customer_id'][4:],customer_key=r[COLS['DIM-013'][0]],agreement_stage='DIRECT',recipe_bom_key=k('DIM-411','BOM-MN-EV-BIB'),weekly_volume_kg=XR.choice([20,40,60,80]),start_date=None,price_basis='Customer list')
A('DIM-413','agreements','Every canteen and restaurant customer has a direct supply agreement with the sprout bibimbap recipe; weekly volume PLACEHOLDER','Project notes 2026-11-16: tasting first, then direct supply with recipes')


# ---------- Korea logistics center, delivery waves, AI and Physical AI layer (2026-12-21) ----------
SEG={'Shipping warehouse':'FRESH','Logistics center':'FRESH','Central kitchen':'FRESH','Bakery':'BREAD','Egg room':'FRESH','Feed store':'FARM_INPUT','Fertilizer store':'FARM_INPUT'}
for r in T['DIM-403']:
    wid=r['warehouse_id']
    seg='BREAD' if wid.endswith('-BREAD') or r['warehouse_type']=='Bakery' else 'INGREDIENT' if wid.endswith('-LC-ING') or wid.endswith('-CK-DRY') else SEG.get(r['warehouse_type'],'FRESH')
    r.update(segregation_group=seg,handling_mode='MIXED' if wid.endswith('-LC') else 'MANUAL',dock_count=4 if wid.endswith('-LC') else 2 if '-LC' in wid else None)
A('DIM-403','segregation_group, handling_mode, dock_count','Fresh, bread, ingredients and farm inputs never share a zone, dock or vehicle; fresh LC uses AMR for picking (MIXED); docks 4 / 2 PLACEHOLDER','Project notes 2026-11-16 (bread on its own route); dock counts PLACEHOLDER')
LAY={'LC':[('RECEIVE-01','RECEIVE','Receiving dock','Chilled','MANUAL'),('STORE-SPROUT','STORE','Storage rack','Chilled','AMR'),('STORE-KITCHEN','STORE','Storage rack','Chilled','AMR'),('STORE-EGG','STORE','Storage rack','Chilled','AMR'),
             ('PICK-01','PICK','Pick face','Chilled','AMR'),('PICK-02','PICK','Pick face','Chilled','MANUAL'),('STAGE-01','STAGE','Staging lane','Chilled','MANUAL'),('DISPATCH-01','DISPATCH','Dispatch dock','Chilled','MANUAL')],
     'LC-BREAD':[('RECEIVE-01','RECEIVE','Receiving dock','Bread','MANUAL'),('STORE-01','STORE','Storage rack','Bread','MANUAL'),('PICK-01','PICK','Pick face','Bread','MANUAL'),('STAGE-01','STAGE','Staging lane','Bread','MANUAL'),('DISPATCH-01','DISPATCH','Dispatch dock','Bread','MANUAL')],
     'LC-ING':[('RECEIVE-01','RECEIVE','Receiving dock','Chilled','MANUAL'),('STORE-01','STORE','Storage rack','Chilled','MANUAL'),('STORE-FROZEN','STORE','Storage rack','Frozen','MANUAL'),('PICK-01','PICK','Pick face','Chilled','MANUAL'),('DISPATCH-01','DISPATCH','Dispatch dock','Chilled','MANUAL')]}
for h in HUBS:
    hc=h[0][:2]
    for wh,locs in LAY.items():
        for code,zone,typ,temp,mode in locs:
            add('DIM-414',f'WH-{hc}-{wh}-{code}',warehouse_key=k('DIM-403',f'WH-{hc}-{wh}'),zone_code=zone,location_type=typ,temperature_zone=temp,handling_mode=mode,capacity_pallets=None,location_basis='PLACEHOLDER (layout to follow logistics center design)')
    for wid,wh,seg,scope,cut,pick,disp,arr,use in [('FRESH-1','LC','FRESH','Own stores and direct supply','15:00','02:00','06:00','09:00','Fresh'),
                                                   ('FRESH-K','LC','FRESH','Central kitchen and bakery inputs','18:00','20:00','22:00','23:00','Fresh'),
                                                   ('BREAD-1','LC-BREAD','BREAD','Own stores (bread counters)','20:00','05:00','06:30','08:30','Bread')]:
        add('DIM-415',f'WV-{hc}-{wid}',warehouse_key=k('DIM-403',f'WH-{hc}-{wh}'),service_area_key=k('DIM-602',f'SA-{hc}'),segregation_group=seg,customer_scope=scope,order_cutoff_time=cut,pick_start_time=pick,dispatch_time=disp,latest_arrival_time=arr,days_of_week='Daily',vehicle_use=use,
            plan_basis='Dispatch 06:00 and arrival 09:00 as in the simulator delivery rule; other times PLACEHOLDER')
for r in [x for x in T['DIM-004']]:
    fk_=r['facility_key']; mk=r[COLS['DIM-004'][0]]
    for i in range(6,12):
        add('DIM-015',f"EQ-{r['module_id']}-AMR-{i}",equipment_type='AMR (spare)' if i==11 else 'AMR',manufacturer=None,model=None,facility_key=fk_,module_key=mk,install_date=None,rated_power_kw=None)
for h in HUBS:
    hid=h[0]; hc=hid[:2]
    ok=add('DIM-011',f'ORG-{hc}-LCOP',legal_entity_key=k('DIM-606','ENT-KR'),unit_name=f'{h[1]} logistics center operations',unit_type='Team',parent_org_unit_id=None,location_key=k('DIM-002',hid))
    for i in range(4*gsets[h[7]]):
        em_n+=1
        add('DIM-014',f'EMP-{em_n:05d}',org_unit_key=ok,job_role='Picker',home_zone_key=None,skill_level=XR.choice(['L1','L1','L2','L2','L3']),employment_type=XR.choice(['Full-time']*4+['Part-time']))
    for i in range(1,4*gsets[h[7]]+1):
        add('DIM-015',f'EQ-{hc}-LC-AMR-{i:02d}',equipment_type='Logistics center AMR',manufacturer=None,model=None,facility_key=None,module_key=None,install_date=None,rated_power_kw=None)
A('DIM-011/014/015','logistics center operations','Per hub: team ORG-xx-LCOP (Saessak Holdings Korea) with 4 pickers and 4 logistics center AMRs per module set','PLACEHOLDER')
A('DIM-414','storage locations','Per hub logistics center: fresh 8 locations (AMR storage and one AMR pick face), bread 5, ingredients 5','PLACEHOLDER until the logistics center layout is designed')
A('DIM-415','delivery waves','Per hub: FRESH-1 (stores and direct supply, pick 02:00, dispatch 06:00, arrival by 09:00), FRESH-K (kitchen and bakery inputs, evening), BREAD-1 (bread counters, dispatch 06:30); daily','PLACEHOLDER; distribution operating plan to be set with the logistics lead')
DOM={'YIELD':'Production','QUALITY':'Production','DEMAND':'Distribution','GROWTH':'Production','CONTAM':'Production'}
for r in T['DIM-502']: r['domain_area']=DOM[r['prediction_type_code']]
for c,n,tf,hz,dom in [('POS_DEMAND','Store menu demand',FID[('FACT-033','items_sold')],2,'Store'),('INGR_USE','Ingredient use',FID[('FACT-030','issued_qty')],7,'Purchasing'),
                      ('EGG_LAY','Eggs collected',FID[('FACT-035','eggs_collected')],7,'Poultry'),('FERT_OUT','Fertilizer output',FID[('FACT-038','output_kg')],14,'Fertilizer'),
                      ('LC_WORKLOAD','Logistics center order lines',FID[('FACT-040','order_lines')],1,'Logistics center'),('ON_TIME','Delivery wave on time',FID[('FACT-040','on_time_pct')],1,'Distribution')]:
    add('DIM-502',c,prediction_type_name=n,target_field_id=tf,standard_horizon_days=hz,domain_area=dom)
DTX={'ALLOC':('Production','TASK_PLANNING','Module capacity and operating rules (DIM-116); a person approves'),
     'ENV':('Production','CONTROL','Only inside lower and upper limits of DIM-202; controller interlocks reject anything outside'),
     'SHIP':('Distribution','TASK_PLANNING','Cargo temperature limits; fresh and bread never in one vehicle'),
     'TRANSFER':('Distribution','TASK_PLANNING','Only between complement hubs (DIM-605); a person approves')}
for r in T['DIM-504']:
    d_,l_,s_=DTX[r['decision_type_code']]; r.update(domain_area=d_,executor_layer=l_,safety_boundary=s_)
for c,n,ap,dom,lay,sb in [('AMR_INPUT','Floor-5 AMR dispatch order',False,'Production','PHYSICAL_AI','Safety stop, overload and collision protection act independently of the AI'),
                          ('KITCH_PLAN','Kitchen and bakery batch plan',True,'Kitchen and bakery','TASK_PLANNING','Recipe standards and food safety holds cannot be changed by the AI'),
                          ('STORE_REPL','Store replenishment quantity',False,'Store','TASK_PLANNING','Capped by shelf life and store storage space'),
                          ('PO_REORDER','Ingredient and seed reorder',True,'Purchasing','HUMAN','Approved suppliers only; receiving inspection cannot be skipped'),
                          ('LC_WAVE','Wave and pick plan',False,'Logistics center','TASK_PLANNING','Fresh, bread and ingredients never share a wave, zone or vehicle'),
                          ('LC_AMR_TASK','AMR pick and put-away task',False,'Logistics center','PHYSICAL_AI','AMR safety stop and zone access rules act independently of the AI'),
                          ('ROUTE','Delivery route and vehicle',True,'Distribution','TASK_PLANNING','Cargo temperature limits and driver hours'),
                          ('FLOCK_RANGE','Range rotation and house turnover timing',True,'Poultry','HUMAN','Avian influenza special period (housed) overrides any plan'),
                          ('FERT_BATCH','Fertilizer batch mix',True,'Fertilizer','TASK_PLANNING','Batch held until the quality result is PASS')]:
    add('DIM-504',c,decision_type_name=n,requires_human_approval=ap,domain_area=dom,executor_layer=lay,safety_boundary=sb)
for c,n,pt,alg in [('MDL-ALLOC-v0.1','Production allocation optimizer','DEMAND','Rule-based optimizer'),('MDL-TRANSFER-v0.1','Inter-hub transfer planner','DEMAND','Rule-based optimizer'),
                   ('MDL-POS-v0.1','Store menu demand forecaster','POS_DEMAND','Time-series model'),('MDL-INGR-v0.1','Ingredient use forecaster','INGR_USE','Time-series model'),
                   ('MDL-EGG-v0.1','Laying rate model','EGG_LAY','Mixed-effects model'),('MDL-FERT-v0.1','Fertilizer output model','FERT_OUT','Regression'),
                   ('MDL-LCWAVE-v0.1','Wave workload and pick planner','LC_WORKLOAD','Heuristic scheduler'),('MDL-ROUTE-v0.1','Delivery route planner','ON_TIME','Vehicle routing heuristic')]:
    add('DIM-501',c,model_name=n,prediction_type_key=k('DIM-502',pt),algorithm=alg,training_data_from=None,training_data_to=None,training_dataset_id=None,model_status='Development')
A('DIM-501','models 5 and 6','MDL-ALLOC and MDL-TRANSFER added: the simulator already wrote decisions with model keys 5 and 6','Fix 2026-12-21')
A('DIM-504','executor_layer','HUMAN, TASK_PLANNING, PHYSICAL_AI, CONTROL follow the six-layer AI to Physical AI execution architecture (CEO 2026-12-19); safety control is independent of the AI','CEO 2026-12-19')

# ---------- cereal sprouts for bread dough: named only, not simulated ----------
# Added last so that no earlier key moves. No product, recipe, seed rate or seed weight yet: the simulator skips a variety without a product.
for n,(crop,v) in enumerate([('Barley sprouts','Barley'),('Oat sprouts','Oat'),('Wheat sprouts','Wheat')],1):
    ck=add('DIM-006',f'CROP-{14+n:03d}',crop_name=crop,crop_category='Cereal sprouts',module_class='SS')
    vk=add('DIM-007',f'VAR-{17+n:03d}',crop_key=ck,variety_name=v,variety_code=f'SYN-{17+n:03d}',standard_cycle_days=9,standard_dark_days=3,seed_rate_g_per_crate=None,operating_profile_key=k('DIM-110','MICRO'),growth_cycle_key=None)
    T['DIM-007'][-1]['growth_cycle_key']=add('DIM-114',f'GC-VAR-{17+n:03d}-9D',variety_key=vk,operating_profile_key=k('DIM-110','MICRO'),cycle_days=9,dark_days=3,harvests_per_day=1)
A('DIM-006/007','cereal sprouts','Barley, oat and wheat (VAR-018 to VAR-020) for bread dough, SS modules. The 9-day cycle is the SS plan, not a tested cycle. Seed rate, recipe and product are empty, and the simulator does not grow them yet','Founder: barley, oat and wheat go into the dough as sprouts (2026-12-25); cycle PLACEHOLDER')

# ---------- Sangju population: one figure with the Integrated Operating Plan and the homepage ----------
# Set last, so that the customer list built from the first figure (2.10M) and every key stay as they are.
T['DIM-602'][k('DIM-602','SA-SJ')-1]['population']=T['DIM-408'][k('DIM-408','MKT-SA-SJ')-1]['population']=2230000

# ---------- finance: labour cost groups, assets, accounts, funding stages (added last; no earlier key moves) ----------
for c,n,g,dct in [('LAB-SGA','Sales, logistics, kitchen and store labour','Labour',False),('MAT-SAN','Sanitation and test consumables','Materials',False),('MAT-MIX','Leafy-green materials, not split yet','Materials',True),('OVH-EQUIP','Forklift and equipment rental','Overhead',False)]:
    add('DIM-307',c,cost_category_name=n,cost_group=g,is_direct=dct)
SP='Gongju staffing plan 2026-11-17'
DIVISION={'POULTRY':'LIVESTOCK','FERTILIZER':'FERTILIZER','LOGISTICS':'DISTRIBUTION','KITCHEN':'FOOD_PROCESSING','BAKERY':'FOOD_PROCESSING','STOREOPS':'STORES','STOREEVDAY':'STORES','STOREPREM':'STORES'}
for c,n,e,lv,ly,ob,al,hd,b in [
 ('SSCREW','Microgreens sowing and harvest crews','PRODUCTION_COMPANY','HUB','1 HUB_CREW','MICROGREENS','Direct','SS set',SP),
 ('CSCREW','Leafy-green crew','PRODUCTION_COMPANY','HUB','1 HUB_CREW','LEAFY','Direct','CS module',SP+' (assumption)'),
 ('QUALITY','Quality team: microbiology and growth control','PRODUCTION_COMPANY','HUB','2 HUB_SHARED','ALL_CROPS','Crates harvested','SS set',SP),
 ('FACILITY','Facility team: electrical, mechanical, cleaning','PRODUCTION_COMPANY','HUB','2 HUB_SHARED','ALL_CROPS','Crates harvested','SS set',SP),
 ('HUBOFFICE','Hub office: accounting, personnel, public works, secretary','PRODUCTION_COMPANY','HUB','3 PRODUCTION_MGMT','ALL_CROPS','Crates harvested','SS set',SP),
 ('PRODMGMT','Production management: production CEO, section managers over several hubs','PRODUCTION_COMPANY','MULTI_HUB','3 PRODUCTION_MGMT','ALL_CROPS','Hubs managed','SS set',SP+'; section managers from the second hub, number not set'),
 ('PRODHEAD','Production department heads at Saessak Holdings Korea','KOREA','COUNTRY','3 PRODUCTION_MGMT','ALL_CROPS','Hubs managed','Country','Charged to the production companies as a service; headcount NOT SET'),
 ('SALESHQ','Sales head office','KOREA','COUNTRY','4 SALES_DELIVERY','SALES','Kg sold','Country',SP),
 ('LOGISTICS','Logistics center and delivery team','KOREA','HUB','4 SALES_DELIVERY','SALES','Kg sold','Hub',SP),
 ('KITCHEN','Central kitchen','KOREA','HUB','5 KITCHEN_STORE','STORE','Kitchen batches','Hub',SP),
 ('BAKERY','Bakery','KOREA','HUB','5 KITCHEN_STORE','STORE','Kitchen batches','Hub','Headcount NOT SET'),
 ('STOREOPS','Store supervisor and hygiene team','KOREA','HUB','5 KITCHEN_STORE','STORE','Store sales','Hub',SP),
 ('STOREEVDAY','Everyday store staff','KOREA','HUB','5 KITCHEN_STORE','STORE','Direct','Everyday store',SP),
 ('STOREPREM','Premium store staff','KOREA','HUB','5 KITCHEN_STORE','STORE','Direct','Premium store',SP),
 ('POULTRY','Poultry farm','PRODUCTION_COMPANY','HUB','6 FARM_BYPRODUCT','EGGS','Direct','SS set',SP),
 ('FERTILIZER','Fertilizer plant','PRODUCTION_COMPANY','HUB','6 FARM_BYPRODUCT','FERTILIZER','Direct','SS set',SP),
 ('HOLDING','Saessak Holdings (UK) staff and directors','HOLDING','GROUP','7 HOLDING','GROUP','Not charged on','Group','Headcount NOT SET')]:
    add('DIM-308',c,labor_group_name=n,employer_type=e,org_level=lv,business_division=DIVISION.get(c,'CROPS' if e=='PRODUCTION_COMPANY' else 'SHARED'),cost_layer=ly,cost_object=ob,allocation_driver=al,headcount_driver=hd,group_basis=b)
for h in HUBS:
    hid=h[0]; hc=hid[:2]
    for code,nm,ent in [('CS','Leafy-green team',f'ENT-APC-{hc}'),('OFF','Hub office',f'ENT-APC-{hc}'),('FARM','Poultry farm team',f'ENT-APC-{hc}'),('FERT','Fertilizer plant team',f'ENT-APC-{hc}'),('CK','Central kitchen team','ENT-KR')]:
        add('DIM-011',f'ORG-{hc}-{code}',legal_entity_key=k('DIM-606',ent),unit_name=f'{h[1]} {nm.lower()}',unit_type='Team',parent_org_unit_id=None,location_key=k('DIM-002',hid))
for c,nm in [('ORG-KR-SALES','Korea sales head office'),('ORG-KR-PRODM','Korea production management')]:
    add('DIM-011',c,legal_entity_key=k('DIM-606','ENT-KR'),unit_name=nm,unit_type='Department',parent_org_unit_id=None,location_key=None)
for h in HUBS:
    hid=h[0]; hn=hid.replace('-','')
    for code,cl,nm,life,meth,b in [('LAND','LAND','production site',None,'None','Land is not depreciated'),('BLDG','BUILDING','production building',40,'Straight-line','Founder decision 2026-12-29'),('EQUIP','EQUIPMENT','production equipment',20,'Straight-line','PLACEHOLDER: depends on plant maintenance')]:
        add('DIM-612',f'AST-{hn}-{code}',asset_name=f'{h[1]} {nm}',asset_class=cl,legal_entity_key=k('DIM-606',f'ENT-APC-{hid[:2]}'),location_key=k('DIM-002',hid),site_key=k('DIM-607',f'SITE-{hn}-PROD'),facility_key=None if cl=='LAND' else k('DIM-003',f'{hid}-F01'),equipment_key=None,in_service_date=None,useful_life_years=life,depreciation_method=meth,life_basis=b,asset_status='Planned')
PL,BS,CF='PROFIT_LOSS','BALANCE','CASH_FLOW'
for c,n in [('CONS','Consigned sale'),('COMM','Commission on consigned sales'),('RETURN','Unsold goods returned, no price')]: add('DIM-610',c,transaction_type_name=n)
for c,n,st,gr,sg,src,el in [
 ('PL-SALE-DIR','Sales to outside customers',PL,'Sales',1,'FACT-014 (own goods, customers that are not internal)',False),
 ('PL-SALE-STO','Store sales',PL,'Sales',1,'FACT-033 (own goods)',False),
 ('PL-SALE-GRP','Sales to group entities',PL,'Sales',1,'FACT-020 PROD, EGG, FEED (seller side)',True),
 ('PL-BUY-GRP','Purchases from group entities',PL,'Purchases',-1,'FACT-020 PROD, EGG, FEED (buyer side)',True),
 ('PL-BUY-ING','Purchased ingredients, feed and packaging',PL,'Purchases',-1,'FACT-029',False),
 ('PL-MAT','Seed, medium, packaging, sanitation materials',PL,'Production cost',-1,'FACT-015',False),
 ('PL-ENE','Electricity and water',PL,'Production cost',-1,'FACT-015',False),
 ('PL-LAB-CREW','Labour: hub crews',PL,'Production cost',-1,'FACT-015, FACT-043',False),
 ('PL-LAB-SHARE','Labour: hub quality and facility teams',PL,'Production cost',-1,'FACT-015, FACT-043',False),
 ('PL-LAB-MGMT','Labour: production management',PL,'Production cost',-1,'FACT-015, FACT-043',False),
 ('PL-LAB-FARM','Labour: poultry farm and fertilizer plant',PL,'Egg and fertilizer cost',-1,'FACT-015, FACT-043',False),
 ('PL-LAB-SALES','Labour: sales head office and logistics',PL,'Selling cost',-1,'FACT-015, FACT-043',False),
 ('PL-LAB-STORE','Labour: central kitchen and stores',PL,'Store cost',-1,'FACT-015, FACT-043',False),
 ('PL-FRT','Freight',PL,'Selling cost',-1,'FACT-015',False),
 ('PL-OVH','Repairs, rental, insurance, administration',PL,'Overhead',-1,'FACT-015',False),
 ('PL-DEP','Depreciation',PL,'Depreciation',-1,'FACT-046',False),
 ('BS-CASH','Cash',BS,'Assets',1,'Bank statements on the finance server',False),
 ('BS-RECV','Receivables',BS,'Assets',1,'Invoices and settlements on the finance server',False),
 ('BS-STOCK','Stock',BS,'Assets',1,'FACT-011, FACT-025, FACT-030',False),
 ('BS-FIXED','Land, buildings and equipment',BS,'Assets',1,'FACT-046',False),
 ('BS-PAY','Payables',BS,'Liabilities',-1,'Supplier invoices on the finance server',False),
 ('BS-LOAN','Loans',BS,'Liabilities',-1,'FACT-044 (loans)',False),
 ('BS-EQUITY','Equity paid in',BS,'Equity',-1,'FACT-044 (equity)',False),
 ('CF-FUND-IN','Funds received',CF,'Funding',1,'FACT-044',False),
 ('CF-FUND-USE','Funds used',CF,'Funding',-1,'FACT-045',False),
 ('PL-SALE-CONS','Sales to customers on consignment (producer)',PL,'Sales',1,'FACT-020 CONS (seller side)',False),
 ('PL-COMM-IN','Commission earned on consigned sales',PL,'Sales',1,'FACT-020 COMM (seller side)',True),
 ('PL-COMM-OUT','Commission paid on consigned sales',PL,'Selling cost',-1,'FACT-020 COMM (buyer side)',True),
 ('BS-CONS','Money collected for producers, not yet paid out',BS,'Liabilities',-1,'FACT-020 (lines without paid_date)',True)]:
    add('DIM-613',c,account_name=n,statement=st,account_group=gr,sign=sg,source_tables=src,eliminated_in_group=el,external_account_code=None)
for i,(c,n) in enumerate([('PRE-SEED','Pre-seed'),('SEED','Seed'),('SERIES-A','Series A'),('SERIES-B','Series B')],1):
    add('DIM-611',c,funding_stage_name=n,sequence_no=i,stage_status='Planned',purpose=None)
A('DIM-308','labour cost groups','17 groups in 7 cost layers: hub crews, hub shared teams, production management, sales and delivery, kitchen and stores, farm and by-products, holding','Gongju staffing plans 2026-11-17; the layers are a proposal. The staff list in DIM-014 is an older, smaller SYNTHETIC rule and does not match these headcounts')
A('DIM-611','funding stages','Names and order only','Amounts, purpose and investors are not public')
A('DIM-612','assets','Land, building and equipment of each production site; useful life 40 years (buildings) and 20 years (equipment)','Founder 2026-12-29 for buildings; equipment PLACEHOLDER. Logistics centers, stores, poultry farms and fertilizer plants follow when designed')
A('DIM-613','management accounts','29 accounts, the same for every entity','Proposal, to confirm with the finance lead and the tax accountant')

# ---------- parties (DIM-614) and the division of each site ----------
DIVISION={'Production hub':'CROPS','Shipping warehouse':'CROPS','Poultry farm':'LIVESTOCK','Fertilizer plant':'FERTILIZER','Logistics center':'DISTRIBUTION','Store':'STORES',
          'Central kitchen':'FOOD_PROCESSING','Bakery':'FOOD_PROCESSING','Office':'SHARED'}
for r in T['DIM-607']: r['business_division']=DIVISION[r['site_type']]
A('DIM-607','business_division','By site type','Same division names as DIM-308 and FACT-047')
party_of={}
for r in T['DIM-606']:
    typ={'Holding company':'HOLDINGS','Agricultural production corporation':'APC'}.get(r['entity_type'],'KOREA')
    party_of[r['entity_id']]=add('DIM-614',r['entity_id'],party_type=typ,parent_party_key=party_of.get(r['parent_entity_id']),legal_entity_key=r['legal_entity_key'])
ent_id={r['legal_entity_key']:r['entity_id'] for r in T['DIM-606']}; hub_id={r['location_key']:r['hub_id'] for r in T['DIM-002']}
store_at={r['site_key']:r for r in T['DIM-608']}; cus_by_name={r['customer_name']:r['customer_key'] for r in T['DIM-013']}
used=set()
for r in T['DIM-607']:                 # a store, its site and its "own store" customer row are one party
    st=store_at.get(r['site_key']); hc=hub_id[r['location_key']][:2] if r['location_key'] else ''
    name=f"Own store {st['store_id'][4:]}" if st else {'Bakery':f'Bakery {hc}','Central kitchen':f'Internal kitchen {hc}'}.get(r['site_type'])
    cu=cus_by_name.get(name)
    if cu: used.add(cu)
    add('DIM-614',st['store_id'] if st else r['site_id'],party_type='STORE' if st else 'SITE',parent_party_key=party_of[ent_id[r['legal_entity_key']]],site_key=r['site_key'],
        store_key=st['store_key'] if st else None,customer_key=cu)
for r in T['DIM-013']:
    if r['customer_key'] not in used: add('DIM-614',r['customer_id'],party_type='CUSTOMER',customer_key=r['customer_key'])
for r in T['DIM-012']: add('DIM-614',r['supplier_id'],party_type='SUPPLIER',supplier_key=r['supplier_key'])
A('DIM-614','parties','Built from entities, sites, stores, customers and suppliers; each is listed once','Document 19')

# ---------- finish: tails and column order ----------
SKIPPED={'DIM-124':'Created in step 3 (one product LOT per packing run, egg day and fertilizer batch)','DIM-123':'Created in step 3 (flocks placed and replaced during the run)','DIM-118':'Created in step 3 (one batch per seed or substrate treatment)','DIM-008':'Created in step 3 (one LOT per sowing)','DIM-103':'Created in step 3 (seed lots on receipt)','DIM-104':'Created in step 3 (substrate batches on receipt)','DIM-506':'Created by each model run (step 6)'}
out={}
for tid,cols in COLS.items():
    rows=T.get(tid,[])
    for r in rows:
        if 'valid_from' in cols: r.setdefault('valid_from','2027-01-01'); r.setdefault('valid_to','9999-12-31'); r.setdefault('is_current',True)
        r.update(data_class='SYNTHETIC',simulation_run_id=RUN,source_system='SYNTH-GEN',loaded_at=NOW)
        extra=set(r)-set(cols)
        assert not extra,(tid,extra)
    out[tid]=pd.DataFrame(rows,columns=cols)
    if tid=='DIM-614': out[tid]=out[tid].astype({c:'Int64' for c in cols if c.endswith('_key')})
import pickle; os.makedirs('/tmp/md',exist_ok=True); pickle.dump((out,ASSUME,SKIPPED,TNAME),open('/tmp/md/out.pkl','wb'))
for tid,df in out.items(): print(tid,TNAME[tid],len(df))
