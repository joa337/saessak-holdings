# 19. Storage, index and extraction by party

**Status:** version 0.5, 2027-01-02. No hub is in operation yet. The founder approved the change on 2027-01-02, and the data structure now follows this document: field dictionary v0.9, the SQL in [`design/sql/`](../../design/sql/) and the simulator. Row permissions are in document 20. Set by the founder: the warehouse is managed around the shaft, goods in and out of the logistics warehouse, and each party; servers attach where a party writes or extracts; a server carries out the permissions; two companies operate in Korea and share one platform; Korea sells the farming corporation's produce on consignment, so that the farming corporation concentrates on production. Points marked as assumed are not confirmed.

**Drawing:** [`design/diagrams/OLAP_Store_Index_Extract_20270102.html`](../../design/diagrams/OLAP_Store_Index_Extract_20270102.html) (Korean and English)

Every figure below comes from 14 days of simulated operation of nine hubs (2027-01-01 to 01-14, seed 1, AI on) loaded into PostgreSQL 16, with every box written (`run_sim.py --boxes`). They test the structure. They are not production results.

## The test the design must pass

One box can be followed from the shaft, through the warehouse and delivery, to the sale and the accounts. And each party sees its own part of that path and no more.

## 1. What broke, and what closes it

| Break | Before | Now |
|---|---|---|
| After harvest | A box carried only the LOT. A product LOT joins 1 to 4 production LOTs, so a box led to 12 to 240 shafts, 70 on average | FACT-050 Box Content: which harvest unit went into which box, with weight |
| Warehouse out | None of 22,204 outgoing rows of FACT-011 had a LOT; daily stock had none either | Product LOT on every stock row of produce, eggs and fertilizer; FACT-051 Box Scan at packing, receipt, loading and handover |
| Between companies | No LOT on any row of FACT-020 | FACT-049 Production Supply: one handover line per product LOT, without a price. FACT-020 stays the money, by day and product |
| Sale | No LOT on any row of FACT-014. 806 of 21,679 order lines have several sales lines, so the order line alone does not find the box | Shipment number and product LOT on the sales line |
| Delivery | FACT-012 named one production LOT although the box comes from a product LOT that can join several | Product LOT on the shipment line |
| Store | FACT-033 and FACT-034 have no LOT | The last scan gives the store and the product LOT; what comes back is in FACT-054. Till sales name the dish only |
| Loading | 34 columns in 30 tables were too short or of the wrong type for the model's own simulated data. Decision numbers are text, but four facts stored them as a number that points to another key | Corrected in the dictionary. `design/sql/tools/check_column_types.py` lists none |

A box now leads to 1 or 2 shafts in 95% of cases (1.6 on average, 7 at most). In the run each of the 192,844 boxes holds 5 kg of known harvest units, and each of the 192,233 delivered boxes has its packing, receipt, loading and handover on record, also the 2,337 that moved between hubs first.

**Condition at the packing station.** The link holds only if produce is packed in harvest order and the station knows which harvest unit it is filling from. Where produce is mixed, the box is linked to every harvest unit of that stretch, so the trace is wider but never wrong. The machine supplier and the production director have to confirm the packing order.

**Limit at the till.** The till knows the dish, not the box. The OPEN scan shows which box was open at that time, and no more.

**Accounting rule.** FACT-014 also holds deliveries to our own stores, kitchens and bakeries: $1.57 million of $6.36 million in the test. Korea buys them for its own use (assumed, see below), so they are no customer sales: FACT-014 marks them `sale_basis` OWN, and customer sales CONSIGNMENT. Adding FACT-014 and the till sales (FACT-033) in full counts the same produce twice.

## 2. Store: three centres, one set of numbers

| Centre | Table | Its number |
|---|---|---|
| Shaft | FACT-009 Harvest, FACT-002 Production Event, Dim_Physical_Position | Shaft position, harvest unit |
| Goods in and out | FACT-011 Inventory, FACT-012 Logistics, FACT-039 LC Task, FACT-051 Box Scan | Box, product LOT, shipment |
| Party | `Dim_Party`, and an owner on every record | Party |

| New structure | One row is | Main fields |
|---|---|---|
| DIM-614 Party | One party, once | `party_id`, type, parent party, and its keys in DIM-606, 607, 608, 013 and 012 |
| DIM-124 Product LOT | One product LOT | Product, hub, packing date, use-by date, boxes, release status |
| SUP-007 Party Tree | One party below another | `same_company`; filled from DIM-614 |
| FACT-048 Production Request | One variety, hub and harvest day | Requested and accepted kilograms |
| FACT-049 Production Supply | One product LOT handed over | Planned, harvested, packed, handed over, accepted; grade |
| FACT-050 Box Content | One harvest unit in one box | `box_id`, `harvest_unit_id`, product LOT, production LOT, shaft, weight |
| FACT-051 Box Scan | One scan | Step, warehouse, vehicle, result. Steps of 16 plus PACK at the hub and CENTER_IN at the logistics center |
| FACT-052 Delivery Case, 053 Delivery Receipt, 054 Return, 055 Quality Claim, 058 Delivery Trip | Section 6 | |
| FACT-056 LOT Step Count | One LOT at one production step | Crates in, out, rejected |
| FACT-057 Energy Production | One source and hour | Energy made, used on site, sent out |

The model has 88 dimensions, 58 facts, 7 support structures and 2,696 fields, with 825 foreign keys and 420 indexes.

### One list of parties

Today one store is three records: a store (DIM-608), a site (DIM-607) and a customer called "Own store" (DIM-013). In DIM-614 it is one. Types: HOLDINGS, KOREA, APC (farming corporation, one per hub), SITE (an operating place of a company, such as a logistics center or kitchen), STORE, CUSTOMER, SUPPLIER. Document 20 (identity and access) adds AUDITOR, SYSTEM and PUBLIC for access.

### Two companies in Korea

| Company | Role (founder, 2027-01-02) | Places it runs |
|---|---|---|
| Saessak Holdings Korea | Holding company of Korea; distribution and logistics; sales and stores; food processing and dining | Logistics center, stores, central kitchen, bakery, office |
| Farming corporation, one per hub | Growing; recycling of by-products; fertilizer; farm-linked energy | Production hub, shipping warehouse, fertilizer plant, poultry farm |

Poultry at the farming corporation and one corporation per hub are assumptions until the founder confirms them.

* **The businesses of Korea are divisions, not parties.** A site carries `business_division` with the names of document 18: DISTRIBUTION, STORES and FOOD_PROCESSING in Korea; CROPS, LIVESTOCK and FERTILIZER in the farming corporation; SHARED for both. One company, one set of books, a result per division.
* **Korea is a holding and an operating company at once.** `party_tree` marks with `same_company` whether a path stays inside one company. Korea's daily work reads only its own records and those in which it is the holder or the counterparty. Only its holding role reads the farming corporations' records in full. Without this mark, a sales account of Korea would read every growing record.

### Sale on consignment: owner and holder

The farming corporation owns the goods until they are sold. Korea holds, delivers and sells them, and records all of it. Owner and holder are therefore two fields.

| Exchange | Record | Owner | Counterparty | Content |
|---|---|---|---|---|
| 1. What is needed | FACT-048 Production Request | Korea | Farming corporation | Kilograms by variety and date; the answer `accepted_kg`. No customer, order, price or forecast |
| 2. What was grown | FACT-049 Production Supply | Farming corporation | Korea | Planned and actual kilograms, quality grade, boxes handed over and accepted, by product LOT |
| 3. What it brought | Settlement in FACT-020, details in document 18 | Korea | Farming corporation | One line per day, farming corporation, kind and product: sales value, commission, Korea's own purchases, returns. The LOTs behind it are on the sales lines. No customer |

* **The farm plans from the request.** Korea's forecast ends in the request, and the farming corporation turns the request into a plan with its own yield and capacity. `request_id` is on FACT-001. In the run 1,778 requests asked for 1,059,650 kg and the farms accepted 964,110 kg (91%); 689 requests were met only in part. Korea sees that gap on the day of the request, not at the harvest.
* **Whose money is it?** Each box sold must name its farming corporation, and only the product LOT does. In the run 1,047 sales lines ($74,064 in 14 days, 1.2%) were produce moved from another hub. Without the LOT, the settlement would pay the wrong corporation. The product LOT is therefore needed for settlement, not only for tracing.
* **Checked against document 18.** The totals are those of its branch: $4,787,630 on consignment and $1,571,094 of Korea's own purchases. No consigned line has an owner other than the maker of its product LOT. Fertilizer has one sales line per batch now, so there are 77 more lines with the same value.
* **Who sees what.** After the handover the owner is the farming corporation itself, not its hub site, so an account at the hub sees no sales. Document 20 closes orders, sales, deliveries and customers to the farming corporation and leaves it its stock and its settlement.
* **Quality comes back without the customer.** FACT-055 Quality Claim, owner Korea, counterparty the farming corporation: refused and returned boxes by product LOT, day and reason. It is made from the receipts and returns of section 6 and names no customer.
* **Unsold produce** still belongs to the farming corporation. Leftovers from the logistics center that go to its poultry farm are a return, not the feed sale FACT-020 records today (186 rows). What a store leaves over is Korea's by then. Spent substrate and manure never leave it.
* **Assumed, not confirmed:** eggs and fertilizer follow the same rule as produce; what goes to Korea's own stores, kitchens and bakeries it buys when the boxes leave the logistics center, where a scan gives the count, so that the till needs no LOT for the settlement (packed eggs sold in stores stay on consignment); the contract says who bears waste and loss.

### Energy the farm makes

The model recorded energy used, not energy made. FACT-057 Energy Production takes one row per source and hour: energy made, used on site, sent out, and by-products used as input. Owner: the farming corporation. Energy is for the farm's own use. FACT-037 has a new purpose, ENERGY_INPUT. The table is empty in the simulation, because no energy plant is planned yet.

### One owner on every record

| Field | Meaning |
|---|---|
| `owner_party_key` | The party whose record it is. Never empty |
| `holder_party_key` | Who has the goods, or acts for the owner. Only where that is not the owner. The holder writes, the owner reads |
| `counter_party_key` | The other side of a movement or trade: customer, supplier, buyer, receiving site. Only where there is one |

| Records | Owner | Counterparty |
|---|---|---|
| Produce, eggs and fertilizer after the handover: FACT-011, 012, 014, 019, leftovers in FACT-037, box scans | The farming corporation that grew them. **Holder:** logistics center, or Korea for the sale | Customer or site that receives |
| FACT-001 to 010, 022 to 028, 035 to 038, 056, 057 | Farming corporation's site: hub, poultry farm or fertilizer plant | Supplier for material receipts and resource use; receiver for residues |
| FACT-011, 012, 014 for Korea's own goods, also what it bought for its stores and kitchens; FACT-039, 040, 058 | Logistics center or other warehouse site; Korea for FACT-014 | Customer, store or site that receives |
| FACT-013, 016 | Saessak Holdings Korea | Customer |
| FACT-015, 043, 045, 046, 047 | The company that carries the amount | Charged company; supplier |
| FACT-017 Predictions | The party that plans with it: Korea for demand, kitchen for ingredients, logistics center for its workload, the fertilizer plant for its output, the hub for the rest | |
| FACT-018 Decisions | Korea for ALLOC, which reads demand; otherwise the party that carries it out: kitchen, logistics center, fertilizer plant or hub | |
| FACT-020 Intercompany | The company that issues it | The other company |
| FACT-029 to 032 | The site | Supplier for purchases |
| FACT-033, 034, 041 | Store | |
| FACT-048 Request, 055 Claim | Saessak Holdings Korea | Farming corporation |
| FACT-049 Supply, 050 Box Content | Farming corporation for the supply; its hub for the box content | Korea for the supply |
| FACT-052, 053, 054 Cases, receipts, returns | Korea's logistics center | Customer, store or site that receives |
| FACT-042 Seed orders, FACT-044 Funding | Hub that orders; company that receives | Supplier; company that pays |

Where a record names a company, that company is its owner or its holder. The database refuses a row without an owner, in every fact. In the run every row has one, and the result equals an independent calculation from the sites, customers and LOTs for every fact. FACT-041, 044, 045, 047, 052, 055 and 057 are empty in the simulation, so their rule is written but not proven. The permission server sets the owner from the identity of the writer; a sender cannot name another party as owner. For goods on consignment the holder writes, and the product LOT sets the owner.

## 3. Index: one path for each way in

| Way in | Index | Tables |
|---|---|---|
| Shaft | position, date | FACT-002, 003, 009, Box Content |
| Harvest unit | harvest unit, unique | FACT-009 |
| Box | box number | Box Content, Box Scan |
| Product LOT | product LOT | Box Scan, FACT-011, 012, 014, 019, 049, 050, 051 |
| Warehouse | warehouse, date | FACT-011, 039, Box Scan |
| Party | owner, date; holder, date and counterparty, date where filled | Every fact |
| Order | order number, line | FACT-012, 013, 014 |
| Shipment, trip | shipment, trip number | FACT-012, 014, 039, 051, 053 |

Location and module carry the date as a second column. Monthly tables have a small block index on the date instead of a full one. Measure before adding any other index, because each one slows every write.

One year of boxes at nine hubs (8.2 million contents, 8.4 million movements), measured on test tables of the same form before the change, second run, milliseconds:

| Question | No index | With index |
|---|---:|---:|
| Which shafts is this box from? | 591 | 1.1 |
| Where did one shaft's boxes go in a month? | 1,355 | 2.0 |
| What came in and went out of one warehouse in a day, by LOT? | 698 | 31.7 |
| What did one store get in a week? | 755 | 0.8 |
| Who holds a recalled LOT? | 679 | 0.5 |

The two tables took 2.4 GB for the year and their indexes 0.9 GB. The scans are now four per box, about 20 million a year, so FACT-051 will be about twice as large as in that test. On the built tables with 14 days of data, `trace_box` answers in 7 ms for a box that moved between hubs, and `boxes_of_shaft` in 4 ms.

### Months and sensor values

* **Split by month:** FACT-002, 004, 005, 009, 011, 012, 050 and 051 (built for 2027); later the cold chain readings of 16. Three years stay online, as in [05](05-database-design.md); older months go to the lake. A trace reads both, and the box number carries the packing date, so it knows where to look.
* **Hourly sensor values in the warehouse.** The simulator writes one value a day per sensor. Document 05 plans one a minute. For 6,460 sensors that is 3.4 billion rows and about 800 GB a year, not the "tens of gigabytes" stated there before. Hourly average, lowest and highest make 57 million rows and about 14 GB. One-minute values stay in the lake, and an alarm keeps the minutes around it.

## 4. Permission: what this design hands over

Identity, roles, the permission server and what happens when it is down belong to document 20 (identity and access). This design gives it one rule for every table: a party sees a row if it, or a party below it in the same company, is the owner, the holder or the counterparty.

Inside one company by default; across companies only for a holding role. Tested with a draft of that rule on every fact, the two box tables and the production request, for both companies, a logistics center, a hub, a store, a fertilizer plant, a customer, a supplier, no party, and the two holding roles: the rows seen were exactly the expected rows in every table, and with no party set there were none. Korea's own business sees 0.56 million rows, its holding role 1.42 million.

The building blocks are built (owner, holder, counterparty, DIM-614, SUP-007). Found in the present [`050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql) and handed to document 20: row rules cover 14 of 40 facts, so a hub manager reads 19 others for the whole country; any new role that is not a hub manager sees everything; and reading a monthly partition directly skips the rule.

## 5. Extract: defined questions, not open tables

A server never reads raw tables freely. The extracts are built in [`080_extracts.sql`](../../design/sql/080_extracts.sql), schema `serve`: 12 views and 2 trace functions. It calls a defined extract, through the permission server, as the signed-in person or as itself.

| Route | For | Source | Fresh |
|---|---|---|---|
| Look up | One box, order, shaft or LOT | Warehouse, live | Seconds after loading |
| Daily sheet | A party's day: in, out, stock, sales | Views that carry the owner; stored daily summaries only if a view becomes slow | After each load |
| Close | Finance, audit | Monthly close, each total linked to its records | Monthly |
| Bulk | AI training, multi-year analysis, UK | Frozen copy in the lake | Nightly |
| Public | Released open data | Published files | By release |

| View or function in `serve` | Answers |
|---|---|
| `production_request` | What Korea needs, by variety and date, and what the farm accepted |
| `production_day` | What a hub harvested, packed and handed over, with quality |
| `settlement_month` | What a farming corporation gets for a month |
| `warehouse_day`, `stock_for_sale` | Goods in, out and on hand by LOT; what can be sold |
| `delivery`, `supplier_delivery` | Every stop with its signature; what a supplier brought |
| `customer_order` | A customer's own orders and deliveries |
| `sales_day`, `store_day`, `store_sales_day`, `cost_month` | Sales, stores and cost for Korea and finance |
| `trace_box`, `boxes_of_shaft` | From a box back to its shafts; from a shaft to its boxes |

| Party | Writes | Extracts | Server | Found by |
|---|---|---|---|---|
| Farming corporation, each hub | Sowing, environment, harvest, quality, packing; by-products, fertilizer, energy; answer to the request | Production request, own shafts and LOTs, boxes accepted or refused, settlement | Production and shipping | Shaft, owner |
| Korea: logistics | Receipt, stock, picking, loading, delivery, temperature | Orders without names, boxes on the way, LOT near its use-by date | Logistics center; Delivery | Warehouse, box, shipment |
| Korea: food processing and dining | Ingredient receipts, batches | Forecast, ingredient and product stock | Food processing and dining | Site, supplier |
| Korea: sales | Orders, sales, price, production request, settlement | Stock that can be sold, delivery status, demand | Order and payment | Order, customer |
| Store | Receipt, opening, stock count, till sales | Boxes due today, own stock and sales | Data collection; Order and payment | Store, product LOT |
| Direct supply customer | Order | Own orders, deliveries, where each box was grown | Order and payment | Order, box |
| Supplier | Nothing directly | Own deliveries and inspection results | Web and API | Supplier |
| Finance, audit, executives | Cost, settlement, close | Totals by company and hub with their records | Finance | Company, month |
| Saessak Holdings (UK) | Group standards | Every country, every party | Own copy in London | Country, company |
| AI | Predictions, proposals | What the signed-in user may see; scheduled jobs read a frozen training set | AI | Owner, LOT, date |
| Equipment at the hub | Readings, results | Approved plans only | Data collection; Command | Shaft, equipment |

Rules for every extract:

* It names its owner fields and the time of its data.
* Views run with the caller's rights (`security_invoker = true`). Materialized views are not used, because row rules do not apply to them.
* A customer's trace shows where and when the box was grown, not commission or settlement between companies, other customers or staff.
* Totals by party add up to the total of the facts. `design/sql/tools/check_storage.sql` checks this after each load; in the run every total agrees.

## 6. From field entry to the signature

The founder set the flow (2027-01-02): field entry, quantity at each production step, quality, agreement with the WMS, vehicle to transport (VMS to TMS), the customer's signature as the end, and returns in the same flow. Each step was checked against the data model and the simulated run.

| Step | What was missing | Now |
|---|---|---|
| Field entry and quantity per step | No count after placement, through germination and descent | FACT-056: one count per LOT at each of 10 steps from sowing to packing. In the run 9,538 of 793,568 crates are rejected at harvest, none earlier, because the simulator loses none there |
| Quality | No hold. A failed LOT was not stopped at packing or loading | `release_status` on DIM-124: HELD, RELEASED, REJECTED. Only RELEASED can be loaded. The simulator releases every LOT |
| Agreement with the WMS | The farming corporation's shipping warehouse had no stock rows, and two companies shared one count | Stock rows at the shipping warehouse; packed, handed over and accepted boxes are separate fields in FACT-049. A difference opens a case, and Korea is answerable for the accepted count |
| Picking | 8,154 boxes for our own kitchens and bakeries had no pick task | They have pick and staging tasks |
| VMS to TMS | No trip record that joins vehicle, driver and stops | `trip_id` on the shipment and FACT-058, one row per trip |
| Signature | No signature anywhere | FACT-053 |
| Returns | No record of what came back, why and what became of it | FACT-054 |

**Two findings on delivery.** At 800 kg a vehicle, the morning wave needs about 10 trips at Gongju and 37 at Miryang, but the plan has 3 to 5 fresh-goods vehicles per hub: only 714 of 2,774 delivery trips have a planned vehicle. And the wave plan starts picking at 02:00, while the harvest is at 04:00. Vehicle load and wave times are placeholders; both need a decision before the fleet is ordered.

### One chain of counts

Per product LOT, later per box: sown, harvested, packed, handed over by the farming corporation, received by the WMS, loaded, signed for, returned. Each count is made by the party that holds the produce at that moment, and compared with the one before. Document 16 already does this from planned to accepted; this adds the production side before it and the returns after it. The cases of 16 (FACT-052) have three more steps: PRODUCTION, PACKING and CENTER_IN.

### The signature closes the delivery

FACT-053 Delivery Receipt, one row per shipment line; a stop has one signature time:

| Field | Meaning |
|---|---|
| `receipt_id`, `shipment_id`, `trip_id` | The stop |
| `signed_ts`, `signer_party_key`, `signer_role` | When, for which party, in which role. No name |
| `sign_method` | SIGNATURE for a customer, CONFIRM for our own store, UNATTENDED with a photo until someone confirms |
| `accepted_boxes`, `refused_boxes` | What was signed for |
| `signature_ref` | Number of the signature file. The file and the name stay on the delivery server |

* Signed: the shipment is delivered, and the sales line is made from the accepted boxes, not the loaded ones.
* Not signed: the shipment stays open, and no sale is recorded.
* A trip ends when every stop is signed or its boxes have come back, and the vehicle has returned.

### Returns run the same way back

FACT-054 Return, one row per box or product LOT that comes back:

| Field | Meaning |
|---|---|
| `return_id`, `receipt_id`, `box_id`, product LOT | What came back, and from which delivery |
| `return_reason` | REFUSED, UNDELIVERED, CUSTOMER, RECALL, LEFTOVER |
| `return_result` | RESTOCK, FEED, WASTE. Produce that left a customer's hands is never restocked |
| `sales_doc_id`, `settlement_id` | The sale and the settlement it corrects |

Leftovers from our stores were never sold, so they correct no sale. In the run 4,408 returns from our stores weigh 190,598 kg, because the simulated store orders are far above what the recipes use; that is a known fault of the simulator, not a forecast.

Both tables also carry `location_key`, the owner and the counterparty, like the other tables of 16, so hub and party rules apply to them.

### Two companies, two sets of accounts

| Moment | Farming corporation | Saessak Holdings Korea |
|---|---|---|
| WMS accepts the boxes | No sale. Its stock, now held by Korea | Holds the goods, no purchase |
| Customer signs | Sale to the customer | Commission |
| Boxes leave the logistics center for Korea's own stores and kitchens (assumed) | Sale to Korea | Purchase |
| Settlement | Receives sales value less commission | Pays it out |
| Return, waste | Less sales or stock, as the contract says | Commission corrected |

Each record has one owner, so each company's books are made from its own records, and the group total removes the commission and the sales between them (document 18, finance). Invoices on consignment, the rate of the commission and the rules for trade between related companies are for the tax accountant and a lawyer to confirm.

## 7. State of the change

| Step | Change | Result of the check |
|---|---|---|
| 1. Repair | Column lengths and types, decision numbers | All simulated data loads without an error; all 825 foreign keys hold |
| 2. Owner | DIM-614, owner, holder and counterparty; request and supply | No row without an owner |
| 3. Product LOT and box | DIM-124, FACT-050, FACT-051, product LOT on FACT-011, 012, 014, 019 | Every box leads to its shafts and its farming corporation |
| 4. Indexes and months | Section 3 | Built; the year test is to be repeated on the built tables |
| 5. Counts, signature, returns | Section 6 | Every shipment is signed for and on a trip |
| 6. Extracts | Section 5 | Totals equal the facts |

The simulator checks steps 2, 3 and 5 on every run (V-15 to V-18).

## Not proven yet

| Point | Why |
|---|---|
| Packing in harvest order | The simulator assumes it |
| Counts that differ, holds, refusals, quality claims | The fields exist, but the simulator makes none of them |
| Store stock by LOT, OPEN scan | No LOT at the till. The OPEN step exists and is not simulated |
| Energy, reservations, funding | Tables are empty |
| Writing speed with the new indexes, a full year on the built tables | Only reading was measured, on test tables |
| Reading a trace across warehouse and lake | Design only |
| Cold chain readings and the other fields of 16 | Left to the delivery design |
