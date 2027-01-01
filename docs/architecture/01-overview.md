# 01. Overview: one platform, three layers

**Status:** design for review, version 0.8, last updated 2027-01-02 (first version 2026-12-20). No hub is in operation yet.

## What the platform is for

**Definition.** Saessak Holdings builds an AI control architecture centred on the gravity-driven production system. It brings the whole production facility into one intelligent operating system: seed receiving and treatment, cultivation, environmental control, internal logistics by AMR (autonomous mobile robots), and harvest, processing and shipping. At its centre is the Integrated Control Motherboard, an architecture concept, not a device and not a supplier: it does not replace individual equipment, it connects every piece of equipment and operating system and manages the state of the whole facility. Safety interlocks, emergency stop and real-time device control stay with PLCs (programmable logic controllers) and dedicated controllers; AI adjusts commands only inside the allowed range. See [04 OLAP data model, section 2](04-olap-data-model.md#2-overall-data-architecture).

The gravity-descent vertical farm system produces at each hub. Production and quality at each hub are the responsibility of the directors. The platform described here is the layer above that: it **links production to sales** across every hub of a country, and then across every country, so that what is sown today matches what will be sold when it is harvested.

| Responsibility | Owner | What the platform gives them |
|---|---|---|
| Vertical growing system (shafts, modules, control logic) | Founder | Standard controller interface, site store and data contract that every hub uses |
| Production and quality at each hub | Production and quality directors | Plans, recipes and setpoints in; harvest, quality and environment data out; AI proposals to approve |
| Production-to-sales link inside a country | Country operating company (Korea: Saessak Holdings Korea) | National data platform: all hubs, stores and customers in one warehouse, demand forecast, allocation, inter-hub transfers |
| Group decisions across countries | Saessak Holdings Ltd (UK) | Every country's varieties, supply prices, output, cost and margin in one global lake; the right to set standards |

## Three layers

**Decided by the founder (2026-12-30):** there is no server at the hubs. The national platform at Saessak Holdings Korea controls every region and is the decision point for what is written to every site store. Each hub keeps only its equipment controllers, its safety devices and a small Physical AI store that holds approved plans and records for a while. The store follows the HBF (High Bandwidth Flash) structure, with SSD (solid-state drives) used for now. Nothing is in operation yet. This replaces the hub server decision of 2026-12-29.

```mermaid
flowchart TB
  subgraph G["Global layer: Saessak Holdings Ltd (UK), AWS London eu-west-2"]
    GL[("Global data lake<br/>every country, full detail")]
    GS["Standards and decisions<br/>varieties, recipes, price guidelines"]
    GB["Board dashboards"]
  end
  subgraph K["Country layer: Saessak Holdings Korea, AWS Seoul ap-northeast-2"]
    API["National Platform API"]
    WH[("National warehouse<br/>82 dimensions, 40 facts")]
    LK[("Country data lake<br/>raw, curated, ML")]
    AI["AI pipeline<br/>predictions and planning rules"]
    SALES["Team servers<br/>orders, logistics center, delivery, finance, kitchen, POS (see 11)"]
  end
  subgraph E["Site layer: each hub (9 in Korea), no server"]
    ES[("Physical AI store<br/>HBF structure (SSD for now)<br/>approved plans, records waiting to be sent")]
    PLC["Equipment controllers and safety devices<br/>shafts, HVAC, lighting, irrigation, AMR"]
  end
  PLC <--> ES
  ES -- "fact batches, alarms" --> API
  API -- "plans, setpoints, recipes, approved decisions" --> ES
  SALES <--> API
  API --> WH
  API --> LK
  WH <--> AI
  LK <--> AI
  LK -- "daily replication of curated data" --> GL
  GL --> GB
  GS -- "standards pulled by each country" --> API
```

| Layer | Where it runs | Keeps working when the link above is down? | Holds |
|---|---|---|---|
| Site | Equipment controllers, safety devices and a small Physical AI store at each hub; no server | Yes. The controllers keep working from the plans already in the store; new decisions wait for the link | Approved plans, recipes and limits in force, recent readings, records not yet sent |
| Country | Country production AWS account, in-country region | Yes. Country operations do not depend on the UK. This is the decision point for every hub | All hubs, stores and customers of the country: the full star schema, the country data lake, the AI models |
| Global | Global data account, London | Not needed for daily operations | Replica of every country's curated data, group reference data, standards and decisions |

## Design principles

1. **Decide nationally, act locally.** Saessak Holdings Korea decides what every hub does and writes approved plans to each site store. The controllers at the hub carry them out in real time and keep safety; the cloud never sits in the control loop.
2. **One data contract everywhere.** Every hub in every country sends the same facts with the same field names (the field dictionary). A new hub or a new country adds rows, not new structures.
3. **The holding company owns the data.** Ownership is written into the AWS account structure and into an intercompany data licence ([02](02-data-sovereignty-and-accounts.md)).
4. **AI proposes, people approve.** Planning results are stored as proposed decisions (status Pending); the responsible director or manager approves them before they reach a hub ([06](06-process-flows.md)).
5. **Real and synthetic data never mix by accident.** Every row carries `data_class` (REAL or SYNTHETIC) and `simulation_run_id`, so the simulator's 9-hub data can train models now and be filtered out once pilot data exists.
6. **Money in local currency plus USD.** Facts keep the local amount and currency code; the platform adds USD at the group's daily rate for consolidation.

## What "AI" means here

AI on this platform is prediction models trained on the warehouse (demand, yield, quality, growth and others; equipment failure is planned) and planning rules that turn predictions into proposals (production allocation, environment adjustment and others). Both run on schedule inside the country account. The rules do not solve a mathematical optimisation today; that is a later option once real data can show it does better ([13](13-ai-models.md)). Systems exchange data with them through the National Platform API. There is no paid conversational model in the loop, so there is no per-token cost.

## Where the rest is

| Topic | Document | Implementation files |
|---|---|---|
| AWS accounts, data ownership, licence | [02](02-data-sovereignty-and-accounts.md) | [`design/iam/`](../../design/iam/) |
| Network | [03](03-network.md) | |
| Logical data model (OLAP) | [04](04-olap-data-model.md) | [`design/dictionary/`](../../design/dictionary/) |
| Physical databases and storage | [05](05-database-design.md) | [`design/sql/`](../../design/sql/) |
| Process flows | [06](06-process-flows.md) | |
| API integration | [07](07-api-integration.md) | [`design/api/`](../../design/api/) |
| Access roles and permissions | [08](08-access-control.md) | [`design/iam/`](../../design/iam/), [`design/sql/050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql) |
| Rolling out to another country | [09](09-country-rollout.md) | |
| Cost and build plan | [10](10-cost-and-roadmap.md) | |
| Public site and internal team servers | [11](11-operational-systems.md) | |
| The whole system in one drawing | [17](17-system-map.md) | [`design/diagrams/`](../../design/diagrams/) |
