# 11. Operational systems: public site and internal team servers

**Status:** proposal (2026-12-29, updated 2027-01-01; the Toss links are detailed in [14](14-toss-integration.md)). The founder decided four points: the public website is separate from the internal servers; each internal server is run by the lead of its team; web-based information, internal access and the flow between servers form one structure; and there is no server at the hubs: the national platform decides for every region, on a private network. Which teams get their own server, and the exact rights of each lead, are proposals in this document and are not yet decided.

This document breaks down the "Sales systems" box of [01](01-overview.md) and sits beside the site stores of the hubs. The OLAP warehouse ([04](04-olap-data-model.md)) is not an operating system. Teams work in the servers below, and the warehouse keeps the record of what they did.

## The picture

A phone-friendly drawing of the same structure, with the flows numbered 1 to 8: [`design/diagrams/Server_Architecture_20261229.html`](../../design/diagrams/Server_Architecture_20261229.html).

```mermaid
flowchart TB
  subgraph WEB["Web: one site, two faces"]
    PORTAL["Staff portal<br/>one sign-in, screens by team and role"]
    PAGES["Public pages<br/>homepage, order form, open data"]
    GW["Internal gateway<br/>sign-in, role check, audit"]
    PAPI["Public API<br/>orders in, open data out"]
    PAY["Toss<br/>Toss Payments (homepage)<br/>Toss Place (store POS)"]
  end
  subgraph INT["Inside: team servers, each run by its team lead"]
    ORD["Order and customer<br/>sales team lead"]
    LC["Logistics center<br/>logistics center lead"]
    DLV["Delivery<br/>delivery team lead"]
    FIN["Finance<br/>finance lead"]
    KIT["Purchasing and kitchen<br/>kitchen lead"]
    POS["Store POS<br/>store operations lead"]
    PROD["Production and shipping<br/>hub managers, own hub only"]
  end
  subgraph HUB["Each hub, on site, no server"]
    EDGE[("Physical AI store<br/>HBF structure (SSD for now)<br/>approved plans, records")]
    CTL["Equipment controllers<br/>and safety devices"]
  end
  PLAT["National data platform<br/>API, OLAP warehouse, AI<br/>platform administrator"]
  PORTAL --> GW
  PAGES <--> PAPI
  PAGES --> PAY
  PAY --> PAPI
  GW -- "7 by role" --> ORD & LC & DLV & FIN & KIT & POS & PROD
  PAPI -- "1 order, payment" --> ORD
  PAPI -- "store sale events" --> POS
  ORD -- "2 lines, no address" --> LC
  ORD -- "3 stops with address" --> DLV
  LC -- "4 loaded boxes" --> DLV
  DLV -- "delivered" --> ORD
  ORD --> FIN
  LC <-- "5 release, shipped" --> PROD
  ORD & LC & DLV & FIN & KIT & POS -- "6 records" --> PLAT
  PROD --> PLAT
  PLAT -- "approved plans, private network" --> EDGE
  EDGE -- "records" --> PLAT
  EDGE <--> CTL
  PLAT -- "8 open data, staged" --> PAPI
```

Three rules hold the picture together:

1. **One web front, two doors.** Public pages and the staff portal are one website with two faces. The public pages hold no data and reach the system only through the public API, which accepts new orders, payment results and store sale events, and serves open data. Staff reach their servers only through the internal gateway after signing in. No team server can be reached directly from the internet.
2. **One sign-in, screens by role.** Staff sign in once (single sign-on with multi-factor authentication, as in [08](08-access-control.md)). The gateway opens only the screens of their own team's server; team leads manage their team from the same portal, and directors also see the data platform's dashboards. Every access is logged.
3. **One order number everywhere.** The order number given at intake (order_id and line number) travels through every server and into the OLAP record, so an order can be followed from intake to invoice ([04](04-olap-data-model.md), "From order to delivery").

## No server at the hubs

**Decided by the founder (2026-12-30):** there is no server at the hubs. The national platform at Saessak Holdings Korea controls every region and is the decision point for what is written to every site store. Each hub keeps only its equipment controllers, its safety devices and a small Physical AI store that holds approved plans and records for a while. The store follows the HBF (High Bandwidth Flash) structure, with SSD (solid-state drives) used for now. Nothing is in operation yet. This replaces the hub server decision of 2026-12-29.

| Where | What is there |
| --- | --- |
| National platform (Saessak Holdings Korea) | All data (OLAP), AI, production and shipping plans, approval, monitoring of every hub, and the decision point for every site store |
| Each hub | Equipment controllers and safety devices, and a small Physical AI store with approved plans and records ([12](12-physical-ai-execution.md)). CCTV recordings also stay at the hub on their own recorder ([03](03-network.md)) |

The production and shipping records that the hub server would have held are kept by a production and shipping service on the national platform. Each hub manager works in it through the staff portal and sees only their own hub. When the network is down, the controllers continue on the stored plans and the site store keeps the records until the link returns.

## The national private network

Hubs, logistics centers and the internal team servers all reach the national data platform over one national private network. Nothing on that network is reachable from the internet; the only public entry stays the public API.

| Option | How | Good | Bad |
| --- | --- | --- | --- |
| A. Encrypted VPN over the internet | Two encrypted tunnels per hub over two internet providers, into one network hub at the country platform; LTE or 5G as a third path | Fast to set up, lowest cost, same design at every hub; already the design in [03](03-network.md) | Speed and delay depend on the internet providers |
| B. Carrier private line | A dedicated line or managed private network from a Korean carrier between each hub and the country platform | Fixed speed and delay, carrier service-level agreement | Monthly cost per hub (PLACEHOLDER, quote needed); longer lead time; one carrier |
| C. Mixed (recommended) | Start Gongju on A; add a carrier private line into the cloud region for the country platform once three hubs run, and keep A as the backup path at every hub | Cheap at the start, dedicated capacity when volume grows, two independent paths | Two link types to operate |

**Recommendation: option C**, in line with the open decision in the [README](README.md): VPN for the pilot and Gongju, a private line from the third hub, the LTE or 5G path kept at every hub for alarms.

## Internal servers (proposal)

| Server | Operator | Holds | Does not hold |
| --- | --- | --- | --- |
| Order and customer | Sales team lead | Orders, order status, store and buffet reservations, customers, delivery addresses and phone numbers, payment approvals | Stock, routes |
| Logistics center | Logistics center lead | Delivery waves, pick lists, stage and load tasks, logistics center stock, robot task queue | Buyer names, addresses, phone numbers |
| Delivery | Delivery team lead | Vehicles, drivers, routes, stops of the day, proof of delivery | Payments; addresses beyond the day's stops |
| Finance | Finance lead | Invoices, payment settlement, cost entries, intercompany invoices, payroll, funding, assets, monthly close and filing packs ([18](18-finance-and-accounting.md)) | Delivery addresses |
| Purchasing and kitchen | Kitchen lead | Ingredient orders, seed purchase orders (approved by the buyer), receipts, recipes, kitchen and bakery batches | Customer data |
| Store POS | Store operations lead | Till sales, store stock, today's reservation list (guest name for the day only) | Other customer data |
| Production and shipping (one service for all hubs, on the national platform) | Hub managers, own hub only | Production, shipping warehouse stock, transfer requests, results sent by each site store | Customer data |
| Staff portal and internal gateway | Platform administrator | Sign-in, roles, team screens, access log | Business data (it stays on the team servers) |
| Public pages and public API | Platform administrator | Homepage, order form, open data pages | Stored data of any kind |
| National data platform (already in [01](01-overview.md)) | Platform administrator | API, OLAP warehouse, data lake, AI models | Buyer names, addresses, phone numbers |

In industry terms the logistics center server is the WMS (Warehouse Management System) and the delivery server is the TMS (Transportation Management System). What passes between them and the store is detailed in [16](16-delivery-and-store-receiving.md).

Buyer names, addresses and phone numbers live only on the order server. The delivery server receives them for the day's stops only and deletes them after delivery. How long each record is kept is under [Keeping and deleting buyer data](#keeping-and-deleting-buyer-data).

## What passes between servers

| From | To | What | When |
| --- | --- | --- | --- |
| Public API | Order and customer | New order, payment approval from the payment provider | At once |
| Public API | Store POS | Store sale and refund events from Toss Place, signature checked; the store POS server then fetches the order from Toss | At once |
| Order and customer | Store POS | The day's reservations for that store: time, guests, menu item, guest name; and, after the visit, prepaid buffet covers for the store day | Each morning and at every change |
| Order and customer | Purchasing and kitchen | Reserved guests per menu item and day, without names | Daily, and at every large change |
| National data platform | Purchasing and kitchen | Seed order proposal per hub and variety (FACT-042), for the buyer to approve | When stock and open orders reach the reorder point |
| Purchasing and kitchen | Production and shipping | Approved seed orders with number, quantity and due date, so the hub can receive against them | When the order is placed |
| Production and shipping | Purchasing and kitchen | Seed received against the order: lot, quantity, inspection result | On receipt |
| Store POS | National data platform | The day's sales per menu item, without receipts or customer details | About every 15 minutes and at day close |
| Internal gateway | Each team server | Signed-in staff member, team and role; only that team's screens open | At sign-in and on each request |
| Order and customer | Logistics center | Confirmed order lines by product and wave, without address | At the wave's order cut-off |
| Order and customer | Delivery | Stops of the day with address, phone and time window | At the wave's order cut-off |
| Logistics center | Production and shipping | Boxes to release per variety for the wave | Evening before the wave |
| Production and shipping | Logistics center | Boxes shipped, with box barcode and LOT | On shipment |
| Logistics center | National data platform | Shortage that the responsible hub cannot cover | At once; the platform proposes a neighbouring hub transfer for approval |
| Delivery | Logistics center | Vehicle, driver and stop order; later, boxes brought back | Before picking; at return |
| Logistics center | Delivery | Boxes loaded per stop | At loading |
| Delivery | Order and customer | Delivered, partly delivered or failed, per order line | At each stop |
| Delivery, store receiving | National data platform | Box scans at handover and at receipt, kept as separate events ([16](16-delivery-and-store-receiving.md)) | At each stop; later if there is no network |
| Order and customer | Finance | Delivered lines to invoice; refunds | After delivery |
| Purchasing and kitchen | Logistics center | Kitchen and bakery goods to ship | Per batch |
| Store POS | Finance | Day close | Daily |
| Every internal server | National data platform | Records for the OLAP facts, without buyer names, addresses or phone numbers | Near real time or nightly |
| National data platform | Site store of each hub (over the national private network) | Approved plan packages: sowing, dispatch, set points, release lists | After approval and checks |
| Site store of each hub | National data platform, production and shipping | Command results, readings, box scans | Near real time; after an outage, in time order |
| National data platform | Logistics center | Approved transfers and wave decisions | After approval |
| National data platform | Public API, open data pages | Open data, without buyer names, addresses or phone numbers | In planned stages |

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
| C. Hybrid (recommended) | Public part physically separate; internal teams as separate services, each with its own database and operator role, on the national platform; hubs keep only controllers, safety devices and a small store | The public door is hard-separated from internal data; each team still owns its service; cost close to B; hubs keep running offline on stored plans | Internal services share the platform's availability, so the platform needs high availability from the start |

**Recommendation: option C.** The public pages and public API run in their own AWS account and network, with only the public API exposed; the staff portal and internal gateway sit inside with the team servers. Each internal team server is its own service with its own database inside the national platform account, so a team lead operates it without touching anything else. A service can later move to its own account if a team grows large. The hubs have no server; production keeps running without the internet because the controllers read approved plans from the site store ([01](01-overview.md)). Since every hub depends on one platform for new decisions, the platform runs in at least two availability zones from the start.

## Two payment paths: online orders and store tills

Homepage orders and store sales are paid in different places and reach the platform by different routes. They are not one system.

| | Homepage order | Store sale |
| --- | --- | --- |
| Where the customer pays | Online checkout of the payment provider (Toss Payments) | Card terminal and till of the store's point-of-sale (POS) system |
| Who is the provider | Toss Payments | Toss POS (Toss Place), chosen by the founder (2026-12-29) |
| Which server receives it | Public API, then the order and customer server | Store POS server |
| Where it lands in the OLAP | FACT-013 Fact_Order (payment fields), then FACT-014 Fact_Sales | FACT-033 POS sales (store, menu item, part of the day, payment type, daily summary) and FACT-034 store stock |

Both paths use Toss, so online and store payments come from one provider family, and Toss is meant to go with us into other countries. Toss Place offers a server API for its POS (orders, payments, menu and signed event messages; [Open API](https://docs.tossplace.com/reference/open-api/intro.html), checked 2026-12-30), so no plugin in the till is needed for sales data. The full design is in [14](14-toss-integration.md). What we need from Toss POS:

| Item | Requirement |
| --- | --- |
| Receipt lines | From the Open API, per order: store, time, menu item, quantity, amount, payment type, cancellation |
| Day close | The Open API documents no day-close record, so the store POS server makes one per store per day from the orders and payments, for finance |
| Menu codes | Each till item and topping carries our menu code (DIM-410), so the line maps to a recipe and its ingredients |
| Delivery to us | The store POS server receives events, fetches the orders and sums them into FACT-033 by store, menu item, part of the day, order channel and payment type. It sends the whole day to `PUT /sales/pos-days/{storeId}/{date}` ([07](07-api-integration.md)), which replaces the earlier copy, so nothing is counted twice |
| Card data | Card numbers never leave the POS vendor; we receive only the payment type and the approval reference |

## Orders and LOTs

One order line can be filled from several LOTs, and one LOT can fill several orders. This many-to-many link is already in the data: every row of FACT-012 Fact_Logistics is one box movement and carries both `order_id` and `lot_key`, so it works as the link table. The view `v_order_fulfilment` lists the LOTs used per order line. In a 14-day simulation run, 754 orders were filled from more than one LOT and 1,775 LOTs went to more than one order.

## When a hub comes back online

A hub keeps running without the network ([06](06-process-flows.md), section 5). These rules decide what happens to records when the link returns.

| Rule | How |
| --- | --- |
| One owner per record | The order server owns orders; the production and shipping service owns production, harvest and boxes shipped, from the records each site store sends; the logistics center owns waves and loading; delivery owns proof of delivery. Only the owner changes a record; the others send requests |
| No double counting | Every batch has a batch number and every record its own key; a batch sent twice is answered `DUPLICATE` and nothing loads twice ([07](07-api-integration.md)) |
| Order changes during an outage | Orders are never edited in place. A change after the wave's cut-off is a cancellation line plus a new line on the order server; the hub receives the new plan in its site store when the link returns |
| Release requests during an outage | They wait on the national platform. The hub can still ship the release list already in its site store. The logistics center ships from the stock it already holds and records any shortage; if the hub cannot ship in time, the platform proposes a neighbouring hub transfer as usual |
| Shipment conflicts | On return, the platform matches boxes shipped against order lines. A difference (more, fewer, other variety) is not overwritten; it goes to the logistics center lead as an exception to settle with a correction line |
| Two times on every record | The time the event happened on site and the time it reached the platform are both kept, so late data is placed on the right day and reports show the hub as late, not as zero |

## Keeping and deleting buyer data

Korean law sets minimum periods for e-commerce records (Enforcement Decree of the Act on Consumer Protection in Electronic Commerce, Article 6) and requires personal data to be destroyed without delay once the purpose ends, or stored separately when another law requires it to be kept (Personal Information Protection Act, Article 21). Periods below follow those rules; confirm them with legal advice before launch.

| Record | Kept on | How long | Then |
| --- | --- | --- | --- |
| Address and phone for the day's stops | Delivery server | Until the stop is confirmed delivered, plus a short window for failed deliveries (PLACEHOLDER days) | Deleted |
| Guest name and phone of a reservation paid at the till (premium store) | Order server | Until the visit, plus 30 days (PLACEHOLDER) | Deleted |
| Contract, cancellation, payment and supply records of an order or a prepaid reservation | Order server, separate store after delivery | 5 years | Deleted |
| Customer complaints and disputes | Order server, separate store | 3 years | Deleted |
| Display and advertising records | Public pages archive | 6 months | Deleted |
| Order facts without buyer identity | National data platform (OLAP) | Permanent; no name, address or phone is stored there | Kept |
| Backups holding buyer data | Order server backups | Until the backup expires (35 days, see below) | Expire with the backup |

## Backup and recovery for the team servers

The team servers are separate services, each with its own database on the national platform, so they share the platform protection of [05](05-database-design.md): continuous backup with 35-day point-in-time restore, a daily snapshot in a separate account, recovery point 5 minutes, recovery time under 1 hour. Each team lead can ask for a restore of the team's own database; only the platform administrator runs it. A site store holds only copies of plans and records not yet sent: a failed unit is replaced by the spare and its plans are written again from the national platform. Recovery drills: one restore per team database and one site store replacement per year (PLACEHOLDER frequency).

## Open points

| Point | Proposed |
| --- | --- |
| Which teams get a server | The seven in the table above; confirm with the sales, logistics and finance leads when they are hired |
| Build or buy | Buy standard software for warehouse management and delivery routing where it can export by order number; management accounts run on the platform ([18](18-finance-and-accounting.md)); build only the public API, the staff portal and gateway, and the links |
| Order intake before the order server exists | Homepage shows the form only; no orders are taken until the public API and order server run |
| Store POS link | Toss POS chosen; its server API covers orders, payments and menu. To confirm with Toss: that a company may connect its own stores, the review and the fees ([14](14-toss-integration.md)) |
| Payments outside Korea | Toss Payments accepts foreign cards, PayPal and Alipay+ for a Korean business (USD and JPY settlement need a separate contract). Whether Toss POS and Toss Payments run for a local company abroad is not confirmed; the public API and store POS server talk to the provider through one payment adapter, so a local provider can be added in a country where Toss does not operate |
| Failed-delivery window on the delivery server | PLACEHOLDER days |
