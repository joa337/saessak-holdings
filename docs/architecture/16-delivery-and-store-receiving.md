# 16. Delivery and store receiving by barcode

**Status:** proposal (2027-01-01). Decided by the founder: logistics starts at the Gongju hub and must be able to grow to logistics hubs across the country; each store is supplied every two days; the logistics design has three systems, WMS for the warehouse, TMS for the transport and VMS for the vehicles, and their data is joined into one; the delivery team always carries a barcode reader; each store receives with a reader or a device that can scan; the delivery scan and the store scan are separate events; a difference starts a check by itself; a confirmed receipt updates store stock, delivery status, the difference record, the link to till sales and the reorder forecast; and the barcode is joined to the temperature history, with the air in the vehicle and the product itself measured separately. Everything else here is a proposal. Nothing is running. Times and limits marked PLACEHOLDER are set when the first store opens.

## In one minute

* **Same box, different moments.** The logistics center, the driver and the store each scan the same box label. Each scan is its own record. Nobody can change another person's scan.
* **A box needs its own number.** Today the label carries a product LOT, which many boxes share. With only a LOT we can see that one box is missing, but not which one. We add a box number.
* **Every missing box has a place and an owner.** Four counts (planned, loaded, handed over, accepted) split any difference into the step where it happened.
* **Only accepted boxes become store stock.** The next delivery is calculated from what the store really has, not from what was sent.
* **Where it was, how warm, how long.** The scans say which space a box was in and when. The temperature record of that space says the rest. No box needs its own sensor.
* **Gongju first, the whole country later.** A new logistics center is a new set of rows and devices, not a new system.
* **The delivery team joins the production LOT to the store's stock.** Without its scans the chain from seed to sale breaks at the truck.

## WMS, TMS, VMS: one box number

| System | Full name | The question it answers |
| --- | --- | --- |
| WMS | Warehouse Management System | Which boxes are where in the warehouse, and which leave now? |
| TMS | Transportation Management System | Which boxes go to which store, on which trip, and have they arrived? |
| VMS | Vehicle Management System | Where is each vehicle, is it cold, and is it fit to drive? |

The store system with the till (POS, point of sale) stands at the end of the chain.

```mermaid
flowchart LR
  subgraph W["WMS: warehouse"]
    W1[Receive] --> W2[Stock] --> W3[Pick] --> W4[Check] --> W5["Load<br/>LOAD scan"]
  end
  subgraph M["TMS: transport"]
    M1["Plan trip<br/>stops, driver"] --> M2["Follow trip<br/>arrival estimate"] --> M3["Hand over<br/>HANDOVER scan"]
  end
  subgraph V["VMS: vehicles"]
    V1["Ready vehicles<br/>inspection, repair"]
    V2["Live vehicle<br/>position, air temperature,<br/>cooling unit, door"]
  end
  subgraph S["Store system and POS"]
    S1["Receive<br/>RECEIVE scan"] --> S2["Confirm<br/>stock up"] --> S3[Sell]
  end
  V1 -- "vehicles fit to use" --> M1
  M1 -- "vehicle, stop order" --> W3
  W5 -- "loaded boxes" --> M2
  V2 -- "position, temperature, alarm" --> M2
  M3 -- "arrived boxes" --> S1
  S2 -- "accepted boxes" --> M3
  S2 -- "accepted boxes, cases" --> W2
  W & M & V & S --> P["National data platform<br/>four counts, box history, forecast"]
```

| System | Manages | Main records | AI decisions it carries out |
| --- | --- | --- | --- |
| WMS | Receiving and inspection, LOT and use-by date, place and stock, picking, sorting, loading, stock counts | FACT-011, FACT-039, FACT-040, DIM-414 | LC_WAVE, LC_AMR_TASK, STORE_REPL |
| TMS | Trips, stops, routes, driver of the trip, arrival estimate, delivery status, transport cost | FACT-012, DIM-603 | SHIP, ROUTE |
| VMS | Vehicle register, position, cooling unit and set temperature, air temperature, doors, daily inspection, repair, distance and energy, documents due | DIM-404, cold chain readings, FACT-007 | None yet |
| Store and POS | Receipt, store stock, sales | FACT-034, FACT-033 | |

### Where one system stops and the next starts

| Easy to mix up | Owner | Why |
| --- | --- | --- |
| LOAD scan | WMS | It takes the box out of warehouse stock. The TMS starts the trip from it; nobody counts twice |
| Which vehicle goes where | TMS | The TMS chooses only from vehicles the VMS reports as ready |
| Is the vehicle ready | VMS | Inspection passed, no open fault, cooling unit at its set temperature. A vehicle that is not ready cannot be chosen |
| Position and air temperature | VMS | They belong to the vehicle, also when it is empty or parked |
| Which boxes were on board then | TMS | The VMS knows a zone was at 6 °C. The TMS knows which trip and boxes were in it |
| Product temperature | WMS at loading, store at receipt | It is measured on the box, not on the vehicle |
| The driver | TMS for the trip, VMS for the inspection sheet | One employee number (DIM-014) in both |

**How they join.** WMS and TMS share the box number and `shipment_id`. TMS and VMS share the vehicle number and time. Through the TMS, every box gets its vehicle history without the VMS knowing a single box.

### What passes between them

| Message | From | To | When | Carries |
| --- | --- | --- | --- | --- |
| Ready vehicles | VMS | TMS | Before the trip plan, and at once when it changes | Vehicle, zones, free capacity, reason if not ready |
| Transport plan | TMS | WMS | Before picking starts | Vehicle, driver, stops in order. The last stop is loaded first |
| Load complete | WMS | TMS | At departure | Box numbers per stop, product temperature sample |
| Trip start and end | TMS | VMS | At departure and return | Vehicle, trip, target temperature by zone |
| Vehicle state | VMS | TMS | Every few minutes on the road | Position, air temperature by zone, cooling unit, door |
| Arrival estimate | TMS | Store | During the journey | Expected time, number of deliveries; not the box count |
| Handover complete | TMS | Store | At the store | Stop number, time. The driver's count opens after confirmation |
| Receipt confirmed | Store | WMS, TMS | At confirmation | Accepted boxes, refused boxes with reason, product temperature |
| Return | TMS | WMS | Vehicle back at the center | Boxes still on the vehicle, leftovers |
| Vehicle alarm | VMS | TMS, driver | At once | Vehicle, zone, minutes above the limit, or cooling unit fault |
| Cargo alarm | TMS | WMS, quality lead, stores still to be served | Right after a vehicle alarm | The boxes on board and their stops |

All messages carry the same `shipment_id`, `order_id` and box numbers and go through the national platform's API, so any of the three can be bought, replaced or run by a logistics partner without changing the others. With hired vehicles, the partner's vehicle system sends the same vehicle messages.

### What fresh produce adds to standard systems

| Needed | WMS | TMS | VMS | Store |
| --- | --- | --- | --- | --- |
| Storage temperature by product, with LOT | Zone by product; oldest use-by date leaves first | Never mixes products that need different zones | Set temperature per zone | Fridge place by variety |
| Vehicle temperature as it happens | | Joins it to the boxes | Measures air per zone | |
| Product temperature at loading | Sample before the LOAD scan; too warm is not loaded | Receives the value | Zone already cold before loading | |
| Alarm on the road | Prepares replacement boxes | Finds the boxes and stops, may send another vehicle | Detects it, warns the driver | Sees "being checked" |
| Quantity, temperature and time at receipt | Receives the result | Closes the stop | | Records all three |

**When choosing a system, ask first:** Can one installation run many warehouses, with separate settings and access for each, and what does each added center cost? Does it track each box number, not only the LOT? Does it send every event by API at once? Does it accept late data with the original time? Can it hold a temperature limit per product? Who owns the data, and can we take all of it out? For the VMS also ask: does it read the cooling unit itself, not only a loose sensor, and does it keep readings while there is no signal? A WMS or TMS that cannot run many centers, track box numbers or send events by API does not fit this design. TMS and VMS are often sold as one product; that is fine if both sets of messages can be read separately.

## From Gongju to the whole country

WMS, TMS and VMS each run **once for Korea**, on the national platform. Gongju is the first logistics center in them, not a system of its own. Opening the next one adds data, people and devices; no program is copied or changed.

```mermaid
flowchart TB
  N["National platform<br/>one WMS, one TMS, one VMS<br/>one box number system"]
  N --> G["Gongju<br/>2028"]
  N --> A["Namwon, Miryang<br/>2029"]
  N --> B["Sangju, Gyeongju,<br/>North Yeoju 2030"]
  N --> C["Paju, Hwaseong,<br/>Pocheon 2031"]
  G <-- "boxes between<br/>partner hubs" --> A
```

The years are the opening order already used in the simulation.

| Opened by the end of | 2028 | 2029 | 2030 | 2031 |
| --- | --- | --- | --- | --- |
| Logistics centers | 1 | 3 | 6 | 9 |
| Delivery waves run each day (three per center) | 3 | 9 | 18 | 27 |

### What stays the same and what each center sets

| The same everywhere | Set by each center |
| --- | --- |
| Box label, scan steps, four counts, case causes | Wave times, routes, store groups A and B |
| Messages between WMS, TMS, VMS and stores | Warehouse map: zones, slots, robots or hand picking |
| Temperature limits by product | Number of vehicles, zones per vehicle, devices |
| Devices tested once and approved | Its own team and team leads |
| How results are measured | Time limits, inside the national range |

Settings are rows in the database (DIM-002, DIM-403, DIM-404, DIM-414, DIM-415, DIM-608), never written into a program. So the Gongju team can change a wave time without a programmer, and Namwon can start from a copy of Gongju's settings.

### Boxes between logistics centers

With one hub, a box goes only from the center to a store. With several hubs, a box can also go from hub to hub when one is short (FACT-019, approved by a person). The same scans cover it:

| Step | Scan | Result |
| --- | --- | --- |
| Leaves the sending center | LOAD, trip type TRANSFER | Sender's stock down, box in transit |
| Arrives at the receiving center | CENTER_IN | Receiver's stock up by accepted boxes; a difference opens a case |
| Goes on to a store | LOAD again, a new trip | Same box number, so its first hub, LOT and temperature history stay with it |

Partner hubs come first (DIM-605: Gongju and Namwon, Gyeongju and Miryang, Sangju and North Yeoju). Long trips use the 5-ton refrigerated truck planned at each hub, not the store delivery vehicles. A vehicle belongs to one center in the VMS and can be lent to another for a set period.

### Who sees what

| Role | Sees |
| --- | --- |
| Driver, store staff | Own trip, own store |
| Center lead, delivery team lead | Own center; also boxes on the way to it |
| National logistics lead (from the second center) | All centers side by side: cases per 1,000 boxes, on time, minutes above the limit, cost per box |
| Holding company | All of it, read only |

The limit is set in the database by hub, as in [08](08-access-control.md), not by hiding screens.

### If the national system cannot be reached

One system for the country must not mean one stop for the country. Each device keeps today's trips, its box list and the label rules, so loading, driving, handing over and receiving go on, and the scans are sent later. A center that is cut off does not stop another. New trip plans and transfers wait.

### Opening a new center

1. Add the hub, warehouses, slots, vehicles, waves and stores, starting from a copy of Gongju's settings.
2. Give out the hub's two-letter code for box numbers and create the team's accounts.
3. Connect the network, devices, vehicle units and temperature sensors.
4. Run one week of trial trips with test boxes, including a missing box, a warm vehicle and a lost connection.
5. Start with a few stores, compare with Gongju's figures, then add the rest.

**Before the second center opens, Gongju must show:** every box scanned at LOAD and RECEIVE, cases closed on time, stock counts that agree with the system, and no setting that needed a program change. The limits for these are set after the first months of real data.

## The flow

A working mock-up of the three screens, with a missing box, a box at the wrong store and a failed cooling unit: [`design/diagrams/Delivery_Store_Receiving_20270101.html`](../../design/diagrams/Delivery_Store_Receiving_20270101.html). Its quantities and temperatures are examples.

```mermaid
sequenceDiagram
  autonumber
  participant P as National data platform
  participant L as Logistics center
  participant D as Driver
  participant S as Store
  P->>L: replenishment lines for the wave (planned boxes)
  L->>L: LOAD scan, box by box, onto the stop's cage
  Note over L,P: logistics center stock down, boxes in transit
  D->>D: vehicle, route, departure
  D->>S: HANDOVER scan while unloading
  S->>S: RECEIVE scan, count and condition check
  S->>P: confirm receipt
  P->>P: compare planned, loaded, handed over, accepted
  P-->>S: store stock up by accepted boxes
  P-->>D: stop closed, or case opened
  D->>L: RETURN scan of anything still on the vehicle
```

| Step | Who scans | Device | What the scan proves | What changes |
| --- | --- | --- | --- | --- |
| 1. Load (LOAD) | Delivery team at the logistics center | Driver's phone with 2D scanner; the center also has wireless handheld scanners | This box left on this vehicle for this stop | Logistics center stock goes down; the box is in transit |
| 2. Hand over (HANDOVER) | Driver at the store | Driver's phone with 2D scanner | This box was taken off here, at this time | The stop shows as arrived; cargo temperature is attached |
| 3. Receive (RECEIVE) | Store staff | Tablet or phone camera; a fixed 2D reader in large stores | The store has this box, in this condition | Nothing yet; the store is still counting |
| 4. Confirm | Store staff, one button | Same device | The count is finished | Stock, delivery status, difference, forecast (see below) |
| 5. Return (RETURN) | Driver, back at the center | Driver's phone | This box was still on the vehicle | Back into logistics center stock, or waste |

Two later scans in the store are optional and useful: **OPEN**, when staff open a box, and **LEFTOVER**, when unused produce goes back as poultry feed. Both are explained below.

The driver does not enter the kitchen. Store staff receive the boxes and bring out leftovers, as already decided. Leftovers are scanned and weighed at the store, the box is recycled, and only the contents go back (FACT-034 `returned_feed_qty`, FACT-037 LEFTOVER_SPROUT, FACT-020 FEED).

### "Ordered quantity" for our own stores

Our stores do not place orders. The platform calculates the need until the following delivery from till sales and recipes (decision type STORE_REPL) and writes it as a standing order line (FACT-013, order type STAND). That line is the **planned** quantity here. A direct supply customer has a real order line in the same table. So one comparison, by `order_id` and line, works for both.

### Every two days

Each store gets a delivery every second day. The wave FRESH-1 still leaves the logistics center every morning (DIM-415): the stores are split into two groups, A and B, and each morning serves one group. This keeps vehicles and staff evenly busy.

```text
Boxes for the next delivery = (expected use from that delivery to the one after, two days
                               + reserve - stock expected in the store at that delivery) / 5 kg, rounded up
```

The amount for each variety is capped by its use-by date and its fridge place. The store group is a new field, `delivery_group`, in DIM-608. Which store is in which group follows the routes and is set by the logistics center lead.

## Four counts, one difference each

| Difference | Meaning | First to check |
| --- | --- | --- |
| Planned - loaded | Short at the logistics center | Logistics center lead |
| Loaded - handed over | Still on the vehicle, or given to another stop | Driver |
| Handed over - received | Driver and store disagree | Driver and store together |
| Received - accepted | Refused: damaged, too warm, wrong item | Store, with a photo |

The four differences always add up to planned minus accepted, so nothing is left unexplained. A later scan proves the earlier steps: if the store has a box the driver forgot to scan, the step is marked "scan missed" and is not a loss.

**The founder's example.** Planned 20, loaded 20, handed over 20, received and accepted 19. Differences are 0, 0, 1 and 0. The case is "handed over, not received", for exactly one box number, opened the moment the store confirms.

Counts are compared by box number, not only by total. If a store gets 20 boxes but one belongs to the next stop, the total looks right and is still wrong: one box is missing and one is extra. The platform looks for the missing number among the extras of the other stops and links the two cases.

## When something does not match

```mermaid
stateDiagram-v2
  [*] --> Open: difference at confirmation
  Open --> Closed: box number found at another stop or by a RETURN scan
  Open --> Checking: driver checks the vehicle, store counts again
  Checking --> Closed: found, moved, damaged or not loaded
  Checking --> Lead: not found by the wave order cut-off
  Lead --> Closed: logistics center lead records it as lost
```

| Rule | Proposal |
| --- | --- |
| Who is told | Driver and store at once; the logistics center lead when the case is not closed in time |
| Time limit | The order cut-off of the next wave (15:00 for FRESH-1, PLACEHOLDER in DIM-415), so a needed box can still go out the next morning |
| Filling the gap | If the store's stock lasts until its next delivery, the shortage is added there. If not, a neighbouring store or the vehicle passing nearby the next morning fills it (order type URG) |
| While the case is open | The box stays "in transit, being checked". It is not store stock, so the store's next delivery covers the gap |
| How it closes | With one cause: FOUND_ON_VEHICLE, OTHER_STOP, NOT_LOADED, LATE_SCAN, DAMAGED, WARM, LOST. LOST removes the box from stock with an ADJUST movement in FACT-011 |
| What the lead sees | Cases by step, route, store and cause over time. The aim is to repair the step, not to blame one person for one box |
| Product recall | The same box numbers answer "which stores hold this LOT, and how many boxes are unopened" |

### Cases the screens must handle

| Case | What happens |
| --- | --- |
| Same box scanned twice at one step | Counted once; the screen says "already scanned" |
| Box belongs to another stop | Refused at loading. At the store it is listed as extra and never added silently |
| Label cannot be read | Staff type the printed box number; marked MANUAL. A step with many manual entries needs better labels or printing |
| No network in the store or vehicle | Scans are saved on the device and sent later, with both the scan time and the arrival time at the platform. Each scan has its own number, so sending twice does no harm |
| Nobody at the store when the driver arrives | The driver's scan and a photo stand until staff receive the boxes. The stop shows "waiting for receipt" and reminds the store after a set time (PLACEHOLDER). Stock does not go up before that |
| Store confirms by mistake | A correction is a new record with a reason; the first one stays |
| Late scan after confirmation | Closes the matching case as LATE_SCAN and adds the box to stock |
| Direct supply customer without our device | The driver opens a one-time page; the customer checks the count and signs. The signature closes the delivery, and the accepted count is what we invoice (FACT-014). Without a signature the shipment stays open |

**Counting blind.** The store screen does not show the driver's count until the store confirms. If staff see "20" first, they tend to press 20.

## Temperature history of each box

The vehicle's cooling unit keeps produce cold; it does not cool it down. Produce must be at the right temperature before loading. So two temperatures are kept apart:

| Measured | How | When | Answers |
| --- | --- | --- | --- |
| Air in the space | Fixed sensors in the shipping warehouse, logistics center zone, vehicle zone and store fridge | Every few minutes (PLACEHOLDER) | Did the equipment hold its temperature? |
| Product | Probe between the leaves of one sample box, or a logger packed between boxes | At LOAD and at RECEIVE, per stop | Did the produce stay cold? |

Opening the door warms the air within minutes and the produce much later. Judging by air alone would refuse good boxes, and judging by product alone would miss a failing cooling unit.

```mermaid
flowchart LR
  A["Center zone<br/>until LOAD scan"] --> B["Vehicle zone<br/>LOAD to HANDOVER"]
  B --> C["Store door<br/>HANDOVER to RECEIVE"]
  C --> D["Store fridge<br/>RECEIVE to OPEN"]
  T["Temperature record<br/>by space and time"] --> H["Box history<br/>space, minutes, average, highest,<br/>minutes above the limit"]
  A & B & C & D --> H
```

The box history is computed: each scan closes one stay and opens the next, and each stay takes the readings of its space for those minutes. Vehicle position is stored with the same time stamps, so the place of a warm period is known too.

| Rule | Proposal |
| --- | --- |
| Limit | By product, not one number for all. Starting references from the founder: microgreens 4 °C or below, leafy greens 1 to 5 °C by item, cold-sensitive varieties in their own zone. The quality director sets the final values |
| Before loading | Sample above the limit: do not load; back to cooling |
| On the road | Air above the limit longer than the allowed minutes (PLACEHOLDER): the VMS warns the driver and the TMS; the TMS tells the logistics center which boxes are affected |
| At the store | Sample above the limit: the stop's boxes are marked WARM and are not accepted into stock; the quality lead decides |
| No readings for a stay | Shown as "unknown", never as fine |

Equipment types, numbers and costs are in the cold chain equipment list, not here. What this design needs from any device: its own number, the vehicle or room and zone number, the time of measuring, storage while the network is down, and a way to send data to our API.

## What one confirmation starts

| Founder's item | What the platform does | Where |
| --- | --- | --- |
| 1. Store stock goes up | Accepted boxes x 5 kg, by variety | FACT-034 `delivered_qty` |
| 2. Delivery complete | All accepted: Delivered. Some: Partly delivered. None: Not delivered | FACT-013 `order_status`; FACT-012 receipt fields |
| 3. Difference recorded | One case per box; one shared case when boxes were never loaded or a whole stop is warm | New delivery case fact |
| 4. Link to till sales | Which LOTs the store was using when it sold each dish | Box scans joined to FACT-033 through the recipe (DIM-411, DIM-412) |
| 5. Reorder forecast | Need = expected use - real stock. A day when the store ran out is marked, so low sales are not learned as low demand | STORE_REPL, POS_DEMAND, FACT-016 `lost_sales_qty` |

All five run from one confirmation event with one number, so a repeated message cannot add stock twice.

### How far the link to a sale can go

The till knows "2 bibimbap at 12:10". It does not know which box the microgreens came from. The honest limits are:

| Scans in place | What we can say about a dish |
| --- | --- |
| Receive only | It used one of the LOTs in the store that day, most likely the oldest (first in, first out) |
| Receive and OPEN | It used the box open at that time: normally one LOT per variety |

The OPEN scan is one scan per box, not per dish. It also gives the real life of a box in the store and a second check on recipe grams ([14](14-toss-integration.md)). It is recommended, but receiving can start without it.

## Devices

| User | Device | Notes |
| --- | --- | --- |
| Driver | Industrial smartphone with 2D scanner | Always carried; one device for route, scan, photo and temperature |
| Logistics center | Wireless handheld scanner | Loading and return |
| Store | Tablet or phone camera | Enough for a normal store |
| Large store | Fixed 2D barcode reader | When camera scanning becomes the slow part |

* **One web page, any device.** Store receiving is a page of the staff portal ([11](11-operational-systems.md)). A 2D reader types the number like a keyboard; a phone uses its camera.
* **Camera support differs by browser.** The built-in [barcode detection function](https://developer.mozilla.org/docs/Web/API/Barcode_Detection_API) is [not available in every browser](https://caniuse.com/mdn-api_barcodedetector), so the page carries its own reading library. Test it on the exact phones and tablets, with cold and wet labels, before buying.
* **Prices:** no quote yet, so none is given.

## The label

One 2D code (QR or DataMatrix) on each 5 kg box, plus the same number in print.

| Content | Example | Why |
| --- | --- | --- |
| Box number (new) | `BX-GJ-20280312-00417` | Finds one box |
| Product LOT | `PL-20280312-GJ-0007` | Recall, trace to shaft, seed and climate |
| Product | `PRD-003-5KG`, Broccoli | Read by people without a device |
| Harvest date, use-by date, net weight | 2028-03-12, 2028-03-19, 5 kg | First in, first out. Seven days is the current synthetic shelf life |

The code itself holds only the box number. The rest is looked up, so a correction does not need a new label. If a large customer asks for the GS1 standard, the same label can carry [GS1 application identifiers](https://gs1.org/standards/barcodes/application-identifiers) (product 01, LOT 10, serial 21) once the company has GS1 numbers. The box number then goes in the serial field.

The printer at packing gives out the number. Each hub prefixes its own code, so numbers never clash and printing works without the network.

## Data to add

Three new facts here, two related ones in document 19, and a few fields. **They are not in the field dictionary yet.** FACT numbers are given when they are added, because two other changes to the fact list are still open.

### New fact: Fact_Box_Scan (one scan of one box at one step)

| Field | Type | Meaning |
| --- | --- | --- |
| scan_id | VARCHAR(40) | Made on the device; a repeat is ignored |
| box_id | VARCHAR(25) | Box number on the label |
| scan_step | VARCHAR(10) | PACK, CENTER_IN, LOAD, HANDOVER, RECEIVE, OPEN, LEFTOVER, RETURN. PACK is the production company's packing, CENTER_IN the WMS taking the box in |
| trip_id | VARCHAR(30) | Trip: one vehicle, one driver, its stops |
| scan_ts, received_ts | TIMESTAMP | Time on the device, time at the platform |
| location_key | DIM-002 | Hub whose center or store made the scan; also decides who may see it |
| shipment_id, order_id, order_line_no | as in FACT-012 | Stop and planned line; empty for an extra box |
| transfer_id | as in FACT-019 | Filled for trips between hubs |
| product_key, lot_key | DIM-010, DIM-008 | Looked up from the box number |
| warehouse_key, site_key, store_key | DIM-403, DIM-607, DIM-608 | Where it was scanned |
| vehicle_key, wave_key | DIM-404, DIM-415 | Vehicle and wave |
| employee_key | DIM-014 | Who scanned (role-limited) |
| device_id, input_method | VARCHAR | Device; SCANNER, CAMERA or MANUAL |
| condition_code | VARCHAR(10) | OK, DAMAGED, WARM, WRONG_ITEM |

### New fact: Fact_Delivery_Case (one difference, from opening to closing)

| Field | Type | Meaning |
| --- | --- | --- |
| case_id | VARCHAR(40) | Case number |
| from_location_key, to_location_key | DIM-002 | Hub that sent and hub that receives; the same for a store delivery |
| shipment_id, order_id, order_line_no | as in FACT-012 | Stop and planned line |
| box_id | VARCHAR(25) | The box; empty when it was never loaded |
| gap_step | VARCHAR(12) | PRODUCTION, PACKING, CENTER_IN, LOADING, TRANSIT, HANDOVER, CONDITION, EXTRA |
| quantity_boxes | INTEGER | 1 for a numbered box; more when boxes were never loaded or a whole stop is warm |
| opened_ts, due_ts, closed_ts | TIMESTAMP | For time to close |
| case_status | VARCHAR(10) | OPEN, CHECKING, LEAD, CLOSED |
| cause_code | VARCHAR(20) | One of the seven causes above |
| linked_case_id | VARCHAR(40) | Missing box matched with an extra elsewhere |
| closed_by_key | DIM-014 | Who closed it |

### New fact: Fact_Cold_Chain_Reading (one reading of one space or logger)

FACT-004 holds the climate of the growing modules and has no vehicle or warehouse key, so storage and transport get their own table.

| Field | Type | Meaning |
| --- | --- | --- |
| reading_ts, received_ts | TIMESTAMP | Time measured, time at the platform |
| location_key | DIM-002 | Hub of the space or the vehicle |
| measure_type | VARCHAR(10) | AIR or PRODUCT |
| warehouse_key, storage_location_key, store_key, vehicle_key | DIM-403, DIM-414, DIM-608, DIM-404 | The space; one of room or vehicle is filled |
| zone_no | INTEGER | Zone inside the vehicle or room |
| sensor_key | DIM-204 | Sensor, probe or logger |
| box_id | VARCHAR(25) | Sample box, for PRODUCT readings |
| temp_c, humidity_pct, setpoint_c | DECIMAL(5,2) | Measured values; set value the cooling unit reports |
| unit_status | VARCHAR(10) | RUNNING, DEFROST, OFF, FAULT |
| latitude, longitude | DECIMAL(9,6) | Vehicle position |

A view, `v_box_temperature_history`, joins it with the scans. FACT-012 `cargo_temp_avg_c` and `cargo_temp_max_c` are then computed from these readings.

**Two related records, still a proposal in document 19:** `Fact_Delivery_Receipt` (one row per stop: who signed in which role, accepted and refused boxes) and `Fact_Return` (what came back, why, and what became of it). They use the same `receipt_id`, `trip_id` and `box_id` as here.

### Fields on existing tables

| Table | Change |
| --- | --- |
| FACT-012 Fact_Logistics | Keep `boxes` as loaded. Add `handed_over_boxes`, `received_boxes`, `accepted_boxes`, `receipt_ts`, `receipt_id`, `trip_id`. FACT-019 already keeps shipped and received boxes apart for transfers between hubs |
| FACT-034 Fact_Store_Stock | `delivered_qty` means accepted, not sent. No new field |
| FACT-007 Fact_Equipment_Status | Add `vehicle_key`, so faults, inspections and repairs of vehicles are kept beside those of other equipment |
| DIM-404 Dim_Transportation | Add `zone_count`, `plate_no`, `vehicle_status` (READY, IN_USE, REPAIR, OUT) |
| FACT-040 Fact_Delivery_Wave_Run | Add `accepted_rate_pct` and `cases_opened`. The present `fill_rate_pct` counts what was shipped, so it cannot see a loss on the road |
| DIM-608 Dim_Store | Add `delivery_group` (A or B) |
| DIM-301 Dim_Quality_Standard | Add `temp_min_c`, `temp_max_c` and `max_minutes_above`, by product and version |
| LOT lineage (SUP-001) | Add the step from product LOT to box number, so `GET /trace/boxes/{barcode}` can also answer where the box is |

### New calls on the National API (proposal)

| Call | From | Rule |
| --- | --- | --- |
| `POST /delivery/readings` | VMS, loggers, store fridges | A batch of temperature and position readings, late ones included |
| `POST /delivery/scans` | Driver, center, store devices | A batch of scans; repeats ignored by `scan_id` |
| `POST /delivery/stops/{shipmentId}/receipt` | Store | Confirms once; a second confirmation returns the first result |
| `GET /delivery/stops/{shipmentId}` | All three | Hides the driver's count from the store until it confirms |
| `POST /delivery/cases/{caseId}/close` | Logistics center lead, or automatic match | Needs a cause |

## Who owns what

| Record | Owner | Others can |
| --- | --- | --- |
| Planned lines, loading, return, cases | WMS (logistics center server) | Read |
| Trips, stops, handover scans, photo | TMS (delivery team) | Read |
| Vehicle register, position, cooling unit, air temperature, inspection, repair | VMS (delivery team) | Read |
| Receive scans, confirmation, store stock | Store system (store POS server) | Read, after confirmation |
| Comparison of the four counts | National data platform | Read |

No buyer name, address or phone is in a scan or a case ([11](11-operational-systems.md)). Handing boxes to our own store is not a sale: both the logistics center and the stores belong to Saessak Holdings Korea. The sale between companies happens earlier, when the production company hands over to the logistics center (FACT-020). There the production company scans out (PACK) and the WMS scans in (CENTER_IN), each on its own record.

## Order of building

| Step | What | Proves |
| --- | --- | --- |
| 1 | Box number on the label at packing | Every box can be told apart |
| 2 | LOAD and RECEIVE scans, confirmation, store stock | Stock is right with only two scans |
| 3 | HANDOVER and RETURN scans, cases | Every difference has a step and an owner |
| 4 | Reorder from accepted stock | The next delivery repairs the last one |
| 5 | VMS: vehicle air temperature, position and readiness; product probe at LOAD and RECEIVE | Each box has a temperature history |
| 6 | OPEN scan, link to till sales | Seed to dish |
| 7 | Second center, transfer trips | The same system runs two centers with no program change |

Measure from the first day: accepted boxes over planned, cases per 1,000 boxes, time to close a case, share of manual entries, minutes above the limit per box, and seconds per box at the store.

## Open points

| Point | Proposed |
| --- | --- |
| Direct supply customers: every day or every two days | By agreement (DIM-413). The two-day rule was given for stores |
| Does the driver scan every box at the store? | Yes at first. If it is slow, one cage label can stand for its boxes at handover; the store still scans each box |
| Who runs the WMS, TMS and VMS | Us, or a logistics partner. The messages above stay the same in both cases |
| Who is at the store when FRESH-1 arrives (by 09:00) | To set with the store operations lead |
| Temperature limits and allowed minutes by variety | Quality director, before the first delivery |
| OPEN scan in every store | Start with one store and measure the extra work |
