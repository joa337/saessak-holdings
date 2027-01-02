# Dimension and fact definitions for the Saessak OLAP field dictionary.
# Dimension field tuple: (name, type, unit, role, ref, description, ai, example)
# role: NK natural key/identifier, FK foreign key, ATTR attribute
D = []
def dim(did, table, entity, freq, fields, scd=True):
    D.append(dict(id=did, table=table, entity=entity, freq=freq, fields=fields, scd=scd))

A = lambda n, t, d, ex='', u='', ai='FEATURE': (n, t, u, 'ATTR', '', d, ai, ex)
N = lambda n, t, d, ex='': (n, t, '', 'NK', '', d, 'KEY', ex)
R = lambda n, ref, d, ai='CONTEXT', ex='': (n, 'BIGINT', '', 'FK', ref, d, ai, ex)

dim('DIM-001','Dim_Time','calendar date','Generated once a year',[
 N('date_key','INTEGER','Date key in YYYYMMDD form','20261219'),
 A('calendar_date','DATE','Calendar date','2026-12-19'),
 A('day_of_week','VARCHAR(3)','Day of week','SAT'),
 A('iso_week','INTEGER','ISO (International Organization for Standardization) week number','51'),
 A('month','INTEGER','Month number','12'),
 A('quarter','INTEGER','Calendar quarter','4'),
 A('year','INTEGER','Calendar year','2026'),
 A('fiscal_year','INTEGER','Fiscal year of the group','2026'),
 A('season','VARCHAR(10)','Season (spring, summer, autumn, winter)','winter'),
 A('is_public_holiday','BOOLEAN','Korean public holiday flag','false'),
],scd=False)
dim('DIM-002','Dim_Location','production hub location','On change',[
 N('hub_id','VARCHAR(8)','Hub identifier','GJ-01'),
 A('hub_name','VARCHAR(50)','Hub name','Gongju','','CONTEXT'),
 A('country_code','CHAR(3)','ISO country code','KOR','','CONTEXT'),
 A('province','VARCHAR(30)','Province','Chungcheongnam-do','','CONTEXT'),
 A('city','VARCHAR(30)','City or county','Gongju','','CONTEXT'),
 R('axis_key','DIM-601','Axis the hub belongs to'),
 R('service_area_key','DIM-602','Service area the hub supplies'),
 R('hub_grade_key','DIM-604','Current hub grade'),
 A('latitude','DECIMAL(9,6)','Site latitude','36.446','degree'),
 A('longitude','DECIMAL(9,6)','Site longitude','127.119','degree'),
 A('hub_status','VARCHAR(12)','Planned, under construction, operating, closed','planned','','CONTEXT'),
])
dim('DIM-003','Dim_Facility','facility (building)','On change',[
 N('facility_id','VARCHAR(12)','Facility identifier','GJ-01-F01'),
 R('location_key','DIM-002','Hub the facility belongs to'),
 R('legal_entity_key','DIM-606','Owner of the building'),
 A('building_name','VARCHAR(50)','Building name','Production building 1','','CONTEXT'),
 A('building_use','VARCHAR(30)','Production, shipping warehouse, office','Production','','CONTEXT'),
 A('floor_count','INTEGER','Number of floors','5'),
 A('gross_floor_area_m2','DECIMAL(10,1)','Gross floor area','','m2'),
 A('commissioning_date','DATE','Date the facility starts operation','','','CONTEXT'),
])
dim('DIM-004','Dim_Module','production module','On change',[
 N('module_id','VARCHAR(20)','Module identifier (permanent, never reused)','GJ-01-F01-SS-08-01'),
 R('facility_key','DIM-003','Facility the module sits in'),
 A('module_type','CHAR(2)','Module family: SS (microgreens) or CS (salad and larger crops)','CS'),
 A('module_class','VARCHAR(5)','Module class = harvest operation: SS (8-tier), CS-03 (3-tier), CS-02 (2-tier), CS-01 (1-tier); the number is tiers per harvest','CS-02'),
 A('module_serial','VARCHAR(5)','Tiers-per-harvest code and serial within the facility','02-01','','CONTEXT'),
 A('column_count','INTEGER','Number of columns (variety mix)','16'),
 A('row_count','INTEGER','Number of rows (output allocation)','20'),
 A('shaft_count','INTEGER','Number of shafts','320'),
 A('tiers_per_shaft','INTEGER','Crate tiers per shaft','72'),
 A('module_status','VARCHAR(12)','Planned, commissioning, operating, idle','operating','','CONTEXT'),
])
dim('DIM-005','Dim_Physical_Position','fixed position inside a module','On change',[
 N('position_id','VARCHAR(30)','Position identifier = module + column + row','GJ-01-F01-SS-08-01-C03-R12'),
 R('module_key','DIM-004','Module the position belongs to'),
 A('column_no','INTEGER','Column number (variety mix)','3'),
 A('row_no','INTEGER','Row number (output allocation)','12'),
 A('shaft_id','VARCHAR(12)','Shaft identifier read from the lid barcode','SH-0312','','KEY'),
 A('shaft_group_id','VARCHAR(8)','Shaft group (environment control zone)','SG-01'),
 A('lid_barcode','VARCHAR(30)','Barcode printed on the shaft lid','','','NONE'),
 A('tier_definition','VARCHAR(10)','Tier set defined by the barcode (64 or 72 tiers)','72'),
])
dim('DIM-016','Dim_Control_Segment','control segment = floor x shaft group (x 8-tier block on floor 3) inside a module','On change',[
 N('segment_id','VARCHAR(40)','Segment identifier = module + floor + block + shaft group','GJ-01-F01-SS-08-01-L3B1-SG01'),
 R('module_key','DIM-004','Module'),
 A('floor_level','INTEGER','Building floor (5 sowing input and first dark day, 4 dark, 3 greening, 2 growing, 1 drying and harvest)','3'),
 A('tier_block_no','INTEGER','8-tier block inside the floor where light timing is set per block (floor 3); 1 elsewhere','1'),
 A('tier_from','INTEGER','First tier of the segment (counted from the top)','25'),
 A('tier_to','INTEGER','Last tier of the segment','32'),
 A('shaft_group_id','VARCHAR(8)','Shaft group (rows controlled together)','SG-01'),
 R('growth_stage_key','DIM-009','Growth stage the crates are in on this floor','FEATURE'),
 A('hvac_served','BOOLEAN','Air handling controlled in this segment','true'),
 A('lighting_served','BOOLEAN','Lighting controlled in this segment','true'),
 A('irrigation_served','BOOLEAN','Nozzles or mist controlled in this segment','true'),
])
dim('DIM-006','Dim_Crop','crop','On change',[
 N('crop_id','VARCHAR(10)','Crop identifier','CROP-001'),
 A('crop_name','VARCHAR(50)','Crop name','Radish microgreens','','CONTEXT'),
 A('crop_category','VARCHAR(20)','Microgreens or leafy greens','Microgreens'),
 A('module_class','VARCHAR(5)','Module class the crop grows in (SS, CS-03, CS-02, CS-01)','SS'),
])
dim('DIM-007','Dim_Variety','variety','On change',[
 N('variety_id','VARCHAR(10)','Variety identifier','VAR-001'),
 R('crop_key','DIM-006','Crop of the variety'),
 A('variety_name','VARCHAR(50)','Variety name','','','CONTEXT'),
 A('variety_code','VARCHAR(20)','Supplier or internal variety code','','','CONTEXT'),
 A('standard_cycle_days','INTEGER','Standard days from sowing to harvest','9','day'),
 A('standard_dark_days','INTEGER','Standard days in darkness','3','day'),
 A('seed_rate_g_per_crate','DECIMAL(8,2)','Standard seed weight per crate (empty for transplanted crops)','','g'),
 A('standard_tsw_g','DECIMAL(8,2)','Standard thousand-seed weight (seed size)','10.0','g'),
 R('default_seed_method_key','DIM-117','Seed disinfection method chosen for the variety (selectable; a batch may use another)','FEATURE'),
 R('default_substrate_mix_key','DIM-119','Substrate mix used for the variety','FEATURE'),
 R('operating_profile_key','DIM-110','Crop operating profile (8, 3, 2 or 1 harvest configuration)','FEATURE'),
 R('growth_cycle_key','DIM-114','Standard growth cycle','FEATURE'),
])
dim('DIM-008','Dim_Production_LOT','production LOT','On every sowing; status on change',[
 N('lot_id','VARCHAR(20)','LOT identifier, new at every sowing','LOT-20261219-0001'),
 R('module_key','DIM-004','Module the LOT is grown in (module ID is never the LOT ID)'),
 R('crop_key','DIM-006','Crop'),
 R('variety_key','DIM-007','Variety'),
 R('recipe_key','DIM-102','Recipe version the LOT is grown under','FEATURE'),
 R('seed_lot_key','DIM-103','Seed lot used','FEATURE'),
 R('seed_treatment_batch_key','DIM-118','Seed disinfection batch the sown seed came from','FEATURE'),
 R('substrate_key','DIM-104','Main substrate batch used (other component batches through the stock records of the day)','FEATURE'),
 R('substrate_mix_key','DIM-119','Substrate mix used','FEATURE'),
 R('substrate_treatment_batch_key','DIM-118','Substrate sterilization batch (CS mixes)','FEATURE'),
 R('operating_profile_key','DIM-110','Operating profile of the LOT','FEATURE'),
 R('shaft_configuration_key','DIM-113','Shaft set-up the LOT runs in','FEATURE'),
 R('harvest_spec_key','DIM-115','Harvest specification','FEATURE'),
 R('operating_rule_key','DIM-116','Operating rule the LOT runs under','FEATURE'),
 A('sowing_date','DATE','Sowing date','2026-12-19'),
 A('planned_harvest_date','DATE','Planned harvest date','2026-12-28'),
 A('crate_count','INTEGER','Crates sown in the LOT','','crate'),
 R('production_status_key','DIM-106','Current LOT status'),
],scd=False)
dim('DIM-009','Dim_Growth_Stage','growth stage','On change',[
 N('stage_code','VARCHAR(10)','Stage code','DARK'),
 A('stage_name','VARCHAR(30)','Sowing, dark germination, greening, growing, pre-harvest drying','Dark germination','','CONTEXT'),
 A('sequence_no','INTEGER','Order of the stage','2'),
 A('light_condition','VARCHAR(10)','Dark or light','Dark'),
 A('floor_level','INTEGER','Floor where the stage happens in the shaft','4'),
])
dim('DIM-010','Dim_Product','product (SKU, stock keeping unit)','On change',[
 N('product_id','VARCHAR(15)','Product identifier','PRD-SS-001-5KG'),
 A('product_name','VARCHAR(80)','Product name','','','CONTEXT'),
 R('crop_key','DIM-006','Crop'),
 R('variety_key','DIM-007','Variety'),
 A('product_type','VARCHAR(20)','Raw produce, egg, fertilizer, kitchen product (kimchi, sauce), bakery product','Raw produce'),
 R('packaging_key','DIM-402','Standard packaging'),
 A('net_weight_kg','DECIMAL(8,3)','Net weight per sales unit','5.000','kg'),
 A('producing_site_type','VARCHAR(20)','Where it is made: production hub, poultry farm, fertilizer plant, central kitchen, bakery','Production hub','','CONTEXT'),
 A('shelf_life_days','INTEGER','Shelf life from production (PLACEHOLDER where not measured)','3','day'),
 A('temperature_zone','VARCHAR(10)','CHILLED, AMBIENT, FROZEN; bread travels on its own route','CHILLED','','CONTEXT'),
])
dim('DIM-011','Dim_Organization','organization unit','On change',[
 N('org_unit_id','VARCHAR(12)','Organization unit identifier','ORG-GJ-PROD'),
 R('legal_entity_key','DIM-606','Legal entity of the unit'),
 A('unit_name','VARCHAR(50)','Unit name','Gongju production team','','CONTEXT'),
 A('unit_type','VARCHAR(20)','Department, team, operating unit','Team','','CONTEXT'),
 A('parent_org_unit_id','VARCHAR(12)','Parent unit','','','NONE'),
 R('location_key','DIM-002','Hub where the unit works'),
])
dim('DIM-012','Dim_Supplier','supplier','On change',[
 N('supplier_id','VARCHAR(12)','Supplier identifier','SUP-0001'),
 A('supplier_name','VARCHAR(80)','Supplier name','','','NONE'),
 A('supplier_category','VARCHAR(30)','Seed, substrate, packaging, energy, equipment','Seed'),
 A('country_code','CHAR(3)','Supplier country','KOR'),
 A('certification','VARCHAR(50)','Certifications held','','','CONTEXT'),
])
dim('DIM-013','Dim_Customer','customer','On change',[
 N('customer_id','VARCHAR(12)','Customer identifier','CUS-000123'),
 A('customer_name','VARCHAR(80)','Customer name','','','NONE'),
 A('customer_type','VARCHAR(20)','Own store, canteen, contract caterer, restaurant, distributor, farm (fertilizer buyer), internal kitchen, bakery','Canteen'),
 A('is_internal','BOOLEAN','Customer is a group entity or site','false'),
 R('service_area_key','DIM-602','Service area of the customer'),
 R('delivery_line_key','DIM-603','Delivery line serving the customer'),
 A('contract_start_date','DATE','Supply contract start','','','CONTEXT'),
])
dim('DIM-014','Dim_Employee','employee (pseudonymised)','On change',[
 N('employee_id','VARCHAR(12)','Pseudonymised employee identifier; no names stored','EMP-0042'),
 R('org_unit_key','DIM-011','Organization unit'),
 A('job_role','VARCHAR(30)','Operator, inspector, driver, manager','Operator'),
 R('home_zone_key','DIM-121','Hygiene zone the person normally works in','FEATURE'),
 A('skill_level','VARCHAR(10)','Skill level','L2'),
 A('employment_type','VARCHAR(20)','Full-time, part-time, contract','Full-time','','CONTEXT'),
])
dim('DIM-015','Dim_Equipment','equipment, device or sensor asset','On change',[
 N('equipment_id','VARCHAR(50)','Equipment identifier','EQ-GJ01-HVAC-03'),
 A('equipment_type','VARCHAR(30)','HVAC, LED lighting, nozzle, lift, inter-floor lift, stacking station, AMR, sensor, washer','HVAC'),
 A('manufacturer','VARCHAR(50)','Manufacturer','','','CONTEXT'),
 A('model','VARCHAR(50)','Model','','','CONTEXT'),
 R('facility_key','DIM-003','Facility'),
 R('module_key','DIM-004','Module served, if any'),
 A('install_date','DATE','Installation date'),
 A('rated_power_kw','DECIMAL(8,2)','Rated power','','kW'),
])
dim('DIM-101','Dim_Production_Process','production process step','On change',[
 N('process_code','VARCHAR(10)','Process code','SOW'),
 A('process_name','VARCHAR(60)','Seed receipt, seed disinfection, seed soaking, seed input, sowing, frame fixing, inter-floor lift, bundle stacking, AMR transfer, placement, germination, descent, harvest','Sowing','','CONTEXT'),
 A('sequence_no','INTEGER','Order in the cycle','2'),
])
dim('DIM-102','Dim_Production_Recipe','growth recipe version','On every new version',[
 N('recipe_id','VARCHAR(25)','Recipe identifier','RCP-VAR001'),
 A('recipe_version','VARCHAR(10)','Version; a change creates a new row','v1.2'),
 R('variety_key','DIM-007','Variety the recipe is for'),
 A('cycle_days','INTEGER','Days from sowing to harvest','9','day'),
 A('dark_tiers','INTEGER','Tiers kept dark','24','tier'),
 A('irrigation_pattern','VARCHAR(50)','Irrigation pattern by 8-tier block','on-off-on-off','','FEATURE'),
 R('approved_by_key','DIM-014','Person who approved the version','NONE'),
 A('effective_from','DATE','First sowing date allowed with this version'),
])
dim('DIM-103','Dim_Seed_Lot','seed lot','On receipt',[
 N('seed_lot_id','VARCHAR(20)','Seed lot identifier','SEED-2026-118'),
 R('supplier_key','DIM-012','Seed supplier'),
 R('variety_key','DIM-007','Variety'),
 A('supplier_lot_no','VARCHAR(30)','Lot number printed by the seed supplier','NL-24-55871','','CONTEXT'),
 A('tested_germination_rate_pct','DECIMAL(5,2)','Germination rate tested on receipt','','%'),
 A('thousand_seed_weight_g','DECIMAL(8,2)','Thousand-seed weight of the lot (seed size)','10.4','g'),
 A('seed_size_grade','VARCHAR(10)','Seed size grade from the supplier certificate (S, M, L)','M'),
 A('supplier_pretreated','BOOLEAN','Seed already treated by the supplier','false'),
 A('received_date','DATE','Date received','','','CONTEXT'),
 A('expiry_date','DATE','Expiry date','','','CONTEXT'),
])
dim('DIM-104','Dim_Substrate','substrate batch','On receipt',[
 N('substrate_batch_id','VARCHAR(20)','Substrate batch identifier (one received batch of one material)','SUB-2026-044'),
 R('material_key','DIM-305','Substrate material received (coco peat, perlite, peat moss)','FEATURE'),
 A('substrate_type','VARCHAR(30)','Substrate type','','','FEATURE'),
 A('supplier_batch_no','VARCHAR(30)','Batch number printed by the supplier','','','CONTEXT'),
 R('supplier_key','DIM-012','Supplier'),
 A('received_date','DATE','Date received','','','CONTEXT'),
])
dim('DIM-105','Dim_Work_Operation','work operation','On change',[
 N('operation_code','VARCHAR(10)','Operation code','LOAD'),
 A('operation_name','VARCHAR(40)','Operation name','Crate loading','','CONTEXT'),
 A('operation_category','VARCHAR(20)','Manual, automated, semi-automated','Automated'),
 A('standard_minutes','DECIMAL(6,2)','Standard time per unit','','min'),
])
dim('DIM-106','Dim_Production_Status','production status','On change',[
 N('status_code','VARCHAR(10)','Status code','RUN'),
 A('status_name','VARCHAR(20)','Waiting, in progress, completed, stopped','In progress','','CONTEXT'),
 A('is_terminal','BOOLEAN','Status ends the LOT','false','','CONTEXT'),
])
dim('DIM-107','Dim_Harvest_Method','harvest method','On change',[
 N('harvest_method_code','VARCHAR(10)','Harvest method code','CUT-A'),
 A('method_name','VARCHAR(30)','Harvest method','Machine cut','','CONTEXT'),
 A('cut_height_mm','DECIMAL(5,1)','Cut height above substrate','','mm'),
])
dim('DIM-110','Dim_Crop_Operating_Profile','crop operating profile','On change',[
 N('operating_profile_code','VARCHAR(12)','Operating profile code, separate from module type','MICRO'),
 A('operating_profile_name','VARCHAR(40)','Microgreens, small salad, leafy greens, large crop','Microgreens','','CONTEXT'),
 R('harvest_configuration_key','DIM-111','Harvest configuration (8, 3, 2 or 1)','FEATURE'),
 R('crop_size_class_key','DIM-112','Crop size class','FEATURE'),
 A('module_class','VARCHAR(5)','Module class that runs the profile (one class per profile)','SS','','CONTEXT'),
])
dim('DIM-111','Dim_Harvest_Configuration','harvest configuration','On change',[
 N('harvest_configuration_code','CHAR(2)','Tiers moved per harvest: 8, 3, 2 or 1','8'),
 A('tiers_per_harvest','INTEGER','Tiers that descend and are harvested together','8','tier'),
 A('configuration_name','VARCHAR(40)','SS microgreens, CS-03 small salad, CS-02 leafy greens, CS-01 large crop','SS microgreens','','CONTEXT'),
 A('density_class','VARCHAR(20)','High density to per-plant space','High density'),
])
dim('DIM-112','Dim_Crop_Size_Class','crop size class','On change',[
 N('size_class_code','VARCHAR(8)','MICRO, SMALL, STANDARD, LARGE','MICRO'),
 A('size_class_name','VARCHAR(20)','Size class name','Micro','','CONTEXT'),
 A('typical_max_height_mm','DECIMAL(6,1)','Typical final plant height (to set per crop)','','mm'),
])
dim('DIM-113','Dim_Shaft_Configuration','shaft configuration','On every change of set-up',[
 N('shaft_configuration_id','VARCHAR(16)','Shaft set-up identifier','SHC-72T-H8'),
 R('harvest_configuration_key','DIM-111','Harvest configuration the set-up serves'),
 A('tiers_per_shaft','INTEGER','Active tiers in the shaft (barcode-defined)','72','tier'),
 A('tier_pitch_mm','DECIMAL(6,1)','Vertical spacing between crates (to set per configuration)','','mm'),
 A('crate_type','VARCHAR(10)','Crate type and depth (A, B)','A'),
 A('dark_tiers','INTEGER','Tiers kept dark','','tier'),
 A('irrigated_blocks','VARCHAR(80)','Irrigated tier blocks','','','FEATURE'),
])
dim('DIM-114','Dim_Growth_Cycle','growth cycle','On every new version',[
 N('growth_cycle_id','VARCHAR(16)','Growth cycle identifier','GC-VAR001-9D'),
 R('variety_key','DIM-007','Variety'),
 R('operating_profile_key','DIM-110','Operating profile'),
 A('cycle_days','INTEGER','Days from sowing to harvest','9','day'),
 A('dark_days','INTEGER','Days in darkness','3','day'),
 A('harvests_per_day','INTEGER','Harvest steps per day per shaft','1','count'),
])
dim('DIM-115','Dim_Harvest_Specification','harvest specification','On every new version',[
 N('harvest_spec_id','VARCHAR(16)','Harvest specification identifier','HS-MICRO-CUT'),
 R('operating_profile_key','DIM-110','Operating profile'),
 R('harvest_method_key','DIM-107','Harvest method'),
 A('product_form','VARCHAR(30)','Cut greens, whole head, root-on plant','Cut greens'),
 A('target_unit_weight_g','DECIMAL(8,1)','Target weight per crate or per plant (to set per crop)','','g'),
 R('product_key','DIM-010','Product made'),
])
dim('DIM-116','Dim_Operating_Rule','operating rule (crop profile x harvest configuration x shaft configuration)','On every new version',[
 N('operating_rule_id','VARCHAR(20)','Rule identifier','OR-SS-H8'),
 R('operating_profile_key','DIM-110','Crop operating profile the rule allows','FEATURE'),
 R('harvest_configuration_key','DIM-111','Harvest configuration (8, 3, 2 or 1)','FEATURE'),
 R('shaft_configuration_key','DIM-113','Shaft set-up required','FEATURE'),
 A('module_class','VARCHAR(5)','Module class the rule applies to (SS, CS-03, CS-02, CS-01)','SS'),
 A('crates_per_harvest_unit','INTEGER','Crates in one harvest unit (= tiers per harvest)','8','crate'),
 A('harvest_steps_per_day','INTEGER','Harvest steps per shaft per day','1','count'),
 A('shaft_capacity_crates_per_day','INTEGER','Crates one shaft delivers per day (crates per unit x steps)','8','crate'),
 A('min_tier_pitch_mm','DECIMAL(6,1)','Smallest tier pitch the crop needs','250','mm'),
 A('max_plant_height_mm','DECIMAL(6,1)','Tallest plant the set-up accepts (to set per crop)','','mm'),
 A('changeover_days','INTEGER','Days a shaft is idle when switching to this set-up','','day'),
 A('is_allowed','BOOLEAN','Combination allowed in planning and simulation','true','','CONTEXT'),
 A('rule_basis','VARCHAR(120)','Where the rule comes from (project decision, design, placeholder)','','','NONE'),
])
dim('DIM-117','Dim_Sanitation_Method','sanitation method (selectable; seed, substrate, water, crate, frame, surface, pipe, air, waste)','On every new version',[
 N('method_code','VARCHAR(12)','Method code','SD-NAOCL'),
 A('method_name','VARCHAR(50)','Method name','Seed hypochlorite soak','','CONTEXT'),
 A('target_type','VARCHAR(10)','What is treated: SEED, SUBSTRATE, WATER, CRATE, FRAME, SURFACE, PIPE, AIR, WASTE, HOUSE (poultry house turnover)','SEED'),
 A('method_category','VARCHAR(12)','Chemical, thermal, physical, filtration, disposal, none','Chemical'),
 R('agent_material_key','DIM-305','Disinfectant or cleaning agent (empty for thermal, physical or none)'),
 A('standard_concentration_ppm','DECIMAL(10,1)','Standard concentration (SETPOINT)','20000','ppm'),
 A('standard_temp_c','DECIMAL(5,1)','Standard solution, water or steam temperature (SETPOINT)','','degC'),
 A('standard_duration_min','DECIMAL(6,1)','Standard contact time (SETPOINT)','15','min'),
 A('rinse_required','BOOLEAN','Rinse with clean water after treatment','true'),
 A('dry_required','BOOLEAN','Drying required before reuse','false'),
 A('standard_soak_min','DECIMAL(6,1)','Seed soaking time after treatment, 0 = sown dry (SETPOINT)','0','min'),
 A('method_basis','VARCHAR(200)','Source of the standard values or PLACEHOLDER','','','NONE'),
])
dim('DIM-118','Dim_Treatment_Batch','treatment batch of seed or substrate','On every treatment',[
 N('treatment_batch_id','VARCHAR(30)','Batch identifier (target + hub + item + date + serial)','STB-GJ-001-20281003-01'),
 A('target_type','VARCHAR(10)','SEED or SUBSTRATE','SEED'),
 R('seed_lot_key','DIM-103','Seed lot treated (seed batches)'),
 R('substrate_key','DIM-104','Substrate batch treated (substrate batches)'),
 R('method_key','DIM-117','Method used for this batch (selected)','FEATURE'),
 R('location_key','DIM-002','Hub that treated the batch'),
 A('treatment_date','DATE','Treatment date','2028-10-03','','CONTEXT'),
],scd=False)
dim('DIM-119','Dim_Substrate_Mix','substrate mix (materials, depth and volume per crate)','On every new version',[
 N('mix_id','VARCHAR(15)','Mix identifier','MIX-SS-20'),
 A('mix_name','VARCHAR(50)','Mix name','Microgreens 20 mm','','CONTEXT'),
 A('module_type','CHAR(2)','Module family the mix is for (SS or CS)','SS'),
 A('module_class','VARCHAR(5)','Module class the mix is for (SS, CS-03, CS-02, CS-01)','SS'),
 A('depth_mm','DECIMAL(5,1)','Substrate depth in the crate','20','mm'),
 A('volume_l_per_crate','DECIMAL(6,2)','Standard substrate volume per crate','12','L'),
 A('nutrient_preloaded','BOOLEAN','Nutrient for the cycle mixed into the substrate at sowing (CS)','false'),
 R('sterilization_method_key','DIM-117','Substrate sterilization method (selectable)','FEATURE'),
 A('mix_basis','VARCHAR(200)','Source of the values or PLACEHOLDER','','','NONE'),
])
dim('DIM-120','Dim_Substrate_Mix_Component','material share in a substrate mix (bridge)','On every new version',[
 N('mix_component_id','VARCHAR(25)','Component identifier = mix + material','MIX-CS-90-COCO'),
 R('mix_key','DIM-119','Substrate mix'),
 R('material_key','DIM-305','Substrate material (coco peat, perlite, peat moss)'),
 A('share_pct','DECIMAL(5,1)','Share of the mix by volume (components add to 100)','60','%'),
])
dim('DIM-121','Dim_Hygiene_Zone','hygiene zone','On change',[
 N('zone_id','VARCHAR(20)','Zone identifier (facility + zone code)','GJ-01-F01-Z-SOW'),
 R('facility_key','DIM-003','Facility'),
 A('zone_name','VARCHAR(40)','Zone name','Sowing room','','CONTEXT'),
 A('zone_function','VARCHAR(16)','Receipt, pre-treatment, sowing, growing, harvest, washing, packing, waste','Sowing'),
 A('floor_level','INTEGER','Floor','1'),
 A('hygiene_class','VARCHAR(12)','CLEAN, INTERMEDIATE or DIRTY; people and items move only from clean to dirty without a hygiene step','CLEAN'),
 A('gowning_required','BOOLEAN','Gowning and hand wash required to enter','true'),
])
dim('DIM-122','Dim_Poultry_House','poultry house of a free-range laying farm','On change',[
 N('house_id','VARCHAR(16)','House identifier (farm site + house number)','GJ-01-PH-03'),
 R('site_key','DIM-607','Poultry farm site'),
 R('location_key','DIM-002','Hub the farm belongs to'),
 A('house_no','INTEGER','House number 1 to 10 on the ring','3'),
 A('ring_next_house_no','INTEGER','Next house in the counter-clockwise ring (1-6 and 5-10 joined)','2'),
 A('house_role','VARCHAR(12)','LAYING; house 10 takes in pullets, house 1 sends spent hens out','LAYING'),
 A('capacity_birds','INTEGER','Birds the house holds (4,000 to 5,000 per house)','4500','bird'),
 A('width_m','DECIMAL(5,1)','House width','20','m'),
 A('has_range','BOOLEAN','Own fenced free-range plot with trees','true'),
 A('house_basis','VARCHAR(200)','Source of the values or PLACEHOLDER','','','NONE'),
])
dim('DIM-123','Dim_Flock','flock of laying hens raised from chicks on the farm','On change',[
 N('flock_id','VARCHAR(30)','Flock identifier','GJ-01-FL-2028-03'),
 R('site_key','DIM-607','Poultry farm site'),
 A('breed','VARCHAR(30)','Native Korean laying breed, chosen for avian influenza resistance','Korean native','','CONTEXT'),
 A('hatch_date','DATE','Hatch date of the chicks','','','CONTEXT'),
 A('placement_date','DATE','Date placed into house 10 from the rearing line','','','CONTEXT'),
 A('placed_birds','INTEGER','Birds placed','4500','bird'),
 A('planned_depletion_date','DATE','Planned date the spent hens leave from house 1 (PLACEHOLDER)','','','CONTEXT'),
 A('flock_status','VARCHAR(10)','REARING, LAYING, DEPLETED','LAYING'),
],scd=False)
dim('DIM-124','Dim_Product_LOT','product LOT: what one packing run, egg day or fertilizer batch made','On every packing run; release status on change',[
 N('product_lot_id','VARCHAR(25)','Product LOT identifier; the box number is this identifier and a serial number','PL-20261228-GJ-0007'),
 A('lot_type','VARCHAR(12)','PRODUCE, EGG or FERTILIZER','PRODUCE'),
 R('product_key','DIM-010','Product'),
 R('variety_key','DIM-007','Variety, for produce'),
 R('location_key','DIM-002','Hub that made it; it stays the same when boxes move to another hub'),
 R('producer_party_key','DIM-614','Farming corporation that made it and owns it until it is sold or bought by Saessak Holdings Korea'),
 A('packed_date','DATE','Date packed or graded','2026-12-28'),
 A('use_by_date','DATE','Packed date plus the shelf life of the product; empty where the product has none','2027-01-04'),
 A('quantity_packed','INTEGER','Units made: 5 kg boxes, eggs or 20 kg bags','108'),
 A('net_weight_kg','DECIMAL(12,3)','Net weight made','540','kg'),
 A('release_status','VARCHAR(10)','HELD until the inspection result is in, then RELEASED or REJECTED; only RELEASED may be loaded','RELEASED'),
 A('release_ts','TIMESTAMP','Time the status was set (UTC)','','','CONTEXT'),
 R('released_by_key','DIM-014','Who set the status','NONE'),
],scd=False)
dim('DIM-201','Dim_Environmental_Parameter','environmental parameter','On change',[
 N('parameter_code','VARCHAR(10)','Parameter code','TEMP'),
 A('parameter_name','VARCHAR(40)','Temperature, relative humidity, CO2, PPFD, airflow, water temperature; water quality (pH, EC, free chlorine, turbidity); air quality (particulate matter, airborne spores)','Temperature','','CONTEXT'),
 A('standard_unit','VARCHAR(12)','Standard unit for all readings','degC','','CONTEXT'),
 A('physical_min','DECIMAL(10,3)','Lowest physically possible value (outlier check)','','','NONE'),
 A('physical_max','DECIMAL(10,3)','Highest physically possible value (outlier check)','','','NONE'),
])
dim('DIM-202','Dim_Environmental_Setpoint','setpoint version (the only home of target values)','On every new version',[
 N('setpoint_id','VARCHAR(40)','Setpoint identifier','SP-RCP001-DARK-TEMP-v3'),
 R('recipe_key','DIM-102','Recipe version'),
 R('growth_stage_key','DIM-009','Growth stage'),
 R('parameter_key','DIM-201','Parameter'),
 ('target_value','DECIMAL(10,3)','by parameter','ATTR','','Target value; value class SETPOINT','FEATURE','21.0'),
 ('lower_limit','DECIMAL(10,3)','by parameter','ATTR','','Lowest allowed value; value class SETPOINT. With upper_limit it is the range AI control may adjust within; the controller rejects commands outside it','FEATURE','20.0'),
 ('upper_limit','DECIMAL(10,3)','by parameter','ATTR','','Highest allowed value; value class SETPOINT (upper end of the range AI control may adjust within)','FEATURE','22.0'),
])
dim('DIM-203','Dim_Control_Mode','control mode','On change',[
 N('control_mode_code','VARCHAR(8)','AUTO, MANUAL, AI (AI acts only inside the setpoint limits; safety interlocks stay with PLCs and dedicated controllers)','AI'),
 A('control_mode_name','VARCHAR(30)','Automatic, manual, AI control','AI control','','CONTEXT'),
])
dim('DIM-204','Dim_Sensor','sensor','On change and every calibration',[
 N('sensor_id','VARCHAR(50)','Sensor identifier','SN-GJ01-SG01-T01'),
 R('equipment_key','DIM-015','Asset record of the sensor'),
 R('parameter_key','DIM-201','Parameter measured'),
 R('position_key','DIM-005','Position where it is mounted'),
 R('segment_key','DIM-016','Control segment (floor x shaft group) the sensor reads'),
 A('accuracy','DECIMAL(8,3)','Stated accuracy in the parameter unit','0.2','','FEATURE'),
 A('sampling_interval_s','INTEGER','Sampling interval','60','s'),
 A('last_calibration_date','DATE','Last calibration','','','FEATURE'),
 A('calibration_status','VARCHAR(12)','Valid, due, overdue','Valid','','FEATURE'),
])
dim('DIM-205','Dim_Control_Device','control device','On change',[
 N('control_device_id','VARCHAR(50)','Control device identifier','CD-GJ01-SG01-LED'),
 R('equipment_key','DIM-015','Asset record'),
 A('device_type','VARCHAR(20)','HVAC, lighting, nozzle, mist, curtain, lift','Lighting'),
 R('segment_key','DIM-016','Control segment (floor x shaft group) the device controls'),
 A('controlled_zone','VARCHAR(20)','Floor, block and shaft group controlled','L3B1-SG01','','CONTEXT'),
])
dim('DIM-206','Dim_Alarm','alarm type','On change',[
 N('alarm_code','VARCHAR(12)','Alarm code','TEMP-HIGH'),
 A('alarm_name','VARCHAR(40)','Alarm name','Temperature above limit','','CONTEXT'),
 A('severity','VARCHAR(8)','Info, warning, critical','Warning'),
 R('parameter_key','DIM-201','Parameter, if any'),
])
dim('DIM-207','Dim_Maintenance','maintenance type','On change',[
 N('maintenance_code','VARCHAR(10)','Maintenance code','PM-30'),
 A('maintenance_name','VARCHAR(40)','Maintenance name, incl. air filter change and pipe flushing','Monthly preventive check','','CONTEXT'),
 A('is_planned','BOOLEAN','Planned (preventive) or unplanned (repair)','true'),
 A('standard_interval_days','INTEGER','Standard interval','30','day'),
])
dim('DIM-301','Dim_Quality_Standard','quality standard version','On every new version',[
 N('standard_id','VARCHAR(15)','Standard identifier with version','QS-SS-001-v2'),
 R('product_key','DIM-010','Product'),
 A('min_weight_g_per_crate','DECIMAL(8,1)','Minimum harvest weight per crate','','g'),
 A('max_defect_rate_pct','DECIMAL(5,2)','Maximum defect rate','','%'),
 A('target_height_mm','DECIMAL(6,1)','Target plant height','','mm'),
 A('shelf_life_days','INTEGER','Required shelf life','','day'),
])
dim('DIM-302','Dim_Quality_Grade','quality grade','On change',[
 N('grade_code','VARCHAR(4)','Grade code','A'),
 A('grade_name','VARCHAR(20)','Grade name','Premium','','CONTEXT'),
 A('grade_rank','INTEGER','1 = best','1'),
 A('is_sellable','BOOLEAN','Grade can be sold as product','true'),
])
dim('DIM-303','Dim_Defect_Type','defect type','On change',[
 N('defect_code','VARCHAR(10)','Defect or hazard code','MOLD'),
 A('defect_name','VARCHAR(40)','Defect or hazard name','Mould','','CONTEXT'),
 A('defect_category','VARCHAR(20)','Disease, discoloration, physical, foreign matter','Disease'),
 A('severity','VARCHAR(8)','Minor, major, critical','Critical'),
 A('hazard_group','VARCHAR(24)','Produce defect, indicator organism, pathogen, airborne, pest, physical','Produce defect'),
 A('action_limit','DECIMAL(10,2)','Result at or above which action is taken (PLACEHOLDER; quality director sets)','',''),
 A('limit_unit','VARCHAR(16)','Unit of the limit (log CFU/g, CFU/m3, count, detected)','','','CONTEXT'),
])
dim('DIM-304','Dim_Resource_Type','resource type','On change',[
 N('resource_code','VARCHAR(10)','Resource code','WATER'),
 A('resource_name','VARCHAR(30)','Water, seed, energy, substrate, packaging','Water','','CONTEXT'),
 A('standard_unit','VARCHAR(10)','Standard unit','m3','','CONTEXT'),
])
dim('DIM-305','Dim_Material','material','On change',[
 N('material_id','VARCHAR(15)','Material identifier','MAT-BOX-5KG'),
 A('material_name','VARCHAR(50)','Material name','5 kg paper box','','CONTEXT'),
 A('material_category','VARCHAR(20)','Crate, box, label, cleaning, substrate, disinfectant, spare part, food ingredient, poultry feed, bedding, chick, fertilizer input, packaging','Box'),
 A('specification','VARCHAR(80)','Specification','','','CONTEXT'),
 R('supplier_key','DIM-012','Main supplier'),
 A('storage_zone','VARCHAR(10)','MEAT, SEAFOOD, CHILLED, SPROUT, LEAFY, FRUIT, DRY, FROZEN, FARM; kept apart in every store room','DRY','','CONTEXT'),
 R('regional_material_key','DIM-609','Regional raw material it is bought as, if any'),
 A('purchase_unit','VARCHAR(8)','Unit it is bought and stocked in','kg','','CONTEXT'),
])
dim('DIM-306','Dim_Energy_Type','energy type','On change',[
 N('energy_code','VARCHAR(10)','Energy code','ELEC-GRID'),
 A('energy_name','VARCHAR(30)','Grid electricity, on-site solar, heating, cooling','Grid electricity','','CONTEXT'),
 A('standard_unit','VARCHAR(8)','Standard unit','kWh','','CONTEXT'),
 A('is_renewable','BOOLEAN','Renewable source','false'),
])
dim('DIM-307','Dim_Cost_Category','cost category','On change',[
 N('cost_category_code','VARCHAR(10)','Cost category code','LAB-DIR'),
 A('cost_category_name','VARCHAR(60)','Cost category name','Direct labour','','CONTEXT'),
 A('cost_group','VARCHAR(20)','Labour, materials, energy, logistics, overhead','Labour'),
 A('is_direct','BOOLEAN','Direct or allocated cost','true'),
])
dim('DIM-308','Dim_Labor_Cost_Group','labour cost group (who works, for which entity, and which product cost carries it)','On change',[
 N('labor_group_code','VARCHAR(10)','Labour cost group code','SSCREW'),
 A('labor_group_name','VARCHAR(100)','Labour cost group name','Microgreens sowing and harvest crews','','CONTEXT'),
 A('employer_type','VARCHAR(20)','PRODUCTION_COMPANY, KOREA or HOLDING: the entity that pays these people','PRODUCTION_COMPANY'),
 A('org_level','VARCHAR(12)','HUB (one hub), MULTI_HUB (several hubs), COUNTRY, GROUP','HUB'),
 A('business_division','VARCHAR(16)','Division of the employer the people work for. Farming corporation: CROPS, LIVESTOCK, FERTILIZER, SHARED. Saessak Holdings Korea: DISTRIBUTION, STORES, FOOD_PROCESSING, SHARED','CROPS'),
 A('cost_layer','VARCHAR(20)','1 HUB_CREW, 2 HUB_SHARED, 3 PRODUCTION_MGMT, 4 SALES_DELIVERY, 5 KITCHEN_STORE, 6 FARM_BYPRODUCT, 7 HOLDING','1 HUB_CREW'),
 A('cost_object','VARCHAR(20)','What the cost is charged to: MICROGREENS, LEAFY, ALL_CROPS, EGGS, FERTILIZER, SALES, STORE, GROUP','MICROGREENS'),
 A('allocation_driver','VARCHAR(40)','How a shared cost is split: direct, crates harvested, kg sold, hubs managed','Direct'),
 A('headcount_driver','VARCHAR(40)','What the plan headcount is counted per: SS set, CS module, hub, store type, country','SS set'),
 A('group_basis','VARCHAR(120)','Source of the grouping, or NOT SET when the headcount is not decided','Gongju staffing plan 2026-11-17','','NONE'),
])
dim('DIM-401','Dim_Processing_Operation','processing operation','On change',[
 N('processing_op_code','VARCHAR(10)','Processing operation code','PACK'),
 A('processing_op_name','VARCHAR(50)','Sorting, washing, packing, processing','Packing','','CONTEXT'),
 A('standard_minutes','DECIMAL(6,2)','Standard time per box','','min'),
])
dim('DIM-402','Dim_Packaging','packaging','On change',[
 N('packaging_id','VARCHAR(12)','Packaging identifier','PKG-5KG'),
 A('packaging_type','VARCHAR(30)','5 kg paper box by variety, retail pack','5 kg paper box'),
 A('net_weight_kg','DECIMAL(8,3)','Net weight per pack','5.000','kg'),
 R('material_key','DIM-305','Material used'),
 A('is_returnable','BOOLEAN','Box is collected back (false for paper boxes)','false','','CONTEXT'),
])
dim('DIM-403','Dim_Warehouse','warehouse','On change',[
 N('warehouse_id','VARCHAR(20)','Warehouse identifier','WH-GJ01-SHIP'),
 R('site_key','DIM-607','Site of the warehouse'),
 R('legal_entity_key','DIM-606','Owning entity'),
 A('warehouse_type','VARCHAR(30)','Shipping warehouse, logistics center, cold store','Shipping warehouse'),
 A('temperature_zone','VARCHAR(12)','Chilled, ambient, bread','Chilled'),
 A('capacity_pallets','INTEGER','Capacity','','pallet'),
 A('segregation_group','VARCHAR(12)','FRESH (sprouts, kitchen products, eggs), BREAD, INGREDIENT, FARM_INPUT: groups never share a zone, dock or vehicle','FRESH'),
 A('handling_mode','VARCHAR(12)','MANUAL, AMR (autonomous mobile robots) or MIXED','MIXED'),
 A('dock_count','INTEGER','Loading docks (PLACEHOLDER)','4','dock'),
])
dim('DIM-404','Dim_Transportation','vehicle','On change',[
 N('vehicle_id','VARCHAR(12)','Vehicle identifier','VH-GJ-07'),
 A('vehicle_type','VARCHAR(40)','Truck size and type','1-ton refrigerated'),
 A('is_refrigerated','BOOLEAN','Refrigerated vehicle','true'),
 A('dedicated_use','VARCHAR(12)','Fresh produce or bread (never mixed in one vehicle)','Fresh'),
 A('capacity_kg','DECIMAL(8,1)','Load capacity','','kg'),
 R('legal_entity_key','DIM-606','Owning or contracting entity'),
])
dim('DIM-405','Dim_Distribution_Channel','distribution channel','On change',[
 N('distribution_channel_code','VARCHAR(10)','Channel code','DIRECT'),
 A('distribution_channel_name','VARCHAR(80)','Direct delivery, via logistics center, other','Direct delivery','','CONTEXT'),
])
dim('DIM-406','Dim_Sales_Channel','sales channel','On change',[
 N('sales_channel_code','VARCHAR(10)','Channel code','STORE'),
 A('sales_channel_name','VARCHAR(30)','Own store, canteen, restaurant, delivery-only market, online (homepage)','Own store','','CONTEXT'),
])
dim('DIM-407','Dim_Order_Type','order type','On change',[
 N('order_type_code','VARCHAR(10)','Order type code','STD'),
 A('order_type_name','VARCHAR(30)','Standard, standing order, urgent, intercompany','Standing order','','CONTEXT'),
])
dim('DIM-408','Dim_Market','market','On change',[
 N('market_id','VARCHAR(12)','Market identifier','MKT-SA-GJ'),
 R('service_area_key','DIM-602','Service area (empty for delivery-only markets)'),
 A('market_type','VARCHAR(20)','Service area market or delivery-only market (for example Seoul)','Service area market'),
 A('population','INTEGER','Resident population','2040000','person'),
 A('population_ref_date','DATE','Date of the population figure','2026-10-31','','CONTEXT'),
])
dim('DIM-409','Dim_Price','price list entry','On every price change',[
 N('price_id','VARCHAR(40)','Price identifier','PR-PRD001-IC-2027'),
 R('product_key','DIM-010','Product'),
 A('price_type','VARCHAR(20)','List, contract, intercompany, feed-use','Intercompany'),
 A('unit_price_local','DECIMAL(14,2)','Price per unit in local currency','','local currency'),
 A('currency_code','CHAR(3)','ISO currency code','KRW','','CONTEXT'),
 A('unit_price_usd','DECIMAL(14,4)','Price per unit in USD at the rate of the effective date','','USD'),
 A('effective_from','DATE','Price valid from','','','CONTEXT'),
])
dim('DIM-410','Dim_Menu_Item','menu item sold at the store POS (point of sale)','On change',[
 N('menu_item_id','VARCHAR(16)','Menu item identifier','MN-EV-BIB'),
 A('menu_item_name','VARCHAR(60)','Menu item name','Sprout bibimbap','','CONTEXT'),
 A('sales_line','VARCHAR(12)','Hansaedam line: EVERYDAY, PREMIUM, BREAD, BUFFET, CAFE, EGG','EVERYDAY'),
 A('menu_category','VARCHAR(16)','Bibimbap, salad, topping, bread, buffet cover, drink, retail egg','Bibimbap'),
 A('list_price_local','DECIMAL(10,0)','List price (KRW)','5000','KRW'),
 R('recipe_bom_key','DIM-411','Recipe that makes one unit'),
 A('is_event_item','BOOLEAN','Opening-event or rotation item','false'),
 A('price_basis','VARCHAR(120)','Source of the price or PLACEHOLDER','','','NONE'),
])
dim('DIM-411','Dim_Recipe_BOM','recipe or bill of materials (BOM) for one output','On every new version',[
 N('bom_id','VARCHAR(20)','Recipe identifier','BOM-MN-EV-BIB'),
 A('output_type','VARCHAR(20)','MENU_ITEM (made in the store) or KITCHEN_PRODUCT (made in the central kitchen or bakery)','MENU_ITEM'),
 R('output_product_key','DIM-010','Kitchen or bakery product made (KITCHEN_PRODUCT only)'),
 A('producing_site_type','VARCHAR(20)','Store, central kitchen, bakery','Store','','CONTEXT'),
 A('output_qty','DECIMAL(10,3)','Output of one recipe run','1','by unit'),
 A('output_unit','VARCHAR(8)','Unit of the output','portion','','CONTEXT'),
 A('standard_yield_pct','DECIMAL(5,1)','Expected yield of the inputs (SETPOINT)','95','%'),
 A('bom_basis','VARCHAR(120)','Source of the quantities or PLACEHOLDER','','','NONE'),
])
dim('DIM-412','Dim_BOM_Component','component line of a recipe (bridge)','On every new version',[
 N('bom_component_id','VARCHAR(30)','Component identifier = recipe + line','BOM-MN-EV-BIB-03'),
 R('bom_key','DIM-411','Recipe'),
 A('component_type','VARCHAR(10)','PRODUCT (own sprouts, eggs, kitchen products) or MATERIAL (purchased ingredient)','PRODUCT'),
 R('product_key','DIM-010','Own product used'),
 R('material_key','DIM-305','Purchased ingredient used'),
 A('qty_per_output','DECIMAL(10,4)','Quantity per one output unit (SETPOINT)','0.060','by unit'),
 A('component_unit','VARCHAR(8)','kg, each, L','kg','','CONTEXT'),
 A('is_sprout','BOOLEAN','Own sprouts or leafy greens: used to turn POS sales back into demand by variety','true'),
])
dim('DIM-413','Dim_Supply_Agreement','direct supply agreement with a canteen, caterer or restaurant','On change',[
 N('agreement_id','VARCHAR(16)','Agreement identifier','AGR-GJ-0012'),
 R('customer_key','DIM-013','Customer supplied directly'),
 A('agreement_stage','VARCHAR(12)','TASTING (free tasting), DIRECT (regular supply), ENDED','DIRECT'),
 R('recipe_bom_key','DIM-411','Recipe provided with the supply (sprout bibimbap, sauces, salad)'),
 A('weekly_volume_kg','DECIMAL(10,1)','Agreed weekly volume','40','kg'),
 A('start_date','DATE','Start of the stage','','','CONTEXT'),
 A('price_basis','VARCHAR(20)','Price list used','Customer list','','CONTEXT'),
])
dim('DIM-414','Dim_Storage_Location','zone or slot inside a warehouse or logistics center','On change',[
 N('storage_location_id','VARCHAR(40)','Storage location identifier = warehouse + zone + slot','WH-GJ-LC-PICK-01'),
 R('warehouse_key','DIM-403','Warehouse or logistics center'),
 A('zone_code','VARCHAR(12)','RECEIVE, STORE, PICK, STAGE, DISPATCH','PICK'),
 A('location_type','VARCHAR(20)','Receiving dock, storage rack, pick face, staging lane, dispatch dock','Pick face'),
 A('temperature_zone','VARCHAR(12)','Chilled, ambient, bread, frozen','Chilled'),
 A('handling_mode','VARCHAR(12)','MANUAL or AMR','AMR'),
 A('capacity_pallets','INTEGER','Capacity (PLACEHOLDER)','','pallet'),
 A('location_basis','VARCHAR(120)','Source of the layout or PLACEHOLDER','','','NONE'),
])
dim('DIM-415','Dim_Delivery_Wave','planned delivery wave of a logistics center (distribution operating plan)','On every plan change',[
 N('wave_id','VARCHAR(24)','Wave identifier = logistics center + group + number','WV-GJ-FRESH-1'),
 R('warehouse_key','DIM-403','Logistics center the wave leaves from'),
 R('service_area_key','DIM-602','Service area served'),
 A('segregation_group','VARCHAR(12)','FRESH or BREAD (never in the same wave or vehicle)','FRESH'),
 A('customer_scope','VARCHAR(60)','Own stores, direct supply (canteens, restaurants), kitchen and bakery, farms','Own stores and direct supply'),
 A('order_cutoff_time','TIME','Orders after this time go to the next wave','15:00'),
 A('pick_start_time','TIME','Picking starts','02:00'),
 A('dispatch_time','TIME','Vehicles leave','06:00'),
 A('latest_arrival_time','TIME','Promised latest arrival','09:00'),
 A('days_of_week','VARCHAR(20)','Days the wave runs','Daily'),
 A('vehicle_use','VARCHAR(12)','Fresh or Bread vehicles (DIM-404 dedicated_use)','Fresh'),
 A('plan_basis','VARCHAR(120)','Source of the times or PLACEHOLDER','','','NONE'),
])
dim('DIM-501','Dim_AI_Model','AI model version','On every new version',[
 N('model_id','VARCHAR(20)','Model identifier with version','MDL-YIELD-v1.0'),
 A('model_name','VARCHAR(50)','Model name','LOT yield predictor','','CONTEXT'),
 R('prediction_type_key','DIM-502','What the model predicts or decides'),
 A('algorithm','VARCHAR(40)','Algorithm family','Gradient boosting','','CONTEXT'),
 A('training_data_from','DATE','Start of training data','','','CONTEXT'),
 A('training_data_to','DATE','End of training data','','','CONTEXT'),
 A('training_dataset_id','VARCHAR(30)','Frozen training dataset reference','','','CONTEXT'),
 A('model_status','VARCHAR(12)','Development, shadow, production, retired','Shadow','','CONTEXT'),
])
dim('DIM-502','Dim_Prediction_Type','prediction type','On change',[
 N('prediction_type_code','VARCHAR(12)','Prediction type code','YIELD'),
 A('prediction_type_name','VARCHAR(30)','Demand, growth, quality, yield, contamination risk','Yield','','CONTEXT'),
 A('target_field_id','VARCHAR(16)','Field ID of the actual value the prediction is compared with','FACT-009-F09','','CONTEXT'),
 A('standard_horizon_days','INTEGER','Usual forecast horizon','9','day'),
 A('domain_area','VARCHAR(20)','Production, logistics center, distribution, kitchen and bakery, store, purchasing, poultry, fertilizer','Production','','CONTEXT'),
])
dim('DIM-503','Dim_Optimization_Target','optimization target','On change',[
 N('optimization_code','VARCHAR(10)','Target code','COST'),
 A('optimization_name','VARCHAR(30)','Quality, cost, output, energy','Cost','','CONTEXT'),
 A('direction','VARCHAR(4)','MIN or MAX','MIN','','CONTEXT'),
])
dim('DIM-504','Dim_Decision_Type','decision type','On change',[
 N('decision_type_code','VARCHAR(12)','Decision type code','ALLOC'),
 A('decision_type_name','VARCHAR(40)','Production allocation, environment adjustment, shipment, inter-hub transfer','Production allocation','','CONTEXT'),
 A('requires_human_approval','BOOLEAN','A person must approve before execution','true','','CONTEXT'),
 A('domain_area','VARCHAR(20)','Production, logistics center, distribution, kitchen and bakery, store, purchasing, poultry, fertilizer','Production','','CONTEXT'),
 A('executor_layer','VARCHAR(30)','Layer that carries the decision out: HUMAN, TASK_PLANNING (orchestration), PHYSICAL_AI (robots, lifts, AMR), CONTROL (controllers within set ranges)','TASK_PLANNING','','CONTEXT'),
 A('safety_boundary','VARCHAR(120)','What the AI cannot override (safety stops, interlocks, food safety holds)','','','CONTEXT'),
])
dim('DIM-505','Dim_Confidence_Level','confidence band','On change',[
 N('confidence_band_code','VARCHAR(4)','Band code','HIGH'),
 A('lower_bound_pct','DECIMAL(5,2)','Lower bound of the band','80','%'),
 A('upper_bound_pct','DECIMAL(5,2)','Upper bound of the band','100','%'),
])
dim('DIM-506','Dim_Model_Execution','model run','Every model run',[
 N('run_id','VARCHAR(30)','Model run identifier','RUN-20261220-0300-YIELD'),
 R('model_key','DIM-501','Model version run'),
 A('run_ts','TIMESTAMP','Run start time (UTC)','','','CONTEXT'),
 A('input_cutoff_ts','TIMESTAMP','Latest data time the run could see (prevents leakage)','','','CONTEXT'),
 A('code_version','VARCHAR(40)','Code version used','','','NONE'),
 A('run_status','VARCHAR(12)','Succeeded, failed, partial','Succeeded','','NONE'),
],scd=False)
dim('DIM-601','Dim_Axis','hub axis','On change',[
 N('axis_id','VARCHAR(5)','Axis identifier','AX-W'),
 A('axis_name','VARCHAR(20)','West axis or East axis','West axis','','CONTEXT'),
 A('hub_sequence','VARCHAR(80)','Hubs in order along the axis','PJ-01, HS-01, GJ-01, NW-01','','CONTEXT'),
])
dim('DIM-602','Dim_Service_Area','service area','On change',[
 N('service_area_id','VARCHAR(8)','Service area identifier','SA-GJ'),
 A('service_area_name','VARCHAR(40)','Service area name','Gongju service area','','CONTEXT'),
 A('supplying_hub_id','VARCHAR(8)','Hub that supplies the area','GJ-01','','CONTEXT'),
 R('axis_key','DIM-601','Axis'),
 A('cities','VARCHAR(200)','Cities and counties included','Gongju, Sejong, Daejeon, Nonsan','','CONTEXT'),
 A('population','INTEGER','Resident population','2040000','person'),
 A('population_ref_date','DATE','Date of the population figure','2026-10-31','','CONTEXT'),
])
dim('DIM-603','Dim_Delivery_Line','delivery line','On change',[
 N('delivery_line_id','VARCHAR(12)','Delivery line identifier','SA-GJ-DL1'),
 R('service_area_key','DIM-602','Service area'),
 A('line_no','INTEGER','Line number, from 1 per hub','1'),
 A('cities_served','VARCHAR(120)','Cities on the line','Daejeon','','CONTEXT'),
 A('route_km','DECIMAL(7,1)','Route length','','km'),
])
dim('DIM-604','Dim_Hub_Grade','hub grade','On change',[
 N('hub_grade_code','CHAR(1)','Grade A to D','A'),
 A('population_min','INTEGER','Lower bound of service-area population (minus 15%)','1700000','person'),
 A('population_max','INTEGER','Upper bound of service-area population (plus 15%)','2300000','person'),
 A('module_sets','INTEGER','SS and CS module sets (SS 16 x 20 plus CS 16 x 10 per set)','1','set'),
])
dim('DIM-605','Dim_Hub_Relationship','hub relationship','On change',[
 N('relationship_id','VARCHAR(16)','Relationship identifier','REL-GJ01-NW01'),
 R('hub_a_key','DIM-002','First hub'),
 R('hub_b_key','DIM-002','Second hub'),
 A('relationship_type','VARCHAR(20)','Volume complement','Volume complement'),
])
dim('DIM-606','Dim_Legal_Entity','legal entity','On change',[
 N('entity_id','VARCHAR(20)','Entity identifier','ENT-KR-SALES'),
 A('entity_name','VARCHAR(80)','Entity name','Saessak Holdings Korea','','CONTEXT'),
 A('entity_type','VARCHAR(60)','Holding company, operating company, agricultural production corporation','Operating company'),
 A('country_code','CHAR(3)','Country of registration','KOR','','CONTEXT'),
 A('parent_entity_id','VARCHAR(20)','Parent entity','ENT-UK-HOLD','','CONTEXT'),
 A('parent_ownership_pct','DECIMAL(5,2)','Share held by the parent','100','%','CONTEXT'),
 A('functional_currency','CHAR(3)','Currency of the books','KRW','','CONTEXT'),
])
dim('DIM-607','Dim_Site','site (parcel and use)','On change',[
 N('site_id','VARCHAR(14)','Site identifier','SITE-GJ01-LC'),
 A('site_type','VARCHAR(30)','Production hub, shipping warehouse, logistics center, central kitchen, bakery, store, office','Logistics center'),
 R('legal_entity_key','DIM-606','Entity that owns the parcel'),
 R('location_key','DIM-002','Hub location nearby'),
 A('business_division','VARCHAR(16)','Division that runs the site, same names as DIM-308 and FACT-047. Farming corporation: CROPS, LIVESTOCK, FERTILIZER. Saessak Holdings Korea: DISTRIBUTION, STORES, FOOD_PROCESSING, SHARED','DISTRIBUTION'),
 A('parcel_id','VARCHAR(30)','Land parcel reference','','','NONE'),
 A('site_area_m2','DECIMAL(10,1)','Site area','','m2'),
])
dim('DIM-608','Dim_Store','store','On change',[
 N('store_id','VARCHAR(12)','Store identifier','STR-DJ-001'),
 R('site_key','DIM-607','Site of the store'),
 R('service_area_key','DIM-602','Service area'),
 A('store_type','VARCHAR(20)','Everyday, Premium, Buffet (Hansaedam lines); proposal pending the food director','Everyday'),
 A('has_bread_counter','BOOLEAN','Hansaedam Bread counter in the same building (Everyday stores)','true'),
 A('seats','INTEGER','Seats (PLACEHOLDER)','40'),
 A('opening_date','DATE','Opening date','','','CONTEXT'),
])
dim('DIM-609','Dim_Regional_Material','regional raw material','On change',[
 N('regional_material_code','VARCHAR(12)','Material code','RM-HANWOO'),
 A('material_name','VARCHAR(40)','Hanwoo beef, kimchi, chili powder, salmon','Hanwoo beef','','CONTEXT'),
 R('origin_location_key','DIM-002','Hub where the material is sourced'),
 A('standard_unit','VARCHAR(8)','Standard unit','kg','','CONTEXT'),
])
dim('DIM-610','Dim_Transaction_Type','intercompany transaction type','On change',[
 N('transaction_type_code','VARCHAR(10)','Transaction type code','FEED'),
 A('transaction_type_name','VARCHAR(40)','Consigned sale, commission, produce or eggs bought for own use, unsold goods returned, feed-use sale, material transfer, service charge (production management by Saessak Holdings Korea)','Feed-use sale','','CONTEXT'),
])

dim('DIM-611','Dim_Funding_Stage','funding stage','On change',[
 N('funding_stage_code','VARCHAR(12)','Funding stage code','SEED'),
 A('funding_stage_name','VARCHAR(40)','Funding stage name','Seed','','CONTEXT'),
 A('sequence_no','INTEGER','Order of the stages','2'),
 A('stage_status','VARCHAR(12)','Planned, open, closed, spent','Planned','','CONTEXT'),
 A('purpose','VARCHAR(200)','What the stage pays for; kept in the internal system, empty in public files','','','NONE'),
])
dim('DIM-612','Dim_Asset','asset in the asset register (land, building, equipment, vehicle, intangible)','On change',[
 N('asset_id','VARCHAR(24)','Asset identifier','AST-GJ01-BLDG'),
 A('asset_name','VARCHAR(80)','Asset name','Gongju production building','','CONTEXT'),
 A('asset_class','VARCHAR(20)','LAND, BUILDING, EQUIPMENT, VEHICLE, INTANGIBLE, CONSTRUCTION (not in service yet)','BUILDING'),
 R('legal_entity_key','DIM-606','Entity that owns the asset'),
 R('location_key','DIM-002','Hub the asset serves'),
 R('site_key','DIM-607','Site (parcel) the asset stands on'),
 R('facility_key','DIM-003','Facility, if it belongs to one'),
 R('equipment_key','DIM-015','Equipment record, when the asset is one machine'),
 A('in_service_date','DATE','Date depreciation starts; empty while under construction','','','CONTEXT'),
 A('useful_life_years','INTEGER','Useful life; empty for land','40','year'),
 A('depreciation_method','VARCHAR(20)','Straight-line, or None for land','Straight-line','','CONTEXT'),
 A('life_basis','VARCHAR(120)','Source of the useful life, or PLACEHOLDER','','','NONE'),
 A('asset_status','VARCHAR(12)','Planned, construction, in service, disposed','Planned','','CONTEXT'),
])
dim('DIM-613','Dim_Account','management account (group chart of accounts)','On change',[
 N('account_code','VARCHAR(12)','Management account code, the same in every entity and country','PL-LAB-CREW'),
 A('account_name','VARCHAR(60)','Account name','Labour: hub crews','','CONTEXT'),
 A('statement','VARCHAR(12)','PROFIT_LOSS, BALANCE or CASH_FLOW','PROFIT_LOSS'),
 A('account_group','VARCHAR(30)','Line of the management report the account rolls up to','Production cost'),
 A('sign','INTEGER','1 adds to profit or assets, -1 subtracts','-1','','CONTEXT'),
 A('source_tables','VARCHAR(80)','Facts the monthly close reads for this account','FACT-015, FACT-043','','NONE'),
 A('eliminated_in_group','BOOLEAN','Sales between group entities, removed in the consolidated report','false','','CONTEXT'),
 A('external_account_code','VARCHAR(20)','Account number in the outside ledger of the tax accountant; empty until one is connected','','','NONE'),
])

dim('DIM-614','Dim_Party','party: whoever owns, holds or receives a record','On change',[
 N('party_id','VARCHAR(40)','Party identifier: the entity, store, site, customer or supplier identifier','ENT-APC-GJ'),
 A('party_type','VARCHAR(12)','HOLDINGS, KOREA, APC (farming corporation), SITE, STORE, CUSTOMER, SUPPLIER','APC'),
 R('parent_party_key','DIM-614','Company that runs the site or store, or owns the company'),
 R('legal_entity_key','DIM-606','Filled when the party is a company'),
 R('site_key','DIM-607','Filled when the party is a site or a store'),
 R('store_key','DIM-608','Filled when the party is a store'),
 R('customer_key','DIM-013','Filled when the party is a customer, also for our own stores, kitchens and bakeries'),
 R('supplier_key','DIM-012','Filled when the party is a supplier'),
])

# ---------------- Facts ----------------
# field tuple: (name, type, unit, role, ref, value_class, description, ai, example)
F = []
def fact(fid, table, grain, freq, fields):
    F.append(dict(id=fid, table=table, grain=grain, freq=freq, fields=fields))
fk = lambda n, ref, d, ai='CONTEXT': (n, 'BIGINT', '', 'FK', ref, 'ID', d, ai, '')
dk = lambda d='Date of the record': ('date_key','INTEGER','','FK','DIM-001','ID',d,'CONTEXT','20261219')
ts = lambda n='event_ts', d='Exact time of the record (UTC; shown in KST, Korea Standard Time)': (n,'TIMESTAMP','','ATTR','','CONTEXT',d,'CONTEXT','')
nk = lambda n, d, ex='', L=30: (n,f'VARCHAR({L})','','NK','','ID',d,'KEY',ex)
m = lambda n, t, u, vc, d, ai='FEATURE', ex='': (n,t,u,'MEASURE','',vc,d,ai,ex)
c = lambda n, t, d, ex='', ai='CONTEXT': (n,t,'','ATTR','','CONTEXT',d,ai,ex)

fact('FACT-001','Fact_Production_Plan','One plan line per module, variety, plan date and plan version','Daily (plan run)',[
 dk('Planned production date'), nk('plan_version','Plan version; earlier versions are kept','PLAN-20261220-01'),
 fk('location_key','DIM-002','Hub'), fk('module_key','DIM-004','Module'), fk('crop_key','DIM-006','Crop'),
 fk('variety_key','DIM-007','Variety'), fk('product_key','DIM-010','Product'),
 fk('operating_profile_key','DIM-110','Operating profile'), fk('shaft_configuration_key','DIM-113','Shaft set-up planned','FEATURE'),
 m('planned_rows','INTEGER','row','PLANNED','Rows allocated to the variety'),
 m('planned_crates','INTEGER','crate','PLANNED','Crates to sow'),
 m('planned_output_kg','DECIMAL(12,3)','kg','PLANNED','Planned harvest weight'),
 ('source_decision_id','VARCHAR(40)','','FK','FACT-018','ID','AI decision the plan came from, if any','CONTEXT',''),
 c('request_id','VARCHAR(40)','Production request the plan answers (FACT-048)','REQ-20261220-GJ-V-001','KEY'),
])
fact('FACT-002','Fact_Production_Event','One event on one LOT','Per event',[
 dk(), ts(), fk('lot_key','DIM-008','Production LOT'), fk('module_key','DIM-004','Module'),
 fk('position_key','DIM-005','Position (column, row, shaft)'), fk('crop_key','DIM-006','Crop'), fk('variety_key','DIM-007','Variety'),
 fk('process_key','DIM-101','Process step'), fk('operation_key','DIM-105','Work operation'),
 fk('employee_key','DIM-014','Operator','NONE'), fk('equipment_key','DIM-015','Equipment used'),
 c('harvest_unit_id','VARCHAR(40)','Harvest unit: the 8, 3, 2 or 1 crates that move and are harvested together (shaft + date + step)','SH-0312-20261228-1','KEY'),
 c('crate_barcode','VARCHAR(30)','Crate (tray) barcode; crates move, so they are recorded here, not in a dimension','CR-000918','KEY'),
 c('tier_no','INTEGER','Tier the crate is on at the event','72'),
 m('crate_count','INTEGER','crate','OBSERVED','Crates handled in the event'),
 m('seed_input_g','DECIMAL(10,2)','g','MEASURED','Seed weight put in (seed input events only)'),
 fk('production_status_key','DIM-106','LOT status after the event'),
])
fact('FACT-003','Fact_Growth_Observation','One observation of one LOT at one time and position','Per observation (proposed daily per LOT)',[
 dk(), ts(), fk('lot_key','DIM-008','Production LOT'), fk('module_key','DIM-004','Module'),
 fk('position_key','DIM-005','Position observed'), fk('growth_stage_key','DIM-009','Growth stage'),
 fk('recipe_key','DIM-102','Recipe version'), fk('variety_key','DIM-007','Variety'),
 m('days_after_sowing','INTEGER','day','DERIVED','Days since sowing'),
 m('canopy_height_mm','DECIMAL(6,1)','mm','MEASURED','Average plant height'),
 m('germination_rate_pct','DECIMAL(5,2)','%','MEASURED','Share of seeds germinated'),
 m('sample_fresh_weight_g','DECIMAL(8,2)','g','MEASURED','Fresh weight of a standard sample'),
 m('color_index','DECIMAL(6,3)','index','MEASURED','Colour index from image analysis'),
 c('observation_method','VARCHAR(10)','Camera or manual','Camera'),
 c('image_ref','VARCHAR(200)','Link to the stored image','','NONE'),
])
fact('FACT-004','Fact_Environment','One sensor reading of one parameter','Sensor interval (proposed 60 s raw in the time-series store; hourly aggregate in the warehouse)',[
 dk(), ts('reading_ts','Time of the reading (UTC)'), fk('location_key','DIM-002','Hub'), fk('module_key','DIM-004','Module'),
 fk('position_key','DIM-005','Position (carries the shaft group)'), fk('segment_key','DIM-016','Control segment (floor x shaft group)'), fk('sensor_key','DIM-204','Sensor'),
 fk('parameter_key','DIM-201','Parameter'),
 m('actual_value','DECIMAL(10,3)','by parameter','MEASURED','Measured value only; setpoints are never stored here'),
 c('unit','VARCHAR(12)','Unit of the value (must match the parameter standard unit)','degC'),
 c('aggregation_level','VARCHAR(8)','RAW, HOUR or DAY','HOUR'),
 m('sample_count','INTEGER','count','DERIVED','Readings behind an aggregate row'),
])
fact('FACT-005','Fact_Control_Event','One control command and its result','Per command',[
 dk(), ts('command_ts','Time the command was sent'), fk('module_key','DIM-004','Module'),
 fk('position_key','DIM-005','Shaft group controlled'), fk('segment_key','DIM-016','Control segment (floor x shaft group)'), fk('parameter_key','DIM-201','Parameter'),
 ('setpoint_key','BIGINT','','FK','DIM-202','SETPOINT_REF','Setpoint in force; the value itself stays in DIM-202','FEATURE',''),
 fk('control_device_key','DIM-205','Device'), fk('control_mode_key','DIM-203','Auto, manual or AI'),
 fk('alarm_key','DIM-206','Alarm that triggered the command, if any'),
 ('decision_id','VARCHAR(40)','','FK','FACT-018','ID','AI decision behind the command, if any','CONTEXT',''),
 m('command_value','DECIMAL(10,3)','by device','COMMAND','Value sent to the device (for example fan speed %)'),
 c('execution_status','VARCHAR(12)','Executed, Rejected (outside the allowed range or blocked by a safety interlock in the PLC or controller), Failed, Timed out','Executed'),
 m('executed_value','DECIMAL(10,3)','by device','CONTROL_RESULT','Value the device reports it reached'),
 m('response_time_s','DECIMAL(8,2)','s','CONTROL_RESULT','Time from command to execution'),
])
fact('FACT-006','Fact_Resource_Consumption','One resource use per module (or LOT) per metering period','Meter interval (proposed hourly); daily load',[
 dk('Day of the period'), ts('period_start_ts','Start of the metering period'), ts('period_end_ts','End of the metering period'),
 fk('location_key','DIM-002','Hub'), fk('module_key','DIM-004','Module'), fk('lot_key','DIM-008','LOT, when use can be tied to one'),
 fk('resource_type_key','DIM-304','Resource'), fk('energy_type_key','DIM-306','Energy type (energy rows)'),
 fk('material_key','DIM-305','Material (material rows)'), fk('supplier_key','DIM-012','Supplier'), fk('cost_category_key','DIM-307','Cost category'),
 m('quantity','DECIMAL(14,3)','by resource','MEASURED','Quantity used'),
 c('unit','VARCHAR(8)','Unit of the quantity','kWh'),
 c('metering_method','VARCHAR(10)','METERED or ALLOCATED','METERED'),
])
fact('FACT-007','Fact_Equipment_Status','One status period or maintenance job of one asset','Per status change',[
 dk(), ts('status_start_ts','Status start'), ts('status_end_ts','Status end'),
 fk('equipment_key','DIM-015','Asset'), fk('facility_key','DIM-003','Facility'), fk('module_key','DIM-004','Module'),
 fk('maintenance_key','DIM-207','Maintenance type, if a maintenance job'), fk('alarm_key','DIM-206','Alarm, if any'),
 c('status_code','VARCHAR(10)','Running, idle, fault, maintenance','Running','FEATURE'),
 m('run_hours','DECIMAL(10,2)','h','MEASURED','Operating hours in the period'),
 m('downtime_min','DECIMAL(10,1)','min','MEASURED','Unplanned downtime'),
 c('failure_code','VARCHAR(12)','Failure code, if any','','LABEL'),
 m('maintenance_cost_usd','DECIMAL(14,2)','USD','TRANSACTION','Cost of the job'),
])
fact('FACT-008','Fact_Quality_Inspection','One inspection of one LOT (one defect per row when defects are found)','Per inspection',[
 dk(), ts(), fk('lot_key','DIM-008','LOT'), fk('module_key','DIM-004','Module'), fk('crop_key','DIM-006','Crop'),
 fk('variety_key','DIM-007','Variety'), fk('quality_standard_key','DIM-301','Standard version'),
 ('grade_key','BIGINT','','FK','DIM-302','ID','Grade given','LABEL',''),
 fk('defect_type_key','DIM-303','Defect found, if any'), fk('inspector_key','DIM-014','Inspector','NONE'),
 m('sample_count','INTEGER','crate','OBSERVED','Crates sampled'),
 m('sample_weight_g','DECIMAL(10,2)','g','MEASURED','Weight of the sample'),
 m('defect_count','INTEGER','count','OBSERVED','Defective units found'),
 m('defect_rate_pct','DECIMAL(5,2)','%','DERIVED','Defect count over sample','LABEL'),
 ('is_marketable','BOOLEAN','','MEASURE','','OBSERVED','Passed for sale','LABEL','true'),
])
fact('FACT-009','Fact_Harvest','One harvest unit (8, 3, 2 or 1 crates of one shaft at one harvest step)','Per harvest',[
 dk(), ts('harvest_start_ts','Harvest start'), ts('harvest_end_ts','Harvest end'),
 fk('location_key','DIM-002','Hub'), fk('lot_key','DIM-008','LOT'), fk('module_key','DIM-004','Module'),
 fk('position_key','DIM-005','Shaft harvested'),
 c('harvest_unit_id','VARCHAR(40)','Harvest unit harvested (one row per harvest unit)','SH-0312-20261228-1','KEY'), fk('operating_rule_key','DIM-116','Operating rule in force'), fk('crop_key','DIM-006','Crop'), fk('variety_key','DIM-007','Variety'),
 fk('harvest_method_key','DIM-107','Harvest method'), fk('product_key','DIM-010','Product made'),
 fk('harvest_configuration_key','DIM-111','Harvest configuration (8, 3, 2 or 1)','FEATURE'), fk('harvest_spec_key','DIM-115','Harvest specification'),
 m('tiers_harvested','INTEGER','tier','OBSERVED','Tiers harvested in the operation'),
 m('crates_harvested','INTEGER','crate','OBSERVED','Crates harvested'),
 m('net_weight_kg','DECIMAL(12,3)','kg','MEASURED','Harvested weight after trimming','LABEL'),
 m('yield_per_crate_kg','DECIMAL(8,3)','kg','DERIVED','Net weight over crates','LABEL'),
 m('labour_min','DECIMAL(8,1)','min','MEASURED','Labour time'),
])
fact('FACT-010','Fact_Processing','One processing run','Per run',[
 dk(), ts(), nk('processing_run_id','Processing run identifier','PRC-20261228-003'),
 fk('location_key','DIM-002','Hub'), fk('processing_op_key','DIM-401','Operation'), fk('packaging_key','DIM-402','Packaging'),
 fk('product_key','DIM-010','Product'), fk('input_lot_key','DIM-008','Main input LOT (all inputs in LOT lineage)'),
 c('output_product_lot_id','VARCHAR(25)','Product LOT created','PL-20261228-0007','KEY'),
 m('input_weight_kg','DECIMAL(12,3)','kg','MEASURED','Input weight'),
 m('output_weight_kg','DECIMAL(12,3)','kg','MEASURED','Output weight'),
 m('waste_kg','DECIMAL(12,3)','kg','MEASURED','Waste weight'),
 m('boxes_packed','INTEGER','box','OBSERVED','5 kg boxes packed'),
 m('processing_yield_pct','DECIMAL(5,2)','%','DERIVED','Output over input'),
])
fact('FACT-011','Fact_Inventory','One stock movement, or one daily snapshot, per warehouse and product LOT','Per movement; snapshot daily at close',[
 dk(), ts(), fk('warehouse_key','DIM-403','Warehouse'), fk('legal_entity_key','DIM-606','Owner of the stock: the production company until the goods are sold or taken into use by Saessak Holdings Korea'),
 fk('product_key','DIM-010','Product'), fk('lot_key','DIM-008','Production LOT'),
 c('product_lot_id','VARCHAR(25)','Product LOT on the box barcode','PL-20261228-0007','KEY'),
 fk('product_lot_key','DIM-124','Product LOT moved or on hand; on every row of produce, eggs and fertilizer','KEY'),
 c('movement_type','VARCHAR(10)','RECEIPT, ISSUE, ADJUST or SNAPSHOT','RECEIPT'),
 m('quantity_boxes','INTEGER','box','OBSERVED','Boxes moved or on hand'),
 m('quantity_kg','DECIMAL(12,3)','kg','OBSERVED','Weight moved or on hand'),
 m('storage_days','INTEGER','day','DERIVED','Days since harvest'),
 m('storage_temp_c','DECIMAL(5,2)','degC','MEASURED','Store temperature at the snapshot'),
 fk('storage_location_key','DIM-414','Zone or slot in the warehouse'),
])
fact('FACT-012','Fact_Logistics','One shipment line','Per shipment',[
 dk('Dispatch date'), nk('shipment_id','Shipment identifier','SHP-20261229-0102'), c('line_no','INTEGER','Line within the shipment','1','NONE'),
 fk('from_warehouse_key','DIM-403','Warehouse shipped from'), fk('to_site_key','DIM-607','Site delivered to'),
 fk('customer_key','DIM-013','Customer, if external'), fk('vehicle_key','DIM-404','Vehicle'), fk('delivery_line_key','DIM-603','Delivery line'),
 fk('distribution_channel_key','DIM-405','Distribution channel'),
 fk('product_key','DIM-010','Product'), fk('lot_key','DIM-008','Production LOT (from box barcode)'), fk('product_lot_key','DIM-124','Product LOT delivered','KEY'),
 ts('dispatch_ts','Dispatch time'), ts('arrival_ts','Arrival time'),
 m('boxes','INTEGER','box','OBSERVED','Boxes shipped'),
 m('weight_kg','DECIMAL(12,3)','kg','OBSERVED','Weight shipped'),
 m('transit_min','DECIMAL(8,1)','min','DERIVED','Arrival minus dispatch'),
 m('cargo_temp_avg_c','DECIMAL(5,2)','degC','MEASURED','Average cargo temperature'),
 m('cargo_temp_max_c','DECIMAL(5,2)','degC','MEASURED','Highest cargo temperature'),
 m('freight_cost_usd','DECIMAL(14,2)','USD','TRANSACTION','Freight cost allocated to the line'),
 fk('wave_key','DIM-415','Delivery wave of the logistics center'),
 c('order_id','VARCHAR(25)','Order the shipment line delivers (FACT-013); empty for transfers and internal supply','ORD-20261220-0451','KEY'), c('order_line_no','INTEGER','Line of that order','1','NONE'),
 c('trip_id','VARCHAR(40)','Trip that carried the line (FACT-058)','TRP-GJ-20261229-FRESH-1-01','KEY'), c('receipt_id','VARCHAR(40)','Signature or confirmation at the stop (FACT-053); empty while the delivery is open','','KEY'),
 m('accepted_boxes','INTEGER','box','TRANSACTION','Boxes the receiver signed for'),
])
fact('FACT-013','Fact_Order','One order line','Per order',[
 dk('Order date'), ts('order_ts','Order time'), nk('order_id','Order identifier','ORD-20261220-0451'), c('line_no','INTEGER','Line number','1','NONE'),
 fk('customer_key','DIM-013','Customer'), fk('product_key','DIM-010','Product'), fk('sales_channel_key','DIM-406','Sales channel'),
 fk('market_key','DIM-408','Market'), fk('order_type_key','DIM-407','Order type'),
 fk('supply_agreement_key','DIM-413','Direct supply agreement, if any'),
 c('requested_delivery_date','DATE','Requested delivery date'),
 m('ordered_qty','DECIMAL(12,3)','by unit','TRANSACTION','Quantity ordered','LABEL'),
 c('unit','VARCHAR(8)','Order unit','box'),
 c('order_status','VARCHAR(20)','Open, confirmed, delivered, partly delivered, not delivered, cancelled','Confirmed'),
 fk('location_key','DIM-002','Hub responsible for the order (its service area); stock a neighbour sends in is in FACT-019, and the LOT shows where it was grown'),
 c('payment_method','VARCHAR(16)','Invoice (business customers) or online payment (homepage orders)','Online payment'),
 c('payment_provider','VARCHAR(20)','Payment provider for online orders; empty for invoice orders','Toss Payments'),
 c('payment_key','VARCHAR(200)','Transaction key returned by the payment provider; empty for invoice orders','PAY-20270301-000123'),
 c('payment_status','VARCHAR(12)','Not required, ready, approved, cancelled, refunded','Approved'),
 fk('wave_key','DIM-415','Delivery wave planned to serve the order'),
])
fact('FACT-014','Fact_Sales','One sales line','Per invoice line (store supply, direct supply, distributors, fertilizer); menu sales at stores are in FACT-033',[
 dk(), ts(), nk('sales_doc_id','Receipt or invoice number','INV-20261229-0088'), c('line_no','INTEGER','Line number','1','NONE'),
 fk('legal_entity_key','DIM-606','Entity that sells and invoices: always Saessak Holdings Korea'), c('sale_basis','VARCHAR(12)','CONSIGNMENT (goods of a producer, sold on commission) or OWN (goods of the seller, including supply to its own stores and kitchens)','CONSIGNMENT'),
 fk('consignor_entity_key','DIM-606','Production company that owned the goods until this sale; empty for own goods'), fk('customer_key','DIM-013','Customer'), fk('store_key','DIM-608','Store, if store sale'),
 fk('product_key','DIM-010','Product'), fk('sales_channel_key','DIM-406','Sales channel'), fk('location_key','DIM-002','Hub that delivered the order; the LOT shows the hub that grew it'),
 fk('lot_key','DIM-008','Production LOT (traced through the box barcode)'), fk('product_lot_key','DIM-124','Product LOT sold; it names the farming corporation to be paid','KEY'), fk('price_key','DIM-409','Price list entry used'),
 m('quantity','DECIMAL(12,3)','by unit','TRANSACTION','Quantity sold','LABEL'),
 m('unit_price_local','DECIMAL(14,2)','local currency','TRANSACTION','Unit price charged'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('sales_amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Net sales amount'),
 m('fx_rate_to_usd','DECIMAL(14,6)','rate','TRANSACTION','Exchange rate used'),
 m('sales_amount_usd','DECIMAL(16,2)','USD','DERIVED','Net sales in USD','LABEL'),
 c('vat_treatment','VARCHAR(10)','Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line','EXEMPT'),
 m('vat_amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Value added tax charged on top of the net sales amount'),
 m('returned_qty','DECIMAL(12,3)','by unit','TRANSACTION','Quantity returned by the customer'),
 c('order_id','VARCHAR(25)','Order the sales line bills (FACT-013); empty for store menu sales and fertilizer','ORD-20261220-0451','KEY'), c('order_line_no','INTEGER','Line of that order','1','NONE'), c('shipment_id','VARCHAR(30)','Shipment that delivered the goods (FACT-012)','SHP-20261229-0102','KEY'),
])
fact('FACT-015','Fact_Cost','One cost entry per entity, cost category and period','Monthly close; daily where available',[
 dk('Last day of the period'), nk('cost_entry_id','Cost entry identifier','CST-202612-00031'),
 fk('legal_entity_key','DIM-606','Entity'), fk('location_key','DIM-002','Hub'), fk('module_key','DIM-004','Module, if allocated'),
 fk('lot_key','DIM-008','LOT, if allocated'), fk('cost_category_key','DIM-307','Cost category'),
 fk('labor_cost_group_key','DIM-308','Labour cost group (labour entries only)'), fk('account_key','DIM-613','Management account'),
 m('amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Cost amount'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('amount_usd','DECIMAL(16,2)','USD','DERIVED','Cost amount in USD','LABEL'),
 c('vat_treatment','VARCHAR(10)','Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line','EXEMPT'),
 m('vat_amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Value added tax paid on top of the cost amount (input tax)'),
 c('allocation_basis','VARCHAR(30)','Direct, by crate, by kWh, by labour hour','by crate'),
])
fact('FACT-016','Fact_Market_Demand','One actual demand figure per market, product and period','Weekly',[
 dk('Last day of the period'), fk('market_key','DIM-408','Market'), fk('customer_key','DIM-013','Customer, if customer level'),
 fk('product_key','DIM-010','Product'), fk('sales_channel_key','DIM-406','Sales channel'),
 m('actual_demand_qty','DECIMAL(14,3)','by unit','OBSERVED','Demand that occurred (orders plus measured lost sales); forecasts go to FACT-017','LABEL'),
 m('lost_sales_qty','DECIMAL(14,3)','by unit','DERIVED','Demand not served (stock-outs)','LABEL'),
 c('unit','VARCHAR(8)','Unit','kg'),
 c('data_source','VARCHAR(30)','Orders, POS, market survey','Orders'),
])
fact('FACT-017','Fact_AI_Prediction','One prediction per model run and target','Every model run',[
 dk('Date the prediction is for'), fk('run_key','DIM-506','Model run'), fk('model_key','DIM-501','Model version'),
 fk('prediction_type_key','DIM-502','Prediction type'), fk('confidence_band_key','DIM-505','Confidence band'),
 fk('location_key','DIM-002','Hub'), fk('module_key','DIM-004','Module'), fk('lot_key','DIM-008','LOT'),
 fk('variety_key','DIM-007','Variety'), fk('product_key','DIM-010','Product'), fk('market_key','DIM-408','Market'),
 m('predicted_value','DECIMAL(14,4)','by target','PREDICTION','Predicted value; never written back into measured fields','NONE'),
 m('lower_bound','DECIMAL(14,4)','by target','PREDICTION','Lower bound of the interval','NONE'),
 m('upper_bound','DECIMAL(14,4)','by target','PREDICTION','Upper bound of the interval','NONE'),
 m('horizon_days','INTEGER','day','PREDICTION','Days between run and target date','NONE'),
 c('feature_snapshot_id','VARCHAR(40)','Frozen inputs used, for audit and retraining','','NONE'),
])
fact('FACT-018','Fact_AI_Decision','One decision and its execution status','Every decision',[
 dk(), ts('decision_ts','Decision time'), nk('decision_id','Decision identifier','DEC-20261220-0007',L=40),
 fk('run_key','DIM-506','Model run'), fk('model_key','DIM-501','Model version'), fk('decision_type_key','DIM-504','Decision type'),
 fk('optimization_target_key','DIM-503','Optimization target'), fk('location_key','DIM-002','Hub'),
 fk('module_key','DIM-004','Module'), fk('position_key','DIM-005','Shaft group, if any'),
 ('based_on_prediction_id','BIGINT','','FK','FACT-017','ID','Prediction the decision used','NONE',''),
 m('decision_value','DECIMAL(14,4)','by decision','DECISION','Decided quantity or value (for example rows to allocate)','NONE'),
 c('decision_payload','JSON','Full decision detail','','NONE'),
 c('approval_status','VARCHAR(30)','Auto-approved, approved, rejected, pending','Approved','NONE'),
 fk('approved_by_key','DIM-014','Person who approved','NONE'),
 c('execution_ref','VARCHAR(30)','ID of the plan line, control event or transfer that executed it','','NONE'),
 m('expected_benefit_usd','DECIMAL(14,2)','USD','DECISION','Benefit the model expected','NONE'),
])
fact('FACT-019','Fact_Inter_Hub_Transfer','One transfer line per product LOT between two hubs','Per transfer',[
 dk('Dispatch date'), nk('transfer_id','Transfer identifier','TRF-20261229-0004'),
 fk('from_location_key','DIM-002','Sending hub'), fk('to_location_key','DIM-002','Receiving hub'),
 fk('hub_relationship_key','DIM-605','Complement relationship used'), fk('axis_key','DIM-601','Axis'),
 fk('variety_key','DIM-007','Variety'), fk('product_key','DIM-010','Product'), fk('lot_key','DIM-008','Production LOT'), fk('product_lot_key','DIM-124','Product LOT moved; one line per product LOT','KEY'),
 fk('vehicle_key','DIM-404','Vehicle'), c('trip_id','VARCHAR(40)','Trip that carried the line (FACT-058)','TRP-NW-20261229-TRANSFER-01','KEY'), c('line_no','INTEGER','Line of the transfer','1','NONE'),
 c('transfer_reason','VARCHAR(20)','Shortage, surplus, backup production','Shortage','FEATURE'),
 ('decision_id','VARCHAR(40)','','FK','FACT-018','ID','AI decision behind the transfer, if any','CONTEXT',''),
 m('planned_boxes','INTEGER','box','PLANNED','Boxes planned'),
 m('shipped_boxes','INTEGER','box','TRANSACTION','Boxes shipped','LABEL'),
 m('received_boxes','INTEGER','box','TRANSACTION','Boxes received'),
 m('shipped_kg','DECIMAL(12,3)','kg','TRANSACTION','Weight shipped'),
 ts('dispatch_ts','Dispatch time'), ts('receipt_ts','Receipt time'),
 m('transfer_cost_usd','DECIMAL(14,2)','USD','TRANSACTION','Transport cost'),
])
fact('FACT-020','Fact_Intercompany_Transaction','One line of the account between two group companies: consigned sales, commission, goods bought for own use, unsold goods returned','Daily per company, type and product; paid once a month',[
 dk('Date of the sale, purchase or return'), nk('invoice_id','Line document identifier','ICI-20261229-0012'), c('line_no','INTEGER','Line number','1','NONE'),
 fk('transaction_type_key','DIM-610','What the line is: consigned sale, commission, own-use purchase, return and so on'),
 fk('seller_entity_key','DIM-606','Seller; for a consigned sale the production company that owned the goods'), fk('buyer_entity_key','DIM-606','Buyer; for a consigned sale Saessak Holdings Korea, which collected the money and passes it on'),
 fk('from_site_key','DIM-607','Site handed over from'), fk('to_site_key','DIM-607','Site handed over to'),
 fk('product_key','DIM-010','Product'), fk('lot_key','DIM-008','Production LOT'), fk('price_key','DIM-409','Price entry; empty when the line adds up several customer prices'),
 m('quantity_boxes','INTEGER','box','TRANSACTION','Boxes'),
 m('quantity_kg','DECIMAL(12,3)','kg','TRANSACTION','Weight'),
 m('unit_price_local','DECIMAL(14,2)','local currency','TRANSACTION','Unit price'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Line amount'),
 m('amount_usd','DECIMAL(16,2)','USD','DERIVED','Line amount in USD'),
 c('vat_treatment','VARCHAR(10)','Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line','EXEMPT'),
 m('vat_amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Value added tax charged on top of the line amount'),
 c('settlement_id','VARCHAR(20)','Monthly statement of the production company that shows the line; one payment per statement','STL-202902-GJ'),
 c('contract_id','VARCHAR(30)','Consignment contract that sets the rate, who bears spoilage and the payment day; the contract itself is on the finance server','','NONE'),
 m('commission_rate_pct','DECIMAL(6,3)','%','TRANSACTION','Commission rate agreed for the line (consigned sales and commission lines)'),
 c('tax_document_type','VARCHAR(12)','STATEMENT (the customer invoice is the tax document), INVOICE (exempt goods), TAX_INVOICE (commission), NONE; the approval number is on the finance server','STATEMENT'),
 c('settlement_due_date','DATE','Day the month is paid out','2029-03-10'), c('paid_date','DATE','Day it was paid; empty until then',''),
])
fact('FACT-021','Fact_Cross_Axis_Material_Transfer','One bulk transfer line of a regional material','Per transfer',[
 dk('Dispatch date'), nk('transfer_id','Transfer identifier','XAX-20261229-0002'),
 fk('from_axis_key','DIM-601','Sending axis'), fk('to_axis_key','DIM-601','Receiving axis'),
 fk('origin_location_key','DIM-002','Origin hub'), fk('receiving_location_key','DIM-002','Receiving hub'),
 fk('regional_material_key','DIM-609','Regional material'), fk('supplier_key','DIM-012','Supplier'), fk('vehicle_key','DIM-404','Vehicle'),
 m('quantity','DECIMAL(14,3)','by material','TRANSACTION','Quantity moved'),
 c('unit','VARCHAR(8)','Unit','kg'),
 m('onward_split_count','INTEGER','hub','TRANSACTION','Hubs it is split to along the receiving axis'),
 m('transfer_cost_usd','DECIMAL(14,2)','USD','TRANSACTION','Transport cost'),
])
fact('FACT-022','Fact_Hub_Capacity','One snapshot per hub, module and day','Daily snapshot',[
 dk('Snapshot date'), fk('location_key','DIM-002','Hub'), fk('hub_grade_key','DIM-604','Grade at the date'),
 fk('module_key','DIM-004','Module'), fk('service_area_key','DIM-602','Service area'), fk('operating_profile_key','DIM-110','Operating profile, one row per profile in use'),
 m('installed_rows','INTEGER','row','OBSERVED','Rows installed'),
 m('active_rows','INTEGER','row','OBSERVED','Rows in production'),
 m('active_shafts','INTEGER','shaft','OBSERVED','Shafts in production'),
 m('planned_output_kg','DECIMAL(12,3)','kg','PLANNED','Planned output for the day'),
 m('actual_output_kg','DECIMAL(12,3)','kg','DERIVED','Harvested output for the day (sum of FACT-009)','LABEL'),
 m('row_utilization_pct','DECIMAL(5,2)','%','DERIVED','Active over installed rows'),
])
fact('FACT-023','Fact_Bundle_Transfer','One AMR dispatch: the bundles for up to 5 rows of one column, placed at the same time on floor 5','Per dispatch',[
 dk('Placement date'), nk('transfer_id','Dispatch identifier','BTR-20281003-GJ-0017'),
 fk('location_key','DIM-002','Hub'), fk('facility_key','DIM-003','Facility'), fk('module_key','DIM-004','Module'),
 fk('lot_key','DIM-008','Production LOT of the bundles'), fk('variety_key','DIM-007','Variety'),
 fk('lift_equipment_key','DIM-015','Inter-floor lift that carried the last frame'),
 c('column_no','INTEGER','Column of the module','3'), c('row_from','INTEGER','First row of the group','1'), c('row_to','INTEGER','Last row of the group','5'),
 m('bundle_count','INTEGER','bundle','OBSERVED','Bundles placed together (one per row, up to 5; one AMR each)'),
 m('tiers_per_bundle','INTEGER','tier','OBSERVED','Frames stacked per bundle = tiers per harvest of the module class (SS 8, CS-03 3, CS-02 2, CS-01 1)'),
 m('frame_count','INTEGER','frame','DERIVED','bundle_count x tiers_per_bundle'),
 ts('lift_start_ts','First frame of the group leaves floor 1'), ts('group_ready_ts','Last bundle of the group stacked on floor 5'),
 ts('placed_ts','All bundles of the group placed in their shafts'),
 m('wait_min','DECIMAL(8,2)','min','DERIVED','Time the ready group waited for the AMR fleet'),
 m('amr_cycle_min','DECIMAL(8,2)','min','OBSERVED','AMR travel, placement and return'),
 c('result_code','VARCHAR(10)','OK, LATE (not placed before the next day descent, 24 h), FAILED','OK'),
])

fact('FACT-024','Fact_Material_Receipt','One receipt of one seed lot or one substrate batch at one hub, with the receiving inspection','Per receipt',[
 dk('Receipt date'), nk('receipt_id','Receipt identifier','RCV-20281001-GJ-0001'),
 c('seed_order_id','VARCHAR(30)','Seed purchase order the receipt belongs to (FACT-042); empty for substrate','SPO-20280917-GJ-0001','KEY'),
 c('item_type','VARCHAR(10)','SEED or SUBSTRATE','SEED'),
 fk('location_key','DIM-002','Receiving hub'), fk('seed_lot_key','DIM-103','Seed lot (seed receipts)'),
 fk('substrate_key','DIM-104','Substrate batch (substrate receipts)'), fk('material_key','DIM-305','Substrate material (substrate receipts)'),
 fk('variety_key','DIM-007','Variety (seed receipts)'), fk('supplier_key','DIM-012','Supplier'),
 fk('inspector_key','DIM-014','Person who inspected the receipt','NONE'),
 m('received_qty','DECIMAL(12,3)','kg or L','OBSERVED','Quantity received: seed in kg, substrate in L'),
 c('unit','VARCHAR(4)','kg or L','kg'),
 m('germination_test_pct','DECIMAL(5,2)','%','MEASURED','Seed: germination test'),
 m('thousand_seed_weight_g','DECIMAL(8,2)','g','MEASURED','Seed: thousand-seed weight'),
 m('purity_pct','DECIMAL(5,2)','%','MEASURED','Seed: physical purity'),
 m('ph','DECIMAL(4,2)','pH','MEASURED','Substrate: pH'),
 m('ec_ds_m','DECIMAL(5,2)','dS/m','MEASURED','Substrate: electrical conductivity'),
 m('moisture_pct','DECIMAL(5,2)','%','MEASURED','Substrate: moisture'),
 m('amount_usd','DECIMAL(12,2)','USD','OBSERVED','Purchase amount'),
 c('result_code','VARCHAR(10)','ACCEPT, HOLD, REJECT','ACCEPT'),
])
fact('FACT-025','Fact_Material_Stock','One daily stock line per hub and seed lot or substrate batch; use per crate is back-calculated from stock','Daily at close',[
 dk('Stock date'), c('item_type','VARCHAR(10)','SEED or SUBSTRATE','SEED'),
 fk('location_key','DIM-002','Hub'), fk('seed_lot_key','DIM-103','Seed lot'), fk('substrate_key','DIM-104','Substrate batch'),
 fk('material_key','DIM-305','Substrate material'), fk('variety_key','DIM-007','Variety (seed lines)'),
 c('unit','VARCHAR(4)','kg (seed) or L (substrate)','kg'),
 m('opening_qty','DECIMAL(14,3)','kg or L','OBSERVED','Stock at the start of the day'),
 m('received_qty','DECIMAL(14,3)','kg or L','OBSERVED','Received during the day'),
 m('closing_qty','DECIMAL(14,3)','kg or L','OBSERVED','Stock counted at the end of the day'),
 m('adjustment_qty','DECIMAL(14,3)','kg or L','OBSERVED','Written off, returned or moved out (leftover of a lot that is closed)'),
 m('consumed_qty','DECIMAL(14,3)','kg or L','DERIVED','opening + received - adjustment - closing'),
 m('crates_sown','INTEGER','crate','OBSERVED','Crates sown or filled with the item during the day'),
 m('use_per_crate','DECIMAL(10,3)','g or L','DERIVED','Seed g per crate or substrate L per crate = consumed / crates (back-calculated)'),
 m('seed_count_per_crate','INTEGER','seeds','DERIVED','Seed lines: use_per_crate / thousand-seed weight x 1,000'),
 m('standard_use_per_crate','DECIMAL(10,3)','g or L','PLANNED','Seed rate of the variety, or mix volume x component share'),
 m('variance_pct','DECIMAL(6,2)','%','DERIVED','Back-calculated use against standard'),
])
fact('FACT-026','Fact_Sanitation_Event','One sanitation job: seed disinfection, substrate sterilization, water treatment, crate or frame washing, surface or pipe cleaning, waste disposal','Per job',[
 dk(), nk('sanitation_event_id','Job identifier','SAN-20281003-GJ-00012'),
 ts('start_ts','Job start'), ts('end_ts','Job end (seed: soak end)'),
 c('target_type','VARCHAR(10)','SEED, SUBSTRATE, WATER, CRATE, FRAME, SURFACE, PIPE, AIR, WASTE','SEED'),
 fk('method_key','DIM-117','Method selected'), fk('location_key','DIM-002','Hub'), fk('facility_key','DIM-003','Facility'),
 fk('zone_key','DIM-121','Hygiene zone where the job was done'), fk('module_key','DIM-004','Module (crates, frames, pipes)'),
 fk('treatment_batch_key','DIM-118','Seed or substrate batch'), fk('seed_lot_key','DIM-103','Seed lot'), fk('substrate_key','DIM-104','Substrate batch'),
 fk('equipment_key','DIM-015','Tank, washer, pipe section or filter'), fk('employee_key','DIM-014','Operator','NONE'),
 c('item_id','VARCHAR(30)','Crate or frame barcode for item-level records (empty for module-day totals)','CR-000918'),
 m('item_count','INTEGER','each','OBSERVED','Crates, frames or items treated'),
 m('avg_reuse_count','DECIMAL(8,1)','cycles','DERIVED','Average times the crates or frames have been reused'),
 m('quantity','DECIMAL(12,3)','kg, L or m3','OBSERVED','Seed kg, substrate L, water m3 or waste kg treated'),
 c('unit','VARCHAR(4)','kg, L, m3','kg'),
 m('actual_concentration_ppm','DECIMAL(10,1)','ppm','MEASURED','Measured concentration'),
 m('actual_temp_c','DECIMAL(5,1)','degC','MEASURED','Measured temperature'),
 m('contact_min','DECIMAL(6,1)','min','MEASURED','Actual contact time'),
 m('soak_min','DECIMAL(6,1)','min','MEASURED','Seed: soaking time'),
 m('dry_min','DECIMAL(6,1)','min','MEASURED','Crate or frame: drying time'),
 m('agent_used_l','DECIMAL(10,2)','L','OBSERVED','Agent solution used'),
 c('result_code','VARCHAR(10)','DONE, RELEASED, RETREAT, DISCARDED','DONE'),
])
fact('FACT-027','Fact_Hygiene_Test','One sample tested for one hazard; before and after samples link to the sanitation job','Per sample and hazard',[
 dk('Sampling date'), nk('sample_id','Sample identifier','SMP-20281003-GJ-00031'), ts('sample_ts','Sampling time'),
 c('sample_type','VARCHAR(12)','SEED, SUBSTRATE, WATER, SURFACE_SWAB, AIR, PRODUCT, PEST_TRAP','SURFACE_SWAB'),
 c('sample_stage','VARCHAR(8)','BEFORE or AFTER a sanitation job, or ROUTINE','ROUTINE'),
 c('sanitation_event_id','VARCHAR(30)','Sanitation job the sample checks (before and after pairs)','SAN-20281003-GJ-00012','KEY'),
 fk('location_key','DIM-002','Hub'), fk('zone_key','DIM-121','Hygiene zone sampled'), fk('module_key','DIM-004','Module'),
 fk('position_key','DIM-005','Shaft position sampled'), fk('equipment_key','DIM-015','Sampling point (tank, nozzle, filter, washer)'),
 fk('hazard_key','DIM-303','Hazard tested'), fk('lot_key','DIM-008','Production LOT (product samples)'),
 fk('seed_lot_key','DIM-103','Seed lot (seed samples)'), fk('substrate_key','DIM-104','Substrate batch (substrate samples)'),
 m('result_value','DECIMAL(10,3)','by hazard','MEASURED','Result in the hazard limit unit'),
 m('is_detected','BOOLEAN','flag','MEASURED','Hazard detected'),
 m('exceeds_limit','BOOLEAN','flag','DERIVED','result_value at or above the action limit'),
 m('log_reduction','DECIMAL(6,2)','log','DERIVED','AFTER samples: log10 drop against the BEFORE sample of the same job (verifies the sanitation)'),
 c('result_code','VARCHAR(10)','PASS, ACTION, NOT_TESTED','PASS'),
])
fact('FACT-028','Fact_Zone_Movement','One move of one person from one hygiene zone to another','Per move',[
 dk(), ts('move_ts','Time of the move'), fk('employee_key','DIM-014','Person (pseudonymised)'),
 fk('location_key','DIM-002','Hub'), fk('from_zone_key','DIM-121','Zone left'), fk('to_zone_key','DIM-121','Zone entered'),
 m('hand_wash_done','BOOLEAN','flag','OBSERVED','Hand wash recorded at the door'),
 m('gowning_done','BOOLEAN','flag','OBSERVED','Gowning recorded'),
 m('is_allowed_route','BOOLEAN','flag','DERIVED','Move from a dirtier to a cleaner zone only with the hygiene steps done'),
 c('result_code','VARCHAR(10)','OK or BREACH','OK'),
])

# ---------------- Korea purchasing, central kitchen and bakery, stores (POS), poultry, fertilizer (2026-12-21) ----------------
fact('FACT-029','Fact_Purchase_Receipt','One received line of a purchased material (food ingredient, feed, chicks, packaging) at a Saessak Holdings Korea or production company site','Per receipt line',[
 dk('Receipt date'), ts('receipt_ts','Receipt time'), nk('receipt_id','Receipt identifier','PR-20280312-0041'), c('line_no','INTEGER','Line number','1','NONE'),
 fk('legal_entity_key','DIM-606','Buying entity (Korea for food, production company for feed, chicks and bags)'),
 fk('site_key','DIM-607','Receiving site (logistics center, central kitchen, bakery, poultry farm, fertilizer plant)'),
 fk('warehouse_key','DIM-403','Store room it goes into'), fk('supplier_key','DIM-012','Supplier (farms are bought from directly)'),
 fk('material_key','DIM-305','Material received'), fk('regional_material_key','DIM-609','Regional raw material, if bought as one'),
 c('supplier_lot_no','VARCHAR(30)','Supplier lot or delivery note number','','KEY'),
 m('received_qty','DECIMAL(12,3)','by unit','TRANSACTION','Quantity received'),
 c('unit','VARCHAR(8)','Unit','kg'),
 m('unit_price_local','DECIMAL(12,2)','KRW','TRANSACTION','Unit price'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('amount_local','DECIMAL(14,2)','KRW','DERIVED','Quantity x unit price'),
 m('amount_usd','DECIMAL(14,2)','USD','DERIVED','Amount in USD'),
 c('vat_treatment','VARCHAR(10)','Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line','EXEMPT'),
 m('vat_amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Value added tax paid on top of the amount (input tax)'),
 m('receipt_temp_c','DECIMAL(5,1)','degC','MEASURED','Product temperature at receipt (chilled and frozen goods)'),
 c('inspection_result','VARCHAR(10)','ACCEPTED, REJECTED, PARTIAL','ACCEPTED'),
])
fact('FACT-030','Fact_Ingredient_Stock','One daily stock line per site, store room and purchased material','Daily',[
 dk(), fk('site_key','DIM-607','Site'), fk('warehouse_key','DIM-403','Store room'), fk('material_key','DIM-305','Material'),
 m('opening_qty','DECIMAL(12,3)','by unit','DERIVED','Stock at start of day'),
 m('received_qty','DECIMAL(12,3)','by unit','TRANSACTION','Received (FACT-029)'),
 m('issued_qty','DECIMAL(12,3)','by unit','TRANSACTION','Issued to kitchen, bakery, stores, poultry houses or fertilizer batches'),
 m('waste_qty','DECIMAL(12,3)','by unit','OBSERVED','Written off (expired, damaged)'),
 m('closing_qty','DECIMAL(12,3)','by unit','MEASURED','Counted stock at end of day'),
 c('unit','VARCHAR(8)','Unit','kg'),
 m('days_of_cover','DECIMAL(6,1)','day','DERIVED','Closing stock / average daily issue'),
])
fact('FACT-031','Fact_Kitchen_Batch','One production batch at a central kitchen or bakery (kimchi, sauce, bread)','Per batch',[
 dk(), ts('start_ts','Batch start'), ts('end_ts','Batch end'), nk('batch_id','Batch identifier (printed on the containers)','KB-GJ-20280312-07'),
 fk('site_key','DIM-607','Central kitchen or bakery'), fk('bom_key','DIM-411','Recipe'), fk('product_key','DIM-010','Product made'),
 fk('processing_operation_key','DIM-401','Main operation (kimchi, sauce, bake)'),
 m('planned_qty','DECIMAL(12,3)','by unit','PLANNED','Planned output (from tomorrow store need)'),
 m('produced_qty','DECIMAL(12,3)','by unit','OBSERVED','Output'),
 c('unit','VARCHAR(8)','Unit','kg'),
 m('yield_pct','DECIMAL(5,1)','%','DERIVED','Output against the recipe standard for the inputs used','LABEL'),
 m('waste_qty','DECIMAL(12,3)','by unit','OBSERVED','Rejected or wasted output'),
 m('staff_count','INTEGER','person','OBSERVED','People on the batch'),
])
fact('FACT-032','Fact_Batch_Component_Use','One component used in one kitchen or bakery batch; links bread and kimchi back to sprout LOTs and flocks','Per batch and component',[
 dk(), nk('batch_id','Batch (FACT-031)','KB-GJ-20280312-07'), fk('bom_key','DIM-411','Recipe'), fk('site_key','DIM-607','Site'),
 fk('product_key','DIM-010','Own product used (sprouts, eggs)'), fk('material_key','DIM-305','Purchased ingredient used'),
 fk('lot_key','DIM-008','Sprout production LOT (from the box barcode)'), fk('flock_key','DIM-123','Flock the eggs came from'),
 m('standard_qty','DECIMAL(12,4)','by unit','DERIVED','Recipe quantity for the output made'),
 m('actual_qty','DECIMAL(12,4)','by unit','OBSERVED','Quantity actually used'),
 c('unit','VARCHAR(8)','Unit','kg'),
 m('variance_pct','DECIMAL(6,1)','%','DERIVED','Actual against standard'),
])
fact('FACT-033','Fact_POS_Sales','One POS summary line per store, menu item, day part and payment type (receipt-level lines stay in the store POS system)','Daily load from each store POS',[
 dk(), fk('store_key','DIM-608','Store'), fk('menu_item_key','DIM-410','Menu item'), fk('legal_entity_key','DIM-606','Selling entity'),
 c('sale_basis','VARCHAR(12)','CONSIGNMENT (sold unprocessed for a producer, for example egg packs) or OWN (meals, bread, bought goods)','OWN'),
 c('day_part','VARCHAR(10)','BREAKFAST, LUNCH, AFTERNOON, DINNER','LUNCH'),
 c('order_channel','VARCHAR(12)','DINE_IN, TAKEOUT, DELIVERY, RESERVATION (prepaid buffet), OTHER','DINE_IN'),
 c('payment_type','VARCHAR(12)','CARD, MOBILE, CASH, PREPAID, TRANSFER, STAFF_CARD (deferred staff meal settlement), OTHER','CARD'),
 m('receipts','INTEGER','receipt','TRANSACTION','Receipts with the item'),
 m('items_sold','INTEGER','unit','TRANSACTION','Units sold','LABEL'),
 m('gross_amount_local','DECIMAL(14,0)','KRW','TRANSACTION','List price x units'),
 m('discount_local','DECIMAL(14,0)','KRW','TRANSACTION','Discounts and event items'),
 m('net_amount_local','DECIMAL(14,0)','KRW','DERIVED','Gross - discount'),
 m('net_amount_usd','DECIMAL(14,2)','USD','DERIVED','Net amount in USD'),
 c('vat_treatment','VARCHAR(10)','Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line','EXEMPT'),
 m('vat_amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Value added tax contained in the net amount (menu prices include it)'),
])
fact('FACT-034','Fact_Store_Stock','One daily stock line per store and item (own product or purchased ingredient)','Daily',[
 dk(), fk('store_key','DIM-608','Store'), fk('product_key','DIM-010','Own product (sprouts, eggs, kimchi, sauce, bread)'), fk('material_key','DIM-305','Purchased ingredient'),
 m('opening_qty','DECIMAL(12,3)','by unit','DERIVED','Stock at start of day'),
 m('delivered_qty','DECIMAL(12,3)','by unit','TRANSACTION','Delivered by the logistics center (stores do not order on their own)'),
 m('used_qty','DECIMAL(12,3)','by unit','DERIVED','Used = POS units x recipe quantity (back-calculated)'),
 m('waste_qty','DECIMAL(12,3)','by unit','OBSERVED','Wasted in the store'),
 m('returned_feed_qty','DECIMAL(12,3)','by unit','OBSERVED','Leftover sprouts sent back as poultry feed'),
 m('closing_qty','DECIMAL(12,3)','by unit','MEASURED','Counted stock at closing'),
 c('unit','VARCHAR(8)','Unit','kg'),
 m('count_variance','DECIMAL(12,3)','by unit','DERIVED','Counted - (opening + delivered - used - waste - returned)'),
])
fact('FACT-035','Fact_Flock_Daily','One day of one flock in one poultry house','Daily',[
 dk(), fk('house_key','DIM-122','Poultry house'), fk('flock_key','DIM-123','Flock'), fk('location_key','DIM-002','Hub'),
 m('birds_start','INTEGER','bird','OBSERVED','Birds at start of day'),
 m('mortality','INTEGER','bird','OBSERVED','Birds died'),
 m('culled','INTEGER','bird','OBSERVED','Birds culled'),
 m('birds_end','INTEGER','bird','DERIVED','Birds at end of day'),
 m('eggs_collected','INTEGER','egg','OBSERVED','Eggs collected from nests (collection 10:00)','LABEL'),
 m('floor_eggs','INTEGER','egg','OBSERVED','Eggs laid on the floor'),
 m('feed_kg','DECIMAL(10,1)','kg','OBSERVED','Purchased feed given (one afternoon feeding)'),
 m('sprout_feed_kg','DECIMAL(10,1)','kg','OBSERVED','Unsold or under-grown sprouts fed'),
 m('water_l','DECIMAL(10,1)','L','MEASURED','Water drunk'),
 m('range_hours','DECIMAL(4,1)','h','OBSERVED','Hours on the free range (0 in an avian influenza special period)'),
 m('house_temp_avg_c','DECIMAL(5,1)','degC','MEASURED','Average house temperature'),
 c('range_status','VARCHAR(12)','FREE_RANGE or HOUSED (avian influenza special period)','FREE_RANGE'),
])
fact('FACT-036','Fact_Egg_Lot','One daily egg lot per poultry farm, graded and sent through the production company to Korea','Daily',[
 dk(), nk('egg_lot_id','Egg lot identifier','EG-GJ-20280312'), fk('site_key','DIM-607','Poultry farm'), fk('location_key','DIM-002','Hub'),
 fk('product_key','DIM-010','Egg product'),
 m('eggs_graded','INTEGER','egg','OBSERVED','Eggs graded'),
 m('eggs_grade_a','INTEGER','egg','OBSERVED','Grade A eggs'),
 m('eggs_rejected','INTEGER','egg','OBSERVED','Cracked, dirty or floor eggs rejected'),
 m('eggs_to_korea','INTEGER','egg','TRANSACTION','Eggs sent to Saessak Holdings Korea'),
 c('shell_code','VARCHAR(2)','Housing code printed on the shell; 1 = free range','1'),
 c('range_label','VARCHAR(60)','Pack label in an avian influenza special period (housed, code 1 kept)','','NONE'),
])
fact('FACT-037','Fact_Residue_Transfer','One transfer of a residue inside the resource loop (spent substrate, manure, leftover sprouts)','Per transfer',[
 dk(), ts('transfer_ts','Transfer time'), nk('transfer_id','Transfer identifier','RT-GJ-20280312-03'),
 fk('from_site_key','DIM-607','Site it comes from'), fk('to_site_key','DIM-607','Site it goes to'), fk('location_key','DIM-002','Hub'),
 c('residue_type','VARCHAR(20)','SPENT_COCO, SPENT_PEAT_PERLITE, MANURE_BEDDING, LEFTOVER_SPROUT','SPENT_COCO'),
 c('purpose','VARCHAR(16)','BEDDING, FEED, FERTILIZER_INPUT, ENERGY_INPUT','BEDDING'),
 fk('lot_key','DIM-008','Production LOT the substrate or sprouts came from, if known'),
 fk('house_key','DIM-122','Poultry house (bedding in, manure out)'),
 m('weight_kg','DECIMAL(12,1)','kg','MEASURED','Weight moved'),
 m('crate_count','INTEGER','crate','OBSERVED','Spent substrate crates emptied'),
])
fact('FACT-038','Fact_Fertilizer_Batch','One fertilizer production batch at a hub fertilizer plant','Per batch',[
 dk(), ts('start_ts','Batch start'), nk('fert_batch_id','Batch identifier (printed on the bags)','FB-GJ-20280312'),
 fk('site_key','DIM-607','Fertilizer plant'), fk('location_key','DIM-002','Hub'), fk('product_key','DIM-010','Fertilizer product'),
 m('manure_bedding_kg','DECIMAL(12,1)','kg','MEASURED','Manure with coco bedding used'),
 m('spent_coco_kg','DECIMAL(12,1)','kg','MEASURED','Spent coco peat used'),
 m('spent_peat_perlite_kg','DECIMAL(12,1)','kg','MEASURED','Spent CS peat moss and perlite used'),
 m('output_kg','DECIMAL(12,1)','kg','OBSERVED','Fertilizer made'),
 m('bags_20kg','INTEGER','bag','OBSERVED','20 kg bags filled'),
 m('moisture_pct','DECIMAL(5,1)','%','MEASURED','Moisture of the product'),
 m('nitrogen_pct','DECIMAL(5,2)','%','MEASURED','Total nitrogen (PLACEHOLDER until lab results)'),
 c('quality_result','VARCHAR(10)','PASS or HOLD','PASS'),
])
fact('FACT-039','Fact_LC_Task','One warehouse task at a logistics center: receive, put away, pick, stage or load','Per task',[
 dk(), nk('task_id','Task identifier','LCT-GJ-20280312-000123'), fk('warehouse_key','DIM-403','Logistics center'),
 fk('from_location_key','DIM-414','Zone or slot the goods leave'), fk('to_location_key','DIM-414','Zone or slot the goods go to'),
 fk('wave_key','DIM-415','Delivery wave (pick, stage and load tasks)'),
 c('task_type','VARCHAR(10)','RECEIVE, PUTAWAY, PICK, STAGE, LOAD','PICK'),
 fk('product_key','DIM-010','Own product'), fk('material_key','DIM-305','Purchased ingredient'), fk('lot_key','DIM-008','Production LOT (from the box barcode)'),
 fk('to_site_key','DIM-607','Store, kitchen or customer site the pick is for'), fk('customer_key','DIM-013','Customer the pick is for'),
 c('executor_type','VARCHAR(8)','PERSON or AMR','AMR'),
 fk('equipment_key','DIM-015','AMR or lift that did the task'), fk('employee_key','DIM-014','Person who did or checked the task'),
 ('decision_id','VARCHAR(40)','','FK','FACT-018','ID','AI decision that assigned the task, if any','CONTEXT',''),
 ts('start_ts','Task start'), ts('end_ts','Task end'),
 m('quantity','DECIMAL(12,3)','by unit','OBSERVED','Quantity handled'),
 c('unit','VARCHAR(8)','box, kg, each, tray','box'),
 m('duration_min','DECIMAL(8,2)','min','DERIVED','End - start'),
 m('zone_temp_c','DECIMAL(5,2)','degC','MEASURED','Zone temperature during the task'),
 c('result_code','VARCHAR(10)','OK, SHORT (less than asked), DAMAGED, BLOCKED (safety stop)','OK'),
 c('order_id','VARCHAR(25)','Order line the task serves when it serves one line; empty for a batch pick across the wave','ORD-20261220-0451','KEY'), c('order_line_no','INTEGER','Line of that order','1','NONE'),
])
fact('FACT-040','Fact_Delivery_Wave_Run','One run of one delivery wave on one day: plan against actual','Per wave and day',[
 dk(), fk('wave_key','DIM-415','Delivery wave'), fk('warehouse_key','DIM-403','Logistics center'), fk('service_area_key','DIM-602','Service area'),
 m('planned_stops','INTEGER','stop','PLANNED','Stops in the plan'),
 m('actual_stops','INTEGER','stop','OBSERVED','Stops served'),
 m('order_lines','INTEGER','line','TRANSACTION','Order lines in the wave'),
 m('short_lines','INTEGER','line','OBSERVED','Lines picked short'),
 m('fill_rate_pct','DECIMAL(5,1)','%','DERIVED','Quantity shipped over quantity ordered','LABEL'),
 m('vehicles_used','INTEGER','vehicle','OBSERVED','Vehicles that left'),
 m('pick_tasks_amr','INTEGER','task','OBSERVED','Pick tasks done by AMR'),
 m('pick_tasks_person','INTEGER','task','OBSERVED','Pick tasks done by people'),
 ts('pick_end_ts','Last pick finished'), ts('dispatch_ts','Last vehicle left'), ts('last_arrival_ts','Last stop reached'),
 m('on_time_pct','DECIMAL(5,1)','%','DERIVED','Stops reached by the latest arrival time','LABEL'),
 m('weight_kg','DECIMAL(12,1)','kg','OBSERVED','Weight shipped in the wave'),
])
fact('FACT-041','Fact_Reservation','One reserved menu item of one store or buffet reservation; a change closes the line and opens a new one','Per reservation; status updated until the visit is over',[
 dk('Visit date'), nk('reservation_id','Reservation identifier; the buyer name and phone stay on the order and customer server','RSV-20290310-000123'), c('line_no','INTEGER','Line number','1','NONE'),
 fk('store_key','DIM-608','Store or buffet visited'), fk('menu_item_key','DIM-410','Menu item reserved; empty when only seats are reserved'), fk('legal_entity_key','DIM-606','Selling entity'),
 c('reservation_type','VARCHAR(10)','BUFFET, PREMIUM','BUFFET'),
 c('booking_channel','VARCHAR(12)','HOMEPAGE, PHONE, STORE','HOMEPAGE'),
 c('seat_type','VARCHAR(12)','HALL (tables for 2 or 4), ROOM_8, ROOM_10, ROOM_20, COMBINED (joined rooms)','HALL'),
 ts('visit_ts','Reserved visit time'), ts('booked_ts','Time the reservation was confirmed'), ts('cancelled_ts','Time it was cancelled or changed; empty if not'), ts('arrived_ts','Time the guests arrived; empty if not'),
 c('reservation_status','VARCHAR(10)','BOOKED, ARRIVED, NO_SHOW, CANCELLED, CHANGED (replaced by a new line)','BOOKED'),
 m('covers_booked','INTEGER','person','TRANSACTION','Guests reserved'),
 m('covers_arrived','INTEGER','person','OBSERVED','Guests who came','LABEL'),
 m('prepaid_amount_local','DECIMAL(14,0)','KRW','TRANSACTION','Amount paid in advance; 0 when the guest pays at the till'),
 m('refund_amount_local','DECIMAL(14,0)','KRW','TRANSACTION','Amount refunded after a cancellation or no-show'),
 c('payment_provider','VARCHAR(20)','Payment provider of the advance payment; empty if none','Toss Payments'),
 c('payment_key','VARCHAR(200)','Transaction key returned by the payment provider; empty if none','PAY-20290301-000123'),
 c('payment_status','VARCHAR(12)','Not required, ready, approved, cancelled, refunded','Approved'),
 c('till_order_no','VARCHAR(64)','Order number at the store till for this visit, when matched; empty for the prepaid buffet','A-001'),
])
fact('FACT-042','Fact_Seed_Purchase_Order','One seed purchase order for one variety at one hub, from order request to receipt; the buyer approves, one order can have several receipts (FACT-024)','Per order; status updated until received or cancelled',[
 dk('Order request date'), nk('seed_order_id','Seed purchase order identifier','SPO-20280917-GJ-0001'),
 fk('location_key','DIM-002','Hub the seed is delivered to'), fk('variety_key','DIM-007','Variety ordered'), fk('supplier_key','DIM-012','Seed supplier'),
 fk('seed_lot_key','DIM-103','Seed lot received against the order; empty until it arrives'),
 fk('requester_key','DIM-014','Person who requested the order; empty when the rule raised it','NONE'), fk('approver_key','DIM-014','Buyer who approved the order','NONE'),
 ('decision_id','VARCHAR(40)','','FK','FACT-018','ID','AI proposal behind the order (type PO_REORDER); empty when a rule or a person raised it','CONTEXT',''),
 c('order_type','VARCHAR(10)','STOCK (normal lead time), EXPEDITE (stock too low to wait the normal lead time)','STOCK'),
 c('order_status','VARCHAR(15)','REQUESTED, APPROVED, ORDERED, PART_RECEIVED, RECEIVED, REJECTED (by the buyer), CANCELLED','RECEIVED'),
 ts('requested_ts','Time the order was requested'), ts('approved_ts','Time the buyer approved it; empty while waiting'), ts('ordered_ts','Time the order was placed with the supplier'),
 c('needed_date','DATE','First sowing day the seed is needed for','2028-10-01'), c('due_date','DATE','Delivery date agreed with the supplier','2028-10-01'), ts('received_ts','Time of the last receipt; empty until it arrives'),
 m('forecast_use_kg','DECIMAL(12,3)','kg','DERIVED','Seed the sowing plan needs over the days the order covers'),
 m('cover_days','INTEGER','day','DERIVED','Sowing days the order covers'),
 m('on_hand_kg','DECIMAL(12,3)','kg','OBSERVED','Usable stock of the variety for those days when the order was requested'),
 m('on_order_kg','DECIMAL(12,3)','kg','TRANSACTION','Quantity already ordered and not yet received'),
 m('reorder_point_kg','DECIMAL(12,3)','kg','DERIVED','Stock level that triggers an order: use over the lead time and the safety days'),
 m('proposed_qty_kg','DECIMAL(12,3)','kg','DECISION','Quantity proposed by the rule or the AI'),
 m('ordered_qty_kg','DECIMAL(12,3)','kg','TRANSACTION','Quantity the buyer approved and ordered'),
 m('received_qty_kg','DECIMAL(12,3)','kg','OBSERVED','Quantity received so far (sum of the receipts)','LABEL'),
 m('lead_time_days','INTEGER','day','CONTEXT','Days from order to delivery agreed with the supplier'),
 m('unit_price_local','DECIMAL(14,2)','local currency per kg','TRANSACTION','Agreed price; empty until a supplier quote exists'),
 c('currency_code','CHAR(3)','Currency of the price; empty until a supplier quote exists','KRW'),
 m('amount_usd','DECIMAL(12,2)','USD','TRANSACTION','Order amount; empty until a supplier quote exists'),
])
fact('FACT-043','Fact_Labor_Cost','One month of one labour cost group in one organization unit; never one person','Monthly close',[
 dk('Last day of the period'), nk('labor_cost_id','Labour cost line identifier','LBC-202810-GJ-SSCREW'),
 fk('legal_entity_key','DIM-606','Employer'), fk('charged_entity_key','DIM-606','Entity that bears the cost in the end, when the employer charges it on (service charge, FACT-020)'),
 fk('location_key','DIM-002','Hub; empty for country and group staff'), fk('org_unit_key','DIM-011','Organization unit'),
 fk('labor_cost_group_key','DIM-308','Labour cost group'), fk('cost_category_key','DIM-307','Cost category the line is posted to'),
 c('amount_basis','VARCHAR(10)','PLAN (staffing plan) or PAYROLL (total sent by the finance server)','PLAN'),
 m('headcount_fte','DECIMAL(8,2)','person','OBSERVED','People in full-time equivalents'),
 m('paid_hours','DECIMAL(10,1)','hour','OBSERVED','Hours paid, when the time system reports them'),
 m('base_pay_local','DECIMAL(16,2)','local currency','TRANSACTION','Salaries and wages of the group; empty for a plan total'),
 m('bonus_local','DECIMAL(16,2)','local currency','TRANSACTION','Holiday and performance bonuses; empty for a plan total'),
 m('holiday_work_local','DECIMAL(16,2)','local currency','TRANSACTION','Public holiday and overtime allowances; empty for a plan total'),
 m('social_insurance_local','DECIMAL(16,2)','local currency','TRANSACTION','Employer share of social insurance; empty for a plan total'),
 m('severance_local','DECIMAL(16,2)','local currency','TRANSACTION','Severance provision; empty for a plan total'),
 m('amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Total labour cost of the group'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('amount_usd','DECIMAL(16,2)','USD','DERIVED','Total labour cost in USD','LABEL'),
 c('is_small_group','BOOLEAN','Fewer than 5 people: shown only merged with another group, so that no salary can be worked out (limit is PLACEHOLDER)','false'),
])
fact('FACT-044','Fact_Funding','One movement of funds into the group or between its entities, by funding stage; totals only, no investor is named','Per movement',[
 dk('Value date'), nk('funding_id','Funding movement identifier','FND-20280115-001'),
 fk('funding_stage_key','DIM-611','Funding stage'), fk('receiving_entity_key','DIM-606','Entity that receives the money'),
 fk('paying_entity_key','DIM-606','Group entity that pays; empty when the money comes from outside the group'),
 c('funding_type','VARCHAR(15)','EQUITY, GROUP_EQUITY, GROUP_LOAN, BANK_LOAN, REPAYMENT','EQUITY'),
 c('entry_type','VARCHAR(10)','PLANNED, COMMITTED, RECEIVED','RECEIVED'),
 m('amount_local','DECIMAL(18,2)','local currency','TRANSACTION','Amount; a repayment is negative','NONE'),
 c('currency_code','CHAR(3)','Currency','GBP'),
 m('fx_rate_to_usd','DECIMAL(14,6)','rate','TRANSACTION','Exchange rate used','NONE'),
 m('amount_usd','DECIMAL(18,2)','USD','DERIVED','Amount in USD','NONE'),
])
fact('FACT-045','Fact_Fund_Use','One budget, commitment or payment line of a funding stage','Per contract or payment; budget on every new version',[
 dk('Budget, contract or payment date'), nk('fund_use_id','Fund use identifier','FUS-20280301-0007'),
 fk('funding_stage_key','DIM-611','Funding stage that pays'), fk('legal_entity_key','DIM-606','Entity that spends'),
 fk('location_key','DIM-002','Hub'), fk('site_key','DIM-607','Site'), fk('asset_key','DIM-612','Asset the spending builds or buys; empty for running costs'),
 fk('supplier_key','DIM-012','Supplier or contractor'), fk('account_key','DIM-613','Management account'),
 c('entry_type','VARCHAR(10)','BUDGET, COMMITTED (contract signed), PAID','PAID'),
 c('use_type','VARCHAR(15)','LAND, DESIGN, PERMIT, CONSTRUCTION, EQUIPMENT, PILOT, OPERATION','DESIGN'),
 c('budget_version','VARCHAR(10)','Budget version; earlier versions are kept','v1'),
 m('amount_local','DECIMAL(18,2)','local currency','TRANSACTION','Amount without value added tax','NONE'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('fx_rate_to_usd','DECIMAL(14,6)','rate','TRANSACTION','Exchange rate used','NONE'),
 m('amount_usd','DECIMAL(18,2)','USD','DERIVED','Amount in USD','NONE'),
 c('vat_treatment','VARCHAR(10)','Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line','EXEMPT'),
 m('vat_amount_local','DECIMAL(16,2)','local currency','TRANSACTION','Value added tax paid on top of the amount (input tax)'),
])
fact('FACT-046','Fact_Asset_Balance','One asset at one month end','Monthly close',[
 dk('Last day of the period'), fk('asset_key','DIM-612','Asset'), fk('legal_entity_key','DIM-606','Owner'), fk('location_key','DIM-002','Hub'),
 m('acquisition_cost_local','DECIMAL(18,2)','local currency','TRANSACTION','Cost of the asset at the period end'),
 m('additions_local','DECIMAL(18,2)','local currency','TRANSACTION','Cost added in the period'),
 m('depreciation_local','DECIMAL(18,2)','local currency','DERIVED','Depreciation of the period'),
 m('accumulated_depreciation_local','DECIMAL(18,2)','local currency','DERIVED','Depreciation since the start of service'),
 m('book_value_local','DECIMAL(18,2)','local currency','DERIVED','Cost minus accumulated depreciation'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('depreciation_usd','DECIMAL(18,2)','USD','DERIVED','Depreciation of the period in USD'),
 m('book_value_usd','DECIMAL(18,2)','USD','DERIVED','Book value in USD'),
])
fact('FACT-047','Fact_Management_Account','One management account of one entity, division (and hub) in one month, as closed on the platform','Monthly close; a new version when a closed month is corrected',[
 dk('Last day of the period'), fk('legal_entity_key','DIM-606','Entity'), fk('location_key','DIM-002','Hub; empty for country and group amounts'),
 fk('account_key','DIM-613','Management account'),
 c('business_division','VARCHAR(16)','Division within the entity: one set of books per entity, results by division. Farming corporation: CROPS, LIVESTOCK, FERTILIZER, SHARED. Saessak Holdings Korea: DISTRIBUTION, STORES, FOOD_PROCESSING, SHARED','DISTRIBUTION'),
 c('close_version','INTEGER','Version of the monthly close; earlier versions are kept','1'),
 c('close_status','VARCHAR(10)','OPEN, CLOSED, CORRECTED','CLOSED'), ts('closed_ts','Time the month was closed'),
 m('amount_local','DECIMAL(18,2)','local currency','DERIVED','Amount of the month, added up from the source facts of the account'),
 m('balance_local','DECIMAL(18,2)','local currency','DERIVED','Balance at the month end (balance sheet accounts only)'),
 m('budget_local','DECIMAL(18,2)','local currency','PLANNED','Budget of the month'),
 c('currency_code','CHAR(3)','Currency','KRW'),
 m('amount_usd','DECIMAL(18,2)','USD','DERIVED','Amount of the month in USD'),
 m('external_amount_local','DECIMAL(18,2)','local currency','TRANSACTION','Amount of the same account in the statutory books; empty until the tax accountant returns them','NONE'),
 m('external_difference_local','DECIMAL(18,2)','local currency','DERIVED','Statutory amount minus platform amount','NONE'),
 c('reconciliation_status','VARCHAR(15)','NOT_COMPARED, MATCHED, EXPLAINED (known difference, for example tax depreciation), OPEN','NOT_COMPARED'),
 c('difference_reason','VARCHAR(120)','Why the two amounts differ','','NONE'),
])
# ---- documents 16 and 19: exchange between the two companies, boxes, delivery proof, returns, energy ----
fact('FACT-048','Fact_Production_Request','One request of Saessak Holdings Korea to one farming corporation for one variety, needed date and version','Daily; a change is a new version',[
 dk('Date of the request'), ts(), nk('request_id','Request identifier','REQ-20261220-GJ-V-001',L=40), c('request_version','INTEGER','Version; earlier versions are kept','1'),
 fk('location_key','DIM-002','Hub asked to produce'), fk('variety_key','DIM-007','Variety'), fk('product_key','DIM-010','Product'),
 c('needed_date','DATE','Date the produce is needed','2026-12-28'),
 m('requested_kg','DECIMAL(12,3)','kg','PLANNED','Weight needed. The request names no customer, order, price or forecast'),
 m('accepted_kg','DECIMAL(12,3)','kg','PLANNED','Weight the farming corporation expects to deliver from its plan, never more than requested; its answer to the request'),
 c('request_status','VARCHAR(10)','OPEN, ACCEPTED, PARTLY, DECLINED, REPLACED','ACCEPTED'), ts('answered_ts','Time of the answer'),
])
fact('FACT-049','Fact_Production_Supply','One product LOT handed over by a farming corporation to the logistics center','Per handover',[
 dk('Date of the handover'), nk('supply_id','Handover identifier','SUP-PL-20261228-GJ-0007',L=40), c('request_id','VARCHAR(40)','Production request it answers (FACT-048)','REQ-20261220-GJ-V-001','KEY'),
 fk('location_key','DIM-002','Hub that grew it'), fk('variety_key','DIM-007','Variety'), fk('product_key','DIM-010','Product'), fk('product_lot_key','DIM-124','Product LOT','KEY'),
 fk('grade_key','DIM-302','Quality grade: the lowest grade of the production LOTs in it','FEATURE'),
 m('planned_kg','DECIMAL(12,3)','kg','PLANNED','Weight planned at sowing for the LOTs in it'),
 m('harvested_kg','DECIMAL(12,3)','kg','MEASURED','Weight harvested'),
 m('packed_kg','DECIMAL(12,3)','kg','MEASURED','Weight packed'),
 m('rejected_kg','DECIMAL(12,3)','kg','DERIVED','Harvested minus packed'),
 m('boxes_handed_over','INTEGER','box','OBSERVED','Boxes the farming corporation scanned out'), ts('handover_ts','Time handed over'),
 m('boxes_accepted','INTEGER','box','OBSERVED','Boxes the logistics center scanned in; Saessak Holdings Korea answers for this count'), ts('accepted_ts','Time accepted'),
])
fact('FACT-050','Fact_Box_Content','One harvest unit in one box','Per box at packing',[
 dk('Packing date'), ts('packed_ts','Time packed'), fk('location_key','DIM-002','Hub that packed it'),
 c('box_id','VARCHAR(25)','Box number on the label: product LOT and serial number','PL-20261228-GJ-0007-0012','KEY'),
 c('harvest_unit_id','VARCHAR(40)','Harvest unit in the box (FACT-009)','','KEY'), fk('position_key','DIM-005','Shaft it came from'),
 fk('lot_key','DIM-008','Production LOT'), fk('product_lot_key','DIM-124','Product LOT','KEY'), fk('product_key','DIM-010','Product'),
 m('weight_kg','DECIMAL(8,3)','kg','DERIVED','Weight of this harvest unit in the box'),
])
fact('FACT-051','Fact_Box_Scan','One scan of one box at one step','Per scan',[
 dk('Date of the scan'), nk('scan_id','Scan number made on the device; a repeat is ignored','',L=50), c('box_id','VARCHAR(25)','Box number on the label','PL-20261228-GJ-0007-0012','KEY'),
 c('scan_step','VARCHAR(10)','PACK, CENTER_IN, LOAD, HANDOVER, RECEIVE, OPEN, LEFTOVER or RETURN. PACK is the scan of the farming corporation, CENTER_IN that of the logistics center','LOAD'),
 ts('scan_ts','Time on the device'), ts('received_ts','Time at the platform'),
 fk('location_key','DIM-002','Hub whose center or store made the scan'), fk('product_lot_key','DIM-124','Product LOT','KEY'), fk('product_key','DIM-010','Product'), fk('lot_key','DIM-008','Main production LOT'),
 c('trip_id','VARCHAR(40)','Trip (FACT-058)','','KEY'), c('shipment_id','VARCHAR(30)','Stop (FACT-012); empty for an extra box','','KEY'),
 c('order_id','VARCHAR(25)','Order (FACT-013)','','KEY'), c('order_line_no','INTEGER','Line of that order','','NONE'), c('transfer_id','VARCHAR(30)','Transfer between hubs (FACT-019)','','KEY'),
 fk('warehouse_key','DIM-403','Warehouse of the scan'), fk('site_key','DIM-607','Site of the scan'), fk('store_key','DIM-608','Store of the scan'),
 fk('vehicle_key','DIM-404','Vehicle'), fk('wave_key','DIM-415','Delivery wave'), fk('employee_key','DIM-014','Who scanned (role-limited)','NONE'),
 c('device_id','VARCHAR(30)','Device','','NONE'), c('input_method','VARCHAR(10)','SCANNER, CAMERA or MANUAL','SCANNER'), c('condition_code','VARCHAR(12)','OK, DAMAGED, WARM or WRONG_ITEM','OK'),
])
fact('FACT-052','Fact_Delivery_Case','One difference between two counts, from opening to closing','Per difference',[
 dk('Date opened'), nk('case_id','Case number','CASE-20270101-0001',L=40), fk('from_location_key','DIM-002','Hub that sent'), fk('to_location_key','DIM-002','Hub that receives; the same for a store delivery'),
 c('shipment_id','VARCHAR(30)','Stop (FACT-012)','','KEY'), c('order_id','VARCHAR(25)','Order (FACT-013)','','KEY'), c('order_line_no','INTEGER','Line of that order','','NONE'),
 c('box_id','VARCHAR(25)','The box; empty when it was never loaded','','KEY'), fk('product_lot_key','DIM-124','Product LOT, when known','KEY'),
 c('gap_step','VARCHAR(12)','PRODUCTION, PACKING, CENTER_IN, LOADING, TRANSIT, HANDOVER, CONDITION or EXTRA','TRANSIT'),
 m('quantity_boxes','INTEGER','box','OBSERVED','Boxes missing, extra or refused'), ts('opened_ts','Time opened'), ts('due_ts','Time it has to be closed'), ts('closed_ts','Time closed'),
 c('case_status','VARCHAR(10)','OPEN, CHECKING, LEAD or CLOSED','OPEN'), c('cause_code','VARCHAR(20)','Cause found (document 16)',''),
 c('linked_case_id','VARCHAR(40)','Missing box matched with an extra one elsewhere','','KEY'), fk('closed_by_key','DIM-014','Who closed it','NONE'),
])
fact('FACT-053','Fact_Delivery_Receipt','One signature or confirmation of one shipment at its stop; it ends the delivery','Per stop',[
 dk('Date signed'), nk('receipt_id','Receipt identifier','RCV-SHP-20261229-0102',L=40), c('shipment_id','VARCHAR(30)','Shipment received (FACT-012)','SHP-20261229-0102','KEY'), c('trip_id','VARCHAR(40)','Trip (FACT-058)','','KEY'),
 fk('location_key','DIM-002','Hub that delivered'), ts('signed_ts','Time signed'), fk('signer_party_key','DIM-614','Party that signed'),
 c('signer_role','VARCHAR(20)','Role of the signer; the name stays on the delivery server','Receiver'), c('sign_method','VARCHAR(12)','SIGNATURE (customer), CONFIRM (own store, kitchen or bakery) or UNATTENDED (photo until someone confirms)','SIGNATURE'),
 m('accepted_boxes','INTEGER','box','TRANSACTION','Boxes signed for'), m('refused_boxes','INTEGER','box','TRANSACTION','Boxes refused'), m('accepted_kg','DECIMAL(12,3)','kg','TRANSACTION','Weight signed for'),
 c('signature_ref','VARCHAR(40)','Number of the signature file on the delivery server','','NONE'),
])
fact('FACT-054','Fact_Return','One box or product LOT that comes back from a stop','Per return',[
 dk('Date it came back'), ts(), nk('return_id','Return identifier','RTN-GJ-20270101-000001',L=40), fk('location_key','DIM-002','Hub that takes it back'),
 c('receipt_id','VARCHAR(40)','Receipt it belongs to (FACT-053)','','KEY'), c('trip_id','VARCHAR(40)','Trip that brought it back (FACT-058)','','KEY'), c('box_id','VARCHAR(25)','Box number','','KEY'),
 fk('product_key','DIM-010','Product'), fk('product_lot_key','DIM-124','Product LOT; empty for loose leftovers of a store','KEY'),
 c('return_reason','VARCHAR(12)','REFUSED, UNDELIVERED, CUSTOMER, RECALL or LEFTOVER','LEFTOVER'), c('return_result','VARCHAR(10)','RESTOCK, FEED or WASTE. Produce that left the hands of a customer is never restocked','FEED'),
 m('quantity_boxes','INTEGER','box','OBSERVED','Boxes'), m('quantity_kg','DECIMAL(12,3)','kg','OBSERVED','Weight'),
 c('sales_doc_id','VARCHAR(30)','Sale it corrects (FACT-014)','','KEY'), c('settlement_id','VARCHAR(20)','Settlement it corrects (FACT-020)','','KEY'), c('claim_id','VARCHAR(40)','Quality claim made from it (FACT-055)','','KEY'),
])
fact('FACT-055','Fact_Quality_Claim','One product LOT, day and reason that customers refused or returned, reported to the farming corporation without naming a customer','Daily',[
 dk('Date of the claim'), nk('claim_id','Claim identifier','QCL-GJ-20270101-0001',L=40), fk('location_key','DIM-002','Hub that grew it'), fk('product_key','DIM-010','Product'), fk('product_lot_key','DIM-124','Product LOT','KEY'),
 c('claim_reason','VARCHAR(12)','REFUSED, CUSTOMER or RECALL','REFUSED'), fk('defect_type_key','DIM-303','Defect found'),
 m('quantity_boxes','INTEGER','box','OBSERVED','Boxes'), m('quantity_kg','DECIMAL(12,3)','kg','OBSERVED','Weight'),
 c('claim_status','VARCHAR(10)','OPEN, ACCEPTED, DISPUTED or CLOSED','OPEN'), ts('answered_ts','Time the farming corporation answered'),
])
fact('FACT-056','Fact_LOT_Step_Count','One production LOT at one of the 13 process steps','Per LOT and step',[
 dk('Date of the step'), ts(), fk('location_key','DIM-002','Hub'), fk('module_key','DIM-004','Module'), fk('lot_key','DIM-008','Production LOT'), fk('process_key','DIM-101','Process step'),
 m('crates_in','INTEGER','crate','OBSERVED','Crates that entered the step'), m('crates_out','INTEGER','crate','OBSERVED','Crates that left the step'), m('crates_rejected','INTEGER','crate','OBSERVED','Crates taken out at the step'),
 fk('defect_type_key','DIM-303','Cause of the rejected crates'), c('count_method','VARCHAR(10)','SCAN, CAMERA or MANUAL','SCAN'),
])
fact('FACT-057','Fact_Energy_Production','One energy source of one site in one hour','Hourly meter',[
 dk(), ts('period_start_ts','Start of the hour'), fk('location_key','DIM-002','Hub'), fk('site_key','DIM-607','Site of the source'), fk('energy_type_key','DIM-306','Source, for example on-site solar or biomass'), fk('equipment_key','DIM-015','Generator or panel field'),
 m('produced_kwh','DECIMAL(14,3)','kWh','MEASURED','Energy made'), m('used_on_site_kwh','DECIMAL(14,3)','kWh','MEASURED','Energy used by the farming corporation itself'), m('sent_out_kwh','DECIMAL(14,3)','kWh','MEASURED','Energy that left the site; zero while energy is for own use only'),
 m('by_product_input_kg','DECIMAL(12,3)','kg','MEASURED','By-products used as fuel or feedstock (FACT-037, purpose ENERGY_INPUT)'),
])
fact('FACT-058','Fact_Delivery_Trip','One trip: one vehicle, one driver and its stops, from departure to return','Per trip',[
 dk('Dispatch date'), nk('trip_id','Trip identifier','TRP-GJ-20261229-FRESH-1-01',L=40), c('trip_type','VARCHAR(10)','DELIVERY or TRANSFER','DELIVERY'),
 fk('location_key','DIM-002','Hub that sends the vehicle'), fk('warehouse_key','DIM-403','Warehouse it leaves from'), fk('to_location_key','DIM-002','Receiving hub of a transfer'), fk('wave_key','DIM-415','Delivery wave'),
 fk('vehicle_key','DIM-404','Vehicle'), fk('employee_key','DIM-014','Driver (role-limited)','NONE'),
 m('stop_count','INTEGER','stop','OBSERVED','Stops'), m('load_kg','DECIMAL(12,3)','kg','OBSERVED','Weight loaded'),
 ts('depart_ts','Departure'), ts('last_stop_ts','Last stop signed'), ts('return_ts','Vehicle back'), m('distance_km','DECIMAL(10,1)','km','MEASURED','Distance driven'),
 m('carriers_out','INTEGER','carrier','OBSERVED','Cages and other reusable carriers sent out'), m('carriers_back','INTEGER','carrier','OBSERVED','Reusable carriers that came back'),
])

# ---------------- Parties on every fact (document 19) ----------------
# owner on every fact; holder only where goods can be with someone other than their owner; counterparty only where there is another side
HOLDER_FACTS = {'FACT-011','FACT-012','FACT-014','FACT-019','FACT-033','FACT-037','FACT-051'}
COUNTER_FACTS = {'FACT-006','FACT-012','FACT-013','FACT-014','FACT-016','FACT-019','FACT-020','FACT-021','FACT-024','FACT-029','FACT-037','FACT-039','FACT-042','FACT-043','FACT-044','FACT-045',
                 'FACT-048','FACT-049','FACT-051','FACT-052','FACT-053','FACT-054','FACT-055','FACT-058'}
for f in F:
    f['fields'].append(fk('owner_party_key','DIM-614','Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty'))
    if f['id'] in HOLDER_FACTS: f['fields'].append(fk('holder_party_key','DIM-614','Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads'))
    if f['id'] in COUNTER_FACTS: f['fields'].append(fk('counter_party_key','DIM-614','Other side: customer, supplier, receiving site or other company'))
