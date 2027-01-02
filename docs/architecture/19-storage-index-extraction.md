# 19. Storage, index and extraction by party

**Status:** proposal for review, version 0.4, 2027-01-02. No hub is in operation yet. The data structure is not changed: the field dictionary and the SQL run order are as before, and the SQL of this proposal is in [`design/sql/proposed/`](../../design/sql/proposed/). Set by the founder: the warehouse is managed around the shaft, goods in and out of the logistics warehouse, and each party; servers attach where a party writes or extracts; a server carries out the permissions; two companies operate in Korea and share one platform; Korea sells the farming corporation's produce on consignment, so that the farming corporation concentrates on production. The rest is proposed here.

**Drawing:** [`design/diagrams/OLAP_Store_Index_Extract_20270102.html`](../../design/diagrams/OLAP_Store_Index_Extract_20270102.html) (Korean and English)

Every figure below comes from 14 days of simulated operation of nine hubs (2027-01-01 to 01-14, seed 1, AI on) loaded into PostgreSQL 16. They test the structure. They are not production results.

## The test the design must pass

One box can be followed from the shaft, through the warehouse and delivery, to the sale and the accounts. And each party sees its own part of that path and no more.

## 1. What breaks today

| Break | Finding | Change |
|---|---|---|
| After harvest | A box carries only the LOT. A product LOT joins 1 to 4 production LOTs, so a box leads to 12 to 240 shafts, 70 on average | `Fact_Box_Content`: which harvest unit went into which box, with weight |
| Warehouse out | All 22,204 outgoing rows of FACT-011 have no LOT; daily stock has none either | Product LOT on every stock row; box scans at goods in and loading |
| Between companies | `lot_key` empty on all 2,090 rows of FACT-020 | One handover line per product LOT, without a price |
| Sale | `lot_key` empty on all 22,504 rows of FACT-014. Order number and line are not unique there: 806 of 21,679 order lines have several sales lines, and 9,794 of 131,992 traced boxes sit on them | Shipment number, shipment line and product LOT on the sales line |
| Delivery | FACT-012 names one production LOT although the box comes from a product LOT that can join several | Product LOT on the shipment line |
| Store | FACT-033 and FACT-034 have no LOT field | Store stock by product LOT; the OPEN scan of [16](16-delivery-and-store-receiving.md) |
| Loading | 32 columns in 28 tables are too short or of the wrong type for the model's own simulated data. Decision numbers are text, but four facts store them as a number that points to another key | Correct the dictionary first. List: run `design/sql/proposed/check_column_types.py` |

With the change, a microgreens box leads to 1 or 2 shafts (1.49 on average, 95% of boxes) and a leafy-green box to 3 to 8. In the test every one of the 131,992 traced shipped boxes led to its shafts, its handover to Korea, its warehouse receipt, its delivery and at least one sales line.

**Condition at the packing station.** The link holds only if produce is packed in harvest order and the station knows which harvest unit it is filling from. Where produce is mixed, the box is linked to every harvest unit of that stretch, so the trace is wider but never wrong. The machine supplier and the production director have to confirm the packing order.

**Limit at the till.** The till knows the dish, not the box. The OPEN scan shows which box was open at that time, and no more.

**Accounting rule.** FACT-014 also holds deliveries to our own stores, kitchens and bakeries: $1.57 million of $6.36 million in the test. Korea buys them for its own use (proposed below), so they are no customer sales: document 18 marks them `sale_basis` OWN, and customer sales CONSIGNMENT. Adding FACT-014 and the till sales (FACT-033) in full counts the same produce twice.

## 2. Store: three centres, one set of numbers

| Centre | Table | Its number |
|---|---|---|
| Shaft | FACT-009 Harvest, FACT-002 Production Event, Dim_Physical_Position | Shaft position, harvest unit |
| Goods in and out | FACT-011 Inventory, FACT-012 Logistics, FACT-039 LC Task, `Fact_Box_Scan` (16) | Box, product LOT, shipment |
| Party | `Dim_Party`, and an owner on every record | Party |

| New structure | One row is | Main fields |
|---|---|---|
| `Dim_Party` | One party, once | `party_id`, type, parent party, and its keys in DIM-606, 607, 608, 013 and 012 |
| `Dim_Product_LOT` | One product LOT | Product, hub, packing date, use-by date, boxes |
| `Fact_Box_Content` | One harvest unit in one box | `box_id`, `harvest_unit_id`, product LOT, production LOT, shaft, weight |
| `Fact_Box_Scan` | Defined in 16; two steps are added | PACK at the hub and CENTER_IN at the logistics center, also at the receiving center of a transfer between hubs |

Table numbers are given when the open pull requests on the dictionary are merged.

### One list of parties

Today one store is three records: a store (DIM-608), a site (DIM-607) and a customer called "Own store" (DIM-013). In `Dim_Party` it is one. Types: HOLDINGS, KOREA, APC (farming corporation, one per hub), SITE (an operating place of a company, such as a logistics center or kitchen), STORE, CUSTOMER, SUPPLIER. Document 20 (identity and access) adds AUDITOR, SYSTEM and PUBLIC for access.

### Two companies in Korea

| Company | Role (founder, 2027-01-02) | Places it runs |
|---|---|---|
| Saessak Holdings Korea | Holding company of Korea; distribution and logistics; sales and stores; food processing and dining | Logistics center, stores, central kitchen, bakery, office |
| Farming corporation, one per hub | Growing; recycling of by-products; fertilizer; farm-linked energy | Production hub, shipping warehouse, fertilizer plant, poultry farm |

Poultry at the farming corporation and one corporation per hub are assumptions until the founder confirms them.

* **The businesses of Korea are divisions, not parties.** A site of Korea carries `division`: LOGISTICS, SALES or FOOD. One company, one set of books, a result per division.
* **Korea is a holding and an operating company at once.** `party_tree` marks with `same_company` whether a path stays inside one company. Korea's daily work reads only its own records and those in which it is the holder or the counterparty. Only its holding role reads the farming corporations' records in full. Without this mark, a sales account of Korea would read every growing record.

### Sale on consignment: owner and holder

The farming corporation owns the goods until they are sold. Korea holds, delivers and sells them, and records all of it. Owner and holder are therefore two fields.

| Exchange | Record | Owner | Counterparty | Content |
|---|---|---|---|---|
| 1. What is needed | `Fact_Production_Request` | Korea | Farming corporation | Kilograms by variety and date; the answer `accepted_kg`. No customer, order, price or forecast |
| 2. What was grown | `Fact_Production_Supply` | Farming corporation | Korea | Planned and actual kilograms, quality grade, boxes handed over and accepted, by product LOT |
| 3. What it brought | Settlement in FACT-020, details in document 18 | Korea | Farming corporation | One line per day, farming corporation, kind and product: sales value, commission, Korea's own purchases, returns. The LOTs behind it are on the sales lines. No customer |

* **The farm plans from the request.** Today one AI decision (ALLOC) goes from demand and stock straight to the sowing plan, and its record shows forecast and surplus to the hub. It is split in two: Korea's forecast ends in the request, and the farming corporation turns the request into a plan with its own yield and capacity. `request_id` goes on FACT-001. In the run all 2,814 plan rows lead to one of 1,778 requests, and the plans cover 93% of the kilograms those requests need. The answer `accepted_kg` is what would show Korea that gap.
* **Whose money is it?** Each box sold must name its farming corporation, and only the product LOT does. In the run 1,047 sales lines ($74,064 in 14 days, 1.2%) were produce moved from another hub. Without the LOT, the settlement would pay the wrong corporation. The 24,766 outgoing and daily stock rows at Korea's logistics centers, and sales lines have none today. The product LOT is now needed for settlement, not only for tracing.
* **Checked against document 18.** Its branch now writes the LOT and the farming corporation on each sale. On the same 14 days both designs give the same result: 17,060 consigned lines worth $4,787,631, 5,444 own lines worth $1,571,094, and no consigned line whose corporation differs from that of its LOT. Its stock rows name the owner as well, so moved boxes keep their farm. The handover itself has no row there; it will be `Fact_Production_Supply`.
* **Who sees what.** After the handover the owner is the farming corporation itself, not its hub site, so an account at the hub sees no sales. Document 20 closes orders, sales, deliveries and customers to the farming corporation and leaves it its stock and its settlement.
* **Quality comes back without the customer.** `Fact_Quality_Claim`, owner Korea, counterparty the farming corporation: refused and returned boxes by product LOT, day and reason. It is made from the receipts and returns of section 6 and names no customer.
* **Unsold produce** still belongs to the farming corporation. Leftovers from the logistics center that go to its poultry farm are a return, not the feed sale FACT-020 records today (186 rows). What a store leaves over is Korea's by then. Spent substrate and manure never leave it.
* **Assumed, not confirmed:** eggs and fertilizer follow the same rule as produce; what goes to Korea's own stores, kitchens and bakeries it buys when the boxes leave the logistics center, where a scan gives the count, so that the till needs no LOT for the settlement (packed eggs sold in stores stay on consignment); the contract says who bears waste and loss.

### Energy has no place yet

The model records energy used, not energy made. DIM-306 knows grid electricity and on-site solar, and in the run all 532 energy rows of FACT-006 are grid electricity. Proposed: `Fact_Energy_Production`, one row per source and hour: site, source, energy made, used on site, sent out, and by-products used as input. Owner: the farming corporation. Energy is for the farm's own use. Energy from biomass also needs a new entry in DIM-306 and a new purpose in FACT-037.

### One owner on every record

| Field | Meaning |
|---|---|
| `owner_party_key` | The party whose record it is. Never empty |
| `holder_party_key` | Who has the goods, or acts for the owner. Only where that is not the owner. The holder writes, the owner reads |
| `counter_party_key` | The other side of a movement or trade: customer, supplier, buyer, receiving site. Only where there is one |

| Records | Owner | Counterparty |
|---|---|---|
| Produce, eggs and fertilizer after the handover: FACT-011, 012, 014, 019, leftovers in FACT-037, box scans | The farming corporation that grew them. **Holder:** logistics center, or Korea for the sale | Customer or site that receives |
| FACT-001 to 010, 022 to 028, 035 to 038, energy production | Farming corporation's site: hub, poultry farm or fertilizer plant | Supplier for material receipts and resource use; receiver for residues |
| FACT-011, 012, 014 for Korea's own goods, also what it bought for its stores and kitchens; FACT-039, 040 | Logistics center or other warehouse site; Korea for FACT-014 | Customer, store or site that receives |
| FACT-013, 016 | Saessak Holdings Korea | Customer |
| FACT-015, 043, 045, 046, 047 | The company that carries the amount | Charged company; supplier |
| FACT-017 Predictions | The party that plans with it: Korea for demand, kitchen for ingredients, logistics center for its workload, the fertilizer plant for its output, the hub for the rest | |
| FACT-018 Decisions | Korea for ALLOC, which reads demand; otherwise the party that carries it out: kitchen, logistics center, fertilizer plant or hub | |
| FACT-020 Intercompany | The company that issues it | The other company |
| FACT-029 to 032 | The site | Supplier for purchases |
| FACT-033, 034, 041 | Store | |
| Box Content; delivery cases, receipts and returns | Farming corporation's site for what is packed; Korea's logistics center for the rest | The other side: customer, store or farming corporation |
| FACT-042 Seed orders, FACT-044 Funding | Hub that orders; company that receives | Supplier; company that pays |

Where a record names a company, that company is its owner or its holder. All 40 facts got an owner on every row, and so did the facts of the open finance change that hold simulated rows (042, 043, 046). FACT-041, 044, 045 and 047 are empty in the simulation, so their rule is written but not proven. The permission server sets the owner from the identity of the writer; a sender cannot name another party as owner. For goods on consignment the holder writes, and the product LOT sets the owner.

## 3. Index: one path for each way in

| Way in | Index | Tables |
|---|---|---|
| Shaft | position, date | FACT-002, 003, 009, Box Content |
| Harvest unit | harvest unit, unique | FACT-009 |
| Box | box number | Box Content, Box Scan |
| Product LOT | product LOT | Box Scan, FACT-011, 012, 014, 020, 034 |
| Warehouse | warehouse, date | FACT-011, 039, Box Scan |
| Party | owner, date; holder, date and counterparty, date where filled | Every fact |
| Order | order number, line | FACT-012, 013, 014 |

Today's indexes are on date, location, module and production LOT, one column each. Location and module get the date as a second column, and the plain date index goes where the party index covers the question. Measure before adding any other index, because each one slows every write.

One year of boxes at nine hubs (8.2 million contents, 8.4 million movements), second run, milliseconds:

| Question | No index | With index |
|---|---:|---:|
| Which shafts is this box from? | 591 | 1.1 |
| Where did one shaft's boxes go in a month? | 1,355 | 2.0 |
| What came in and went out of one warehouse in a day, by LOT? | 698 | 31.7 |
| What did one store get in a week? | 755 | 0.8 |
| Who holds a recalled LOT? | 679 | 0.5 |

The two tables take 2.4 GB for the year and their indexes 0.9 GB.

### Months and sensor values

* **Split by month:** FACT-002, 004, 005, 009, 011, 012, Box Content, Box Scan and the cold chain readings of 16. Three years stay online, as in [05](05-database-design.md); older months go to the lake. A trace reads both, and the box number carries the packing date, so it knows where to look.
* **Hourly sensor values in the warehouse.** The simulator writes one value a day per sensor. Document 05 plans one a minute. For 6,460 sensors that is 3.4 billion rows and about 800 GB a year, not the "tens of gigabytes" stated there. Hourly average, lowest and highest make 57 million rows and about 14 GB. One-minute values stay in the lake, and an alarm keeps the minutes around it.

## 4. Permission: what this design hands over

Identity, roles, the permission server and what happens when it is down belong to document 20 (identity and access). This design gives it one rule for every table: a party sees a row if it, or a party below it in the same company, is the owner, the holder or the counterparty.

Inside one company by default; across companies only for a holding role. Tested with a draft of that rule on every fact, the two box tables and the production request, for both companies, a logistics center, a hub, a store, a fertilizer plant, a customer, a supplier, no party, and the two holding roles: the rows seen were exactly the expected rows in every table, and with no party set there were none. Korea's own business sees 0.56 million rows, its holding role 1.42 million.

Found in the present [`050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql) and handed to document 20: row rules cover 14 of 40 facts, so a hub manager reads 19 others for the whole country; any new role that is not a hub manager sees everything; and reading a monthly partition directly skips the rule.

## 5. Extract: defined questions, not open tables

A server never reads raw tables freely. It calls a defined extract, through the permission server, as the signed-in person or as itself.

| Route | For | Source | Fresh |
|---|---|---|---|
| Look up | One box, order, shaft or LOT | Warehouse, live | Seconds after loading |
| Daily sheet | A party's day: in, out, stock, sales | Daily summary tables that carry the owner | After each load |
| Close | Finance, audit | Monthly close, each total linked to its records | Monthly |
| Bulk | AI training, multi-year analysis, UK | Frozen copy in the lake | Nightly |
| Public | Released open data | Published files | By release |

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
* Daily summaries by party add up to the total of the facts. This is checked after each load.

## 6. From field entry to the signature

The founder set the flow (2027-01-02): field entry, quantity at each production step, quality, agreement with the WMS, vehicle to transport (VMS to TMS), the customer's signature as the end, and returns in the same flow. Each step was checked against the data model and the simulated run.

| Step | In the model today | Missing | Change |
|---|---|---|---|
| Field entry and quantity per step | Crates at seeding, sowing and harvest; frames at the floor-5 transfer. In the run all 2,814 harvested LOTs have as many crates harvested as sown | No count after placement, through germination and descent. Crates lost on the way show only at harvest | One count per LOT at each of the 13 steps of DIM-101: in, out, rejected with cause |
| Packing | 980,163 kg in, 964,220 kg out, 15,943 kg waste, 192,844 boxes | Nothing in the totals | Box link of section 1 |
| Quality | One inspection per LOT, grade and defects | No hold. A failed LOT is not stopped at packing or loading, and a stock row has no quality state | `release_status` on the product LOT: HELD, RELEASED, REJECTED. Only RELEASED can be loaded |
| Agreement with the WMS | Packed, handed over and received boxes agree for all 1,778 product LOTs, because the simulator writes one number three times | The farming corporation's shipping warehouse has no stock rows. Two companies share one count, so a difference cannot appear | The farming corporation scans out, the WMS scans in, each on its own record. A difference opens a case, and Korea is answerable for the accepted count |
| Picking | 192,233 boxes shipped, 184,079 picked | 8,154 boxes for our own kitchens and bakeries have no pick task | Give internal deliveries pick tasks as well |
| VMS to TMS | Vehicle on every shipment; the messages are designed in 16 | No trip record that joins vehicle, driver and stops | `trip_id` on the shipment, and one trip row with departure, return and distance |
| Signature | Handover and receipt are designed in 16 for stores; customers confirm the count on a one-time page | No signature anywhere | `Fact_Delivery_Receipt`, below |
| Returns | `returned_qty` on the sale (never filled), the RETURN and LEFTOVER scans | No record of what came back, why, what became of it, and which settlement it corrects | `Fact_Return`, below |

### One chain of counts

Per product LOT, later per box: sown, harvested, packed, handed over by the farming corporation, received by the WMS, loaded, signed for, returned. Each count is made by the party that holds the produce at that moment, and compared with the one before. Document 16 already does this from planned to accepted; this adds the production side before it and the returns after it. The cases of 16 (`Fact_Delivery_Case`) get three more steps: PRODUCTION, PACKING and CENTER_IN.

### The signature closes the delivery

`Fact_Delivery_Receipt`, one row per stop:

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

`Fact_Return`, one row per box or product LOT that comes back:

| Field | Meaning |
|---|---|
| `return_id`, `receipt_id`, `box_id`, product LOT | What came back, and from which delivery |
| `return_reason` | REFUSED, UNDELIVERED, CUSTOMER, RECALL, LEFTOVER |
| `result` | RESTOCK, FEED, WASTE. Produce that left a customer's hands is never restocked |
| `sales_doc_id`, `settlement_id` | The sale and the settlement it corrects |

Leftovers from our stores were never sold, so they correct no sale. Cages and other reusable carriers are counted per trip, out and back.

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

## 7. Order of the change

| Step | Change | Done when |
|---|---|---|
| 1. Repair | Column lengths and types, decision numbers | All simulated data loads without an error |
| 2. Owner | `Dim_Party`, owner, holder and counterparty; production request and supply | No record without an owner; each party sees only its rows |
| 3. Product LOT and box | `Dim_Product_LOT`, `Fact_Box_Content`, scans, product LOT on FACT-011, 012, 014, 020, 034 | Any shipped box leads to its shafts and its farming corporation |
| 4. Indexes and months | Section 3 | The five questions answer within a second on a full year |
| 5. Counts, signature, returns | Section 6 | Every box shipped is signed for, returned or in an open case |
| 6. Extracts | Section 5 | Totals by party add up to the whole |

Each step starts in the field dictionary; the SQL, simulator, diagrams and counts on the website follow from it. The open pull requests on the dictionary come first.

## Not proven yet

| Point | Why |
|---|---|
| Packing in harvest order | The simulator has no packing order. The test assumes it |
| Box to sales line, store stock by LOT, OPEN scan | The fields do not exist yet. The test pairs each sales line with its shipment line to find the farming corporation |
| Counts that differ, holds, signatures, returns | The simulator makes none of them, so section 6 is design only |
| Boxes moved between hubs | Left out of the box test; 2,337 boxes in 14 days |
| Writing speed with the new indexes | Only reading was measured |
| Reading a trace across warehouse and lake | Design only |
