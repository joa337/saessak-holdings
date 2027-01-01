# 17. System map: one picture from seed to sale

**Status:** drawing 1 is for the founder to confirm; drawings 2 to 5 are drafts that follow from it. Version 0.1, 2027-01-02. No hub is in operation yet, no server is bought and no cloud service is chosen.

The homepage, warehouse, AI, production control, store tills and logistics are parts of one system. This document sets what each part does and where it ends. Details stay in the documents named in each row.

**Drawings:** [`design/diagrams/System_Map_20270102.html`](../../design/diagrams/System_Map_20270102.html)

## Order of work (set by the founder, 2027-01-02)

| Step | Drawing | State |
|---|---|---|
| 1 | Whole system | For confirmation. Nothing below is final before this |
| 2 | Servers and storage | Draft |
| 3 | Network and security | Draft |
| 4 | Data flow | Draft |
| 5 | Production, logistics and sales links | Draft |
| 6 | Specifications and cost of each server | Not started; after step 1 is confirmed |

## 1. Whole system

```mermaid
flowchart TB
  STAFF["Staff door<br/>one sign-in, screens by role"]
  PUB["Public door<br/>website and public API"]
  subgraph BIZ["Business servers, by area"]
    P["Production<br/>SS, CS, LOT, environment, growth, quality"]
    L["Logistics<br/>WMS, TMS, VMS"]
    S["Sales<br/>orders, POS, menu, customers"]
    M["Management (ERP role)<br/>finance, HR, purchasing, cost, settlement"]
  end
  INT["Integration<br/>standard API, data collection, events"]
  subgraph PLAT["Group integrated data platform"]
    AI["Korea: AI<br/>predictions, planning, proposals only"]
    DATA[("Korea: data<br/>OLAP warehouse, lake, reports")]
    UK[("UK group<br/>global lake, standards, board reports")]
  end
  APR["Approval by a person"]
  GATE["Command gate<br/>allowed list, limits, signature"]
  subgraph HUB["Each hub, on site: no server"]
    STORE[("Physical AI store<br/>signed plans, records")]
    PLC["Controllers and safety devices<br/>check again, stop on their own"]
    EQ["Lifts, AMR, HVAC, lighting, irrigation, sensors"]
  end
  STAFF --> BIZ
  PUB --> BIZ
  BIZ <--> INT
  INT <--> DATA
  AI <--> DATA
  DATA <--> UK
  AI -- "proposal" --> APR --> GATE
  GATE -- "national private network" --> STORE --> PLC <--> EQ
  STORE -- "results and readings" --> INT
  DATA -- "open data" --> PUB
```

| Part | Role | Ends where | Document |
|---|---|---|---|
| Two doors | Staff through sign-in; customers, Toss and outside AI through the public API | Neither door reaches a machine | [11](11-operational-systems.md), [15](15-mcp-and-control-boundary.md) |
| Business servers | Daily work of each team, one service and one database each | A team changes only its own records | [11](11-operational-systems.md), [16](16-delivery-and-store-receiving.md) |
| Integration | The only way between business servers, hubs and the data platform | Carries and checks; decides nothing | [07](07-api-integration.md) |
| Group integrated data platform | Two levels: Korea holds the working data and decides for every hub; the UK sees every country and sets standards | Records and analysis; no daily work is done in it, and it never drives a machine | [01](01-overview.md), [02](02-data-sovereignty-and-accounts.md), [04](04-olap-data-model.md) |
| AI | Predicts and proposes | Cannot approve or send a command | [13](13-ai-models.md) |
| Approval and command gate | A person approves (every type while the models are in development; later DIM-504 decides which types need one). The gate checks the allowed list, limits and version and signs the plan | The only sender to hubs | [12](12-physical-ai-execution.md), [15](15-mcp-and-control-boundary.md) |
| Hub | Store, controllers, machines | The controllers check again and can stop alone, with every link cut | [03](03-network.md), [12](12-physical-ai-execution.md) |

**Two gateways, two names.** The *staff gateway* (called internal gateway in document 11) lets people in. The *command gate* lets plans out to machines. They are separate services with separate rights. The command gate is the plan builder and pre-write check of document 12; it runs on the national platform, so the decision that hubs have no server stands.

The Integrated Control Motherboard of [04](04-olap-data-model.md) is the name of the idea; in this map it is integration, the data platform and the command gate working together.

## Who owns which data

| Area | Server that owns it | Goes to the data platform | Never leaves the server |
|---|---|---|---|
| Production | Production and shipping, one service for all hubs | Plans, LOT, environment, growth, harvest, quality, machine results | Camera recordings, which stay at the hub |
| Logistics | Logistics center (WMS); delivery (TMS, VMS) | Stock, waves, tasks, box movements, temperature | Names and addresses for the day's stops |
| Sales | Order and customer; store POS; kitchen for menus and recipes | Order lines, sales per menu item, demand | Customer names, addresses, phone numbers |
| Management | Finance, which also holds HR and payroll for now; purchasing and kitchen | Cost, internal sales, purchasing and labor totals; the monthly close is done there | Pay per person, ID numbers, original receipts |

ERP is a role shared by finance and purchasing, not a separate product. An outside ledger can be connected later. The VMS is under review with document 16.

## 2. Eight server functions

These are functions, not eight machines. Physical server, virtual server or cloud service is a separate choice.

| Function | In this design |
|---|---|
| Web and API | Website, order form, public API; separate from the inside, stores nothing |
| Application | One service per team: production, logistics center, delivery, orders, store POS, kitchen, finance |
| Database | One database per team service |
| Data warehouse | OLAP star schema (82 dimensions, 40 facts) and the data lake |
| AI | Training, predictions, planning rules |
| Integration | National API, hub messages, loading and checks |
| Security | Sign-in, roles, staff gateway, access log; approval and command gate, run apart from the AI |
| Backup | Copies, audit log archive, restore tests; out of reach of the people who run the platform |

## 3. Network zones

| Zone | Holds | May be reached from |
|---|---|---|
| Public | Website, public API | Internet |
| Business | Staff gateway, team servers | Public API by named calls; staff after sign-in |
| Data | OLAP, lake, AI | Business zone and hubs, through the integration API only |
| Control, at each hub | Store, PLC, sensors, lifts, AMR | The command gate, over the national private network. Never the internet |

Sharing data outside and operating machines from outside are two different things. They use different zones, servers and rights.

## 4. Data flow

Record, collect, keep, predict, propose, approve, check, execute, confirm; the confirmation is a new record. Each step leaves a trace, so a result leads back to its proposal and its data.

## 5. Production, logistics and sales

Three numbers hold the chain together: the LOT from sowing to the box, the box number from packing to the store, the order number from order to invoice. What is sold decides what is sown next ([06](06-process-flows.md)). A new hub adds rows, settings, a store and controllers; the servers exist once per country.

## Open points

| Point | Proposed |
|---|---|
| HR server | Keep HR and payroll in a closed part of the finance server; its own server when the team grows |
| Poultry and fertilizer | Their data is in the model (FACT-035 to FACT-038), but no server owns the daily work. Put both under production and shipping |
| Robots at the logistics center | The command path is drawn only for hubs. Use the same pattern: command gate, small store, controllers |
| Cloud provider | Documents 01 to 10 are written for AWS. Treat it as a candidate to compare, not a choice |
| Cost basis | [10](10-cost-and-roadmap.md) counts 3 logistics centers and no team servers; [04](04-olap-data-model.md) has one logistics center per hub, 9 in all. Recalculate in step 6 |
