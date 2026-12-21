# 04. OLAP Data Model for AI

> Moved from the Claude Doc "Saessak Holdings OLAP Data Architecture for AI" (2026-12-19). This file is now the maintained version. Physical tables generated from the field dictionary are in [`design/sql/`](../../design/sql/), and how they are stored on AWS is in [05-database-design.md](05-database-design.md).

## 1. Purpose and building blocks

**Definition.** Saessak Holdings builds an AI control architecture centred on the gravity-driven production system. It brings the whole production facility into one intelligent operating system: seed receiving and treatment, cultivation, environmental control, internal logistics by AMR (autonomous mobile robots), and harvest, processing and shipping. At its centre is the Integrated Control Motherboard. This is an architecture concept, not a device and not a supplier: it does not replace individual equipment, it connects every piece of equipment and every operating system and manages the state of the whole facility. The data model in this document is the data foundation of that control architecture.

Saessak Holdings needs one multidimensional data model that covers production, operations, logistics and sales, so that AI (Artificial Intelligence) can predict, optimise and decide across the whole chain. The scope is all of Korea: every hub, service area, legal entity and store reports into the same model. The model is built on OLAP (Online Analytical Processing): data is stored as measurable facts and analysed by shared dimensions.

The model separates three building blocks.

| Building block | Question it answers | Example |
|---|---|---|
| Identifier | How is each physical or logical object uniquely named? | Hub `GJ-01`, module `GJ-01-F01-SS-08-01`, LOT `LOT-20261219-0001` |
| Dimension | By which criteria is data classified and analysed? | Time, Location, Module, Crop, Variety, Customer |
| Fact | What happened, when, where and how much? | A sowing event, a temperature reading, a harvest weight, a sale |

An identifier is not data. `SS-08-01` names a module; it does not record anything. Every production, environment and quality record links to the module, but each record has its own grain (the unit of one record) and its own unique ID.

Abbreviations used throughout: SS = microgreens production module, CS = leafy greens production module, LOT = one production batch, ID = identifier, PPFD = Photosynthetic Photon Flux Density (light intensity), CO2 = carbon dioxide.

## 2. Overall data architecture

Six operating domains (A to F) feed the Integrated Control Motherboard. It joins four parts: the OLAP warehouse (analysis and AI training), events and real-time state, LOT lineage, and the operating rules and recipes. The AI layer (G) reads from it to predict, optimise, allocate tasks and decide. Its commands pass a safety boundary of PLCs (programmable logic controllers) and dedicated controllers before they reach the physical systems, and every result flows back to the core.

```mermaid
flowchart LR
  A["A. Master and Reference Data<br/>IDs, organization, hubs, facilities,<br/>crops, varieties, growth recipes"] --> M
  B["B. Production Data<br/>plan, sowing, germination, growing, harvest"] --> M
  C["C. Environment and Control<br/>readings, commands, equipment, sensors"] --> M
  D["D. Quality and Resource<br/>quality, resources, energy, cost,<br/>seed, substrate, hygiene"] --> M
  E["E. Processing and Logistics<br/>processing, inventory, transport,<br/>delivery, AMR input"] --> M
  F["F. Market and Business Data<br/>market, demand, orders, sales, customers, finance"] --> M
  subgraph M["Integrated Control Motherboard (a concept, not a device)"]
    W[("OLAP warehouse<br/>74 dimensions, 28 facts")]
    S["Events and state<br/>FACT-002, 005, 007, 023"]
    L["LOT lineage<br/>seed lot to sale"]
    R["Rules and recipes<br/>DIM-102, DIM-116"]
  end
  M --> G["G. AI and Intelligence<br/>prediction, optimisation, task allocation,<br/>anomaly detection, operating decisions"]
  G --> P["Safety boundary<br/>PLCs and controllers: real-time control,<br/>interlocks, emergency stop;<br/>out-of-range commands rejected (FACT-005)"]
  P --> X["Physical Execution<br/>gravity-driven cultivation, environment and HVAC,<br/>AMR and internal logistics, seed and substrate treatment,<br/>receiving and stock, harvest to shipping"]
  X -- results --> M
```
_One integrated control core links every domain, AI and production. Logically one control core; time-series, operational and warehouse stores can be physically separate._

This is a logical architecture: logically one motherboard, physically separate stores. Real-time sensor data can sit in a time-series database, transactions and live state in an operational database, and analysis in the data warehouse. The events and live state come from FACT-002 (production events, including placement and movement), FACT-005 (control commands and their results), FACT-007 (equipment status) and FACT-023 (AMR bundle transfers); FACT-026 to FACT-028 add sanitation, hygiene tests and zone movements.

### 2.1 Integrated management scope

The motherboard manages eight areas. Each one is already carried by the dimensions and facts of this model.

| Area | What AI and the core manage | Dimensions | Facts |
|---|---|---|---|
| Gravity-driven cultivation | Growing state per shaft, stacking frame movement, descent and harvest schedule | DIM-004 Module, DIM-005 Physical Position, DIM-016 Control Segment, DIM-113 Shaft Configuration, DIM-114 Growth Cycle | FACT-002 Production Event (placement, movement), FACT-003 Growth Observation, FACT-009 Harvest |
| Environmental control | Temperature, humidity, CO2, lighting, HVAC (heating, ventilation and air conditioning), optimisation by floor and shaft group | DIM-201 Environmental Parameter, DIM-202 Environmental Setpoint, DIM-203 Control Mode, DIM-204 Sensor, DIM-205 Control Device | FACT-004 Environment, FACT-005 Control Event |
| Internal logistics | Frame movement, lift and AMR dispatch, route and work order | DIM-015 Equipment (lifts, AMR), DIM-016 Control Segment, DIM-101 Production Process | FACT-023 Bundle Transfer, FACT-002 Production Event |
| Receiving | Seed, substrate and material receipt, inspection, lot tracing | DIM-103 Seed Lot, DIM-104 Substrate, DIM-012 Supplier, DIM-305 Material | FACT-024 Material Receipt, FACT-025 Material Stock |
| Seed and substrate treatment | Disinfection, soaking, substrate sterilization and their history | DIM-117 Sanitation Method, DIM-118 Treatment Batch, DIM-119 Substrate Mix, DIM-121 Hygiene Zone | FACT-026 Sanitation Event, FACT-027 Hygiene Test, FACT-028 Zone Movement |
| AMR management | Position of the 5 AMRs per module, task assignment, transport, shaft input, result | DIM-015 Equipment, DIM-016 Control Segment | FACT-023 Bundle Transfer, FACT-007 Equipment Status |
| Shipping | Harvest, quality inspection, processing, packaging, stock, dispatch | DIM-301 to DIM-303 quality, DIM-401 to DIM-409 processing, logistics and sales | FACT-008 Quality Inspection, FACT-009 Harvest, FACT-010 Processing, FACT-011 Inventory, FACT-012 Logistics, FACT-014 Sales |
| Integrated operations | Production plan, resource allocation, cost, prediction and decisions, the national network | DIM-501 to DIM-506 AI, DIM-307 Cost Category, DIM-601 to DIM-610 national network | FACT-001 Production Plan, FACT-006 Resource Consumption, FACT-015 Cost, FACT-016 Market Demand, FACT-017 AI Prediction, FACT-018 AI Decision, FACT-019 to FACT-022 network |

### 2.2 Cross-domain cascade

The main technical difference is that the core can work out how one operating change spreads through the whole chain. Example: the schedule of a seed disinfection batch changes.

1. Sanitation event moves (FACT-026), and with it the treatment batch and seed lot status (DIM-118, DIM-103).
1. Sowing of the production LOTs that use that batch is recalculated (DIM-008 sowing_date, planned_harvest_date).
1. AMR dispatch to floor 5 is re-planned (FACT-023).
1. Shaft input moves (FACT-002 placement, DIM-016 control segment).
1. Environmental setpoints by floor and stage follow the new timing (DIM-202, FACT-005).
1. Planned harvest dates move (FACT-009).
1. Orders, logistics and sales plans are recalculated (FACT-013, FACT-012, FACT-014).

The change spreads by rule, through the operating rules (DIM-116) and production recipes (DIM-102), not by hand. The field dictionary records this chain as causal rule C-14.

### 2.3 Safety boundary

AI adjusts setpoints, work order and resource allocation. Real-time control of each device, safety interlocks, emergency stop, overload and collision protection stay with PLCs and dedicated controllers, independent of AI.

* AI control (DIM-203) acts only inside the allowed range.
* The allowed range is the lower and upper limit of each setpoint (DIM-202 lower_limit, upper_limit).
* A command outside the range, or blocked by an interlock, is rejected by the controller. The rejection is recorded in FACT-005 (execution_status Rejected), so every AI command and its outcome can be traced.

## 3. Master ID hierarchy

Every record starts from a hierarchical physical ID (country, axis, service area, hub, facility, module, position), and production batches get a separate LOT ID that is created at each sowing.

```mermaid
flowchart TD
  K["KOR<br/>country, then axis AX-W and service area SA-GJ"] --> H["GJ-01<br/>production hub: Gongju"]
  H --> F["GJ-01-F01<br/>Gongju production facility no. 1"]
  F --> SS["GJ-01-F01-SS-08-01<br/>microgreens, 8-tier (SS)"]
  F --> CS["GJ-01-F01-CS-02-01<br/>leafy greens, 2-tier (CS-02)"]
  SS -. grows .-> L["LOT-20261219-0001<br/>crop CROP-001, variety VAR-001<br/>recipe version recorded<br/>new LOT at every sowing"]
  subgraph SUB["Physical sub-structure of each module"]
    C1["Column ID: variety mix"]
    R1["Row ID: output allocation"]
    G1["Shaft Group ID: environment control"]
    T1["Tray / Container ID: physical carrier"]
  end
  SS --- SUB
  CS --- SUB
```
_Modules are permanent; a new LOT is created at every sowing._

The IDs shown are proposed examples. SS and CS mark the module family. The next number is the harvest operation (08 for SS, 03, 02 or 01 for CS) and the last is the serial number within the facility. The module stays in place for years, while each LOT exists only from sowing to sale. Column, row, shaft group and tray are kept as separate position attributes because each carries its own operating meaning.

### 3.1 National hub network

The data model covers all of Korea from the start. Above the hub, two more levels are added: the axis (West or East) and the service area each hub supplies. Every record therefore rolls up from module to hub, service area, axis and country.

```mermaid
flowchart TB
  subgraph W["West axis (AX-W)"]
    PJ["Paju PJ-01, grade C<br/>north-west Gyeonggi, Incheon west"] --- HS["Hwaseong HS-01, grade C<br/>south-west Gyeonggi, Incheon"] --- GJ["Gongju GJ-01, grade A<br/>Gongju, Sejong, Daejeon, Nonsan"] === NW["Namwon NW-01, grade C<br/>Honam, west Gyeongnam"]
  end
  subgraph E["East axis (AX-E)"]
    PC["Pocheon PC-01, grade A<br/>north Gyeonggi"] --- YJ["North Yeoju YJ-01, grade B<br/>south-east Gyeonggi, Gangwon"] === SJ["Sangju SJ-01, grade A<br/>Gumi, Andong, Cheongju, Chungju"] --- GY["Gyeongju GY-01, grade A<br/>Ulsan, Pohang, Yeongcheon"] === MY["Miryang MY-01, grade D<br/>Busan, Daegu, Changwon line"]
  end
  YJ -- Hanwoo beef --> HS
  SJ -- chili powder --> GJ
  NW -- kimchi --> GY
```
_Thick links are volume complement pairs (hubs cover each other when short or in surplus). Arrows are regional raw materials moving in bulk to the other axis. Seoul has no service area and no stores; it receives deliveries only._

| Level | Proposed ID | Example | Meaning |
|---|---|---|---|
| Country | ISO (International Organization for Standardization) country code | KOR | National total |
| Axis | AX-W, AX-E | AX-W (Gyeonggi to Gongju to Namwon) | Chain of hubs that pass volume and materials up and down |
| Service area | SA-xx | SA-GJ (Gongju, Sejong, Daejeon, Nonsan) | Market a hub supplies; holds cities and delivery lines |
| Delivery line | SA-xx-DLn | SA-GJ-DL1 (Daejeon) | Numbered route from the hub, starting at 1 per hub |
| Hub | xx-01 | GJ-01 | Production site of the Agricultural Production Corporation |
| Facility | xx-01-Fnn | GJ-01-F01 | Building on the hub site |

| Hub ID | Hub | Axis | Grade | Service area (summary) | Complement hub | Status |
|---|---|---|---|---|---|---|
| PJ-01 | Paju | West | C | North-west Gyeonggi, Incheon west | None set | Planned |
| HS-01 | Hwaseong | West | C | South-west and west Gyeonggi, Incheon (incl. airport) | None set | Planned |
| GJ-01 | Gongju | West | A | Gongju, Sejong, Daejeon, Nonsan | Namwon | First hub |
| NW-01 | Namwon | West | C | Gwangju, Jeonnam, Jeonju area, Gunsan, south Jeonbuk, west Gyeongnam | Gongju | Planned |
| PC-01 | Pocheon | East | A | North Gyeonggi | None set | Planned |
| YJ-01 | North Yeoju | East | B | South-east Gyeonggi, Wonju, Chuncheon | Sangju | Planned |
| SJ-01 | Sangju | East | A | Sangju area, Cheongju, Chungju, Jecheon | North Yeoju (Gangwon side) | Planned |
| GY-01 | Gyeongju | East | A | Gyeongju, Ulsan, Pohang, Yeongcheon | Miryang | Planned |
| MY-01 | Miryang | East | D | Busan, Daegu, Changwon, Gimhae, Yangsan, Haman | Gyeongju | Planned |

Hub grade follows service-area population (plus or minus 15%): A about 2 million, B about 4 million, C about 6 million, D about 8 million. Each grade step adds one set of SS and CS modules. Grades and service-area populations follow the Integrated Operating Plan (2026-11-17, population as of 2026-10): Paju C 5.12 million, Hwaseong C 6.54 million, Gongju A 2.04 million, Namwon C 5.60 million, Pocheon A 2.01 million, North Yeoju B 3.84 million, Sangju A 2.23 million, Gyeongju A 1.91 million, Miryang D 7.60 million, 19 module units in all. Hub codes are proposals. Seoul is not a service area and has no stores; it is recorded as a delivery-only market.

## 4. Dimension catalog

Sixteen conformed dimensions (DIM-001 to DIM-016) are shared by every domain; DIM-016 Control Segment, added 2026-12-21, is described in section 4.9; domain dimensions add the detail each business area needs. Time, Location, Module, LOT, Crop and Variety are referenced by almost every fact.

### 4.1 Conformed dimensions (shared by all domains)

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-001 | Time | Date, hour, week, month, quarter, year |
| DIM-002 | Location | Country, region, city, production hub |
| DIM-003 | Facility | Building, floor, facility zone |
| DIM-004 | Module | Module type (SS / CS), module number |
| DIM-005 | Physical Position | Column, row, shaft group, tray |
| DIM-006 | Crop | Crop type |
| DIM-007 | Variety | Variety, variety code |
| DIM-008 | Production LOT | LOT, production status, sowing date |
| DIM-009 | Growth Stage | Growth stage |
| DIM-010 | Product | Product, product specification |
| DIM-011 | Organization | Legal entity, department, operating unit |
| DIM-012 | Supplier | Supplier |
| DIM-013 | Customer | Customer, account |
| DIM-014 | Employee | Operator, person in charge |
| DIM-015 | Equipment | Equipment, device, sensor |

### 4.2 Production dimensions

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-101 | Production Process | Sowing, germination, growing, harvest |
| DIM-102 | Production Recipe | Growth recipe version |
| DIM-103 | Seed Lot | Seed lot, seed supplier |
| DIM-104 | Substrate | Substrate type, batch |
| DIM-105 | Work Operation | Operation type, method |
| DIM-106 | Production Status | Waiting, in progress, completed, stopped |
| DIM-107 | Harvest Method | Harvest method, harvest specification |

### 4.3 Environment and control dimensions

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-201 | Environmental Parameter | Temperature, humidity, CO2, PPFD |
| DIM-202 | Environmental Setpoint | Target value, lower and upper limit (the range AI may adjust within) |
| DIM-203 | Control Mode | Automatic, manual, AI control (AI control only inside the allowed range) |
| DIM-204 | Sensor | Sensor type, position, calibration status |
| DIM-205 | Control Device | HVAC (Heating, Ventilation and Air Conditioning), lighting, irrigation |
| DIM-206 | Alarm | Alarm type, severity |
| DIM-207 | Maintenance | Maintenance type, maintenance status |

### 4.4 Quality and resource dimensions

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-301 | Quality Standard | Quality criteria, tolerance |
| DIM-302 | Quality Grade | Grade, grading rule |
| DIM-303 | Defect Type | Defect, disease, discoloration |
| DIM-304 | Resource Type | Water, seed, energy, substrate |
| DIM-305 | Material | Material, specification |
| DIM-306 | Energy Type | Electricity, heating and cooling energy |
| DIM-307 | Cost Category | Labour, materials, energy |

### 4.5 Processing, logistics and sales dimensions

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-401 | Processing Operation | Sorting, washing, packing, processing |
| DIM-402 | Packaging | Packaging type, unit |
| DIM-403 | Warehouse | Warehouse, storage zone |
| DIM-404 | Transportation | Transport mode, vehicle |
| DIM-405 | Distribution Channel | Direct delivery, store, other distribution |
| DIM-406 | Sales Channel | Own stores, restaurants, others |
| DIM-407 | Order Type | Order type, order status |
| DIM-408 | Market | Market, region, sales territory |
| DIM-409 | Price | Price type, pricing policy |

### 4.6 AI dimensions

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-501 | AI Model | Model ID, model version |
| DIM-502 | Prediction Type | Demand, growth, quality, yield |
| DIM-503 | Optimization Target | Quality, cost, yield, energy |
| DIM-504 | Decision Type | Production allocation, environment adjustment, shipment |
| DIM-505 | Confidence Level | Prediction confidence |
| DIM-506 | Model Execution | Run time, run version, status |

### 4.7 National network dimensions

These dimensions make the whole country one model. Axis, Service Area and Hub Grade roll up from Location (DIM-002); Legal Entity extends Organization (DIM-011).

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-601 | Axis | Axis ID (AX-W, AX-E), hubs in order along the axis |
| DIM-602 | Service Area | Service area ID, cities, population, population reference date |
| DIM-603 | Delivery Line | Line number, cities served, hub of origin |
| DIM-604 | Hub Grade | Grade A to D, population range, module sets (SS and CS) |
| DIM-605 | Hub Relationship | Complement hub pair, relationship type, valid from and to |
| DIM-606 | Legal Entity | Saessak Holdings (UK holding company), Saessak Holdings Korea, Agricultural Production Corporation, sales business, ownership share |
| DIM-607 | Site | Site type (production hub, shipping warehouse, logistics center, central kitchen, bakery, store), owning entity, parcel |
| DIM-608 | Store | Store ID, store type, service area, opening date |
| DIM-609 | Regional Material | Regional raw material (for example Hanwoo beef, kimchi, chili powder), origin hub |
| DIM-610 | Transaction Type | Sale of produce, feed-use sale, material transfer, service charge |

Hub Relationship and Service Area are kept with validity dates, because hub areas and complement pairs will change as the network grows.

### 4.8 Harvest configuration dimensions

Module type (SS, CS) and harvest configuration are separate. Harvest configuration is the number of tiers harvested together, set by crop size and final form, so new crops can reuse existing module and shaft rules.

Modules are classified by harvest operation: SS runs 8-tier harvest only, and the CS family is split into CS-03 (3-tier), CS-02 (2-tier) and CS-01 (1-tier). Module type (DIM-004) stays SS or CS; module class carries the harvest operation, and each class has exactly one operating rule (DIM-116).

| Harvest configuration | Profile | Crop form | Size class |
|---|---|---|---|
| 8 tiers | Microgreens / SS | Microgreens and other small crops, high-density harvest | Micro |
| 3 tiers | Small Salad | Small salad greens | Small |
| 2 tiers | Leafy Greens / CS | Standard salad leafy greens | Standard |
| 1 tier | Large Crop | Very large plants, space per plant | Large |

| Dimension ID | Dimension | Main attributes |
|---|---|---|
| DIM-110 | Crop Operating Profile | Profile code, harvest configuration, size class, compatible module types |
| DIM-111 | Harvest Configuration | 8, 3, 2 or 1 tiers per harvest, density class |
| DIM-112 | Crop Size Class | Micro, Small, Standard, Large |
| DIM-113 | Shaft Configuration | Tiers per shaft, tier pitch, crate type, dark tiers, irrigated blocks |
| DIM-114 | Growth Cycle | Variety, profile, cycle days, dark days |
| DIM-115 | Harvest Specification | Product form, harvest method, target weight, product |

### 4.9 Control segment, seed, substrate and hygiene dimensions

Six dimensions were added on 2026-12-21, so the model now has 74. Environment control gets a floor level, and contamination control reuses existing dimensions wherever one already fits.

| Dimension ID | Dimension | One row per | Key fields |
|---|---|---|---|
| DIM-016 | Control Segment | Floor x shaft group in a module (floor 3 of SS in two 8-tier blocks) | floor_level, tier_block_no, tier_from, tier_to, shaft_group_id, growth_stage_key, hvac / lighting / irrigation served |
| DIM-117 | Sanitation Method | Selectable method for seed, substrate, water, crate, frame, surface, pipe, air or waste | target_type, agent material, standard concentration, temperature, contact time, soak time, basis |
| DIM-118 | Treatment Batch | One seed disinfection or substrate sterilization batch | target_type, seed lot or substrate batch, method, hub, date |
| DIM-119 | Substrate Mix | Mix per module class | depth_mm, volume_l_per_crate, nutrient preloaded, sterilization method |
| DIM-120 | Substrate Mix Component | Material share in a mix (bridge) | mix, material (coco peat, perlite, peat moss), share_pct |
| DIM-121 | Hygiene Zone | Zone of a production building (11 per building) | zone function, floor, hygiene class (CLEAN, INTERMEDIATE, DIRTY), gowning required |

Existing dimensions were extended instead of adding new ones:

* **Variety (DIM-007):** standard thousand-seed weight, default disinfection method and substrate mix.
* **Production LOT (DIM-008):** seed treatment batch, substrate mix and substrate treatment batch keys.
* **Seed Lot (DIM-103):** supplier lot number, thousand-seed weight, size grade and supplier pre-treatment.
* **Substrate (DIM-104):** the material received and the supplier batch number.
* **Defect Type (DIM-303):** widened to defects and hazards, covering indicator organisms, pathogens, airborne spores and pests, each with an action limit.
* **Material (DIM-305):** coco peat, perlite, peat moss and disinfectants.
* **Environmental Parameter (DIM-201):** water pH, EC (electrical conductivity), free chlorine, turbidity and PM2.5 (fine particulate matter).
* **Equipment (DIM-015):** disinfection tank, steam sterilizer, water tanks, chlorinator, air filters, crate and frame washers, and pipe sections.
* **Production Process (DIM-101):** receipt, disinfection and soaking steps before seed input.
* **Prediction Type (DIM-502):** contamination risk.

Sensors (DIM-204) and control devices (DIM-205) now point to a control segment, so readings are separated by floor and not only by shaft group. Floors follow the shaft design:

| Floor | Stage | Tiers (SS, 72 total) | Controlled |
|---|---|---|---|
| 5 | Sowing input, first dark day | 1-8 | none (watered at sowing) |
| 4 | Dark germination | 9-24 | mist on the bottom 8 tiers |
| 3 | Greening, light timing per 8-tier block | 25-32, 33-40 | HVAC, lighting, nozzles |
| 2 | Growing | 41-56 | HVAC, lighting, nozzles |
| 1 | Drying and harvest | 57-72 | HVAC |

CS modules use the same five floors, with the tiers split in the same proportion (placeholder). Substrate mixes: SS 100% coco peat at 20 or 30 mm (12 or 18 L per crate). CS uses 90 mm (54 L per crate) of peat moss 80% and perlite 20%. Both mixes are placeholders.

## 5. Fact catalog

Eighteen fact tables hold what actually happened; each has a fixed grain, so that one sensor reading is never mixed with one harvest record. The grain column below is a proposed starting point to confirm in the Fact Dictionary.

| Fact ID | Fact table | Data stored | Proposed grain (one record =) |
|---|---|---|---|
| FACT-001 | Fact_Production_Plan | Production target, planned quantity, allocation by variety | One plan line per module, variety and plan date |
| FACT-002 | Fact_Production_Event | Seed input, sowing, germination, placement, movement, harvest events | One event on one LOT |
| FACT-003 | Fact_Growth_Observation | Growth status, size, weight, growth rate | One observation of one LOT at one time |
| FACT-004 | Fact_Environment | Temperature, humidity, CO2, light, moisture | One sensor reading of one parameter |
| FACT-005 | Fact_Control_Event | Setpoint, control command, actual execution result (executed, rejected by interlock or limit, failed, timed out) | One control command and its result |
| FACT-006 | Fact_Resource_Consumption | Seed, water, substrate, electricity, energy consumed | One resource use per LOT or module per period |
| FACT-007 | Fact_Equipment_Status | Run time, failures, maintenance, equipment state | One status change or maintenance record |
| FACT-008 | Fact_Quality_Inspection | Inspection, grade, defects, marketability | One inspection of one LOT |
| FACT-009 | Fact_Harvest | Harvest quantity, harvest weight, harvest time | One harvest operation per LOT |
| FACT-010 | Fact_Processing | Processed quantity, processing yield, waste | One processing run |
| FACT-011 | Fact_Inventory | Stock level, receipts, issues, storage days | One stock snapshot or movement per product LOT |
| FACT-012 | Fact_Logistics | Delivered quantity, delivery time, freight cost, temperature | One shipment line |
| FACT-013 | Fact_Order | Order quantity, order time, order status | One order line |
| FACT-014 | Fact_Sales | Sales quantity, selling price, revenue, returns | One sales line |
| FACT-015 | Fact_Cost | Labour, materials, energy, operating cost | One cost entry per cost category and period |
| FACT-016 | Fact_Market_Demand | Market demand, expected demand, regional demand | One demand figure per market, product and period |
| FACT-017 | Fact_AI_Prediction | Yield, quality, demand and growth predictions | One prediction per model run and target |
| FACT-018 | Fact_AI_Decision | Production allocation, environment adjustment, resource allocation | One decision and its execution status |

All money values in cost, sales and price facts are recorded in local currency with a currency code, and reported in USD (United States dollars) for group consolidation.

### 5.1 National network facts

Four more facts record how volume and money move between hubs and legal entities, which a single-hub model cannot see.

```mermaid
flowchart LR
  subgraph P["Agricultural Production Corporation"]
    GJ["Hub GJ-01 shipping<br/>5 kg paper box by variety<br/>barcode on every box"]
    NW["Hub NW-01 shipping<br/>complement hub"]
  end
  subgraph S["Sales business (Saessak Holdings Korea)"]
    LC["Logistics center<br/>chilled and bread kept apart"]
    OA["Other-axis hub<br/>regional raw materials"]
  end
  GJ <-- "FACT-019 inter-hub transfer" --> NW
  GJ -- "FACT-020 produce sale" --> LC
  LC -- "FACT-020 feed-use sale" --> GJ
  OA -- "FACT-021 bulk transfer" --> LC
  LC -- FACT-012 --> ST["Stores"]
  LC -- FACT-012 --> CK["Central kitchen"]
  LC -- FACT-012 --> BK["Bakery"]
  LC -- FACT-012 --> B2B["Business customers"]
```
_Every move of produce between hubs and entities is its own fact. FACT-014 records store and business sales, traced back to hub and LOT through box barcodes. Leftover store produce is sold back for poultry feed, never recorded as a return._

| Fact ID | Fact table | Data stored | Proposed grain (one record =) | Linked dimensions |
|---|---|---|---|---|
| FACT-019 | Fact_Inter_Hub_Transfer | Boxes and kg moved, variety, reason (shortage, surplus, backup production), planned versus actual | One transfer line per variety between two hubs | Time, Hub (from, to), Hub Relationship, Axis, Variety, Product, LOT, Transportation |
| FACT-020 | Fact_Intercompany_Transaction | Quantity, unit price, amount, transaction type (produce sale, feed-use sale) | One invoice line between two legal entities | Time, Legal Entity (seller, buyer), Site, Product, LOT, Transaction Type |
| FACT-021 | Fact_Cross_Axis_Material_Transfer | Regional raw material, quantity, origin hub, receiving axis, onward split along the axis | One bulk transfer line | Time, Axis (from, to), Hub, Regional Material, Transportation |
| FACT-022 | Fact_Hub_Capacity | Active rows and shafts, module sets, planned versus used capacity | One snapshot per hub and day | Time, Hub, Hub Grade, Module, Service Area |

FACT-019 and FACT-022 together let AI decide which hub fills a shortage before any product is short in a store.

### 5.2 Floor-5 input, materials and hygiene facts

Six more facts bring the total to 28. Use of seed and substrate per crate is not measured directly; it is back-calculated from receipts and stock.

| Fact ID | Fact | Grain | Main measures |
|---|---|---|---|
| FACT-023 | Bundle Transfer | One AMR (autonomous mobile robot) dispatch: bundles for up to 5 rows of one column | bundles, tiers per bundle (SS 8, CS-03 3, CS-02 2, CS-01 1), lift start, ready and placed times, wait, result |
| FACT-024 | Material Receipt | One receipt of a seed lot or substrate batch | quantity; germination, thousand-seed weight, purity; pH, EC, moisture; result |
| FACT-025 | Material Stock | One day per hub and seed lot or substrate batch | opening, received, adjustment, closing, consumed; crates sown; use per crate (back-calculated) and its variance from standard |
| FACT-026 | Sanitation Event | One sanitation job | method, batch, zone, equipment, item count and reuse count, actual concentration, temperature, contact, soak and dry times, result |
| FACT-027 | Hygiene Test | One sample tested for one hazard | sample type, BEFORE / AFTER / ROUTINE stage, linked sanitation job, result, limit exceeded, log reduction |
| FACT-028 | Zone Movement | One move of one person between hygiene zones | from and to zone, hand wash, gowning, allowed route |

FACT-004 (environment) and FACT-005 (control) also carry the control segment key. FACT-023 and FACT-026 to FACT-028, with FACT-002, FACT-005 and FACT-007, are the sources of the real-time state layer of the Integrated Control Motherboard (section 2).

## 6. Fact and dimension links

Each fact connects only to the dimensions it really relates to, forming a star schema around it. The diagram shows one fact; the table lists the links for FACT-001 to FACT-018. FACT-019 to FACT-022 list theirs in section 5.1, and FACT-023 to FACT-028 in section 5.2 (28 facts in all).

```mermaid
erDiagram
  Fact_Quality_Inspection }o--|| Dim_Time : "DIM-001 date key"
  Fact_Quality_Inspection }o--|| Dim_Location : "DIM-002 hub"
  Fact_Quality_Inspection }o--|| Dim_Module : "DIM-004 module"
  Fact_Quality_Inspection }o--|| Dim_Crop : "DIM-006 crop"
  Fact_Quality_Inspection }o--|| Dim_Variety : "DIM-007 variety"
  Fact_Quality_Inspection }o--|| Dim_Production_LOT : "DIM-008 LOT"
  Fact_Quality_Inspection }o--|| Dim_Quality_Standard : "DIM-301 standard"
  Fact_Quality_Inspection }o--|| Dim_Quality_Grade : "DIM-302 grade"
```
_One quality inspection of one LOT links to eight dimensions. The fact holds the measures (weight, grade, defect rate, marketable rate); each dimension holds the context._

| Fact | Linked dimensions |
|---|---|
| Production Plan | Time, Location, Module, Crop, Variety, Product |
| Production Event | Time, Location, Module, Position, LOT, Crop, Variety, Process |
| Growth Observation | Time, Module, Position, LOT, Crop, Variety, Growth Stage, Recipe |
| Environment | Time, Location, Module, Shaft Group, Sensor, Parameter |
| Control Event | Time, Module, Shaft Group, Parameter, Setpoint, Control Mode, Equipment |
| Resource Consumption | Time, Location, Module, LOT, Resource, Supplier, Cost Category |
| Equipment Status | Time, Location, Facility, Module, Equipment, Maintenance |
| Quality Inspection | Time, Location, Module, LOT, Crop, Variety, Quality Standard, Grade |
| Harvest | Time, Location, Module, LOT, Crop, Variety, Harvest Method, Product |
| Processing | Time, Location, LOT, Product, Processing Operation, Packaging |
| Inventory | Time, Location, Warehouse, Product, LOT |
| Logistics | Time, Location, Warehouse, Customer, Transportation, Product |
| Order | Time, Customer, Product, Sales Channel, Market |
| Sales | Time, Customer, Product, Sales Channel, Location |
| Cost | Time, Location, Module, LOT, Cost Category |
| Market Demand | Time, Market, Customer, Product, Sales Channel |
| AI Prediction | Time, Module, LOT, Crop, Variety, AI Model, Prediction Type |
| AI Decision | Time, Location, Module, Shaft Group, AI Model, Decision Type, Optimization Target |

Sales data does not link directly to a shaft group. Traceability from a sale back to the shaft and its environment runs through the LOT lineage (section 9).

## 7. Analysis scenarios

The model exists to answer questions across domains, not just to store data. Three scenarios show how the same facts are sliced by different dimensions.

| Scenario | Dimensions | Measures | Answer it gives |
|---|---|---|---|
| 1. Gongju hub productivity | Location (Gongju), Module (SS / CS), Crop, Variety, Time (day / month) | Output, growing area, production period, marketable rate, output per unit area | Productivity and capacity of the Gongju hub by variety and module |
| 2. Quality versus environment | Module, Shaft Group, Variety, Growth Stage, Time, Environmental Parameter | Setpoint versus actual, growth rate, harvest weight, quality grade, defect rate | Which growing conditions are linked to which quality outcomes |
| 3. Production versus sales | Location, Crop / Variety, LOT, Product, Customer, Sales Channel, Time | Output, marketable quantity, shipped quantity, sales quantity, selling price, revenue, waste | How much of what was grown was sold, and the revenue it produced |

Scenario 2 is the core input for AI growth-recipe optimisation. Scenario 3 is the core input for demand-led production allocation by shaft, which is the main operating advantage of the gravity-descent system.

### 7.1 Nationwide scenarios

| Scenario | Dimensions | Measures | Answer it gives |
|---|---|---|---|
| 4. National supply and demand balance | Axis, Service Area, Hub, Variety, Time (day / week) | Demand forecast, planned output, stock, shortage or surplus by hub | Which hubs will be short or in surplus, and by how much, before it happens |
| 5. Complement hub transfers | Hub Relationship, Hub (from, to), Variety, Transportation, Time | Transferred boxes and kg, transfer cost, lead time, share of demand covered by the partner hub | Whether complement pairs (Gongju and Namwon, Gyeongju and Miryang) are balanced, and what transfers cost |
| 6. Hub and service area comparison | Hub, Hub Grade, Service Area, Delivery Line, Store, Time | Output per row, marketable rate, revenue per capita, delivery cost per box, waste | Which hubs and areas perform best on the same standard, and where to add a module set or a new hub |
| 7. Intercompany margin by entity | Legal Entity, Transaction Type, Hub, Product, Time | Intercompany sales, feed-use sales, cost, margin in USD | Profit of each entity and of the group, consolidated nationwide |

Because quality standards, crates, 5 kg boxes and barcodes are the same at every hub, these comparisons are like-for-like from the first day of each new hub.

### 7.2 Contamination tracing

The goal is to trace where contamination starts and how it spreads, and later to let AI predict it. No extra tables are needed: the keys above, plus five views in the simulator database, do the tracing.

| Question | How it is answered | View |
|---|---|---|
| Did the treatment actually work? | Before and after samples of the same job, log reduction per method | v_sanitation_verification |
| Which LOTs share a source? | LOTs grouped by seed lot, treatment batch, substrate batch or crate | v_seed_lot_cross_check |
| Did it spread to other shafts or floors? | Results by zone, floor and date | v_zone_hygiene_timeline |
| Where did a quality loss come from? | A LOT traced back to seed lot, treatment batch, substrate mix and batch, and product tests | v_lot_trace |
| How much seed and substrate does a crate really use? | Stock consumed divided by crates sown, against standard | v_back_calculated_use |

## 8. Physical storage pattern

OLAP never stores everything in one table. The same module produces records in several fact tables, each with its own grain, and they are joined through the module ID and LOT ID. The worked example below follows one LOT in one Gongju module (values are placeholders).

**Module and LOT context**

| Item | Value |
|---|---|
| Hub ID | GJ-01 |
| Facility ID | GJ-01-F01 |
| Module ID | GJ-01-F01-SS-08-01 |
| LOT ID | LOT-20261219-0001 |
| Crop ID | CROP-001 |
| Variety ID | VAR-001 |

**Fact_Production_Event** (one row = one event on one LOT)

| Event ID | Event type | Event time | LOT ID |
|---|---|---|---|
| EVT-001 | Seed input | 2026-12-19 | LOT-20261219-0001 |
| EVT-002 | Sowing | 2026-12-19 | LOT-20261219-0001 |
| EVT-003 | Germination | Time of occurrence | LOT-20261219-0001 |
| EVT-004 | Growing | Time of observation | LOT-20261219-0001 |
| EVT-005 | Harvest | Time of harvest | LOT-20261219-0001 |

**Fact_Environment** (one row = one sensor reading of one parameter)

| Time | Shaft group | Parameter | Actual value | Unit |
|---|---|---|---|---|
| 10:00 | SG-01 | Temperature | Measured | °C |
| 10:00 | SG-01 | Humidity | Measured | % |
| 10:00 | SG-01 | CO2 | Measured | ppm |
| 10:00 | SG-01 | PPFD | Measured | μmol/m²/s |

**Fact_Quality_Inspection** (one row = one inspection of one LOT)

| LOT ID | Inspection date | Weight | Grade |
|---|---|---|---|
| LOT-20261219-0001 | Harvest date | Measured | Inspection result |

High-frequency raw sensor data belongs in a time-series store. The warehouse receives either the raw readings or aggregates (for example hourly averages per shaft group), whichever the analysis needs.

## 9. Supporting structures

Seven structures sit beside the 28 facts and must be managed separately; without them, AI results cannot be traced or trusted.

| No. | Structure | Role |
|---|---|---|
| 1 | Event Log | Record of every operation and state change |
| 2 | Audit Log | Who changed data, when, and the values before and after |
| 3 | Data Quality | Missing values, outliers, sensor reliability |
| 4 | Recipe Version | Change history of growth recipes |
| 5 | Model Version | AI model versions and the training data they used |
| 6 | Relationship Mapping | Links between production LOT, processing LOT and shipment LOT |
| 7 | Forecast Version | Base time and result of each demand and production forecast |

Recipe version is the most important. If a recipe changes for the same variety, every LOT must record which version it was grown under; otherwise a quality difference cannot be attributed to the environment or to the recipe change.

LOT lineage must also be kept as its own structure. One production LOT can split into several product LOTs, and several production LOTs can merge into one processing LOT.

## 10. Layered data model

Fourteen layers run from the organization (L0) to intelligence (L13), and they group into four stages that close a loop: AI decisions are executed in the facility and their results come back as new facts.

```mermaid
flowchart TD
  M["Master Data + Dimension Model (L0 to L4)"] --> F["Operational Facts + Event Data (L5 to L12)"]
  F --> O[("Multidimensional OLAP (all layers)<br/>cross analysis, aggregation, trends, root cause")]
  O --> A["AI Decision + Physical Execution (L13)"]
  A -- "results measured and fed back as facts" --> F
```

| Layer | Area | Core data |
|---|---|---|
| L0 | Organization | Legal entities, organization units |
| L1 | Location | Country, axis, service area, delivery line, hub (9 hubs nationwide) |
| L2 | Facility | Building, facility, floor |
| L3 | Production Structure | Module, column, row, shaft, tray |
| L4 | Crop Master | Crop, variety, growth recipe |
| L5 | Production | Plan, seed, sowing, germination, growing, harvest |
| L6 | Environment and Control | Readings, setpoints, control results |
| L7 | Quality | Inspection, grade, marketability |
| L8 | Resource and Equipment | Materials, water, energy, equipment |
| L9 | Processing | Sorting, processing, packing |
| L10 | Inventory and Logistics | Stock, shipment, delivery |
| L11 | Market and Sales | Demand, orders, sales, customers |
| L12 | Finance | Cost, revenue, profitability |
| L13 | Intelligence | AI analysis, prediction, optimisation, decisions |

## 11. Design principles and next steps

Five principles should be fixed now, before any field is defined.

1. Every record carries a hierarchical identifier that rolls up from module to hub, service area, axis and country, for example Gongju (`GJ-01`).
2. Physical module ID and production LOT ID are always separate.
3. Column, row, shaft group and tray are independent position dimensions, each keeping its operating meaning: column = variety mix, row = output allocation, shaft group = growing environment control.
4. Production, environment, quality, resource and sales are separate facts, linked through conformed dimensions.
5. Measured values, setpoints, control results, AI predictions and AI decisions are never mixed in one field or table.

The model is judged by the questions it can answer. If a Gongju variety misses its quality target, the result must trace back to environment by growth stage, resources used, production LOT, recipe version and work history, and forward to which customer bought it and at what price.

**Field level:** the Dimension and Fact Dictionaries now define every field (ID, name, data type, unit, dimension, grain, collection frequency, AI role and generation rule).

The field dictionary (version 0.3, 2026-12-21) is in [`design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx`](../../design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx): 74 dimension tables (including DIM-116 operating rules, DIM-016 control segments and DIM-117 to DIM-121 for seed, substrate and hygiene), 28 facts and 6 support structures, 1,667 fields, with generation rules and scenarios for the 9-hub synthetic simulation. [`design/sql/tools/generate_ddl.py`](../../design/sql/tools/generate_ddl.py) turns it into the PostgreSQL schema.

## 12. Glossary

| Term | Meaning |
|---|---|
| Gravity-driven cultivation | Saessak production method: crates stacked in a vertical shaft descend tier by tier under gravity, with mechanical load transfer and controlled step-by-step lowering; input at the top, harvest at the bottom, empty crates returned |
| Integrated Control Motherboard | Architecture concept at the centre of the control system: it connects equipment and operating systems and manages the state of the whole facility. It joins the OLAP warehouse, events and real-time state, LOT lineage, and operating rules and recipes. It is not a device and does not replace individual equipment |
| AMR | Autonomous mobile robot; on floor 5 five AMRs place stacked bundles into five rows of one column at the same time |
| PLC | Programmable logic controller: the dedicated controller that runs real-time device control |
| Safety interlock | Controller logic, independent of AI, that blocks an unsafe action (emergency stop, overload, collision) and rejects commands outside the allowed range |
| Control segment | One floor x shaft group in a module (DIM-016), the unit environmental control and readings are recorded by |
| Cross-domain cascade | The chain by which one operating change spreads through linked dimensions and facts by rule (section 2.2) |
