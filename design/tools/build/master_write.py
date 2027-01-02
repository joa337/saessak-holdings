import pickle,pandas as pd,os,shutil
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
out,AS,SK,TN=pickle.load(open('/tmp/md/out.pkl','rb'))
base='design/dictionary/'
xl=base+'Saessak_Synthetic_Master_Data_20261220.xlsx'
csvdir='/tmp/md/csv'; shutil.rmtree(csvdir,ignore_errors=True); os.makedirs(csvdir)
wb=Workbook(); ws=wb.active; ws.title='README'
F=Font(name='Arial',size=10); H=Font(name='Arial',size=10,bold=True,color='FFFFFF'); FILL=PatternFill('solid',fgColor='1F4E78')
lines=[('Saessak Holdings Synthetic Master Data',14,True),
('Step 2 of the development plan, 2026-12-20. Simulation run MD-SYN-20261220-01. Every row is marked data_class = SYNTHETIC and must never be mixed with real pilot data.',10,False),
('Built on the field dictionary v0.9 (Saessak_OLAP_Field_Dictionary_20261220.xlsx): each sheet is one dimension, columns in dictionary order, keys linked across sheets.',10,False),
(f'Scope: {len(out)} dimensions: {len(out)-len(SK)} sheets here; the other {len(SK)} (production LOT, product LOT, seed lot, substrate batch, treatment batch, flock, model run) are filled by each simulation run. 9 hubs on 2 axes, 19 module sets (38 modules, 10,640 shaft positions), control segments (floor x shaft group), 4 crop operating profiles (harvest configuration 8 / 3 / 2 / 1) with 4 operating rules, 14 crops, 17 varieties, recipes and setpoints, sanitation methods, substrate mixes, hygiene zones, entities, sites, stores, customers, staff, equipment and sensors; Korea purchasing materials and suppliers, menu items, recipes and their components, direct supply agreements, poultry houses, logistics center storage locations and delivery waves, the AI models and decision types with the layer that executes each decision, labour cost groups, funding stages (names only), assets and management accounts, and one list of parties.',10,False),
('Values come from project notes where they exist; everything else is a labelled synthetic placeholder. See the Assumptions sheet before using any number.',10,False),
('Not generated in this step: '+'; '.join(f'{k} {TN[k]}: {v}' for k,v in SK.items()),10,False)]
for t,s,b in lines:
    ws.append([t]); c=ws.cell(row=ws.max_row,column=1); c.font=Font(name='Arial',size=s,bold=b,color='1F4E78' if b else '000000'); c.alignment=Alignment(wrap_text=True,vertical='top')
ws.column_dimensions['A'].width=140
sm=wb.create_sheet('Summary'); sm.append(['Table ID','Table Name','Rows','Sheet'])
for tid,df in out.items(): sm.append([tid,TN[tid],len(df),f'{tid} {TN[tid][4:]}'[:31] if len(df) else '(not generated in step 2)'])
a=wb.create_sheet('Assumptions'); a.append(['Table','Field','Value or rule','Basis'])
for r in AS: a.append(list(r))
for sh,w in ((sm,[10,32,8,34]),(a,[14,34,70,70])):
    for i,x in enumerate(w,1): sh.column_dimensions[get_column_letter(i)].width=x
    for c in sh[1]: c.font=H; c.fill=FILL
    for row in sh.iter_rows(min_row=2):
        for c in row: c.font=F; c.alignment=Alignment(wrap_text=True,vertical='top')
    sh.freeze_panes='A2'
for tid,df in out.items():
    df.to_csv(f'{csvdir}/{tid}_{TN[tid]}.csv',index=False)
    if not len(df): continue
    s=wb.create_sheet(f'{tid} {TN[tid][4:]}'[:31]); s.append(list(df.columns))
    for row in df.itertuples(index=False): s.append([None if (v is pd.NA or isinstance(v,float) and pd.isna(v)) else v for v in row])
    for c in s[1]: c.font=H; c.fill=FILL
    for i,col in enumerate(df.columns,1): s.column_dimensions[get_column_letter(i)].width=min(40,max(12,len(col)+2))
    s.freeze_panes='B2'; s.auto_filter.ref=s.dimensions
wb.save(xl)
for f in os.listdir(csvdir): shutil.copy(f'{csvdir}/{f}', 'simulator/master/'+f)
print(xl, os.path.getsize(xl)//1024,'KB')
