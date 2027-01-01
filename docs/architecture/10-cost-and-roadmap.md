# 10. Cost estimate and build plan

**Status:** design for review, version 0.7, last updated 2027-01-02 (first version 2026-12-20). No hub is in operation yet.

## Running cost (Korea, 9 hubs, monthly)

Order-of-magnitude figures from AWS public list prices for Seoul and London, rounded. Confirm with the [AWS Pricing Calculator](https://calculator.aws/) before budgeting; prices and free tiers change.

| Item | Assumption | USD per month |
|---|---|---|
| National warehouse | Aurora PostgreSQL Serverless v2, writer + reader in two zones, average 1 to 2 ACU each, 50 to 100 GB | 350 to 750 |
| Hub and logistics VPN | 9 hubs + 3 logistics centers, one Site-to-Site VPN each | 350 to 450 |
| Transit Gateway | 12 VPN attachments + 2 VPC attachments + data processing (can start with a Virtual Private Gateway and no Transit Gateway while there are few hubs) | 0 to 900 |
| API, IoT Core, Lambda, loaders | Tens of millions of messages and requests a month | 50 to 200 |
| S3 zones and Athena | Raw, curated, ML; under 2 TB in year one | 50 to 150 |
| AI training and batch scoring | Nightly forecasts and planning on small instances, weekly retraining | 100 to 400 |
| NAT, VPC endpoints, data transfer | Two zones | 100 to 250 |
| Security and logging | CloudTrail, Config, GuardDuty, Security Hub, log archive | 100 to 250 |
| Dashboards | QuickSight, about 5 authors and 30 readers | 100 to 300 |
| **Korea total** | | **about 1,300 to 3,700** |
| Global account (London) | Global lake, Athena, board dashboards, Global API | 100 to 400 |

**Not yet counted:** the team servers of [11](11-operational-systems.md), and logistics centers beyond three ([04](04-olap-data-model.md) has one per hub, nine in all). AWS prices are used as a reference; no cloud provider is chosen. The estimate is redone once the system map is confirmed ([17](17-system-map.md)).

The largest swing items are the Transit Gateway (avoidable early on) and the database size. Raw sensor data stays at the hub, which keeps cloud storage and transfer small.

## One-off hardware per hub

| Item | USD |
|---|---|
| Physical AI store unit in the control cabinet, plus one spare: HBF structure (SSD for now) | PLACEHOLDER, quote needed |
| Firewall / VPN gateway, high-availability pair | 2,000 to 5,000 |
| Switches for the VLAN layout | 1,000 to 3,000 |
| UPS for site store and network (30 minutes or more) | 1,000 to 2,000 |
| LTE/5G backup router | 300 to 800 |
| **Per hub, without the store unit** | **about 4,300 to 10,800** |

PLCs, sensors and field wiring are part of the growing system, not of this platform.

## Build plan

This follows the seven-step development order already in use (dictionary, master data, LOT and production data, fact loading, 9-hub simulation, AI, scenario comparison) and extends it to the live platform.

| Phase | Content | Data | Done when |
|---|---|---|---|
| 0. Design (now) | Field dictionary, star schema, simulator, this architecture | Synthetic | Schema builds from the dictionary; simulator fills all 40 facts |
| 1. Platform foundation | AWS organization owned by the UK company, SCPs, kr-dev and kr-prod accounts, Aurora with the generated schema, National API (ingest, master data, AI endpoints) | Synthetic: simulator output loaded through the API | A 90-day 9-hub simulation loads through the API and passes validation V-01 to V-14 |
| 2. AI on synthetic data | Training snapshots, demand and yield models, allocation planner, approval screen | Synthetic | Nightly loop runs end to end, decisions approved and recorded |
| 3. Gongju, first hub | Site store, VPN, outbox and inbox, control panel screen, real production data | Real + synthetic | The hub runs a week offline and catches up without loss; biological parameters calibrated on its operating data |
| 4. Production to sales link | POS and order integration, stock available-to-promise, box barcode traceability | Real | Every sale traces back to a production LOT |
| 5. All Korean hubs | Hub roll-out by template, inter-hub transfers | Real | 9 hubs reporting, transfers proposed and executed |
| 6. Global layer | Global lake, variety catalogue, price guidelines, board dashboards | Real | Holdings board decides from the global lake |
| 7. Next country | Country roll-out ([09](09-country-rollout.md)) | | Second country replicating to the global lake |
