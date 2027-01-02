# Builds Saessak_Synthetic_Generation_Rules_20261220.xlsx
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
OUT='design/dictionary/Saessak_Synthetic_Generation_Rules_20261220.xlsx'
F=Font(name='Arial',size=10); H=Font(name='Arial',size=10,bold=True,color='FFFFFF'); FILL=PatternFill('solid',fgColor='1F4E78')
thin=Side(style='thin',color='BFBFBF'); B=Border(top=thin,bottom=thin,left=thin,right=thin)
wb=Workbook(); wb.remove(wb.active)
def sheet(name,head,rows,widths):
    ws=wb.create_sheet(name); ws.append(head)
    for c in ws[1]: c.font=H; c.fill=FILL; c.alignment=Alignment(wrap_text=True,vertical='top'); c.border=B
    for r in rows:
        ws.append(list(r))
        for c in ws[ws.max_row]: c.font=F; c.alignment=Alignment(wrap_text=True,vertical='top'); c.border=B
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='B2'; ws.auto_filter.ref=ws.dimensions; return ws

_dd=pd.read_excel('design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx','Dimension Dictionary')
_fd=pd.read_excel('design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx','Fact Dictionary')
ND=_dd['Table ID'].nunique(); NF=_fd['Table ID'].nunique()
rd=wb.create_sheet('README')
for t,b in [('Saessak Synthetic Data Generation Rules v0.1 (2026-12-20, updated 2027-01-02)',True),
 (f'Scope: {ND} dimensions and {NF} facts, the same as the field dictionary. FACT-023 to FACT-028 and the control segment (DIM-016) were added on 2026-12-21, then FACT-029 to FACT-040 (Korea purchasing, central kitchen and bakery, store POS, direct supply, poultry, fertilizer, logistics center tasks and delivery waves) the same day. FACT-041 (store and buffet reservations) was added on 2026-12-30 and is not generated. FACT-042 (seed purchase orders) was added on 2026-12-31. FACT-048 to FACT-058, DIM-124 and DIM-614 (requests and supply between the two companies, product LOT, boxes, signatures, returns, trips, step counts, energy, parties) were added on 2027-01-02. FACT-043 to FACT-047 (labour cost, funding, fund use, asset balances, management accounts) were added on 2027-01-01; FACT-044, FACT-045 and FACT-047 are not generated.',False),
 ('Purpose: define how every synthetic row is produced before the generator for step 3 is built, so the simulation tests the Saessak operating architecture rather than random numbers.',False),
 ('Inputs: field dictionary v0.9 (Saessak_OLAP_Field_Dictionary_20261220.xlsx) and synthetic master data run MD-SYN-20261220-01 (Saessak_Synthetic_Master_Data_20261220.xlsx). Rules refer to tables and fields by their dictionary IDs.',False),
 ('Physical chain: Hub > Facility > Module > Shaft > Harvest Unit. A harvest unit is the 8, 3, 2 or 1 crates of one shaft that descend and are harvested together at one harvest step. It is an event grain (FACT-002, FACT-009), not a fixed position.',False),
 ('Loop the simulation follows: physical structure > operating data > OLAP analysis > AI learning and inference > physical control > new operating data.',False),
 ('Sheets: Pipeline (order of generation), Operating Rules (8-3-2-1 against crop needs and shaft capacity), Capacity (what each module can deliver), Allocation Rules, Parameters (every number the generator uses, with its basis), Fact Rules (what creates each fact row and how each measure is computed), Scenarios (parameter changes), Validation (checks for step 4), Volumes (row counts to expect).',False),
 ('Three kinds of generation: RULE (operating rules, deterministic), PROBABILISTIC (rule plus random variation from a stated distribution), SCENARIO (parameter changes over a time window). AI outputs (FACT-017, FACT-018) are never generated randomly; they come only from model runs in step 6.',False),
 ('Every run uses a fixed random seed recorded in Simulation_Run (SUP-006), so any result can be reproduced exactly.',False),
 ('Numbers marked PLACEHOLDER have no project basis yet. They make the simulation run; they do not describe real crops and must be replaced with pilot measurements. Synthetic data validates the architecture and algorithms, not the biological response of the crops.',False),
 ('Module classes: SS = 8-tier harvest only; the CS family is split by harvest operation into CS-03 (3-tier), CS-02 (2-tier) and CS-01 (1-tier). Module type stays SS or CS (family); module class carries the harvest operation. Module IDs read hub-facility-family-tiers-serial, for example GJ-01-F01-SS-08-01 and GJ-01-F01-CS-02-01.',False),
 ('Dimension numbering: the 8-3-2-1 dimensions are DIM-110 to DIM-116 in the dictionary (Harvest Configuration DIM-111, Crop Size Class DIM-112).',False)]:
    rd.append([t]); c=rd.cell(row=rd.max_row,column=1); c.font=Font(name='Arial',size=14 if b else 10,bold=b,color='1F4E78' if b else '000000'); c.alignment=Alignment(wrap_text=True,vertical='top')
rd.column_dimensions['A'].width=140

sheet('Pipeline',['Step','What is generated','Tables','Depends on','Method','Rule summary','Status'],[
 (1,'9 hubs on 2 axes, service areas, delivery lines, markets','DIM-002, DIM-601 to DIM-605, DIM-408','-','MASTER','From project hub network; grades and service areas from the Integrated Operating Plan (2026-11-17)','Done (MD-SYN-20261220-01)'),
 (2,'Facilities per hub','DIM-003','Step 1','MASTER','One production facility per hub','Done'),
 (3,'SS and CS modules per facility','DIM-004','Step 2, hub grade','MASTER','Module sets = hub grade units (A 1, B 2, C 3, D 4); each set = one SS 20 x 20 and one CS 16 x 10 of class CS-03, CS-02 or CS-01','Done'),
 (4,'Shafts (positions) per module','DIM-005','Step 3','MASTER','Column x row grid; shaft group = 2 rows','Done (7,840)'),
 (5,'8-3-2-1 operating rules on shafts','DIM-110 to DIM-116','Steps 3, 4','RULE','Each module class has exactly one operating rule; every shaft in the module runs it','Done (4 rules)'),
 (6,'Crops, varieties, growth cycles, recipes, setpoints','DIM-006, DIM-007, DIM-114, DIM-102, DIM-202','Step 5','MASTER','Cycle days and setpoints per profile and stage','Done'),
 (7,'Production plan and allocation','FACT-001','Steps 5, 6, demand','RULE','Demand-led back-calculation, columns to varieties, rows to volume (Allocation Rules)','Step 3'),
 (8,'LOTs, seed lots, substrate batches','DIM-008, DIM-103, DIM-104','Step 7','RULE','One LOT per module, variety and sowing day; seed lots received ahead of need','Step 3'),
 (9,'Daily production events in time order','FACT-002, FACT-003, FACT-009','Step 8','RULE + PROBABILISTIC','Day loop: sow on top, descend one harvest unit, observe, harvest the bottom unit','Step 3'),
 (10,'Environment and control','FACT-004, FACT-005','Steps 6, 9','PROBABILISTIC','Hourly per shaft group and parameter from setpoint, lag, weather, equipment state','Step 3'),
 (11,'Resources, equipment, quality','FACT-006, FACT-007, FACT-008','Steps 9, 10','RULE + PROBABILISTIC','Energy from lighting and HVAC load; failures from maintenance age; grades from causal model','Step 3'),
 (12,'Processing, inventory, logistics, inter-hub transfers','FACT-010, FACT-011, FACT-012, FACT-019, FACT-021','Step 9, orders','RULE','Pack into 5 kg boxes, ship to logistics center, deliver by line, cover shortages from complement hub','Step 4'),
 (13,'Demand, orders, sales, intercompany, cost','FACT-013 to FACT-016, FACT-020','Step 12','RULE + PROBABILISTIC','Demand by population and calendar; sales limited by stock','Step 4'),
 (14,'Capacity snapshot','FACT-022','Steps 4, 9','DERIVED','Daily per hub, module and profile','Step 4'),
 (14.1,'Floor-5 input by lift, bundle stacking and AMR','FACT-023','Step 9','RULE + PROBABILISTIC','Frames go up in column and row order; bundles of the module tiers per harvest; 5 AMRs place rows 1-5 (6-10, ...) of one column together','Done (simulator)'),
 (14.2,'Seed orders, seed and substrate receipts and stock','FACT-042, FACT-024, FACT-025, DIM-103, DIM-104','Step 9','RULE + PROBABILISTIC','Seed ordered ahead from the sowing plan and received against the order; substrate received when stock runs short; use per crate back-calculated from opening + receipts - adjustment - closing','Done (simulator)'),
 (14.3,'Sanitation jobs and hygiene tests','FACT-026, FACT-027, DIM-118','Steps 9, 14.2','RULE + PROBABILISTIC','Seed and substrate batches, water, surfaces, crates, frames, pipes, air filters, waste; before/after samples give the log reduction','Done (simulator)'),
 (14.4,'People moving between hygiene zones','FACT-028','Step 9','PROBABILISTIC','Three moves per person per day; clean zones need hand wash and gowning','Done (simulator)'),
 (14.5,'Store POS sales and store stock','FACT-033, FACT-034','Step 13 (own store deliveries)','RULE + PROBABILISTIC','Receipts by store type, weekday and area ramp-up; units by menu mix; store use = POS units x recipe; leftover sprouts go back as feed','Done (simulator)'),
 (14.6,'Central kitchen and bakery batches','FACT-031, FACT-032','Step 14.5','RULE + PROBABILISTIC','Batch = store need of each kitchen product; components from the recipe; sprout LOT from the kitchen sprout delivery, eggs from a laying flock','Done (simulator)'),
 (14.7,'Ingredient stock and purchasing','FACT-030, FACT-029','Steps 14.5, 14.6','RULE','Stock by warehouse; reorder under 3 days of cover up to 7 days; receipt the next day with inspection','Done (simulator)'),
 (14.8,'Poultry, eggs, residues and fertilizer','FACT-035 to FACT-038, FACT-020 (EGG), FACT-026 (HOUSE), DIM-123','Steps 9, 13, 14.5','RULE + PROBABILISTIC','9 flocks and one empty house per 10-house ring; one turnover per ring every 7 weeks (manure out, new bedding); spent coco to bedding then fertilizer; fertilizer sold to farms weekly','Done (simulator)'),
 (14.9,'Logistics center tasks and delivery waves','FACT-039, FACT-040, FACT-012 (wave)','Steps 12, 14.5 to 14.8','RULE + PROBABILISTIC','Receive and put away; batch picks (sprouts by AMR, kitchen products, eggs, bread and ingredients by people); staging per stop; loading per vehicle; fresh, bread and ingredients in separate waves','Done (simulator)'),
 (14.95,'Labour cost by group and asset balances','FACT-043, FACT-046, FACT-015 labour entries','Steps 2, 13','RULE','Staffing plan headcount x average cost; straight-line depreciation','Done (simulator)'),
 (15,'Load into OLAP and validate','All facts','Steps 7 to 14','RULE','Validation sheet checks','Step 4'),
 (16,'9-hub simulation and scenarios','All','Step 15','SCENARIO','Scenarios sheet','Step 5'),
 (17,'AI predictions and decisions written back','FACT-017, FACT-018 then FACT-001, FACT-005, FACT-019','Step 16','AI OUTPUT','Model runs only; decisions change the next simulated day','Step 6'),
],[6,40,34,20,18,70,26])

sheet('Operating Rules',['Rule ID','Module class','Module family','Profile','Harvest configuration (tiers per harvest)','Shaft configuration','Tiers per shaft','Cycle days','Dark tiers','Crates per harvest unit','Harvest steps per day','Shaft capacity (crates/day)','Min tier pitch (mm)','Max plant height (mm)','Crop condition to apply','Basis'],[
 ('OR-SS-H8','SS','SS','Microgreens (MICRO)',8,'SHC-72T-H8',72,9,24,8,1,8,250,100,'Crop size class Micro; final height under 100 mm; dense sowing in crate type A','Project shaft design: 72 tiers, 9 days, 8 per day, 25 cm per tier; SS = 8-tier harvest only'),
 ('OR-CS03-H3','CS-03','CS','Small salad (SMALL_SALAD)',3,'SHC-63T-H3',63,21,9,3,1,3,'PLACEHOLDER','PLACEHOLDER','Crop size class Small; baby leaf cut; deeper crate type B','Classification SS / CS-03 / CS-02 / CS-01 (2026-12-20); 21-day cycle from the project plan, under study'),
 ('OR-CS02-H2','CS-02','CS','Leafy greens (LEAFY)',2,'SHC-62T-H2',62,31,6,2,1,2,'PLACEHOLDER','PLACEHOLDER','Crop size class Standard; cut leaves or head','Same; 31-day cycle and 62 tiers from the project plan, under study'),
 ('OR-CS01-H1','CS-01','CS','Large crop (LARGE)',1,'SHC-61T-H1',61,61,3,1,1,1,'PLACEHOLDER','PLACEHOLDER','Crop size class Large; one plant needs a full tier; whole-head harvest','Same; 61-day cycle from the project plan, under study'),
],[12,9,8,24,14,15,9,9,9,11,10,12,11,11,44,48])

sheet('Capacity',['Module class (one module)','Grid','Shafts','Crates per shaft per day','Crates per module per day','Crates per module per year','Yield per crate (kg)','Output per module per day (kg)','Basis'],[
 ('SS','20 x 20',400,8,3200,1168000,1.3,4160,'Project SS unit cost basis: 400 shafts x 8 crates x 365 = 1,168,000 crates; 1.3 kg per crate to verify in pilot'),
 ('CS-03','16 x 10',160,3,480,175200,'PLACEHOLDER 0.6','288 at placeholder yield','Rule: shafts x crates per harvest unit x steps per day'),
 ('CS-02','16 x 10',160,2,320,116800,'PLACEHOLDER 0.8','256 at placeholder yield','Same rule'),
 ('CS-01','16 x 10',160,1,160,58400,'PLACEHOLDER 1.0','160 at placeholder yield','Same rule; CS grid 16 x 10 from hub layout notes (2026-11-10), may change per class'),
],[16,10,8,16,16,16,18,22,70])

sheet('Allocation Rules',['Rule ID','Rule','Detail','Basis'],[
 ('AL-01','Column = variety mix','Each column of a module runs one variety at a time; changing a column variety happens only as its shafts empty','Project rule: column for variety composition'),
 ('AL-02','Row = output allocation','Rows are switched on or off to set volume; an inactive row is not sown and drains as its harvest units are taken out','Project rule: row for output allocation'),
 ('AL-03','Shaft group = environment control','Setpoints apply per shaft group (2 rows); a group runs one recipe version per growth stage band','Project rule: shaft group for growth environment control; 2-row grouping is PLACEHOLDER'),
 ('AL-04','One rule per module class','SS runs only 8-tier harvest; CS-03, CS-02 and CS-01 each run their own rule. Crops are planned only into modules of their class','Classification SS / CS-03 / CS-02 / CS-01 (2026-12-20)'),
 ('AL-05','Demand-led back-calculation','Planned crates per variety per day = (forecast demand kg + safety stock kg - stock kg) / expected yield per crate; then rows = ceiling(crates / (columns for the variety x crates per harvest unit))','Simulation C'),
 ('AL-06','Capacity limit','Planned crates per module per day may not exceed active shafts x shaft capacity; surplus demand goes to the complement hub plan','Operating Rules sheet'),
 ('AL-07','Complement hub first','A shortage is covered first by the complement hub on the same axis, then by other hubs on the axis, never by stopping a service area','Project hub network notes'),
 ('AL-08','Sowing lead time','Sowing for a demand day happens cycle_days earlier; plans are frozen for the cycle once sown','Rule from growth cycle'),
],[8,28,90,50])

P=[ # id, parameter, value, unit, distribution, applies to, basis, status
 ('P-01','SS shafts per module',400,'shaft','fixed','DIM-004','Project SS unit cost (2026-12-17)','Project'),
 ('P-02','SS tiers per shaft',72,'tier','fixed','DIM-113','Project shaft design','Project'),
 ('P-03','Microgreens cycle',9,'day','fixed','DIM-114','Project shaft design','Project'),
 ('P-04','Microgreens dark period',3,'day','fixed','DIM-114','Project shaft design','Project'),
 ('P-05','Microgreens yield per crate, mean',1.3,'kg','normal','FACT-009 net_weight_kg','Project working assumption, to verify in pilot','Project'),
 ('P-06','Yield variation between crates (coefficient of variation)',0.08,'ratio','normal','FACT-009','PLACEHOLDER','Placeholder'),
 ('P-07','Small salad, leafy, large yield per crate',"0.6 / 0.8 / 1.0",'kg','normal','FACT-009','PLACEHOLDER','Placeholder'),
 ('P-08','Seed lot tested germination rate','uniform 90-97','%','uniform','DIM-103','PLACEHOLDER','Placeholder'),
 ('P-09','Germination loss per degC outside dark-stage band per day',2,'% points','fixed','FACT-003','PLACEHOLDER','Placeholder'),
 ('P-10','Yield loss per degC-day outside setpoint band',1.5,'%','fixed','FACT-009','PLACEHOLDER','Placeholder'),
 ('P-11','Yield change per 10% PPFD change in light stages',2,'%','fixed','FACT-009','PLACEHOLDER (diminishing above setpoint +25%)','Placeholder'),
 ('P-12','Sensor noise (standard deviation)','TEMP 0.2 degC, RH 2%, CO2 50 ppm, PPFD 5 umol','by parameter','normal','FACT-004','Equals sensor accuracy in master data (PLACEHOLDER)','Placeholder'),
 ('P-13','Control lag (time to reach a new setpoint)',30,'min','fixed','FACT-004, FACT-005','PLACEHOLDER','Placeholder'),
 ('P-14','Outside weather influence on indoor temperature',0.02,'degC per degC outside','fixed','FACT-004','PLACEHOLDER; outside temperature from a synthetic seasonal curve per hub','Placeholder'),
 ('P-15','Equipment daily failure probability','0.001 rising 10% per week past maintenance interval','probability','Bernoulli','FACT-007','PLACEHOLDER','Placeholder'),
 ('P-16','Base defect probability per LOT',1,'%','Bernoulli','FACT-008','PLACEHOLDER','Placeholder'),
 ('P-17','Extra defect odds per 10 hours of humidity above band',1.5,'odds ratio','logistic','FACT-008','PLACEHOLDER','Placeholder'),
 ('P-18','Network demand level','85% of network planned capacity in the baseline, split by service-area population','ratio','fixed','FACT-016','Rule (keeps demand tied to capacity, not an invented per-capita figure)','Rule'),
 ('P-19','Weekday demand factor (canteens)','Mon-Fri 1.15, Sat 0.6, Sun 0.4','factor','fixed','FACT-016','PLACEHOLDER','Placeholder'),
 ('P-20','Demand noise (coefficient of variation per customer-day)',0.15,'ratio','lognormal','FACT-013','PLACEHOLDER','Placeholder'),
 ('P-21','Safety stock',1,'day of demand','fixed','FACT-001','PLACEHOLDER','Placeholder'),
 ('P-22','Shelf life',7,'day','fixed','FACT-011','Master data quality standard (PLACEHOLDER)','Placeholder'),
 ('P-23','Microgreens supply price',7500,'KRW/kg (USD 5.56)','fixed','DIM-409, FACT-020','Project SS unit cost','Project'),
 ('P-24','Production cost lines other than labour','Yearly plan lines per SS set and CS module, seed per kg, medium per crate, carton per box (finance.py)','USD','fixed','FACT-015','Gongju production company estimated P&L 2026-11-17; leafy-green materials PLACEHOLDER. Replaces the lump sum of USD 4.35 per crate on 2027-01-01','Project'),
 ('P-25','Exchange rate',1350,'KRW per USD','fixed','all money fields','Project SS unit cost','Project'),
 ('P-26','Feed-use price',300,'KRW/kg','fixed','DIM-409','PLACEHOLDER','Placeholder'),
 ('P-27','Environment output resolution','Hourly aggregate per shaft group; 60 s raw for one sample module only','-','-','FACT-004','Rule (raw 60 s for all hubs would be about 1.2 million rows per day)','Rule'),
 ('P-28','Simulation period','2027-01-01 to 2027-12-31 after a 9-day (one cycle) warm-up','-','-','all facts','Rule','Rule'),
 ('P-29','Store meal receipts per weekday','Everyday 220, Premium 140; bread counter 120','receipt/day','lognormal CV 0.12','FACT-033','PLACEHOLDER','Placeholder'),
 ('P-30','Menu mix','Units per receipt by menu item (params.POS_MENU_MIX)','unit/receipt','Poisson','FACT-033','PLACEHOLDER','Placeholder'),
 ('P-31','Menu prices','Sprout bibimbap 5,000 KRW, sprout salad 4,000 KRW; other prices','KRW','fixed','DIM-410','CEO for the two named items; others PLACEHOLDER','Project'),
 ('P-32','Recipe quantities','Per menu item and kitchen product (DIM-412)','by unit','fixed','DIM-412','PLACEHOLDER','Placeholder'),
 ('P-33','Ingredient reorder','Reorder under 3 days of cover, order up to 7 days, lead time 1 day','day','fixed','FACT-029, FACT-030','PLACEHOLDER','Placeholder'),
 ('P-34','Laying curve and flock life','Peak 0.92, from 20 weeks, -0.004 per week after 26 weeks; placed at 18 weeks; one turnover per ring every 49 days','rate','Poisson','FACT-035','PLACEHOLDER','Placeholder'),
 ('P-35','Feed, water and manure per bird','0.115 kg feed, 0.22 L water, 0.12 kg manure per day','per bird','fixed','FACT-035, FACT-037','PLACEHOLDER','Placeholder'),
 ('P-36','Spent substrate per crate','SS coco 0.8 kg (about 934 t per unit-year); CS peat and perlite 8.1 kg (54 L x 0.15 kg/L)','kg/crate','fixed','FACT-037','SS from project estimate 2026-12-20; CS density PLACEHOLDER','Placeholder'),
 ('P-37','Fertilizer','Yield 0.45 of input; capacity 2,000 t per unit-year; 20 kg bag at 3,300 KRW','-','fixed','FACT-038, FACT-014','Capacity and bag price: CEO (2026-11-16, 2026-12-20); yield PLACEHOLDER','Project'),
 ('P-38','Logistics center handling','AMR 0.30 min and person 0.50 min per box or case; staging 2 min + 0.01 min/kg per stop; 800 kg per vehicle','min','normal 10%','FACT-039, FACT-040','PLACEHOLDER','Placeholder'),
 ('P-39','Delivery waves','Fresh pick 02:00, dispatch 06:00, arrive by 09:00; bread dispatch 06:30; kitchen inputs 22:00','time','fixed','DIM-415','06:00 and 09:00 from the delivery rule; others PLACEHOLDER','Placeholder'),
 ('P-40','Seed order lead time','Normal 14 days, urgent 1 day','day','fixed','FACT-042','PLACEHOLDER until supplier quotes exist','Placeholder'),
 ('P-41','Seed order margin','5% above the planned use','%','fixed','FACT-042','PLACEHOLDER','Placeholder'),
 ('P-42','Seed reorder point','Planned use over the lead time (P-40) plus 7 safety days, not past the month of the seed lot','day','fixed','FACT-042','PLACEHOLDER','Placeholder'),
 ('P-43','Headcount by labour cost group','Per SS set: crews 20, quality 7, facility 10, hub office 4, production management 1, poultry 6, fertilizer 3. Per CS module 10. Per hub: logistics 10, kitchen 8, store supervisor and hygiene 4. Everyday store 6, Premium store 10. Sales head office 5','person','fixed','FACT-043','Gongju staffing plans 2026-11-17; crew for leafy greens is an assumption; department heads, bakery and holding NOT SET','Project'),
 ('P-44','Labour cost per head','Average of a published team total (finance.py), the same for every member of the group; not a salary','USD per year','fixed','FACT-043','Gongju staffing plans 2026-11-17','Project'),
 ('P-45','Useful life','Buildings 40 years, equipment 20 years, land not depreciated','year','fixed','FACT-046, DIM-612','Founder 2026-12-29; equipment PLACEHOLDER','Project'),
 ('P-46','Commission on consigned sales',15,'% of the wholesale price','fixed','FACT-020','PLACEHOLDER: the other side of the 85% the producer keeps in the Gongju plan (2026-11-17). Needs a market comparison for related companies','Placeholder'),
]
sheet('Parameters',['Parameter ID','Parameter','Value','Unit','Distribution','Applies to','Basis','Status'],P,[10,46,34,18,12,24,50,12])

FR=[ # fact, trigger, rows, key rule, measure rules, causal rule ref
 ('FACT-001','Plan run each day at 03:00 KST','One per module, variety, day, plan version','plan_version = PLAN-yyyymmdd-nn','planned_crates by AL-05 within AL-06; planned_rows from AL-02; planned_output_kg = crates x expected yield','AL-05, AL-06'),
 ('FACT-002','Each operation on a LOT','Per shaft per day: 1 sowing (top unit), 1 descent, 1 harvest-out; seed input per LOT','harvest_unit_id = shaft_id + sowing date + step; crate barcodes sequential per hub','seed_input_g = crates x variety seed rate x (1 + normal noise 2%); crate_count = crates per harvest unit','Operating Rules'),
 ('FACT-003','Camera pass once a day per shaft group','One per LOT, shaft group and day','-','germination_rate = seed lot rate - P-09 losses; height and weight follow variety growth curve scaled by deviation effects','C-03, C-04'),
 ('FACT-004','Per control segment (floor x shaft group) and parameter','4 x control segments per day (daily aggregate in the simulator)','reading_ts on the hour','actual_value = current stage setpoint + lag response (P-13) + outside influence (P-14) + equipment fault effect + noise (P-12); scenario shocks added','C-02'),
 ('FACT-005','Setpoint change, alarm or AI decision','Event-driven','decision_id filled only for AI mode','command_value = new setpoint mapped to device; executed_value = command if device healthy, else partial or none','C-08'),
 ('FACT-006','Hourly meter per module and resource','24 per module and resource','-','electricity from lit shaft groups and HVAC load; water from irrigated blocks; seed and boxes from events','C-07'),
 ('FACT-007','Status change per equipment','Event-driven','-','failure by P-15; downtime drawn per failure; maintenance on interval','C-08'),
 ('FACT-008','Harvest of each LOT, sample inspection','One per LOT (plus one per defect found)','-','defect by P-16 and P-17; grade by quality standard rules on weight and defects','C-06'),
 ('FACT-009','Each harvest unit at the bottom of a shaft','One per shaft per harvest step (7,840 per day at full use)','harvest_unit_id as in FACT-002','net_weight_kg = crates x yield (P-05 or P-07) x germination effect x environment effect x recipe effect x noise (P-06)','C-05'),
 ('FACT-010','Packing run per hub per variety per day','Per run','product LOT = PL-yyyymmdd-nnnn; lineage row per input LOT','output = input - waste; waste = grade X share + trim; boxes = floor(output / 5)','C-06'),
 ('FACT-011','Every box movement; snapshot at 23:59','Per movement plus daily snapshot','-','stock balance; boxes older than shelf life (P-22) are written off or sold for feed use','Rule'),
 ('FACT-012','Delivery runs per line each morning; inter-hub truck when needed','Per shipment line','-','boxes = confirmed orders on the line; transit from route length; cargo temperature from vehicle status','C-12 rules'),
 ('FACT-013','Customer orders, day before delivery','Per customer per product per day','-','ordered_qty = customer share of service-area demand x weekday factor x noise (P-20)','C-09'),
 ('FACT-014','Store sales and delivered orders','Per line','lot via box barcode','quantity = min(demand, stock); price from DIM-409','C-10'),
 ('FACT-015','Month end per entity and hub','Per cost category','-','yearly plan lines by day; seed by kg, medium by crate, cartons by box, freight by box; labour entries = FACT-043; depreciation is in FACT-046','C-13'),
 ('FACT-016','Weekly per market and product','Per market, product, week','-','actual demand = baseline (P-18) x season x noise; lost sales = demand - sold','C-09'),
 ('FACT-017','Model run (step 6)','Per run and target','-','written by models only','AI'),
 ('FACT-018','Model run (step 6)','Per decision','-','written by models only; executed decisions create FACT-001, FACT-005 or FACT-019 rows next day','AI'),
 ('FACT-019','Shortage at a hub after own stock and production','Per transfer line','-','boxes = min(shortage, partner surplus); partner by AL-07','C-11'),
 ('FACT-020','Each day a producer has sales, own-use purchases or unsold goods','Per day, producer, type and product','settlement_id = STL-yyyymm-hub','CONS = customer amount of its goods; COMM = CONS x rate (P-46); PROD and EGG = own-use quantity x own-use price; RETURN = unsold goods, no price; FEED = unsold goods used by the poultry farm of another producer','C-13'),
 ('FACT-021','Weekly bulk run of regional materials','Per material per week','-','quantity PLACEHOLDER per material; onward split by hub population on the receiving axis','Rule'),
 ('FACT-022','Daily 23:59 per hub, module, profile','Per hub, module, profile, day','-','counts from shaft states; actual output = sum of FACT-009','Derived'),
 ('FACT-023','Each AMR dispatch on floor 5','Per module, column and group of up to 5 rows, day','transfer_id = BTR-date-hub-serial','lift 20 s per frame with 2 active lifts, AMR cycle 8 min (both PLACEHOLDER); 11 AMRs per module (5 working, 5 charging in rotation, 1 spare; 4 h shift and 5 min swap PLACEHOLDER); LATE only if not placed before the next day descent (24 h)','Rule'),
 ('FACT-024','Seed: a seed order arriving. Substrate: a batch running short','Per receipt','receipt_id = RCV-date-hub-serial','seed quantity = ordered quantity, with the order number; substrate = about 30 days of use x 1.1 (first) or 14 days (top-up), rounded to 1,000 L; inspection values with noise','C-18'),
 ('FACT-025','Daily close per hub and seed lot or substrate batch in use','Per hub, item, day with activity','-','closing = opening + received - true use + count error; consumed and use per crate back-calculated; a closed lot leftover goes to adjustment','Rule'),
 ('FACT-026','Every sanitation job','Seed and substrate batches per day; water, zones, crates, frames daily; pipes weekly; filters every 90 days','sanitation_event_id = SAN-date-hub-serial','dose = method standard x noise; low dose (1%, PLACEHOLDER) gives RETREAT','Rule'),
 ('FACT-027','Each sample and hazard','Before and after per treatment batch and pipe flush; daily water and product; weekly air, pest and swabs','sample_id = SMP-date-hub-serial','after = before - log reduction of the method; product counts follow the seed lot load and zone incidents spreading one floor down every 3 days (PLACEHOLDER)','Rule'),
 ('FACT-028','Each move between zones','3 per person per day','-','hand wash and gowning done with 99.5% probability (PLACEHOLDER); BREACH if a clean zone is entered without them','Rule'),
 ('FACT-029','An ingredient order falling due','Per receipt line','receipt_id = PR-hub-date-serial','quantity = 7 days of average use - stock - open orders; supplier from DIM-305; price left empty until purchase contracts exist','C-15'),
 ('FACT-030','Daily close per warehouse and ingredient','Per warehouse, material, day','-','closing = opening + received - issued - waste (P-33)','C-15'),
 ('FACT-031','Kitchen or bakery run per product per day','Per batch','batch_id = KB-hub-date-serial','planned = store need of the product; produced = planned x (1 + noise)','C-15'),
 ('FACT-032','Each recipe component of a batch','Per batch and component','-','standard = recipe quantity x runs; actual = standard x (1 + noise 3%); sprout LOT and flock filled for traceability','C-15'),
 ('FACT-033','Store POS day close','Per store, menu item, day part, payment type','-','units = Poisson(receipts x menu mix); split by day part and payment','C-15'),
 ('FACT-034','Store day close','Per store and item','-','used = POS units x recipe; sprouts delivered by the engine orders; other items delivered = yesterday use; sprouts beyond one day of use go back as feed','C-15'),
 ('FACT-035','Each laying house per day','Per house with a flock','-','eggs = Poisson(birds x laying rate by age); mortality Poisson; feed less the sprout feed share','C-16'),
 ('FACT-036','Egg grading per farm per day','Per hub and day','egg_lot_id = EG-hub-date','rejected = floor eggs + 2% cracked; the rest goes to Saessak Holdings Korea for sale (FACT-020 EGG when cooked, CONS when sold in packs)','C-16'),
 ('FACT-037','Residue hand-over','Per type and purpose per day; manure at each turnover','transfer_id = RT-hub-date-serial','coco = SS crates x 0.8 kg to bedding up to stock, rest to fertilizer; CS peat and perlite to fertilizer; leftover sprouts to feed','C-16'),
 ('FACT-038','Fertilizer plant run when inputs reach 1 t','Per hub and day','fert_batch_id = FB-hub-date','output = inputs x 0.45, capped at the plant capacity; bags = output / 20','C-16'),
 ('FACT-039','Each logistics center task','Receive and put away per receipt; pick per product in a wave; stage per stop; load per vehicle','task_id = LCT-hub-date-serial','duration = handling units x rate (AMR or person) x noise; AMR tasks carry the AI decision when --ai on','C-15'),
 ('FACT-040','Each delivery wave per day','3 waves per hub (fresh, bread, kitchen inputs)','-','pick end = start + pick time / pickers or AMR; dispatch = later of plan and staging end; on time = stops reached by the latest arrival time','C-15'),
 ('FACT-041','A store or buffet reservation','0 (not generated)','reservation_id = RSV-visit date-serial','Table kept empty in the simulation; the simulator writes buffet covers straight to FACT-033 (order channel RESERVATION)','C-17'),
 ('FACT-042','Seed stock and open orders of a variety at or below the reorder point (P-42)','Per order','seed_order_id = SPO-date-hub-serial','quantity = planned seed use of the days covered x (1 + margin) - on hand - on order, rounded up to 1 kg; one seed lot per hub, variety and month, so an order never covers more than that month; EXPEDITE when stock cannot last the lead time; decision_id, people and prices are left empty','C-18'),
 ('FACT-043','Month end per entity, hub and labour cost group','About 14 per hub and month','labor_cost_id = LBC-yyyymm-hub-group','amount = headcount (P-43) x cost per head (P-44) x days / 365; pay components stay empty because the plan gives a total','C-19'),
 ('FACT-044','A funding movement','0 (not generated)','funding_id = FND-date-serial','Table kept empty: amounts are not public','C-19'),
 ('FACT-045','A budget, contract or payment','0 (not generated)','fund_use_id = FUS-date-serial','Table kept empty: amounts are not public','C-19'),
 ('FACT-046','Month end per asset','2 per hub and month (building, equipment)','-','depreciation = cost / useful life (P-45) x days / 365; book value = cost - accumulated depreciation; land has no cost in the public data','C-19'),
 ('FACT-047','Monthly close','0 (not generated)','close_version rises with each correction','amount = sum of the source facts named in DIM-613, per entity and business_division; divisions add up to the entity','C-19'),
 ('FACT-048','Plan run each day at 04:30, before the sowing plan','One per hub, variety and day','request_id = REQ-date-hub-variety','requested = demand planned for the harvest day (rule or MDL-ALLOC); accepted = smaller of the request and the planned crates x expected yield','C-20'),
 ('FACT-049','A product LOT leaves the shipping warehouse for the logistics center','One per product LOT','supply_id = SUP-product LOT','planned = crates sown x standard yield; harvested and packed from FACT-009 and FACT-010; handed over = accepted = packed','C-20'),
 ('FACT-050','A box is packed','About 1.6 per box; only with --boxes','box_id = product LOT-serial','boxes filled in harvest order, 5 kg each','C-21'),
 ('FACT-051','A box is scanned','About 4 per box; only with --boxes','scan_id = SCN-serial','PACK 05:00, CENTER_IN 05:40, LOAD 06:00 (transfers 20:00), HANDOVER 09:00','C-21'),
 ('FACT-052','Two counts differ','0 (not generated)','case_id','Table kept empty: the simulator makes no differences','C-21'),
 ('FACT-053','A shipment arrives','One per shipment line','receipt_id = RCV-shipment','accepted = loaded; SIGNATURE for customers, CONFIRM for own stores, kitchens and bakeries','C-21'),
 ('FACT-054','Leftover produce comes back from a store','One per store, product and day with leftovers','return_id = RTN-hub-date-serial','weight = returned_feed_qty of FACT-034','C-21'),
 ('FACT-055','A customer refuses or returns boxes','0 (not generated)','claim_id','Table kept empty: the simulator makes no refusals','C-20'),
 ('FACT-056','A LOT passes a process step','10 per LOT (steps 4 to 13)','-','crates in = crates sown; rejected at harvest = crates with defects; no loss at other steps','C-06'),
 ('FACT-057','Hourly meter of an energy source','0 (not generated)','-','Table kept empty: no energy plant is planned yet','C-16'),
 ('FACT-058','A vehicle leaves the logistics center','Vehicles of each wave, one per pair of hubs and day for transfers','trip_id = TRP-hub-date-wave-serial','shipments filled into vehicles of 800 kg; vehicle_key only for the planned fleet of DIM-404; return time and distance stay empty','C-21'),
]
sheet('Fact Rules',['Fact','What creates a row','Rows','Key rule','Measure rules','Causal rule (dictionary Causal Model)'],FR,[10,36,36,36,80,22])

sheet('Scenarios',['Scenario','Window','Parameter changes','Expected effect to check'],[
 ('SCN-000 Baseline','Whole year','None','Stable yields, lost sales near zero, small transfers'),
 ('SCN-A1 Recipe comparison','Whole year, VAR-001 and VAR-003 shafts split by column','Columns run v1.0, v1.1-T (+2 degC) and v1.1-L (+25% PPFD)','Yield, cycle and marketable rate differ by recipe (P-10, P-11)'),
 ('SCN-B1 Gongju shortage','30 days','GJ-01: 25% of SS rows inactive (equipment) and yield -10%; NW-01 demand -10% (surplus)','FACT-019 transfers NW-01 to GJ-01; lost sales stay low if transfers work'),
 ('SCN-B2 Regional demand shift','60 days','One service area +20% demand, its neighbour -20%','Allocation changes rows; transfers along the axis'),
 ('SCN-S1 Heatwave','14 days in July to August, chosen hubs','Outside temperature +8 degC over seasonal curve','Indoor deviation, HVAC energy up, defects up, cargo temperature up'),
 ('SCN-S2 Production disruption','5 days','One HVAC or lift failure in one module (P-15 forced)','Failed commands, delayed harvest units, capacity drop'),
 ('SCN-S3 Quality drop','One seed lot','Tested germination 75%','Germination and yield down for LOTs on that seed lot only'),
 ('SCN-S4 Sales surge','7 days, one market','Demand x 1.5','Stock-outs, transfers, re-allocation in following cycle'),
],[26,34,60,60])

sheet('Validation',['Check ID','Check','Rule','Applies to'],[
 ('V-01','Harvest unit size','Crates per FACT-009 row = crates_per_harvest_unit of the shaft operating rule','FACT-009, DIM-116'),
 ('V-02','Shaft capacity','Harvest units per shaft per day <= harvest_steps_per_day','FACT-009'),
 ('V-03','Module class match','Every LOT runs in a module whose class equals the class of its crop operating profile (SS, CS-03, CS-02, CS-01)','DIM-008, DIM-004, DIM-116'),
 ('V-04','Module and LOT kept separate','No LOT ID equals or embeds a module ID as its key; each LOT links to exactly one module','DIM-008'),
 ('V-05','Mass balance','Harvest kg = packed kg + waste kg + feed-use kg (within rounding) per hub and day','FACT-009, FACT-010, FACT-011'),
 ('V-06','Stock balance','Opening + receipts - issues = closing per warehouse, product LOT and day','FACT-011'),
 ('V-07','LOT lineage closed','Every shipped product LOT traces back to at least one production LOT','SUP-001, FACT-012, FACT-014'),
 ('V-08','Value classes not mixed','FACT-004 holds no setpoints; predictions only in FACT-017; decisions only in FACT-018','All facts'),
 ('V-09','Physical limits','Environment values inside DIM-201 physical_min and physical_max','FACT-004'),
 ('V-10','Synthetic flag','Every row has data_class = SYNTHETIC and a simulation_run_id that exists in SUP-006','All tables'),
 ('V-11','Keys resolve','Every foreign key value exists in its dimension; runs on every simulation run','All facts'),
 ('V-12','Sales within stock','Sales quantity never exceeds available stock at the time of sale','FACT-014, FACT-011'),
 ('V-13','Money consistent','amount_usd = amount_local / exchange rate (P-25) within 0.01; labour entries in FACT-015 add up to FACT-043; consigned sales in FACT-014 and FACT-033 = CONS lines in FACT-020; commission = rate','FACT-014, FACT-015, FACT-020, FACT-033, FACT-043'),
 ('V-15','One owner on every row','owner_party_key is filled on every fact row; where a row names a company, it is the company of the owner or the holder','All facts, DIM-614'),
 ('V-16','Product LOT closed','Receipts - issues - write-offs = stock on hand per product LOT and warehouse; boxes handed over = boxes accepted = boxes packed; a consigned sale belongs to the maker of its product LOT','FACT-011, FACT-014, FACT-049, DIM-124'),
 ('V-17','Request and signature','Every plan line answers a request; every shipment is signed for; every shipment of a wave is on a trip','FACT-001, FACT-048, FACT-012, FACT-053, FACT-058'),
 ('V-18','Box trace','Every box holds 5 kg of known harvest units, is delivered once at most, and the scans of a shipment equal its boxes. SKIPPED unless run_sim.py --boxes is given','FACT-009, FACT-050, FACT-051, FACT-012'),
 ('V-14','Reproducible','Same seed and inputs give identical row counts and totals. Needs two extra runs, so it is SKIPPED unless run_sim.py --check-repro is given','SUP-006'),
],[9,28,80,32])

sheet('Volumes',['Table','Rows per day (all 9 hubs, full use)','Rows per year','Basis'],[
 ('FACT-009 Harvest','7,840','about 2.9 million','One harvest unit per shaft per day'),
 ('FACT-002 Production events','about 23,500','about 8.6 million','Sowing, descent and harvest-out per shaft per day'),
 ('FACT-003 Growth observations','about 630 to 2,000','about 0.5 million','Per LOT and shaft group per day'),
 ('FACT-004 Environment (daily per control segment)','about 6,000','about 2.2 million','4 parameters x about 1,500 control segments (floor x shaft group)'),
 ('FACT-026 Sanitation events','about 320','about 0.12 million','Treatment batches, zones, washers, water, pipes'),
 ('FACT-027 Hygiene tests','about 340','about 0.13 million','Before/after pairs, water, product, weekly air, pest and swab'),
 ('FACT-028 Zone movements','about 1,200','about 0.43 million','3 moves x production, quality, maintenance and shipping staff'),
 ('FACT-013 Orders','about 400 to 1,500','about 0.3 million','Customers x products ordered'),
 ('FACT-033 POS sales','about 5,000','about 1.8 million','92 stores x menu items x day parts x payment types'),
 ('FACT-034 Store stock','about 1,500','about 0.55 million','Stores x items used'),
 ('FACT-035 Flock daily','about 170','about 0.06 million','Laying houses'),
 ('FACT-039 Logistics center tasks','about 1,600','about 0.6 million','Receipts, picks, staging, loading'),
],[30,30,24,60])
wb.save(OUT); print(OUT)
