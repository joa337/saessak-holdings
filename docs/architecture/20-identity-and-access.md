# 20. Identity and access management (IAM)

**Status:** proposal for review, version 0.4, 2027-01-02. No hub is in operation yet, no product or cloud service is chosen, and the SQL run order is unchanged: the files of this design are in [`design/sql/proposed/`](../../design/sql/proposed/).

**Set by the founder (2027-01-02):** servers stand where each party writes to the OLAP warehouse and takes from it. Carrying out permissions needs a server of its own. The AI answers within the rights of the person who is connected. AI for outside users and AI for staff are two uses. There are two operating companies: Saessak Holdings Korea, which is both the Korean holding company and the operator of logistics, sales, stores, food processing and restaurants, and the farming corporation, which grows, turns by-products into resources, makes fertilizer and produces farm-linked energy. No separate company for sales, logistics or processing. Each keeps its own books. Korea sells the produce **on consignment**, and the farming corporation concentrates on production and does not deal with the outside. Everything else here is a proposal.

This document decides who may enter, through which server, and what they may do there. Document [19](https://github.com/joa337/saessak-holdings/pull/16) (proposed) decides how the data is stored and gives every record an owner. Document [08](08-access-control.md) stays in force until this one is approved; the differences are listed at the end.

## The rule in one line

> A person or machine can do something only if **their role** allows it, **the server they came through** allows it, and **the record belongs to their own party**, is held by it, or is a deal they are part of. Anything not allowed is closed.

```mermaid
flowchart LR
  WHO["Who<br/>staff, customer,<br/>machine, scheduled job"] --> DIR["Company directory<br/>one sign-in,<br/>two-step or passkey"]
  DIR --> SRV["Server of the party<br/>for example logistics center"]
  SRV -- "1 may this person do this here?" --> PERM{{"Permission server<br/>role AND server AND party"}}
  PERM -- "2 short-lived token" --> SRV
  PERM --> LOG[("Access log")]
  SRV -- "3 token with every request" --> DB[("OLAP warehouse<br/>checks the token again<br/>on every table and row")]
```

## 1. Parties: two companies, kept apart

The legal structure stays simple, two companies, and the platform joins their work. The platform is one; the records, books and responsibility are not.

| Party | What it is | Owns these records |
|---|---|---|
| Saessak Holdings (UK) | Holding company | The platform, its design and standards; reads every country |
| Saessak Holdings Korea | Korean holding company and operating company | Group management. Three businesses, which are divisions and not companies: logistics; sales and stores; food processing and restaurants. One set of books, with a result per division |
| Farming corporation | One per hub (assumed until the founder says otherwise) | Growing, harvest, quality, shipping warehouse, by-products, fertilizer, farm-linked energy, its own books. Poultry and the sale of fertilizer also stay here (assumed) |
| Site, store | A logistics center, kitchen or store, below one of the two companies | Its own daily records |
| Direct-delivery customer | Restaurant, canteen | Nothing in the warehouse; sees its own orders and deliveries |
| Supplier, partner | Seed, substrate, equipment | No sign-in for now |
| Auditor | Outside or internal | Nothing; reads |
| System | Servers, machines, AI | Nothing of its own; acts for one of the parties |
| Public | Visitors, outside AI | Nothing; reads what is published |

Four rules keep the companies apart:

1. **A server of one company does not open for the other company's staff.** Finance of the farming corporation and finance of Saessak Holdings Korea are two servers with two sets of books.
2. **Nobody writes in the books of the other company**, not even the executive of the parent. Each company's own executive approves its own monthly close, and one person cannot keep the books of both.
3. **A deal between the two is one record.** Whoever makes the record owns it, the other is its counterparty, and both read the same line. Korea makes the settlement.
4. **Only group management reads across both:** the country executive, the production and quality directors, and the auditor. No AI job does: each company has its own.

### Consignment: owner and holder

Produce stays the farming corporation's until it is sold, while Korea stores, delivers and sells it. A record of such goods therefore names two parties.

| Party on the record | Reads | Writes and corrects |
|---|---|---|
| Owner (farming corporation) | Yes, where its roles reach: stock and settlement | Only before handover, while nobody else holds the goods |
| Holder (Korea: logistics center or sales) | Yes | Yes. It cannot change whose goods they are |
| Counterparty (customer, store) | Yes | No |

**What passes between the two companies is three things, with quality feedback on the second, and nothing else:**

| From | To | What | Record |
|---|---|---|---|
| Korea | Farming corporation | Volume needed, per variety and day | `fact_production_request` (field dictionary v0.9) |
| Farming corporation | Korea | Volume planned and made, with quality grade | `fact_production_supply` (field dictionary v0.9) |
| Korea | Farming corporation | Boxes refused for quality, by product LOT and reason, without the customer | `fact_quality_claim` (field dictionary v0.9) |
| Korea | Farming corporation | Settlement: sold, in stock, discarded, commission | `fact_intercompany_transaction` |

Orders, customers, prices, deliveries, returns, kitchens and stores are **closed to every account of the farming corporation**, whatever its role, and it has no role that deals with outside parties. Customers, suppliers of Korea and outside AI connect through Korea only. Seeing its own stock at Korea is the one addition to the three. The decision behind a request (ALLOC) shows demand, so it stays with Korea; the farming corporation reads the request only.

**Saessak Holdings Korea wears two hats, so its rights are split in two.** *Group management* reads both companies, appoints people and approves the Korean monthly close, but enters no order, price, stock or delivery. *Business operation* works only in Korea's own records and cannot open the farming corporation's servers. One person may hold a role of each kind; each right in a session carries the role that gave it.

In the SQL the farming corporation has the code `APC` (agricultural production corporation), the code document 19 uses.

## 2. Servers: whose they are

<!-- policy:owners -->
| Server | Belongs to | Run by | Accountable | Whose records | What the other company sees |
|---|---|---|---|---|---|
| Permission server | Saessak Holdings (UK) | Saessak Holdings Korea | Country executive | Accounts, roles and the access log of everyone | The rights are common; each company asks for and approves the rights of its own people |
| Food processing and restaurants | Saessak Holdings Korea | Saessak Holdings Korea | Kitchen lead | Korea: ingredient orders, receipts, kitchen, bakery and food processing batches | Nothing |
| Production and shipping | Farming corporation of the hub | Saessak Holdings Korea, as a service under contract | Hub manager | Farming corporation: sowing, growth, harvest, quality, shipping, poultry, by-products, fertilizer, farm-linked energy | Korea: production and quality directors, the executive and the auditor only; sales and finance staff cannot sign in |
| Logistics center (WMS) | Saessak Holdings Korea | Saessak Holdings Korea | Logistics lead | Korea: picking, loading, waves. Produce in stock stays the farming corporation's; Korea holds it and keeps its records | Farming corporation: cannot sign in; reads its own stock in its own server |
| Delivery (TMS, VMS) | Saessak Holdings Korea | Saessak Holdings Korea | Logistics lead | Korea: vehicles, trips, handover, signature, returns | Nothing |
| Finance, Saessak Holdings Korea | Saessak Holdings Korea | Saessak Holdings Korea | Country executive | Korea: its own books, pay, invoices, bank | Nothing. A deal between the two companies is one record that both read |
| Finance, farming corporation | Farming corporation, one set of books each | Each farming corporation | Farming corporation executive | Farming corporation: its own books, pay, invoices, bank | Korea: the executive and the auditor read totals; Korea finance staff cannot sign in and cannot write |
| Web and API | Saessak Holdings (UK) | Saessak Holdings Korea | Country executive | Published copies only | The same as everyone outside |
| Orders and payments | Saessak Holdings Korea | Saessak Holdings Korea | Sales manager | Korea: orders, customers, addresses, payments, store sales, and sales on consignment for the farming corporation | Nothing. The farming corporation gets the volume asked for and the settlement, not orders, customers or prices |
| AI, staff door | Saessak Holdings (UK) | Saessak Holdings Korea | Country executive | Models, and the questions of each user kept apart | Each user gets answers from the records of their own company and role; each company has its own forecasting job |
| AI, outside door | Saessak Holdings (UK) | Saessak Holdings Korea | Country executive | Nothing of its own | Customers see only their own orders and deliveries |
| Command | Shared platform; every approval and result belongs to the owner of the equipment | Saessak Holdings Korea | Hub manager for growing equipment, logistics lead for warehouse robots | Owner of the equipment: commands sent and their results | One machine identity per company, so a command for one company never uses the approval of another |
| Data collection | Shared platform; every record belongs to the company where the device stands | Saessak Holdings Korea | Hub manager; logistics lead; store lead | Owner of the device | Nothing; a device can only write for its own company |
<!-- /policy:owners -->

"Run by" is not "owned by". Where Saessak Holdings Korea runs a server for a farming corporation, a service contract between the two should say so (see open points).

## 3. Access path to each server

Nobody reaches the warehouse directly. People have no database account at all.

| Server | Who comes in | Path | How they prove it | Never |
|---|---|---|---|---|
| Web and API | Anyone | Internet, public zone | Not needed for published pages; limits on the number of calls | Has no right in the warehouse; serves published copies |
| AI, outside door | Visitors, outside AI, customers | Internet, public zone, separate from the staff AI | Visitors: none, published data only. Customers: sign-in | No staff data, no freight cost, no proposal |
| Orders and payments | Customers, sales staff, payment provider | Customers and provider through the public API; staff through the staff door | Customer sign-in; signed messages from the provider; staff sign-in | Card numbers are never held |
| Food processing and restaurants, logistics center, delivery | Staff of Saessak Holdings Korea; drivers by phone | Staff door, business zone | Staff sign-in; shared scanners need a personal code or badge | No farming corporation staff |
| Production and shipping | Staff of the farming corporation; the two directors | Staff door, business zone | Staff sign-in | No sales or finance staff |
| Finance, one per company | Finance team, executive, auditor; HR for staff codes in the Korean one | Staff door, closed part of the business zone | Staff sign-in; fresh two-step sign-in to correct or approve | Names and pay of one person do not leave this server |
| AI, staff door | Signed-in staff; the scheduled forecasts | Staff door, data zone | The person's own token, or the job's own identity | Cannot approve, correct or send a command |
| Data collection | Site stores, sensors, scanners | National private network | Device certificate, one per device, tied to one company and place | Reads no records; adds only |
| Command | Site stores and warehouse robots | National private network, control zone | Certificates on both sides; signed plans | No person signs in. Not reachable from the internet |
| Permission | The other servers | Data zone, internal only | Server certificates | Holds no business data |

**Who may sign in to which server.** A role that is not on the list is refused, even if it could read something there.

<!-- policy:doors -->
| Server | Roles that may sign in |
|---|---|
| Food processing and restaurants | Kitchen lead, Kitchen staff, Quality director, Country executive, Auditor |
| Production and shipping | Farming corporation executive, Hub manager, Production staff, Quality staff, Production director, Quality director, Country executive, Auditor |
| Logistics center (WMS) | Logistics lead, Warehouse worker, Country executive, Auditor |
| Delivery (TMS, VMS) | Logistics lead, Driver, Country executive, Auditor |
| Finance, Saessak Holdings Korea | Finance team, Country executive, Auditor, HR officer |
| Finance, farming corporation | Finance team, Farming corporation executive, Country executive, Auditor |
| Orders and payments | Sales manager, Store lead, Store staff, Direct-delivery customer, Country executive, Auditor |
| AI, staff door | Every staff role with a right |
| AI, outside door | Direct-delivery customer |
<!-- /policy:doors -->

## 4. Roles

People get a role **at a party**: "hub manager at the Gongju farming corporation", "store staff at store 001". Moving to another hub changes the party, not the role.

<!-- policy:roles -->
| Role | Part | Works for | Given by approval of | Decisions it may approve |
|---|---|---|---|---|
| Holdings (UK): directors and the readers they name | Outside the two companies | Group | Appointment as director | - |
| Country executive | Group management | Korea and its farming corporations | Holdings (UK): directors and the readers they name | Monthly close |
| Finance team | Each company | One company: Korea or one farming corporation | Country executive | - |
| Auditor | Group management | Korea and its farming corporations | Holdings (UK): directors and the readers they name | - |
| Production director | Group management | Korea and its farming corporations | Country executive | ALLOC, TRANSFER, ENV, AMR_INPUT, FLOCK_RANGE, FERT_BATCH |
| Quality director | Group management | Korea and its farming corporations | Country executive | - |
| Sales manager | Business operation | Saessak Holdings Korea only | Country executive | - |
| Farming corporation executive | Farming corporation | One farming corporation (hub) | Country executive | Monthly close |
| Hub manager | Farming corporation | One farming corporation (hub) | Farming corporation executive | ENV, AMR_INPUT, FLOCK_RANGE, FERT_BATCH |
| Production staff | Farming corporation | One farming corporation (hub) | Hub manager | - |
| Quality staff | Farming corporation | One farming corporation (hub) | Hub manager | - |
| Kitchen lead | Business operation | One site (logistics center, kitchen) | Country executive | KITCH_PLAN, PO_REORDER |
| Kitchen staff | Business operation | One site (logistics center, kitchen) | Kitchen lead | - |
| Logistics lead | Business operation | One site (logistics center, kitchen) | Country executive | LC_WAVE, LC_AMR_TASK, STORE_REPL, SHIP, ROUTE |
| Warehouse worker | Business operation | One site (logistics center, kitchen) | Logistics lead | - |
| Driver | Business operation | One site (logistics center, kitchen) | Logistics lead | - |
| Store lead | Business operation | One store | Sales manager | - |
| Store staff | Business operation | One store | Store lead | - |
| Direct-delivery customer | Outside the two companies | One customer | Sales manager | - |
| HR officer | Group management | Korea and its farming corporations | Country executive | - |
| Permission administrator | Platform | Korea and its farming corporations | Country executive | - |
| Platform administrator | Platform | Korea and its farming corporations | Country executive | - |
<!-- /policy:roles -->

Saessak Holdings (UK) does not pass through the country's permission server. It keeps the separate reading right of [02](02-data-sovereignty-and-accounts.md), so nobody in a country can switch it off.

A driver has no right in the warehouse: the delivery server shows only the driver's own stops of the day. Outside visitors have no role.

### Two people, not one

<!-- policy:conflicts -->
| Role | Not together with | Why |
|---|---|---|
| Permission administrator | Any other role | The person who runs the permission server holds no business role |
| Platform administrator | Any other role | The person who runs the servers holds no business role |
| Auditor | Any other role | An auditor holds no other role |
| Finance team | Country executive | Entering the monthly close and approving it are two people |
| Finance team | Farming corporation executive | Entering the monthly close and approving it are two people |
<!-- /policy:conflicts -->

Nobody gives a right to themselves. One person asks, the role named in "Given by approval of" approves, and the system refuses anything else. While the company is small one founder may hold several business roles, but the administrator account must be a separate account from the working account.

## 5. What each role may do

**R** read, **A** add a new record, **C** correct with a reason, **P** propose a decision, **V** approve. A dash means closed. C and V need a fresh two-step sign-in. Nobody can delete.

<!-- policy:matrix -->
**Company-wide roles**

| Area | Country executive | Finance team | Auditor | Production director | Quality director | Sales manager | HR officer |
|---|---|---|---|---|---|---|---|
| Catalogue | R | R | R | R | R | R | - |
| Internal reference | R A C | R | R | R | R | R | - |
| Growing and quality standards | R | - | R | R A C | R A C | - | - |
| Plan and harvest | R | R | R | R A C | R | - | - |
| Growing records | R | - | R | R A C | R | - | - |
| Environment and equipment | R | - | R | R | R | - | - |
| Quality and hygiene | R | - | R | R | R A C | - | - |
| Poultry, by-products and fertilizer | R | R | R | R A C | R | - | - |
| Purchasing | R | R | R | R | R | - | - |
| Kitchen and bakery | R | R | R | - | R | - | - |
| Stock and transfers | R | R | R | R | R | R | - |
| Box scans | R | - | R | R | R | R | - |
| Exchange between the two companies | R | R | R | R | R | R | - |
| Delivery and warehouse work | R | R | R | R | R | R | - |
| Orders and sales | R | R | R | R | - | R A C | - |
| Store sales and stock | R | R | R | - | - | R | - |
| Customers, contracts, prices | R | R | R | - | - | R A C | - |
| Cost and labour totals | R | R A C | R | - | - | - | - |
| Funding, assets, monthly close | R V | R A C | R | - | - | - | - |
| AI predictions and decisions | R | - | R | R P V | R | R P | - |
| Staff codes | R | - | R | - | - | - | R A C |
| Change and event logs | R | - | R | - | - | - | - |

**Roles of one hub, site, store or customer**

| Area | Farming corporation executive | Hub manager | Production staff | Quality staff | Kitchen lead | Kitchen staff | Logistics lead | Warehouse worker | Store lead | Store staff | Direct-delivery customer |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Catalogue | R | R | R | R | R | R | R | R | R | R | R |
| Internal reference | R | R | R | R | R | R | R | R | R | R | - |
| Growing and quality standards | R | R | R | R | - | - | - | - | - | - | - |
| Plan and harvest | R | R A | R A | R | - | - | - | - | - | - | - |
| Growing records | R | R A | R A | R | - | - | - | - | - | - | - |
| Environment and equipment | R | R | R | R | - | - | - | - | - | - | - |
| Quality and hygiene | R | R | - | R A | - | - | - | - | - | - | - |
| Poultry, by-products and fertilizer | R | R A | R A | R | - | - | - | - | - | - | - |
| Purchasing | R | R A | - | - | R A C | R A | - | - | - | - | - |
| Kitchen and bakery | - | - | - | - | R A C | R A | - | - | - | - | - |
| Stock and transfers | R | R A | R A | - | R | - | R A C | R A | - | - | - |
| Box scans | R | R A | R A | R | - | - | R A C | R A | R | R | - |
| Exchange between the two companies | R | R A | R | - | - | - | R | - | - | - | - |
| Delivery and warehouse work | - | - | - | - | R | - | R A C | R A | R | R | R |
| Orders and sales | - | - | - | - | - | - | - | - | - | - | R |
| Store sales and stock | - | - | - | - | - | - | - | - | R A C | R A | - |
| Customers, contracts, prices | - | - | - | - | - | - | - | - | - | - | R |
| Cost and labour totals | R | - | - | - | - | - | - | - | - | - | - |
| Funding, assets, monthly close | R V | - | - | - | - | - | - | - | - | - | - |
| AI predictions and decisions | R | R P V | - | - | R P V | R P | R P V | - | - | - | - |
| Staff codes | - | - | - | - | - | - | - | - | - | - | - |
| Change and event logs | - | - | - | - | - | - | - | - | - | - | - |
<!-- /policy:matrix -->

The areas cover every table of the warehouse. A table that is in no area is closed.

<!-- policy:areas -->
| Area | Holds | Tables | Row rule | Farming corporation |
|---|---|---|---|---|
| Catalogue | Crops, varieties, products, menu, calendar, grades | 15 | shared | by role |
| Internal reference | Hubs, sites, stores, positions, equipment, LOT list, code lists | 63 | shared | by role |
| Growing and quality standards | Recipes, set points and their limits, sanitation methods, quality standards | 7 | shared | by role |
| Plan and harvest | Production plan, harvest, packing, which shaft is in which box, hub capacity, energy and water use, energy made | 7 | party | by role |
| Growing records | Sowing, descent, growth, floor-5 movements | 4 | party | by role |
| Environment and equipment | Sensor readings, control actions, equipment state | 3 | party | by role |
| Quality and hygiene | Inspections, sanitation, hygiene tests, zone movements | 4 | party | by role |
| Poultry, by-products and fertilizer | Flocks, eggs, residues, fertilizer | 4 | party | by role |
| Purchasing | Purchase orders, receipts, material and ingredient stock | 5 | party | by role |
| Kitchen and bakery | Batches and the ingredients used | 2 | party | closed |
| Stock and transfers | Warehouse stock and movements, transfers between hubs | 3 | party | by role |
| Box scans | Every scan of a box from packing to handover | 1 | party | by role |
| Exchange between the two companies | Volume Korea asks for and volume the farming corporation makes, per variety and day, with quality grade, and boxes refused for quality with the reason. No customer, no price. The settlement is in cost | 3 | party | by role |
| Delivery and warehouse work | Deliveries, trips, signatures, returns, open cases, warehouse tasks, waves | 7 | party | closed |
| Orders and sales | Orders, sales, reservations, demand | 4 | party | closed |
| Store sales and stock | Store sales per menu item, store stock | 2 | party | closed |
| Customers, contracts, prices | Customer codes, supply agreements; prices only for company-wide roles | 3 | customer | closed |
| Cost and labour totals | Cost, transfers between companies, labour cost by group | 3 | party | by role |
| Funding, assets, monthly close | Funding, use of funds, assets, management accounts | 6 | party | by role |
| AI predictions and decisions | Predictions, proposals and their approval | 2 | party | by role |
| Staff codes | Staff codes, job and team; no names or pay | 1 | country | by role |
| Change and event logs | Who changed what; LOT links across hubs | 3 | country | by role |
<!-- /policy:areas -->

Row rules: *shared*: everyone with the right reads all rows. *party*: only rows the party owns or is counterparty to. *company*: rows of the company. *customer*: a customer reads only its own row. *country*: company-wide roles of Saessak Holdings Korea only.

## 6. What each server lets its users do

A right counts only where the server also has it. The auditor may read cost, but not through the delivery server.

<!-- policy:servers -->
| Area | Food processing and restaurants | Production and shipping | Logistics center (WMS) | Delivery (TMS, VMS) | Finance, Saessak Holdings Korea | Finance, farming corporation | Orders and payments | AI, staff door | AI, outside door |
|---|---|---|---|---|---|---|---|---|---|
| Catalogue | R | R | R | R | R | R | R | R | R |
| Internal reference | R | R | R | R | R A C | R | R | R | - |
| Growing and quality standards | - | R A C | - | - | R | R | - | R | - |
| Plan and harvest | R | R A C | - | - | R | R | R | R | - |
| Growing records | - | R A C | - | - | R | R | - | R | - |
| Environment and equipment | - | R | - | - | R | R | - | R | - |
| Quality and hygiene | - | R A C | - | - | R | R | - | R | - |
| Poultry, by-products and fertilizer | - | R A C | - | - | R | R | - | R | - |
| Purchasing | R A C | R A | - | - | R | R | - | R | - |
| Kitchen and bakery | R A C | - | - | - | R | - | - | R | - |
| Stock and transfers | R | R A | R A C | R | R | R | R | R | - |
| Box scans | - | R A | R A C | R A | R | - | R | R | - |
| Exchange between the two companies | - | R A | R | - | R | R | R | R | - |
| Delivery and warehouse work | R | - | R A C | R A C | R | - | R | R | R |
| Orders and sales | - | - | - | - | R | - | R A C | R | R |
| Store sales and stock | - | - | - | - | R | - | R A C | R | - |
| Customers, contracts, prices | - | - | - | - | R A C | - | R A C | R | R |
| Cost and labour totals | - | - | - | - | R A C | R A C | - | R | - |
| Funding, assets, monthly close | - | - | - | - | R A C V | R A C V | - | R | - |
| AI predictions and decisions | R V | R V | R V | R V | R | R | R | R P | - |
| Staff codes | - | - | - | - | R A C | - | - | - | - |
| Change and event logs | - | - | - | - | R | - | - | - | - |
<!-- /policy:servers -->

Work done without a person, such as a nightly load, runs under the server's own identity with its own, smaller list:

<!-- policy:services -->
| Server | Reads | Adds | Proposes |
|---|---|---|---|
| Permission server | - | - | - |
| Food processing and restaurants | Catalogue, Internal reference, Purchasing, Kitchen and bakery, AI predictions and decisions | Purchasing, Kitchen and bakery | - |
| Production and shipping | Catalogue, Internal reference, Growing and quality standards, Plan and harvest, Growing records, Environment and equipment, Quality and hygiene, Poultry, by-products and fertilizer, Purchasing, AI predictions and decisions, Stock and transfers, Exchange between the two companies, Box scans | Plan and harvest, Growing records, Quality and hygiene, Poultry, by-products and fertilizer, Purchasing, Stock and transfers, Exchange between the two companies, Box scans | - |
| Logistics center (WMS) | Catalogue, Internal reference, Delivery and warehouse work, Orders and sales, Store sales and stock, AI predictions and decisions, Stock and transfers, Exchange between the two companies, Box scans | Delivery and warehouse work, Stock and transfers, Box scans | - |
| Delivery (TMS, VMS) | Catalogue, Internal reference, Delivery and warehouse work, Stock and transfers, Box scans | Delivery and warehouse work, Box scans | - |
| Finance, Saessak Holdings Korea | Catalogue, Internal reference, Plan and harvest, Poultry, by-products and fertilizer, Purchasing, Kitchen and bakery, Delivery and warehouse work, Orders and sales, Store sales and stock, Customers, contracts, prices, Cost and labour totals, Funding, assets, monthly close, Stock and transfers, Exchange between the two companies, Box scans | Cost and labour totals, Funding, assets, monthly close | - |
| Finance, farming corporation | Catalogue, Internal reference, Plan and harvest, Poultry, by-products and fertilizer, Purchasing, Cost and labour totals, Funding, assets, monthly close, Stock and transfers, Exchange between the two companies | Cost and labour totals, Funding, assets, monthly close | - |
| Web and API | - | - | - |
| Orders and payments | Catalogue, Internal reference, Delivery and warehouse work, Orders and sales, Store sales and stock, Customers, contracts, prices, Stock and transfers, Exchange between the two companies, Box scans | Orders and sales, Store sales and stock, Exchange between the two companies | - |
| AI, staff door | Catalogue, Internal reference, Growing and quality standards, Plan and harvest, Growing records, Environment and equipment, Quality and hygiene, Poultry, by-products and fertilizer, Purchasing, Kitchen and bakery, Delivery and warehouse work, Orders and sales, Store sales and stock, Customers, contracts, prices, AI predictions and decisions, Stock and transfers, Exchange between the two companies, Box scans | AI predictions and decisions | AI predictions and decisions |
| AI, outside door | - | - | - |
| Command | Catalogue, Internal reference, Growing and quality standards, AI predictions and decisions | Growing records, Environment and equipment | - |
| Data collection | Catalogue, Internal reference | Plan and harvest, Growing records, Environment and equipment, Quality and hygiene, Poultry, by-products and fertilizer, Delivery and warehouse work, Store sales and stock, Stock and transfers, Box scans | - |
<!-- /policy:services -->

**Extracts.** Servers ask through the ready-made extracts of document 19 (schema `serve`). Each is open to the servers below and runs with the rights of the person or job that calls it, so the same extract shows each party its own rows.

<!-- policy:extracts -->
| Extract | Called from |
|---|---|
| `serve.production_request` | Production and shipping, Orders and payments, AI, staff door |
| `serve.production_day` | Production and shipping, Orders and payments, AI, staff door |
| `serve.settlement_month` | Finance, Saessak Holdings Korea, Finance, farming corporation, AI, staff door |
| `serve.warehouse_day` | Logistics center (WMS), Production and shipping, Finance, Saessak Holdings Korea, AI, staff door |
| `serve.delivery` | Logistics center (WMS), Delivery (TMS, VMS), Orders and payments, AI, staff door |
| `serve.stock_for_sale` | Logistics center (WMS), Orders and payments, AI, staff door |
| `serve.sales_day` | Orders and payments, Finance, Saessak Holdings Korea, AI, staff door |
| `serve.store_day` | Orders and payments, Finance, Saessak Holdings Korea, AI, staff door |
| `serve.store_sales_day` | Orders and payments, Finance, Saessak Holdings Korea, AI, staff door |
| `serve.customer_order` | Orders and payments, AI, outside door |
| `serve.supplier_delivery` | Food processing and restaurants, Finance, Saessak Holdings Korea |
| `serve.cost_month` | Finance, Saessak Holdings Korea, Finance, farming corporation, AI, staff door |
| `serve.trace_box` | AI, staff door |
| `serve.boxes_of_shaft` | Production and shipping, AI, staff door |
<!-- /policy:extracts -->

## 7. AI: who asks decides, and each company has its own job

| Use | Identity | Reads | May do |
|---|---|---|---|
| Staff ask the staff AI | The person's own token | What that person could read anyway, for their company and place | Answer; propose kinds of decisions the role may propose |
| Customers and visitors ask the outside AI | Customer: own token. Visitor: none | Customer: own orders and deliveries. Visitor: published data | Answer |
| Farm AI, every day | One job per farming corporation, no user | Its own growing, environment, quality and stock records, and the volume asked for. No orders, customers, prices or deliveries | Write forecasts and proposals for its own hub |
| Korea AI, every day | One job of Saessak Holdings Korea, no user | Orders, sales, stores, kitchens, deliveries, stock held, and the volume the farms report. No growing records | Write forecasts and proposals for Korea, including how much each hub should grow |

* Every question is a new request with the user's token, so two people who ask the same thing get different answers.
* Chat history and stored answers are kept per user and never reused for another.
* A stored forecast has an owner like any other record. It is filtered again when someone reads it.
* A model can reveal what it was trained on. Each company's models are trained on that company's records, and forecasts shown to a user are read from the warehouse, not recalled from the model.
* Text in a question or a document cannot widen access: the rights are in the token, which the AI cannot change.

## 8. From sowing to signature: who records each step

| Step | Recorded by | Through | Written to | Must match |
|---|---|---|---|---|
| Sowing, floor-5 input, descent | Production staff; machines | Production and shipping; data collection | Growing records | Plan approved for the day |
| Environment | Sensors | Data collection | Environment and equipment | Set point limits |
| Harvest: crates, kg | Production staff; scales | Production and shipping; data collection | Plan and harvest | LOT and shaft position |
| Quality inspection, grade | Quality staff, not the person who harvested | Production and shipping | Quality and hygiene | LOT |
| Packing into boxes | Production staff | Production and shipping | Plan and harvest | Harvest kg = packed kg + loss |
| Out of the hub's shipping warehouse | Production staff | Production and shipping | Stock, owner: farming corporation | Box numbers |
| Handover on consignment | Production staff ship; warehouse worker receives | Production and shipping; logistics center | Stock, owner: farming corporation, holder: Korea | Boxes shipped = boxes received + difference |
| Into the logistics center (WMS) | Warehouse worker; scanner | Logistics center | Stock, holder: Saessak Holdings Korea | Boxes shipped |
| Picking, loading | Warehouse worker; robots | Logistics center | Logistics | Order lines |
| Vehicle, trip, temperature (VMS, TMS) | Logistics lead; driver; vehicle device | Delivery | Logistics | Boxes loaded |
| Handover and customer's signature | Driver, on the phone; the customer signs on it | Delivery | Time and result to the warehouse; signature and name stay on the delivery server | Boxes handed over |
| Returns and empties | Driver; warehouse worker on arrival | Delivery; logistics center | Logistics | Boxes out = accepted + returned |
| Invoice | Finance of Saessak Holdings Korea | Finance, Saessak Holdings Korea | Orders and sales | Signed quantity |
| Settlement with the farming corporation | Finance of Saessak Holdings Korea; finance of the farming corporation checks it | Finance, both companies read the same record | Cost, both companies as parties | Received = sold + in stock + discarded |

Every step is added by a different hand from the one that checks it, and each has the LOT, box or order number that ties it to the step before. Recorded steps are not changed; a correction keeps the old value, the new value, the person and the reason.

## 9. The permission server

| Job | How |
|---|---|
| Who is it | Takes the sign-in of the company directory. Keeps a code for each person, not the name |
| What may they do | Role AND server AND party, from the tables above. Gives a random token that works for that server only, for 15 minutes, and is renewed while the person works. Machines: 60 minutes |
| Give and end rights | Asks for two people. Ending a right or an account closes open sessions at once |
| Record | Every opening, refusal and request: who, when, through which server, for what |

It does not hold business data and cannot read any.

**The rights table is not edited on the running system.** It is one file, [`design/iam/policy/iam_policy.json`](../../design/iam/policy/iam_policy.json), changed by a reviewed pull request. The SQL and the tables of this document are made from it, so they cannot drift apart.

**If the permission server stops:**

| What | Happens |
|---|---|
| Hubs | Keep running on the signed plans in the site store. Emergency stop and interlocks never depend on it |
| People already working | Until their token ends, at most 15 minutes |
| New sign-ins, approvals, corrections | Wait. Nothing opens by default |
| Device records | Kept on site and sent later |
| Repair | Runs as two copies. Two sealed emergency accounts, held by two people, restore the service; using one raises an alarm and is reviewed |

## 10. People and devices over time

| Event | Action |
|---|---|
| Someone joins | HR registers the person and asks for the role; the approving role approves |
| Moves to another hub or team | The old right is ended, the new one is asked for. Rights do not pile up |
| Leaves | Account disabled the same day; every session ends at once |
| Temporary help, outside technician | Right with an end date from the start |
| Device replaced or lost | Certificate revoked; the new device gets its own |
| Every three months | Each company's executive confirms the list of its people and rights; unused rights are removed |

**Sign-in.** At least one phishing-resistant method (passkey or security key) for everyone, required for approvals, finance and administrators. Sign in again at least every 24 hours and after one hour without use, the limits NIST advises for this level ([SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html)).

**Keeping the records.** The Korean standard for protecting personal data asks for at least three years for the record of rights given, changed and ended, and at least one year for access logs, or two years from 50,000 people or when identification numbers are processed ([summary of Articles 5 and 8](https://itwiki.kr/w/%EA%B0%9C%EC%9D%B8%EC%A0%95%EB%B3%B4%EC%9D%98_%EC%95%88%EC%A0%84%EC%84%B1_%ED%99%95%EB%B3%B4%EC%A1%B0%EC%B9%98_%EA%B8%B0%EC%A4%80), read 2027-01-02; confirm against the legal text). Proposal: keep both for five years, with a copy that the administrators cannot change.

## 11. What was tested

The rules are written for PostgreSQL 16 in [`060_iam.sql`](../../design/sql/proposed/060_iam.sql) and [`061_iam_policy_data.sql`](../../design/sql/proposed/061_iam_policy_data.sql) and run against simulated operation of all nine hubs, with the party register of document 19. Simulated data only; no real person or product is involved.

`python -m pytest design/iam/tests -q`

| Question | Result |
|---|---|
| Does each role, on each server, see exactly the rows it should, on every table? | Yes. Counted a second way, without the access rules |
| Same question to the staff AI: harvest records seen | Country executive 62,675 rows from 9 hubs; Gongju hub manager 3,117 rows from 1 hub; finance team of Saessak Holdings Korea and store staff 0 (7 simulated days) |
| Can a customer use the staff AI, or staff the outside AI? | Refused |
| Can one company's finance team enter or write in the other's books? | Refused |
| Can a hub manager, store or logistics staff sign in to a finance server? | Refused |
| Stolen token used on another server, expired token, disabled person | No rows |
| Can the AI approve? Can a manager approve for another hub, another kind, or in another person's name? | Refused |
| Does the command server see a proposal before a person approves it? | No |
| Can anyone delete, read a monthly partition directly, or change the rights table? | Refused |
| Can someone give themselves a right, or a Gongju manager give one at Paju? | Refused |
| Does the owner read goods on consignment and only the holder write them? Can Korea turn held stock into its own? | Yes. No |
| Does a farming corporation account or its AI see orders, customers, prices, sales, deliveries, stores or kitchens? | No rows |
| Does Korea's AI or sales staff see harvest, growth or environment records? | No rows; only the volume reported |
| Does each server reach only its own extracts, and does a customer find only its own orders there? | Yes |
| Does the farming corporation read box scans after handover, which name order and customer? | No; its own scans up to handover |
| Can the country switch off the holding company's reading right through these rules? | No; it does not pass through them |

Not tested: the sign-in itself, certificates, the network path, load with many users, and the tables that the simulator leaves empty.

## 12. What changes against document 08

| Document 08 and the SQL of 050 | Here |
|---|---|
| People log in to the database in group roles | Nobody does. Only servers connect, with a token per user |
| 14 of 40 fact tables have row rules, and only for hub managers | Every table has one; closed by default |
| The AI account reads everything | Staff questions run with the person's rights; outside AI, farm AI and Korea AI are separate identities |
| Country CEO and finance are one role | Executive and finance are separate, and finance is separate per company |
| Sales manager reads plan and harvest of the farming corporations | Closed. The sales team sees the volume reported, not how it was grown |
| No role for warehouse, drivers, kitchen staff, farming corporation executive | Added |
| Store staff: POS only | Also read arrivals at their own store |
| Store POS server | Part of orders and payments, as in the new system map |
| Named for one cloud provider | Names no provider |

## Open points

| Point | Proposed |
|---|---|
| Korea as holding and operating company | Purposes in the articles of incorporation, limits on a farming corporation, permits and separation of accounts. For legal review |
| What the sales team sees of production | Proposed: the volume request and the volume reported, not the growing records |
| Stand-ins in the tests | The tests use the tables of field dictionary v0.9 (#16) when present. On a tree without them they use stand-ins, and the extract and box scan tests are skipped |
| Contracts between the two companies | Service contract for running servers, a consignment contract, and terms for the three exchanges. For legal review |
| Does the country executive read a farming corporation's books? | Proposed yes, totals only, as the parent company. The other shareholders may need to agree |
| One HR officer for both companies | Staff codes are not split by company yet |
| Freight cost on delivery records | Hidden on the outside AI. The orders and payments server must also leave it out of customer screens |
| Automatic approval of routine decisions after a model is released (DIM-504) | Not open yet. Every decision needs a person |
| Sign-in product | Any directory that supports standard sign-in (OpenID Connect or SAML) and passkeys; the company's existing mail accounts can be the start |
| Warehouse administrators | Whoever owns the database can read it. Two people, sealed account, log copied outside their reach |
