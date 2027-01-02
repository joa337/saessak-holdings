# Saessak Data Platform Architecture

Architecture of the data platform that links production to sales across every Saessak hub, first in Korea and then in other countries, with the data owned by Saessak Holdings Ltd (UK).

**Status:** draft for review, version 0.1 (2026-12-20), data model updated 2026-12-21 (field dictionary v0.4: purchasing, kitchen and bakery, store POS, direct supply, poultry, fertilizer, Korea logistics center, AI by area, AMR 11 per module). Updated 2026-12-29: field dictionary v0.5 (homepage orders, payment fields, one order number from order to invoice) and document 11 on the public site and internal team servers (proposal). Updated 2026-12-30: document 14 on the Toss links; field dictionary v0.6 with FACT-041 store and buffet reservations. Updated 2026-12-31: field dictionary v0.7 with FACT-042 seed purchase orders and the order number on seed receipts. Updated 2027-01-01: field dictionary v0.8 with labour cost, funding, assets and management accounts, and document 18. Hub codes and names marked as proposals in the data model are not final; hub grades and service areas follow the Integrated Operating Plan (2026-11-17).

## In one page

* **Integrated AI control architecture.** The gravity-driven production system sits at the centre. An Integrated Control Motherboard (an architecture concept: OLAP warehouse, events and real-time state, LOT lineage, operating rules) connects every system from seed receiving to shipping; AI works inside a safety boundary held by PLCs and dedicated controllers. Data and knowledge are open; equipment control is closed ([15](15-mcp-and-control-boundary.md)).
* **Three layers.** Each country's operating company runs a national platform on AWS in its own country (Korea: Saessak Holdings Korea, Seoul), which decides for every hub. A hub has no server: its controllers, safety devices and a small Physical AI store carry out approved plans and keep working offline. Saessak Holdings Ltd runs the global layer in London.
* **All Korean hub data in one place.** Production, environment, quality, harvest, inventory, logistics, orders, sales and cost from all 9 hubs, the logistics centers and the stores load into one national warehouse built from the OLAP field dictionary (86 dimensions, 47 facts).
* **The UK owns the data.** The UK company owns the AWS organization; every country account carries read and export roles for the holding company that country administrators cannot remove; every country's full detail is replicated daily to the global lake; an intercompany data licence states the ownership.
* **Production linked to sales.** Each night demand is forecast, a planning rule proposes what each hub should sow and which hubs should cover each other, a director approves, and the plan goes to the hubs. Box barcodes trace every sale back to its LOT.
* **AI through APIs.** Prediction models and planning rules are clients of the National Platform API: they read frozen training data, write predictions and propose decisions. People approve; hubs report what they did. No conversational AI, no token cost.
* **Repeatable.** A new country is the same templates with a new region, currency and hub network.

## Documents

| No. | Document | Covers |
|---|---|---|
| 01 | [Overview](01-overview.md) | Purpose, responsibilities, three layers, principles |
| 02 | [Data sovereignty and AWS accounts](02-data-sovereignty-and-accounts.md) | Organization structure, guardrails, how the UK reads everything, data licence |
| 03 | [Network](03-network.md) | Hub to AWS links, hub VLANs, site store, IP plan |
| 04 | [OLAP data model](04-olap-data-model.md) | Identifiers, dimensions, facts, star schema, analysis scenarios (moved from the earlier Claude Doc) |
| 05 | [Database design](05-database-design.md) | Stores by layer, warehouse schemas, loading, backup |
| 06 | [Process flows](06-process-flows.md) | Daily cycle, demand to sowing, seed to customer, transfers, environment, offline, AI lifecycle, standards |
| 07 | [API integration](07-api-integration.md) | National and Global APIs, contract rules, AI integration, push channel, authentication |
| 08 | [Access control](08-access-control.md) | Roles, machine identities, permission matrix, enforcement |
| 09 | [Country roll-out](09-country-rollout.md) | Steps to add a country, global identifiers |
| 10 | [Cost and build plan](10-cost-and-roadmap.md) | Monthly AWS cost range in USD, hub hardware, phases |
| 11 | [Operational systems](11-operational-systems.md) | One web front (public pages and staff portal), public API and internal gateway, team servers run by team leads, what passes between them (proposal) |
| 12 | [Physical AI execution and control](12-physical-ai-execution.md) | Store-then-execute design: on-site execution store, plan packages, command lifecycle, failure rules, AI limits by machine, operating modes (draft proposal) |
| 13 | [AI models and decision rules](13-ai-models.md) | Inputs, outputs and tests of the 11 predictions; aim, rule and refusal of the 13 decisions; what happens after approval; plan for testing on real data |
| 14 | [Toss integration](14-toss-integration.md) | Store sales through Toss Place and homepage direct supply orders through Toss Payments: flows, codes, checks, premium store and buffet reservations, microgreens use from real sales, what needs Toss to confirm (proposal) |
| 15 | [MCP and control boundary](15-mcp-and-control-boundary.md) | What outside AI may read, what will need a sign-in, what stays closed; the seven security rules and where each is enforced |
| 16 | [Delivery and store receiving](16-delivery-and-store-receiving.md) | WMS, TMS and store system and what passes between them, box barcode scans from the logistics center to the store, four counts, cases for missing boxes, temperature history of each box, what a confirmed receipt updates (proposal) |
| 18 | [Finance and accounting](18-finance-and-accounting.md) | Labour cost from the hub crew to the sales company, funding and use of funds, assets, monthly close on the platform, filing packs for tax, payroll and audit, who can see what (proposal) |
| 19 | [Storage, index and extraction](19-storage-index-extraction.md) | How one box is followed from the shaft to the accounts, one list of parties with an owner on every record, indexes and monthly parts, and what each party writes and extracts |

## Implementation files

| Folder | Content |
|---|---|
| [`design/dictionary/`](../../design/dictionary/) | OLAP field dictionary v0.9 (source of truth for the schema: 88 dimensions, 58 facts, 7 support structures, 2,696 fields), synthetic data generation rules, synthetic master data workbook |
| [`design/diagrams/`](../../design/diagrams/) | Dimension map: how the 88 dimensions and 58 facts connect ([HTML](../../design/diagrams/OLAP_Dimension_Map_20261221.html), [PDF](../../design/diagrams/OLAP_Dimension_Map_20261221.pdf)) |
| [`design/tools/build/`](../../design/tools/build/) | Scripts that build the dictionary, master data, rules workbook and diagram, and `cross_check.py`, which checks that dictionary, SQL, master data, simulator output and documents agree |
| [`design/sql/`](../../design/sql/) | PostgreSQL DDL generated from the dictionary, roles and row-level security, site store database, extracts for each party, global lake (Athena/Iceberg) tables and views |
| [`ai/`](../../ai/) | Saessak AI v0.2: trained models (ONNX), 13 decision planners, safety gate, tests |
| [`context/`](../../context/) | Public context files (JSON) for outside readers and AI, and a read-only MCP server |
| [`design/api/`](../../design/api/) | OpenAPI 3.1 specs: National Platform API, Global Platform API, Sales Intake API |
| [`integrations/toss/`](../../integrations/toss/) | Reference code with tests: Toss orders to FACT-033 and microgreens use, homepage order, reservation and payment rules |
| [`design/iam/`](../../design/iam/) | SCPs, IAM role and permission-set policies, KMS and bucket policies, CloudFormation StackSet for the holdings roles |

## Open decisions

| Decision | Options | Proposed |
|---|---|---|
| Global region | London (`eu-west-2`) or another | London, next to the holding company |
| Hub link at the start | Virtual Private Gateway per VPC, or Transit Gateway from day one | VGW for the pilot, Transit Gateway from the third hub |
| National private network | Encrypted VPN over the internet, carrier private line, or both ([11](11-operational-systems.md)) | VPN for the pilot and Gongju, carrier private line from the third hub, VPN and LTE or 5G kept as backup |
| Approval rules | Which AI decisions can be auto-approved within limits | All manual until models have three months of real accuracy |
| Site store hardware | HBF structure (SSD for now) ([12](12-physical-ai-execution.md)) | To choose before the Gongju hub |
| Domain names | `*.platform.saessak.example` are placeholders | |
