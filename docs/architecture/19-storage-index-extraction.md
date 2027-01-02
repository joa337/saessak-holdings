# 19. Storage, index and extraction by party

**Status:** proposal for review, version 0.1, 2027-01-02. No hub is in operation yet. The data structure is not changed: the field dictionary and the SQL run order are as before, and the SQL of this proposal is in [`design/sql/proposed/`](../../design/sql/proposed/). Set by the founder: the warehouse is managed around the shaft, goods in and out of the logistics warehouse, and each party; servers attach where a party writes or extracts; a server carries out the permissions. The rest is proposed here.

**Drawing:** [`design/diagrams/OLAP_Store_Index_Extract_20270102.html`](../../design/diagrams/OLAP_Store_Index_Extract_20270102.html) (Korean and English)

Every figure below comes from 14 days of simulated operation of nine hubs (2027-01-01 to 01-14, seed 1, AI on) loaded into PostgreSQL 16. They test the structure. They are not production results.

## The test the design must pass

One box can be followed from the shaft, through the warehouse and delivery, to the sale and the accounts. And each party sees its own part of that path and no more.

## 1. What breaks today

| Break | Finding | Change |
|---|---|---|
| After harvest | A box carries only the LOT. A product LOT joins 1 to 4 production LOTs, so a box leads to 12 to 240 shafts, 70 on average | `Fact_Box_Content`: which harvest unit went into which box, with weight |
| Warehouse out | All 22,204 outgoing rows of FACT-011 have no LOT; daily stock has none either | Product LOT on every stock row; box scans at goods in and loading |
| Between companies | `lot_key` empty on all 2,090 rows of FACT-020 | One invoice line per product LOT |
| Sale | `lot_key` empty on all 22,504 rows of FACT-014. Order number and line are not unique there: 806 of 21,679 order lines have several sales lines, and 9,794 of 131,992 traced boxes sit on them | Shipment number, shipment line and product LOT on the sales line |
| Delivery | FACT-012 names one production LOT although the box comes from a product LOT that can join several | Product LOT on the shipment line |
| Store | FACT-033 and FACT-034 have no LOT field | Store stock by product LOT; the OPEN scan of [16](16-delivery-and-store-receiving.md) |
| Loading | 32 columns in 28 tables are too short or of the wrong type for the model's own simulated data. Decision numbers are text, but four facts store them as a number that points to another key | Correct the dictionary first. List: run `design/sql/proposed/check_column_types.py` |

With the change, a microgreens box leads to 1 or 2 shafts (1.49 on average, 95% of boxes) and a leafy-green box to 3 to 8. In the test every one of the 131,992 traced shipped boxes led to its shafts, its intercompany invoice, its warehouse receipt, its delivery and at least one sales line.

**Condition at the packing station.** The link holds only if produce is packed in harvest order and the station knows which harvest unit it is filling from. Where produce is mixed, the box is linked to every harvest unit of that stretch, so the trace is wider but never wrong. The machine supplier and the production director have to confirm the packing order.

**Limit at the till.** The till knows the dish, not the box. The OPEN scan shows which box was open at that time, and no more.

**Accounting rule.** FACT-014 also holds deliveries to our own stores, kitchens and bakeries: $1.57 million of $6.36 million in the test. Till sales (FACT-033) come on top. Group sales are therefore FACT-014 to outside customers plus FACT-033. Adding both tables in full counts the same produce twice.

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
| `Fact_Box_Scan` | Defined in 16; two steps are added | PACK at the hub and CENTER_IN at the logistics center |

Table numbers are given when the open pull requests on the dictionary are merged.

### One list of parties

Today one store is three records: a store (DIM-608), a site (DIM-607) and a customer called "Own store" (DIM-013). In `Dim_Party` it is one. Types: HOLDINGS, KOREA, APC (agricultural production company), SITE (an operating place of a company, such as a logistics center or kitchen), STORE, CUSTOMER, SUPPLIER. Document 20 (identity and access) adds AUDITOR, SYSTEM and PUBLIC for access.

### One owner on every record

| Field | Meaning |
|---|---|
| `owner_party_key` | The party whose record it is. Never empty |
| `counter_party_key` | The other side of a movement or trade: customer, supplier, buyer, receiving site. Only where there is one |

| Records | Owner | Counterparty |
|---|---|---|
| FACT-001 to 010, 022 to 028, 035 to 038 | Production company's site at the hub | Supplier for material receipts and resource use; receiver for residues |
| FACT-011, 012, 039, 040 | Logistics center or other warehouse site | Customer, store or site that receives |
| FACT-013, 014, 016 | Saessak Holdings Korea | Customer |
| FACT-015, 043, 045, 046, 047 | The company that carries the amount | Charged company; supplier |
| FACT-017 Predictions | The party that plans with it: Korea for demand, kitchen for ingredients, logistics center for its workload, the hub for the rest | |
| FACT-018 Decisions | The party that carries it out: kitchen, logistics center or hub | |
| FACT-019 Hub transfers | Sending logistics center | Receiving logistics center |
| FACT-020 Intercompany | Seller | Buyer |
| FACT-029 to 032 | The site | Supplier for purchases |
| FACT-033, 034, 041 | Store | |
| FACT-042 Seed orders, FACT-044 Funding | Hub that orders; company that receives | Supplier; company that pays |

All 40 facts got an owner on every row, and so did the facts of the open finance change that hold simulated rows (042, 043, 046). FACT-041, 044, 045 and 047 are empty in the simulation, so their rule is written but not proven. The permission server sets the owner from the identity of the writer; a sender cannot name another party as owner.

## 3. Index: one path for each way in

| Way in | Index | Tables |
|---|---|---|
| Shaft | position, date | FACT-002, 003, 009, Box Content |
| Harvest unit | harvest unit, unique | FACT-009 |
| Box | box number | Box Content, Box Scan |
| Product LOT | product LOT | Box Scan, FACT-011, 012, 014, 020, 034 |
| Warehouse | warehouse, date | FACT-011, 039, Box Scan |
| Party | owner, date; counterparty, date where filled | Every fact |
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

Identity, roles, the permission server and what happens when it is down belong to document 20 (identity and access). This design gives it one rule for every table: a party sees a row if it, or a party below it, is the owner or the counterparty.

Tested with a draft of that rule on every fact and the two box tables, for a production company, a store, a customer, a supplier and no party: the rows seen were exactly the expected rows in every table, and with no party set there were none.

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
| Production company, each hub | Sowing, environment, harvest, quality, packing | Approved plan, own shafts and LOTs, own sales to Korea, outcome of its boxes | Production and shipping | Shaft, owner |
| Korea: logistics | Receipt, stock, picking, loading, delivery, temperature | Orders without names, boxes on the way, LOT near its use-by date | Logistics center; Delivery | Warehouse, box, shipment |
| Korea: purchasing and kitchen | Ingredient receipts, batches | Forecast, ingredient and product stock | Purchasing and kitchen | Site, supplier |
| Korea: sales | Orders, sales, price | Stock that can be sold, delivery status, demand | Order and payment | Order, customer |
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
* A customer's trace shows where and when the box was grown, not prices between companies, other customers or staff.
* Daily summaries by party add up to the total of the facts. This is checked after each load.

## 6. Order of the change

| Step | Change | Done when |
|---|---|---|
| 1. Repair | Column lengths and types, decision numbers | All simulated data loads without an error |
| 2. Owner | `Dim_Party`, owner and counterparty | No record without an owner; each party sees only its rows |
| 3. Product LOT and box | `Dim_Product_LOT`, `Fact_Box_Content`, scans, product LOT on FACT-011, 012, 014, 020, 034 | Any shipped box leads to its shafts and its invoice line |
| 4. Indexes and months | Section 3 | The five questions answer within a second on a full year |
| 5. Extracts | Section 5 | Totals by party add up to the whole |

Each step starts in the field dictionary; the SQL, simulator, diagrams and counts on the website follow from it. The open pull requests on the dictionary come first.

## Not proven yet

| Point | Why |
|---|---|
| Packing in harvest order | The simulator has no packing order. The test assumes it |
| Box to sales line, store stock by LOT, OPEN scan | The fields do not exist yet |
| Boxes moved between hubs | Left out of the box test; 2,337 boxes in 14 days |
| Writing speed with the new indexes | Only reading was measured |
| Reading a trace across warehouse and lake | Design only |
