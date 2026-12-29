# 11. Operational systems: public site and internal team servers

**Status:** proposal (2026-12-29). The founder decided two points: the public website is separate from the internal servers, and each internal server is run by the lead of its team. Which teams get their own server, and the exact rights of each lead, are proposals in this document and are not yet decided.

This document breaks down the "Sales systems" box of [01](01-overview.md) and sits beside the hub edge servers. The OLAP warehouse ([04](04-olap-data-model.md)) is not an operating system. Teams work in the servers below, and the warehouse keeps the record of what they did.

## The picture

A phone-friendly drawing of the same structure: [`design/diagrams/Server_Architecture_20261229.html`](../../design/diagrams/Server_Architecture_20261229.html).

```mermaid
flowchart LR
  subgraph PUB["Public (visible from outside)"]
    WEB["Homepage<br/>static pages, order form"]
    PAY["Payment provider<br/>(Toss Payments)"]
    INTAKE["Order intake API<br/>the only public entry"]
  end
  subgraph INT["Internal (not reachable from the internet)"]
    ORD["Order and customer server<br/>operator: sales team lead"]
    LC["Logistics center server<br/>operator: logistics center lead"]
    DLV["Delivery server<br/>operator: delivery team lead"]
    FIN["Finance server<br/>operator: finance lead"]
    KIT["Purchasing and kitchen server<br/>operator: kitchen lead"]
    POS["Store POS<br/>operator: store operations lead"]
    PLAT["National data platform<br/>API, OLAP warehouse, AI<br/>operator: platform administrator"]
  end
  subgraph HUB["Each hub (on site)"]
    EDGE["Hub edge server<br/>operator: hub manager"]
  end
  WEB --> INTAKE
  WEB --> PAY
  PAY --> INTAKE
  INTAKE --> ORD
  ORD --> LC
  ORD --> DLV
  LC --> DLV
  DLV --> ORD
  ORD --> FIN
  LC <--> EDGE
  KIT --> LC
  POS --> FIN
  ORD --> PLAT
  LC --> PLAT
  DLV --> PLAT
  FIN --> PLAT
  KIT --> PLAT
  POS --> PLAT
  EDGE <--> PLAT
```

Two rules hold the picture together:

1. **Only one door from outside.** The homepage holds no data. A homepage order passes through the order intake API, which only accepts new orders and payment results and answers with an order number. No internal server can be reached from the internet.
2. **One order number everywhere.** The order number given at intake (order_id and line number) travels through every server and into the OLAP record, so an order can be followed from intake to invoice ([04](04-olap-data-model.md), "From order to delivery").

## Internal servers (proposal)

| Server | Operator | Holds | Does not hold |
| --- | --- | --- | --- |
| Order and customer | Sales team lead | Orders, order status, customers, delivery addresses and phone numbers, payment approvals | Stock, routes |
| Logistics center | Logistics center lead | Delivery waves, pick lists, stage and load tasks, logistics center stock, robot task queue | Buyer names, addresses, phone numbers |
| Delivery | Delivery team lead | Vehicles, drivers, routes, stops of the day, proof of delivery | Payments; addresses beyond the day's stops |
| Finance | Finance lead | Invoices, payment settlement, cost entries, intercompany invoices | Delivery addresses |
| Purchasing and kitchen | Kitchen lead | Ingredient orders, receipts, recipes, kitchen and bakery batches | Customer data |
| Store POS | Store operations lead | Till sales, store stock | Customer data |
| Hub edge (one per hub, already in [03](03-network.md)) | Hub manager | Production, shipping warehouse stock, transfer requests, control data from the control vendor's systems | Customer data |
| National data platform (already in [01](01-overview.md)) | Platform administrator | API, OLAP warehouse, data lake, AI models | Buyer names, addresses, phone numbers |

Buyer names, addresses and phone numbers live only on the order server. The delivery server receives them for the day's stops only and deletes them after delivery (retention period PLACEHOLDER, to set with the privacy notice).

## What passes between servers

| From | To | What | When |
| --- | --- | --- | --- |
| Order intake API | Order and customer | New order, payment approval from the payment provider | At once |
| Order and customer | Logistics center | Confirmed order lines by product and wave, without address | At the wave's order cut-off |
| Order and customer | Delivery | Stops of the day with address, phone and time window | At the wave's order cut-off |
| Logistics center | Hub edge | Boxes to release per variety for the wave | Evening before the wave |
| Hub edge | Logistics center | Boxes shipped, with box barcode and LOT | On shipment |
| Logistics center | National data platform | Shortage that the responsible hub cannot cover | At once; the platform proposes a neighbouring hub transfer for approval |
| Logistics center | Delivery | Boxes loaded per stop | At loading |
| Delivery | Order and customer | Delivered, partly delivered or failed, per order line | At each stop |
| Order and customer | Finance | Delivered lines to invoice; refunds | After delivery |
| Purchasing and kitchen | Logistics center | Kitchen and bakery goods to ship | Per batch |
| Store POS | Finance | Day close | Daily |
| Every internal server | National data platform | Records for the OLAP facts, without buyer names, addresses or phone numbers | Near real time or nightly |
| National data platform | Hub edge, logistics center | Approved plans: sowing, transfers, wave decisions | After approval |

## Team lead as operator (proposal)

A team lead runs the team's server inside limits set by the platform. The lead decides how the team works. The platform administrator keeps the infrastructure and the rules that every server shares.

| The team lead can | The team lead cannot |
| --- | --- |
| Add and remove team members, and give them roles inside the team | Give anyone access to another team's server |
| Set the team's working settings, such as wave times, routes, pick rules and menus | Change data that another team's server owns |
| Approve corrections to the team's own records (each one written to the audit log) | Delete or edit the audit log |
| See the team's dashboards, logs and its records in the warehouse | See buyer data beyond what the team needs |
| Approve AI decisions for the team's area within limits | Change infrastructure, network or backups |
| Stop the team's automatic jobs when something goes wrong | Turn off safety interlocks, which belong to the control systems |

This adds one role to [08](08-access-control.md): **Team lead (system operator)**, one group per server, for example `kr-lead-logistics`.

## Separate machines or one system with separate services

| Option | How | Good | Bad |
| --- | --- | --- | --- |
| A. A separate physical server per team | Each team's server on its own hardware or cloud account | Strongest isolation; a fault stays in one team | Most cost and upkeep; every link between servers must be built and secured; backups and updates multiply |
| B. One system, split by service and permission | One platform; each team's function is a separate service with its own database and role | Cheapest; one backup, one sign-in, one update cycle | A platform fault stops every team; isolation depends on correct permissions |
| C. Hybrid (recommended) | Public part physically separate; internal teams as separate services, each with its own database and operator role, on the national platform; hub edges stay physical on site | The public door is hard-separated from internal data; each team still owns its service; cost close to B; hubs keep running offline | Internal services share the platform's availability, so the platform needs high availability from the start |

**Recommendation: option C.** The public order intake runs in its own AWS account and network, with only the intake API exposed. Each internal team server is its own service with its own database inside the national platform account, so a team lead operates it without touching anything else. A service can later move to its own account if a team grows large. Hub edges are already physical servers on site, because production must keep running without the internet ([01](01-overview.md)).

## Open points

| Point | Proposed |
| --- | --- |
| Which teams get a server | The seven in the table above; confirm with the sales, logistics and finance leads when they are hired |
| Build or buy | Buy standard software for warehouse management, delivery routing and accounting where it can export by order number; build only the order intake and the links |
| Order intake before the order server exists | Homepage shows the form only; no orders are taken until the intake API and order server run |
| Retention of buyer data on the delivery server | PLACEHOLDER |
