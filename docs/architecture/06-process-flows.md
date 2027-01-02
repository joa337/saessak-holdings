# 06. Process flows

**Status:** design for review, version 0.8, last updated 2027-01-01 (first version 2026-12-20). No hub is in operation yet.

The platform closes one loop: **demand decides what is sown, what is sown decides what is harvested, what is sold teaches the next forecast.** The flows below are that loop in detail. Times are Korea Standard Time.

The national platform at Saessak Holdings Korea makes every decision below. A hub has no server; its site store receives approved plans and its controllers carry them out ([01](01-overview.md), [12](12-physical-ai-execution.md)).

## Daily cycle

| Time | Step | System | Responsible person |
|---|---|---|---|
| Through the day | Store sales per menu item about every 15 minutes (FACT-033), direct supply orders and reservations from the homepage as they come ([14](14-toss-integration.md)) | Store POS and order servers to National API | Sales business |
| 22:00 | Store closing: final sales, leftover produce recorded for feed (FACT-034, FACT-037) | POS | Store manager |
| 22:30 | Seed stock check: order request where stock and open orders are at the reorder point (FACT-042) | Inventory to purchasing | Buyer approves the next morning |
| 23:00 | Nightly load check: every hub's outbox drained, batches validated | Loader | Platform team |
| 00:30 | Demand forecast for the next 14 to 21 days by service area, product and day (FACT-017) | AI pipeline | |
| 01:30 | Allocation planning: which hub, module, column and rows sow which variety, and which inter-hub transfers are needed (FACT-018, status Pending) | AI pipeline | |
| 02:30 | Curated export to S3 and replication to the global lake | Export job | |
| 06:30 | Production director reviews and approves proposals on the dashboard | Approval UI to API | Production director |
| 07:00 | Approved plans and transfer orders go to each hub's inbox | API to IoT Core | |
| 07:00 to 18:00 | Sowing, harvest, quality inspection, packing into 5 kg barcoded boxes, shipping | Handheld scanners and site store to API | Hub manager, quality director |
| 08:00 to 20:00 | Delivery along service-area delivery lines | Logistics | Sales business |

The cycle time of the crops (days to weeks) is longer than one day, so each night's plan only changes the rows being sown that day; rows already growing are not disturbed.

## 1. Demand to sowing (production planning)

```mermaid
sequenceDiagram
  autonumber
  participant S as Stores and B2B
  participant API as National API
  participant W as Warehouse
  participant AI as AI pipeline
  participant PD as Production director
  participant E as Site store and controllers
  participant OP as Hub operator
  S->>API: store sales, orders, invoiced sales (FACT-033, FACT-013, FACT-014)
  API->>W: load
  AI->>W: read sales, orders, stock, capacity (FACT-011, FACT-022)
  AI->>API: demand forecast (FACT-017)
  AI->>API: proposed allocation and transfers (FACT-018, Pending)
  PD->>API: approve, change or reject
  API->>W: plan lines (FACT-001) with source_decision_id
  API->>E: inbox PRODUCTION_PLAN (MQTT)
  E->>OP: show plan on the control panel screen
  OP->>E: accept
  E->>API: ack ACCEPTED
  OP->>E: sow rows (barcode scan of shaft lid and crates)
  E->>API: production events, new LOT (FACT-002, DIM-008)
```

The allocation follows the system's own structure: **column = variety mix, row = output volume, shaft group = environment.** The planning rule chooses rows per variety per module within the operating rules of the module class (DIM-116: SS 8-tier, CS-03, CS-02, CS-01).

## 2. Seed to customer (production execution and traceability)

### Seed supply

```mermaid
flowchart LR
  subgraph PR["Procurement: purchasing team"]
    F["Seed use ahead<br/>sowing plan x seed rate"] --> R["Order request<br/>FACT-042 REQUESTED"]
    R --> O["Buyer approves<br/>FACT-042 ORDERED"]
  end
  subgraph IN["Inventory: quantity and lot"]
    G["Receipt and inspection<br/>FACT-024, DIM-103"] --> K["Stock by seed lot<br/>FACT-025"]
    K --> T["Disinfection batch<br/>FACT-026, DIM-118"]
  end
  subgraph SO["Sowing: seeding team"]
    S["Sowing LOT by column and row<br/>DIM-008, FACT-002"]
  end
  O -->|"seed order number"| G
  T --> S
  S -->|"seed used"| K
  K -->|"stock and open orders at the reorder point"| R
```

* **One item code and one lot.** All three areas use the same variety (DIM-007) and seed lot (DIM-103). The receipt carries the seed order number, so a sowing LOT traces back to the order it was bought with.
* **Who answers for what.** Purchasing answers for supply (order, supplier, delivery date), the seeding team for use, and inventory for quantity and lot. Orders are raised per hub and can be bought centrally.
* **When an order is due.** Stock on hand plus open orders falls to the reorder point: planned use over the lead time plus the safety days. The rule or the AI proposes the quantity; the buyer approves it (decision type `PO_REORDER`). Today the rule runs in the simulator only; the AI code proposes ingredient orders, not seed orders yet. An order that cannot wait the normal lead time is marked EXPEDITE.
* **Not settled yet.** Lead time (14 days), safety days (7) and the 5% margin are PLACEHOLDER. Prices stay empty until supplier quotes exist, so suppliers cannot be compared yet.

### Sowing to customer

```mermaid
flowchart LR
  A["Seed lot in stock, disinfected<br/>DIM-103, FACT-026"] --> B["Sowing<br/>new LOT, FACT-002"]
  B --> C["Germination and growth<br/>FACT-003 observations<br/>FACT-004 environment"]
  C --> D["Harvest<br/>FACT-009"]
  D --> Q["Quality inspection<br/>FACT-008"]
  Q -->|marketable| P["Packing 5 kg box<br/>barcode, product LOT<br/>FACT-010, lineage"]
  Q -->|not marketable| X["Feed use<br/>FACT-037"]
  P --> I["Hub shipping stock<br/>FACT-011"]
  I --> T["Hand-over on consignment<br/>producer still owns the boxes"]
  T --> L["Logistics center<br/>FACT-012"]
  L --> S["Store, kitchen, bakery,<br/>business customer<br/>FACT-014"]
  S -->|leftover| X
```

The production company owns the boxes until they are sold. Each day, sales of its goods, the commission of Saessak Holdings Korea and the boxes used in its own stores and kitchens are written to FACT-020, so each company's profit is visible ([18](18-finance-and-accounting.md)). The box barcode links each sale to its product LOT, and LOT lineage (`meta.lot_lineage`) links that back to the production LOT, module, shaft group, recipe version and environment history: `GET /trace/boxes/{barcode}`.

Between the logistics center and the store, the driver and the store each scan the same boxes as separate events, and only accepted boxes become store stock: [16](16-delivery-and-store-receiving.md) (proposal).

## 3. Shortage or surplus between hubs

```mermaid
sequenceDiagram
  participant AI as AI pipeline
  participant PD as Production director
  participant A as Hub A (short)
  participant B as Complement hub B
  AI->>AI: forecast demand vs planned output + stock by hub (scenario 4)
  AI->>PD: propose INTER_HUB_TRANSFER B to A, variety, boxes, date
  PD->>AI: approve
  AI->>B: inbox TRANSFER_ORDER
  B->>B: pick and ship boxes
  B->>A: delivery
  B-->>AI: FACT-019 shipped
  A-->>AI: FACT-019 received
```

Complement pairs (for example Gongju and Namwon, Gyeongju and Miryang) are the first choice; the planner looks at other hubs on the same axis next. If the shortage is structural (repeats for weeks), the proposal becomes a change to the sowing allocation instead of transfers.

## 4. Environment: recipe, control and AI adjustment

```mermaid
sequenceDiagram
  participant G as Holdings (UK)
  participant C as Country platform
  participant E as Site store and controllers
  participant PLC as PLC
  participant AI as AI pipeline
  participant HM as Hub manager
  G->>C: recipe release (variety, version, setpoints by stage)
  C->>E: inbox RECIPE_RELEASE
  E->>PLC: setpoints by shaft group and growth stage
  loop every minute
    PLC->>PLC: control inside the limits (local loop)
    PLC->>E: readings and results
  end
  E->>C: 1-minute aggregates (FACT-004), commands and results (FACT-005)
  AI->>C: proposed ENVIRONMENT_ADJUSTMENT (FACT-018, Pending)
  HM->>C: approve (every change while the models are in development)
  C->>E: inbox SETPOINT_CHANGE
  E->>PLC: apply within the recipe's allowed range
  E->>C: ack APPLIED
```

Environment adjustments follow the same approval rule as the other decisions: pending until a person approves while the models are in development; once a type is released, changes inside the DIM-202 limits may go on without approval (DIM-504). The controllers refuse anything outside the limits in both cases. The rule corrects only deviations that last; humidity that jumps from day to day is left alone ([13](13-ai-models.md)).

Safety rule enforced at the site, by the controllers: a setpoint change from the cloud is applied only inside the tolerance range of the recipe in force (DIM-202). Anything outside it is rejected locally, whatever the cloud says.

## 5. Running without the internet

```mermaid
stateDiagram-v2
  [*] --> Online
  Online --> Offline: both lines and LTE lost
  Offline --> Offline: controllers continue on the stored recipe and plan;<br/>facts queue in outbox;<br/>operator uses manual mode at the control panel
  Offline --> Catching_up: link back
  Catching_up --> Online: outbox drained in time order,<br/>inbox fetched with since=last applied
```

* The plan in force at the time of the outage keeps running. If an outage lasts past the plan horizon, the controllers hold the environment on the recipe in force and the operator works in manual mode at the control panel, recorded with `control_mode = MANUAL`.
* Nothing is lost: the site store holds 14 days of records or more.
* No new decision is made at the hub during an outage. Decisions come from the national platform when the link returns.
* The country platform shows the hub as late, not as zero production, so forecasts are not distorted while data is in transit.

## 6. AI model lifecycle

```mermaid
flowchart LR
  S["Training snapshot<br/>POST /ai/training-views/{id}/snapshots<br/>cut-off time, REAL and/or SYNTHETIC"] --> T["Train<br/>SageMaker job"]
  T --> R["Register version<br/>POST /ai/models"]
  R --> SH["Shadow run<br/>predictions stored, not used"]
  SH --> CMP{"Better than current<br/>on recent real data?"}
  CMP -->|yes| P["Promote: used in nightly runs"]
  CMP -->|no| D["Keep current model"]
  P --> M["Monitor accuracy<br/>prediction vs actual daily"]
  M -->|drift| S
```

Until pilot data exists, models are trained on simulator data (SYNTHETIC) so that the whole loop can be built and tested. The pilot adds real equipment and sequence records. Biological responses (yield, quality) are calibrated on operating data from the Gongju hub, because growing conditions in the pilot differ from a full hub. From then on synthetic data is kept only for rare scenarios (heat wave, equipment failure, quality drop, sales spike).

## 7. Standards from the holding company

```mermaid
sequenceDiagram
  participant B as Holdings board (UK)
  participant GL as Global lake
  participant GA as Global API
  participant C as Country platform
  B->>GL: compare countries (varieties, prices, yields, margins)
  B->>GA: publish variety approval / recipe release / price guideline
  GA->>GA: record in decision register
  C->>GA: pull standards (daily)
  C->>C: new DIM-007 / DIM-102 / DIM-409 versions
  C-->>GL: next replication shows the standard in use
```
