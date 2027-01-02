import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dictionary_defs import D, F
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

GEN = {'ID':'RULE','CONTEXT':'RULE','MEASURED':'PROBABILISTIC','OBSERVED':'PROBABILISTIC','PLANNED':'RULE',
       'COMMAND':'RULE','CONTROL_RESULT':'PROBABILISTIC','SETPOINT':'RULE','SETPOINT_REF':'RULE','TRANSACTION':'RULE',
       'DERIVED':'DERIVED','PREDICTION':'AI OUTPUT','DECISION':'AI OUTPUT','AUDIT':'SYSTEM'}
# Causal drivers for key fields (direction only; coefficients calibrated with pilot data)
DRV = {
 ('FACT-002','seed_input_g'):'Variety seed rate x crates sown; small weighing noise',
 ('FACT-003','canopy_height_mm'):'Days after sowing, variety curve, temperature and PPFD deviation from setpoint by stage',
 ('FACT-003','germination_rate_pct'):'Seed lot tested germination rate, dark-stage temperature and humidity',
 ('FACT-003','sample_fresh_weight_g'):'Growth curve of variety and recipe; environment deviation; random plant variance',
 ('FACT-003','color_index'):'PPFD and light hours in greening stage',
 ('FACT-004','actual_value'):'Setpoint of the stage + control lag + outside weather + equipment status + sensor noise; scenario shocks',
 ('FACT-005','executed_value'):'Command value, device capacity, equipment status (fault scenarios)',
 ('FACT-006','quantity'):'Active shafts, lighting hours, HVAC load from outside temperature, irrigation pattern',
 ('FACT-007','downtime_min'):'Equipment age, maintenance interval, failure scenarios',
 ('FACT-008','defect_rate_pct'):'Humidity and temperature deviation, seed lot, storage days; disease scenarios',
 ('FACT-008','grade_key'):'Rule on weight, height and defect rate against the quality standard version',
 ('FACT-009','net_weight_kg'):'Crates x variety standard yield x germination x environment deviation effect x recipe effect + noise',
 ('FACT-010','waste_kg'):'Defect rate and grade mix of input LOTs',
 ('FACT-011','quantity_boxes'):'Harvest minus shipments; rule-based stock balance',
 ('FACT-012','transit_min'):'Route length of the delivery line, time of day, vehicle',
 ('FACT-012','cargo_temp_max_c'):'Vehicle refrigeration status, outside temperature, transit time',
 ('FACT-013','ordered_qty'):'Customer base demand x weekday and season pattern x promotion and events + noise; demand surge scenarios',
 ('FACT-014','quantity'):'Min(order or walk-in demand, available stock)',
 ('FACT-016','actual_demand_qty'):'Market population x consumption rate x seasonality + noise',
 ('FACT-016','lost_sales_qty'):'Demand minus quantity sold when stock runs out',
 ('FACT-019','shipped_boxes'):'Shortage at receiving hub and surplus at sending hub, inside complement pair; AI decision',
 ('FACT-022','actual_output_kg'):'Sum of FACT-009 for the hub and day',
 ('FACT-023','wait_min'):'Frames arrive from 3 inter-floor lifts at a fixed cycle; a group of 5 bundles is ready when its last frame is stacked; the 5-AMR fleet takes groups in order',
 ('FACT-023','amr_cycle_min'):'Fixed AMR cycle (PLACEHOLDER) + small noise',
 ('FACT-025','closing_qty'):'Opening + receipts - true use (crates x standard x lot noise, PLACEHOLDER) - small count error',
 ('FACT-025','use_per_crate'):'Back-calculated: (opening + received - adjustment - closing) / crates sown',
 ('FACT-026','actual_concentration_ppm'):'Method standard x (1 + noise); occasional low dose (PLACEHOLDER rate) leads to RETREAT',
 ('FACT-027','result_value'):'Indicator count before treatment from a lot or zone level + noise; after = before - log reduction of the method (PLACEHOLDER); pest and spore counts rise with humidity',
 ('FACT-027','log_reduction'):'BEFORE result - AFTER result for the same sanitation job',
 ('FACT-028','result_code'):'Shift pattern of zone moves; small breach probability (PLACEHOLDER)',
 ('FACT-029','received_qty'):'Reorder when stock falls under cover days (PLACEHOLDER) of recipe use; supplier by material',
 ('FACT-030','closing_qty'):'Opening + received - issued (recipe use) - waste (PLACEHOLDER rate)',
 ('FACT-031','produced_qty'):'Planned = next-day store need from POS x recipe; produced = planned x yield noise (PLACEHOLDER)',
 ('FACT-032','actual_qty'):'Recipe quantity x output x (1 + noise); sprouts drawn from the oldest delivered LOT',
 ('FACT-033','items_sold'):'Covers per store type x day part x weekday (PLACEHOLDER) x menu mix (PLACEHOLDER)',
 ('FACT-034','used_qty'):'POS units x recipe quantity; delivered = yesterday use (stores do not order)',
 ('FACT-035','eggs_collected'):'Birds x laying rate (PLACEHOLDER, by flock age) x noise; floor-egg share PLACEHOLDER',
 ('FACT-036','eggs_to_korea'):'Eggs graded - rejected; all eggs go through the production company to Korea',
 ('FACT-037','weight_kg'):'Spent SS crates x coco per crate (from the substrate mix) as bedding; CS peat and perlite to the fertilizer plant; manure and bedding out at each house turnover',
 ('FACT-038','output_kg'):'(Manure + spent substrate) x dry-matter yield (PLACEHOLDER); bags = output / 20 kg',
 ('FACT-039','duration_min'):'Task time per unit by executor (AMR or person, PLACEHOLDER) x quantity + noise; picks follow the wave plan (DIM-415)',
 ('FACT-040','on_time_pct'):'Last pick against the wave dispatch time; late dispatch pushes arrivals past the latest arrival time',
 ('FACT-041','covers_arrived'):'Not generated yet; filled from the first real reservation',
 ('FACT-042','proposed_qty_kg'):'Planned seed use of the days covered x (1 + margin, PLACEHOLDER) - on hand - on order, rounded up to the 1 kg pack',
 ('FACT-042','received_qty_kg'):'Sum of the FACT-024 receipts that carry the order number',
 ('FACT-043','amount_local'):'Headcount of the staffing plan x average yearly cost per head of a published team total x days / 365',
 ('FACT-044','amount_local'):'Not generated: funding amounts are not public',
 ('FACT-045','amount_local'):'Not generated: budgets and payments are not public',
 ('FACT-046','depreciation_local'):'Straight line: cost / useful life x days / 365; buildings 40 years, equipment 20 years (PLACEHOLDER)',
 ('FACT-048','requested_kg'):'Demand forecast + buffer - projected stock at the needed date (the allocation rule or AI decision of FACT-018)',
 ('FACT-048','accepted_kg'):'Smaller of the request and the planned crates x expected yield',
 ('FACT-049','boxes_handed_over'):'Boxes packed; the simulator loses none',
 ('FACT-050','weight_kg'):'Boxes are filled in harvest order (assumption to confirm with the machine supplier): overlap of the harvest unit and the 5 kg box',
 ('FACT-051','scan_step'):'One scan per box at packing, logistics center in, loading and handover; written only when the run is started with --boxes',
 ('FACT-052','quantity_boxes'):'Not generated: the simulator makes no counting differences',
 ('FACT-053','accepted_boxes'):'Equal to the boxes loaded; the simulator makes no refusals',
 ('FACT-054','quantity_kg'):'Leftover produce of our stores sent to the poultry farm (FACT-034 returned_feed_qty)',
 ('FACT-055','quantity_boxes'):'Not generated: the simulator makes no refusals',
 ('FACT-056','crates_out'):'Crates of the LOT; the simulator loses none between steps',
 ('FACT-057','produced_kwh'):'Not generated: no energy plant is planned yet',
 ('FACT-058','stop_count'):'Stops of the wave filled into vehicles up to the vehicle load',
 ('FACT-047','amount_local'):'Not generated yet; the monthly close adds up the source facts named in DIM-613',
}
ws_font = Font(name='Arial', size=10)
hdr_font = Font(name='Arial', size=10, bold=True, color='FFFFFF')
hdr_fill = PatternFill('solid', fgColor='1F4E78')
band_fill = PatternFill('solid', fgColor='DDEBF7')
thin = Side(style='thin', color='BFBFBF')
border = Border(top=thin, bottom=thin, left=thin, right=thin)
wrap = Alignment(wrap_text=True, vertical='top')

wb = Workbook()

def sheet(title, headers, rows, widths, band_col=None):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for cidx in range(1, len(headers)+1):
        cl = ws.cell(row=1, column=cidx); cl.font = hdr_font; cl.fill = hdr_fill; cl.alignment = wrap; cl.border = border
    prev = None; shade = False
    for r in rows:
        ws.append(r)
        if band_col is not None:
            if r[band_col] != prev: shade = not shade; prev = r[band_col]
        for cidx in range(1, len(headers)+1):
            cl = ws.cell(row=ws.max_row, column=cidx); cl.font = ws_font; cl.alignment = wrap; cl.border = border
            if band_col is not None and shade: cl.fill = band_fill
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'C2' if band_col is not None else 'A2'
    ws.auto_filter.ref = ws.dimensions
    return ws

HEAD = ['Table ID','Table Name','Field ID','Field Name','Data Type','Unit','Dimension','Grain','Collection Frequency',
        'Description','Key Role','Value Class','AI Role','Generation Method','Causal Drivers / Generation Rule','Example']
W = [10,24,14,26,14,12,11,30,22,48,9,15,10,15,44,22]

def tail_common(tid, table):
    return [('data_class','VARCHAR(10)','','ATTR','','CONTEXT','REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load','NONE','SYNTHETIC'),
            ('simulation_run_id','VARCHAR(30)','','FK','SUP-006','ID','Simulation run that generated the row; empty for real data','NONE','SIM-20270105-01'),
            ('source_system','VARCHAR(20)','','ATTR','','CONTEXT','System the row came from','NONE','MES'),
            ('loaded_at','TIMESTAMP','','ATTR','','AUDIT','Load time into the warehouse (UTC)','NONE','')]

drows = []; index = []
for d in D:
    tid, table = d['id'], d['table']
    grain = f"One row per {d['entity']}" + (" version (history kept)" if d['scd'] else "")
    fl = [(f"{table[4:].lower()}_key",'BIGINT','','PK','','ID','Surrogate key used by every fact','KEY','')]
    for (n,t,u,role,ref,desc,ai,ex) in d['fields']:
        vc = 'SETPOINT' if 'SETPOINT' in desc else ('ID' if role in ('NK','FK') else 'CONTEXT')
        fl.append((n,t,u,role,ref,vc,desc,ai,ex))
    if d['scd']:
        fl += [('valid_from','DATE','','ATTR','','CONTEXT','Version valid from','NONE',''),
               ('valid_to','DATE','','ATTR','','CONTEXT','Version valid to (9999-12-31 if current)','NONE',''),
               ('is_current','BOOLEAN','','ATTR','','CONTEXT','Current version flag','NONE','true')]
    fl += tail_common(tid, table)
    for i,(n,t,u,role,ref,vc,desc,ai,ex) in enumerate(fl,1):
        dimcol = ref if role=='FK' else tid
        gen = 'MASTER (rule)' if role in ('PK','NK','ATTR') and vc!='SETPOINT' else ('RULE' if role=='FK' else 'RULE (recipe scenario)')
        if n in ('data_class','simulation_run_id','source_system','loaded_at','valid_from','valid_to','is_current'): gen='SYSTEM'
        if tid=='DIM-001': gen='CALENDAR'
        drv = 'Varied by recipe scenario (Simulation A)' if vc=='SETPOINT' else ''
        drows.append([tid,table,f"{tid}-F{i:02d}",n,t,u,dimcol,grain,d['freq'],desc,role,vc,ai,gen,drv,ex])
    index.append((tid,table,'Dimension',grain,d['freq']))

frows = []
for f in F:
    tid, table = f['id'], f['table']
    fl = [(f"{table[5:].lower()}_sk",'BIGINT','','PK','','ID','Surrogate key of the fact row','NONE','')] + f['fields'] + \
         [('dq_flag_code','VARCHAR(16)','','FK','SUP-003','ID','Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)','FEATURE','OK')] + tail_common(tid, table)
    for i,(n,t,u,role,ref,vc,desc,ai,ex) in enumerate(fl,1):
        dimcol = ref if role=='FK' else '-'
        gen = GEN.get(vc,'RULE')
        if role=='PK' or n in ('data_class','simulation_run_id','source_system','loaded_at'): gen='SYSTEM'
        if n=='dq_flag_code': gen='RULE (quality check)'
        drv = DRV.get((tid,n),'')
        if not drv and vc=='DERIVED': drv='Computed from other fields of the same or linked facts'
        if not drv and vc in ('PREDICTION','DECISION'): drv='Written by the AI model run; never generated as random data'
        frows.append([tid,table,f"{tid}-F{i:02d}",n,t,u,dimcol,f['grain'],f['freq'],desc,role,vc,ai,gen,drv,ex])
    index.append((tid,table,'Fact',f['grain'],f['freq']))

wb.remove(wb.active)
# README
rd = wb.create_sheet('README')
readme = [
 ('Saessak Holdings OLAP Field Dictionary','title'),
 ('Version 0.9, 2027-01-02 (one list of parties, DIM-614 and SUP-007, and an owner on every fact; product LOT, DIM-124, on stock, shipments, transfers and sales; FACT-048 to FACT-058: production request and supply between the two companies, box content and scans, delivery case, receipt and trip, returns, quality claims, count per process step, energy production; 30 columns made wide enough and decision numbers stored as text; version 0.8 added management accounting: DIM-308 labour cost groups, DIM-611 funding stages, DIM-612 assets, DIM-613 management accounts, FACT-043 labour cost, FACT-044 funding, FACT-045 fund use, FACT-046 asset balances, FACT-047 management accounts, and value added tax fields; version 0.7 added FACT-042 seed purchase orders and the order number on the seed receipt, FACT-024; version 0.6 added FACT-041 store and buffet reservations; version 0.5 added homepage orders, payment fields and one order number; version 0.4 added DIM-122, DIM-123, DIM-410 to DIM-415 and FACT-029 to FACT-040 for Korea purchasing, central kitchen and bakery, store POS, direct supply, poultry, fertilizer, the Korea logistics center and its delivery waves, plus the AI and Physical AI layer of each decision type (DIM-504); version 0.3 added DIM-016, DIM-117 to DIM-121 and FACT-023 to FACT-028 for floor-5 input, seed, substrate and hygiene; version 0.2 added DIM-116 operating rules and harvest units). Step 1 of the development plan: field-level Dimension and Fact dictionaries for the national OLAP (Online Analytical Processing) architecture, designed to drive synthetic data generation and later real pilot data.',''),
 ('Architecture document: https://claude.ai/artifact/PSeU6Yt3CMr1q4ric8xDGQ',''),
 ('Sheets','h'),
 ('Index: every table with grain, collection frequency and field count.',''),
 (f'Dimension Dictionary: {len(D)} dimensions, one row per field.',''),
 (f'Fact Dictionary: {len(F)} facts, one row per field.',''),
 ('Reference Values: fixed code lists (harvest configuration 8 / 3 / 2 / 1, size class, operating profile, module type, axis, hub grade).',''),
 ('Support Structures: LOT lineage, audit log, data quality, event log, scenario, simulation run and party tree.',''),
 ('Causal Model: how generated values depend on each other (rule-based, probabilistic, scenario).',''),
 ('Scenarios: abnormal situations the simulation must cover and the fields they change.',''),
 ('AI Training Views: how fields become features and labels for the first AI models.',''),
 ('Columns','h'),
 ('Field ID, Field Name, Data Type, Unit, Dimension, Grain, Collection Frequency: the columns set for the dictionary. Dimension = the dimension a field belongs to or references; "-" for fact measures.',''),
 ('Key Role: PK surrogate key, NK natural identifier (for example module ID, LOT ID), FK reference to a dimension or fact, ATTR attribute, MEASURE numeric fact value.',''),
 ('Value Class: what kind of value the field holds. MEASURED (sensor or scale), OBSERVED (counted or judged by a person or camera), PLANNED, SETPOINT (target, only in DIM-202), SETPOINT_REF (key to a setpoint), COMMAND, CONTROL_RESULT, TRANSACTION (business document), DERIVED (computed), PREDICTION (only in FACT-017), DECISION (only in FACT-018), ID, CONTEXT, AUDIT.',''),
 ('AI Role: KEY (join only), FEATURE (model input), LABEL (value a model learns to predict), CONTEXT (grouping or filter), NONE (not used in training).',''),
 ('Generation Method: MASTER (rule) fixed reference data, RULE (operating rule), PROBABILISTIC (rule plus random variation), DERIVED (computed), AI OUTPUT (written only by a model run), SYSTEM, CALENDAR. Scenario data changes PROBABILISTIC and RULE fields through the Scenarios sheet.',''),
 ('Design rules','h'),
 ('1. Identifiers, dimensions and facts are separate. An identifier (module ID, LOT ID) names an object; facts record what happened.',''),
 ('2. Module ID and LOT ID are never the same field. The module is permanent; a new LOT is created at every sowing.',''),
 ('3. Column, row, shaft group and tray are separate. Fixed positions live in DIM-005; crates move down the shaft, so the crate barcode is recorded in FACT-002 events.',''),
 ('4. Each measure field carries exactly one value class. Target values live only in DIM-202; predictions only in FACT-017; decisions only in FACT-018. A control event holds the command and its result in separate fields and refers to the setpoint by key.',''),
 ('5. Every fact row carries data_class (REAL or SYNTHETIC) and simulation_run_id, so synthetic and pilot data can sit in the same warehouse and never be mixed in analysis or training by mistake.',''),
 ('6. Money is stored in local currency with currency code and exchange rate, and reported in USD.',''),
 ('7. Times are stored in UTC and shown in KST (Korea Standard Time). date_key links every fact to DIM-001.',''),
 ('8. Employees are pseudonymised; no names are stored.',''),
 ('9. Every fact row names its owner (owner_party_key, never empty). Goods sold on consignment belong to the farming corporation that made them until they are sold; whoever holds them is in holder_party_key, and the other side of a movement or trade in counter_party_key.',''),
 ('10. All hub codes, IDs and examples are proposals for review. Example values are illustrative and contain no measured data.',''),
 ('Note on synthetic data','h'),
 ('Synthetic data can test the architecture and the AI pipeline. It cannot prove the biological response of the crops; the coefficients in the Causal Model sheet are placeholders to calibrate with pilot measurements.',''),
]
for txt, kind in readme:
    rd.append([txt]); cl = rd.cell(row=rd.max_row, column=1); cl.alignment = Alignment(wrap_text=True, vertical='top')
    cl.font = Font(name='Arial', size=14 if kind=='title' else 10, bold=kind in ('title','h'), color='1F4E78' if kind in ('title','h') else '000000')
rd.column_dimensions['A'].width = 130

# Index with formulas
ix = sheet('Index', ['Table ID','Table Name','Type','Grain','Collection Frequency','Field Count'], [list(r)+[None] for r in index], [10,32,11,60,40,11])
for r in range(2, ix.max_row+1):
    sh = "'Dimension Dictionary'" if ix.cell(row=r,column=3).value=='Dimension' else "'Fact Dictionary'"
    ix.cell(row=r,column=6).value = f"=COUNTIF({sh}!$A:$A,A{r})"
n = ix.max_row
ix.append(['Total','','','','',f"=SUM(F2:F{n})"])
for cidx in range(1,7):
    cl = ix.cell(row=ix.max_row,column=cidx); cl.font = Font(name='Arial', size=10, bold=True); cl.border = border

sheet('Dimension Dictionary', HEAD, drows, W, band_col=0)
sheet('Fact Dictionary', HEAD, frows, W, band_col=0)

SUP = [
 ('SUP-001','LOT_Lineage','One link between a parent and a child LOT',[
   ('lineage_id','BIGINT','','PK','Link identifier'),('parent_lot_id','VARCHAR(25)','','NK','Parent LOT (production, product or shipment LOT)'),
   ('parent_lot_type','VARCHAR(12)','','ATTR','PRODUCTION, PRODUCT, SHIPMENT'),('child_lot_id','VARCHAR(25)','','NK','Child LOT'),
   ('child_lot_type','VARCHAR(12)','','ATTR','PRODUCTION, PRODUCT, SHIPMENT'),('quantity_kg','DECIMAL(12,3)','kg','MEASURE','Weight passed from parent to child'),
   ('link_event_ref','VARCHAR(30)','','FK','Processing run, shipment or transfer that created the link'),('link_ts','TIMESTAMP','','ATTR','Time of the link')]),
 ('SUP-002','Audit_Log','One change to one field',[
   ('audit_id','BIGINT','','PK','Audit identifier'),('table_name','VARCHAR(40)','','ATTR','Table changed'),('record_key','BIGINT','','ATTR','Row changed'),
   ('field_name','VARCHAR(40)','','ATTR','Field changed'),('old_value','VARCHAR(400)','','ATTR','Value before'),('new_value','VARCHAR(400)','','ATTR','Value after'),
   ('changed_by','VARCHAR(12)','','ATTR','Pseudonymised user or system'),('changed_ts','TIMESTAMP','','ATTR','Time of change'),('reason','VARCHAR(200)','','ATTR','Reason')]),
 ('SUP-003','Data_Quality_Flag','One quality flag code',[
   ('dq_flag_code','VARCHAR(16)','','NK','OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED, LATE'),('description','VARCHAR(200)','','ATTR','Meaning'),
   ('exclude_from_training','BOOLEAN','','ATTR','Rows with this flag are left out of training sets')]),
 ('SUP-004','Event_Log','One operational event of any kind',[
   ('event_log_id','BIGINT','','PK','Event identifier'),('entity_type','VARCHAR(20)','','ATTR','LOT, module, equipment, order, transfer'),
   ('entity_id','VARCHAR(30)','','ATTR','ID of the object'),('event_name','VARCHAR(40)','','ATTR','State change or action'),
   ('event_ts','TIMESTAMP','','ATTR','Time'),('actor','VARCHAR(20)','','ATTR','Person, system or AI model'),('payload','JSON','','ATTR','Detail')]),
 ('SUP-005','Scenario','One simulation scenario definition',[
   ('scenario_id','VARCHAR(12)','','NK','Scenario identifier (see Scenarios sheet)'),('scenario_name','VARCHAR(60)','','ATTR','Name'),
   ('scenario_type','VARCHAR(12)','','ATTR','BASELINE, RECIPE, NETWORK, SHOCK'),('affected_hubs','VARCHAR(80)','','ATTR','Hubs affected'),
   ('start_offset_days','INTEGER','day','ATTR','Start day within the simulation'),('duration_days','INTEGER','day','ATTR','Length'),
   ('parameters','JSON','','ATTR','Shock size and shape (to be set per run)')]),
 ('SUP-006','Simulation_Run','One synthetic data generation run',[
   ('simulation_run_id','VARCHAR(30)','','NK','Run identifier written on every synthetic row'),('scenario_id','VARCHAR(12)','','FK','Scenario applied'),
   ('random_seed','BIGINT','','ATTR','Seed, so the run can be repeated exactly'),('sim_start_date','DATE','','ATTR','First simulated day'),
   ('sim_end_date','DATE','','ATTR','Last simulated day'),('generator_version','VARCHAR(60)','','ATTR','Generator code version'),
   ('calibration_set','VARCHAR(80)','','ATTR','Coefficient set used (placeholder until pilot data exists)'),('created_ts','TIMESTAMP','','ATTR','Run time')]),
 ('SUP-007','Party_Tree','One pair of parties where the second is the first itself or stands below it',[
   ('ancestor_key','BIGINT','','PK','Party above (DIM-614)'),('descendant_key','BIGINT','','PK','The same party, or one below it (DIM-614)'),
   ('same_company','BOOLEAN','','ATTR','True while the path stays inside one company. Saessak Holdings Korea is a holding and an operating company: its daily work reads only pairs marked true, its holding role reads all')]),
]
srows = []
for sid, name, grain, fields in SUP:
    for i,(n,t,u,role,desc) in enumerate(fields,1):
        srows.append([sid,name,f"{sid}-F{i:02d}",n,t,u,role,grain,desc])
sheet('Support Structures', ['Table ID','Table Name','Field ID','Field Name','Data Type','Unit','Key Role','Grain','Description'], srows, [10,20,14,24,14,8,9,36,60], band_col=0)

CAUS = [
 ('C-01','Recipe and setpoints','DIM-102, DIM-202','RULE','Each simulated LOT is assigned a recipe version; setpoints by growth stage come from that version.','Simulation A varies temperature, PPFD, humidity and CO2 setpoints by stage for the same variety.'),
 ('C-02','Environment readings','FACT-004 actual_value','PROBABILISTIC','Reading = stage setpoint + control lag + outside weather influence + equipment effect + sensor noise.','Noise size and lag per parameter: to calibrate with pilot sensors.'),
 ('C-03','Germination','FACT-003 germination_rate_pct','PROBABILISTIC','Starts from seed lot tested rate; reduced by dark-stage temperature or humidity outside the setpoint band.','Effect size: to calibrate.'),
 ('C-04','Growth','FACT-003 canopy_height_mm, sample_fresh_weight_g','PROBABILISTIC','Variety growth curve over days after sowing, shifted by cumulative deviation from setpoints (degree-hours, light integral).','Curve shape per variety: to calibrate.'),
 ('C-05','Yield','FACT-009 net_weight_kg','PROBABILISTIC','Crates x variety standard yield x germination effect x growth effect x recipe effect, plus crate-to-crate variation.','Main label for yield models.'),
 ('C-06','Quality grade','FACT-008 grade_key, defect_rate_pct','RULE + PROBABILISTIC','Defect probability rises with humidity and temperature excursions and storage days; grade follows the standard version rules on weight, height and defects.','Links Simulation A results to marketable rate.'),
 ('C-07','Resources','FACT-006 quantity','RULE + PROBABILISTIC','Electricity from lighting hours and HVAC load (outside temperature); water from irrigation pattern; seed from seed rate x crates.','Feeds cost per kg by hub.'),
 ('C-08','Equipment','FACT-007','PROBABILISTIC','Failure chance per day rising with time since maintenance; failures cut control results and shift environment readings.','Used by the production disruption scenario.'),
 ('C-09','Demand','FACT-016, FACT-013','PROBABILISTIC','Market population x consumption rate x weekday and season pattern, plus noise; customers draw orders from market demand.','Consumption rate: from sales plan assumptions until real sales exist.'),
 ('C-10','Sales','FACT-014 quantity','RULE','Sold = minimum of demand and available stock at the store or customer; unmet demand becomes lost sales.','Creates the production and sales link (Simulation C).'),
 ('C-11','Inter-hub transfer','FACT-019','RULE / AI OUTPUT','When projected stock at a hub falls below demand cover, the complement hub with surplus ships boxes; later the AI decision replaces the rule.','Simulation B: Gongju shortage, Namwon surplus.'),
 ('C-12','Production allocation','FACT-001, FACT-018','RULE / AI OUTPUT','Planned output by variety = forecast demand + safety stock - stock; rows and shaft groups allocated in module capacity limits.','Simulation C: demand-led back-calculation.'),
 ('C-13','Money','FACT-014, FACT-015, FACT-020','RULE','Price list x quantity; costs from the yearly plan lines, materials per crate and kg, labour by cost group (FACT-043) and logistics. Consignment: the producer owns boxes until a customer buys them; each day customer sales of its goods (FACT-014, FACT-033) are credited to it and the commission charged in FACT-020; boxes for own stores and kitchens are bought at the own-use price in DIM-409. All converted to USD.','Hub and entity profitability.'),
 ('C-14','Cross-domain cascade','FACT-026, DIM-118, DIM-103, DIM-008, FACT-023, FACT-002, DIM-016, DIM-202, FACT-005, FACT-009, FACT-013, FACT-012, FACT-014','RULE (through DIM-116 operating rules and DIM-102 recipes)','A moved seed disinfection job (FACT-026) moves its treatment batch and seed lot status (DIM-118, DIM-103) -> sowing and planned harvest date of the LOTs that use it (DIM-008) -> floor-5 AMR dispatch (FACT-023) -> shaft input (FACT-002 placement, DIM-016) -> setpoints by floor and stage (DIM-202, FACT-005) -> harvest (FACT-009) -> orders, logistics and sales plans (FACT-013, FACT-012, FACT-014).','How one operating change spreads through the whole chain in the integrated control architecture. Not yet run as one chained recalculation in the simulator.'),
 ('C-15','Demand from the store till','FACT-033, DIM-410, DIM-411, DIM-412, FACT-034, FACT-031, FACT-032, FACT-030, FACT-029, FACT-039, FACT-040, FACT-012, FACT-013','RULE + PROBABILISTIC','Store POS sales (FACT-033) x recipe components (DIM-411, DIM-412) -> store use and next-day delivery (FACT-034) -> kitchen and bakery batches (FACT-031, FACT-032) -> ingredient stock and reorders (FACT-030, FACT-029) -> logistics center picks and waves (FACT-039, FACT-040) -> shipments (FACT-012) -> sprout demand by variety back to production (FACT-013).','Stores do not order; the logistics center replenishes from POS use. Covers, menu mix and recipe quantities are PLACEHOLDER.'),
 ('C-16','Resource loop','FACT-009, FACT-037, FACT-035, FACT-036, FACT-038, FACT-011, FACT-014, FACT-020','RULE','Harvested SS crates release spent coco (FACT-037 bedding) -> poultry houses (FACT-035) -> eggs (FACT-036, FACT-020 settlement) and manure with bedding at house turnover (FACT-037) + spent CS peat and perlite -> fertilizer batches (FACT-038) -> fertilizer stock and sales to farms (FACT-011, FACT-014). Leftover sprouts from stores and the logistics center go back as feed.','Laying rate, mortality, feed, fertilizer yield and prices other than the 3,300 KRW bag are PLACEHOLDER.'),
 ('C-17','Reservations','FACT-041, FACT-033, DIM-410, DIM-411, DIM-412, FACT-034','NOT GENERATED','Covers booked x expected show share x recipe -> store need for that day; a prepaid buffet visit is written to FACT-033 once, on the visit day (order channel RESERVATION).','Design only: the simulator leaves FACT-041 empty until real reservations exist. Show share is PLACEHOLDER.'),
 ('C-18','Seed supply','FACT-001, FACT-042, FACT-024, FACT-025, FACT-026, DIM-103, DIM-008','RULE','Sowing plan x seed rate -> seed use ahead -> seed purchase order when stock and open orders fall to the reorder point (FACT-042, approved by the buyer) -> receipt and inspection with the order number (FACT-024) -> stock by seed lot (FACT-025) -> disinfection batch (FACT-026) -> sowing LOT (DIM-008), which draws the stock down.','Purchasing answers for supply, the seeding team for use, inventory for quantity and lot. Lead time, safety days and margin are PLACEHOLDER; prices stay empty until quotes exist.'),
 ('C-19','Management accounting','FACT-043, FACT-015, FACT-046, FACT-044, FACT-045, FACT-047, DIM-308, DIM-611, DIM-612, DIM-613','RULE','Headcount by labour cost group -> labour cost (FACT-043) -> cost entries by account (FACT-015); asset cost and useful life -> depreciation and book value (FACT-046); funds received by stage (FACT-044) minus funds used (FACT-045) = funds left; all of them -> monthly close by entity, division and account (FACT-047).','FACT-044, FACT-045 and FACT-047 stay empty in the simulation. Cost layers and divisions in DIM-308 are a proposal.'),
 ('C-20','Exchange between the two companies','FACT-048, FACT-001, FACT-049, FACT-011, FACT-014, FACT-020, FACT-055','RULE','Demand forecast and stock of Saessak Holdings Korea -> production request by variety and day (FACT-048) -> plan of the farming corporation (FACT-001) -> product LOT handed over (FACT-049, DIM-124) -> stock held by Korea and owned by the farming corporation (FACT-011) -> sale by product LOT (FACT-014) -> settlement (FACT-020); refused and returned boxes go back as quality claims (FACT-055).','Three things only pass between the companies: request, supply with quality, settlement.'),
 ('C-21','Box from shaft to signature','FACT-009, FACT-050, FACT-051, FACT-012, FACT-058, FACT-053, FACT-054, FACT-052','RULE','Harvest unit -> box (FACT-050) -> scans at packing, logistics center, loading and handover (FACT-051) -> shipment on a trip (FACT-012, FACT-058) -> signature (FACT-053); what comes back is a return (FACT-054), and two counts that differ open a case (FACT-052).','Packing in harvest order is an assumption. Refusals and differences are not simulated.'),
]
sheet('Causal Model', ['Rule ID','Topic','Fields generated','Data type of generation','Rule (cause to effect)','Notes'], [list(r) for r in CAUS], [8,22,34,20,70,44])

SCN = [
 ('SCN-000','Baseline','BASELINE','All 9 hubs','Normal operation with random variation only','All PROBABILISTIC fields at baseline settings'),
 ('SCN-A1','Recipe comparison','RECIPE','Selected modules','Same variety, different setpoints by stage (temperature, PPFD, humidity, CO2)','DIM-202 target values; FACT-004, FACT-003, FACT-009, FACT-008'),
 ('SCN-B1','Gongju shortage','NETWORK','GJ-01, NW-01','Gongju output below demand; Namwon in surplus','FACT-009 at GJ-01, FACT-019 transfers, FACT-016 lost sales'),
 ('SCN-B2','Regional demand shift','NETWORK','Any service area','Demand rises in one area and falls in another','FACT-016, FACT-013, FACT-019'),
 ('SCN-S1','Heatwave','SHOCK','Chosen hubs','High outside temperature for several days','FACT-004 temperature, FACT-006 HVAC energy, FACT-008 defects, FACT-012 cargo temperature'),
 ('SCN-S2','Production disruption','SHOCK','One module','Equipment failure (HVAC or lift) stops part of a module','FACT-007, FACT-005 failed commands, FACT-002 delays, FACT-022 active rows'),
 ('SCN-S3','Quality drop','SHOCK','One hub','Seed lot or disease problem lowers germination and grade','DIM-103 tested rate, FACT-003, FACT-008'),
 ('SCN-S4','Sales surge','SHOCK','One market','Sudden demand increase (event or season)','FACT-016, FACT-013, FACT-014, FACT-019'),
]
sheet('Scenarios', ['Scenario ID','Name','Type','Hubs','What happens','Fields changed'], [list(r) for r in SCN], [11,22,11,18,50,62])

AIV = [
 ('AI-01','LOT yield prediction','One row per LOT','DIM-008 recipe, seed lot; DIM-007 variety; FACT-004 aggregated by growth stage; FACT-003 early observations; FACT-002 seed input','FACT-009 net_weight_kg, yield_per_crate_kg','Only data with time before the prediction cut-off (DIM-506 input_cutoff_ts)'),
 ('AI-02','Quality grade prediction','One row per LOT','Same as AI-01 plus storage days','FACT-008 grade_key, defect_rate_pct, is_marketable','Recipe comparison (Simulation A)'),
 ('AI-06','Operating profile and shaft set-up','One row per variety, profile and shaft set-up','DIM-110 profile, DIM-111 harvest configuration, DIM-112 size class, DIM-113 shaft set-up, DIM-114 cycle, FACT-009 yields, FACT-022 capacity','Output per shaft-day and revenue per shaft-day (FACT-009, FACT-014)','Reuses shaft rules when a new crop is introduced'),
 ('AI-03','Demand forecast','One row per market, product and week','FACT-016 history, DIM-001 calendar, DIM-408 population, FACT-014 prices','FACT-016 actual_demand_qty','Feeds production allocation'),
 ('AI-04','Production allocation','One row per hub, variety and day','AI-03 forecast (FACT-017), FACT-011 stock, FACT-022 capacity, FACT-009 yields','Optimized output: FACT-018 decision_value; judged by FACT-016 lost_sales_qty and waste','Simulation C'),
 ('AI-05','Inter-hub transfer decision','One row per complement pair and day','FACT-017 forecasts, FACT-011 stock by hub, FACT-022 capacity, FACT-012 transit time','FACT-018 decision; judged by lost sales and FACT-019 transfer cost','Simulation B'),
]
sheet('AI Training Views', ['View ID','Model','Row grain','Features (inputs)','Label or outcome','Notes'], [list(r) for r in AIV], [8,26,30,70,48,40])

REF = [
 ('DIM-111','harvest_configuration_code','8','Microgreens / SS: small crops, high-density harvest, 8 tiers per harvest'),
 ('DIM-111','harvest_configuration_code','3','Small Salad: small salad greens, 3 tiers per harvest'),
 ('DIM-111','harvest_configuration_code','2','Leafy Greens / CS: standard salad leafy greens, 2 tiers per harvest'),
 ('DIM-111','harvest_configuration_code','1','Large Crop: very large plants, space per plant, 1 tier per harvest'),
 ('DIM-112','size_class_code','MICRO','Micro'),('DIM-112','size_class_code','SMALL','Small'),
 ('DIM-112','size_class_code','STANDARD','Standard'),('DIM-112','size_class_code','LARGE','Large'),
 ('DIM-110','operating_profile_code','MICRO','Microgreens profile: harvest configuration 8, size class Micro'),
 ('DIM-110','operating_profile_code','SMALL_SALAD','Small salad profile: harvest configuration 3, size class Small'),
 ('DIM-110','operating_profile_code','LEAFY','Leafy greens profile: harvest configuration 2, size class Standard'),
 ('DIM-110','operating_profile_code','LARGE','Large crop profile: harvest configuration 1, size class Large'),
 ('DIM-004','module_type','SS','Microgreens module (module type; not the same thing as harvest configuration)'),
 ('DIM-004','module_type','CS','Leafy greens module'),
 ('DIM-601','axis_id','AX-W','West axis: Paju, Hwaseong, Gongju, Namwon'),
 ('DIM-601','axis_id','AX-E','East axis: Pocheon, North Yeoju, Sangju, Gyeongju, Miryang'),
 ('DIM-604','hub_grade_code','A','Service area about 2 million people, 1 module set'),
 ('DIM-604','hub_grade_code','B','About 4 million, 2 module sets'),
 ('DIM-604','hub_grade_code','C','About 6 million, 3 module sets'),
 ('DIM-604','hub_grade_code','D','About 8 million, 4 module sets'),
]
sheet('Reference Values', ['Table ID','Field Name','Value','Meaning'], [list(r) for r in REF], [10,28,14,90])

out = 'design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx'
wb.save(out); print(out, len(drows), len(frows))
