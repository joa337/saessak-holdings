# Saessak 9-Hub Synthetic Operation Simulator

Step 3 to step 5 of the development order: it creates synthetic production LOTs and daily operation for all 9 hubs, loads 43 of the 47 Fact tables (FACT-041 reservations, FACT-044 funding, FACT-045 fund use and FACT-047 management accounts stay empty until real data exists) into one OLAP (Online Analytical Processing) database together with the master data, runs the 14 validation checks, and writes a results summary. Every row it writes is marked `data_class = SYNTHETIC` and carries a `simulation_run_id`.

## 1. Run it

Requirements: Python 3.10 or later with pandas, numpy and openpyxl (`pip install -r requirements.txt`).

Windows: double-click `run_sim.bat` (baseline, 90 days). Or from a terminal in this folder:

```
python run_sim.py                                   baseline, 90 days from 2027-01-01
python run_sim.py --scenario SCN-B1 --days 60       one scenario
python run_sim.py --scenario all --no-db            all 8 scenarios plus a comparison workbook
python run_sim.py --scenario SCN-S1 --start 2027-07-01 --days 60   heatwave in summer
python run_sim.py --list                            list scenarios
python run_sim.py --check-repro                     also run check V-14 (reproducibility)
python run_sim.py --years 2028-2040 --ai both --no-db   staged opening: one run per calendar year with only the hubs open that year
```

| Option | Meaning |
|---|---|
| `--scenario` | Scenario ID, a comma-separated list, or `all` |
| `--days` | Days written after the warm-up (default 90) |
| `--start` | First written day (default 2027-01-01) |
| `--seed` | Random seed; the same seed and inputs give the same result |
| `--out` | Output folder (default `results/`) |
| `--no-db` | Delete the database after the summary is written. A 90-day database is about 500 MB, a 30-day one about 170 MB |
| `--boxes` | Also write every box: its content (FACT-050) and its scans (FACT-051). About 80,000 rows a day, so for short runs |
| `--check-repro` | Re-run a 14-day copy twice and compare (V-14) |

A run takes about 35 seconds per 90 days on a laptop-class processor.

## 2. Output

`results/<simulation run ID>/`

* `saessak_olap.sqlite` — one database: 88 dimensions, 58 fact tables, support tables (LOT lineage, data quality flags, scenarios, simulation runs) and 19 analysis views (`v_hub_daily_kpi`, `v_sales_by_hub_product`, `v_transfers`, `v_lot_outcome`, and for seed, substrate and hygiene: `v_lot_trace` (quality back-trace of a LOT to seed lot, treatment batch, substrate mix and batch), `v_seed_lot_cross_check` (LOTs that share a seed lot), `v_sanitation_verification` (log reduction after each sanitation method), `v_zone_hygiene_timeline` (results by zone, floor and date, to follow spread) and `v_back_calculated_use` (seed g and substrate L per crate back-calculated from receipts and stock), and for purchasing, kitchen, stores, logistics and the resource loop: `v_store_menu_sales`, `v_pos_sprout_demand` (sprout use implied by store till sales), `v_bread_trace` (bread batch back to sprout LOT and flour lot), `v_egg_flow` (flock to store), `v_resource_loop` (spent substrate, manure and fertilizer), `v_lc_wave_performance` (logistics center delivery waves), `v_order_fulfilment` (each order line with its responsible hub, delivery wave, shipped boxes, dispatch and arrival times and sales lines) `v_ai_decision_layer` (AI decisions by executor layer and safety boundary) `v_producer_settlement` (monthly statement of each production company: consigned sales, commission, payout) and `v_labor_cost_by_layer` (people and labour cost by month, hub, entity and layer, from the hub crew to stores)). Open it with DB Browser for SQLite, DBeaver, Python or any business intelligence tool.
* `summary.xlsx` — Summary, Hub KPIs (key performance indicators), Network Daily, Scenario Hubs Daily, Transfers, Quality, Labour by Layer, Recipe Comparison, Validation, Table Rows, Notes.

With more than one scenario: `results/scenario_comparison_<start>_<days>d_S<seed>.xlsx` puts the network totals and the scenario hubs inside the scenario window next to the baseline for the same period and seed.

## 3. What the simulation does each day

1. **Plan and sow** (rules AL-01 to AL-05): columns carry varieties, the number of rows sown follows the demand the hub serves plus 10% safety stock; one production LOT per module, variety, day and recipe version. SS modules harvest 8 tiers per step, CS-03, CS-02 and CS-01 modules 3, 2 and 1 (Dim_Operating_Rule).
2. **Environment** per shaft group (2 rows): temperature, humidity, carbon dioxide and light follow the recipe setpoints with daily variation, outside weather and random equipment faults (heating, ventilation and air conditioning or lighting).
3. **Growth and harvest** (causal model C-03 to C-06): seed lot germination minus dark-stage temperature loss, light-stage temperature and light effects, random crate variation, humidity-driven defects. Each harvest unit is one row in Fact_Harvest.
4. **Quality inspection** per LOT: defect rate and yield set grade A, B, C or X.
5. **Packing** into 5 kg boxes as one product LOT (DIM-124) per hub, variety and day; handover on consignment from the farming corporation to Saessak Holdings Korea (FACT-049), receipt at the logistics center. The farming corporation stays the owner until the sale.
6. **Orders, deliveries and sales** to the service area's customers; stock leaves first-in first-out; unmet orders are lost sales.
7. **Expiry**: boxes older than the 7-day shelf life go back as feed-use sales.
8. **Inter-hub transfers** for the next day: complement hub first, then the same axis, then any hub; the freshest boxes are sent.
9. **Weekly** regional material transfers across axes; **weekly** demand and lost sales; **monthly** cost, labour cost by group and asset balances (FACT-015, FACT-043, FACT-046), on the plan lines of `finance.py`.
10. **Floor-5 input**: sown frames go up by lift, are stacked in bundles and placed by AMRs (autonomous mobile robots), 5 rows at a time; each module has 11 AMRs (5 working, 5 charging in rotation, 1 spare). A group is LATE only if it is not placed before the next day's descent (24 h).
11. **Seed supply** (`hygiene.py`, separate random stream, finance unchanged): seed is ordered ahead from the sowing plan (FACT-042), received against the order number (FACT-024) and drawn down by sowing (FACT-025). One seed lot serves one hub, variety and month, so the first order covers that month and a follow-up order is raised when stock and open orders fall to the reorder point. Lead time 14 days, urgent orders 1 day, 7 safety days and 5% margin are PLACEHOLDER; the simulation approves every order at once and leaves decision, people and price empty.
12. **Downstream** (`downstream.py`, separate random stream, finance unchanged): store till (POS, point of sale) sales, store stock, central kitchen and bread factory batches, ingredient purchasing, poultry flocks and eggs, fertilizer plant, and logistics center tasks and delivery waves.

13. **Requests, trips, signatures, returns** (`engine.py`, `downstream.py`): each plan answers a request by Saessak Holdings Korea (FACT-048); each shipment is on a trip (FACT-058) and signed for (FACT-053); leftovers come back from the stores (FACT-054); each LOT is counted at ten steps (FACT-056). Every row gets its owner from `parties.py`. Vehicle load is a PLACEHOLDER. Refusals, count differences, energy and held LOTs are not simulated.

AI prediction and AI decision tables (Fact 17 and 18) are filled only with `--ai on`.

## 4. Scenarios

| ID | Name | What changes |
|---|---|---|
| SCN-000 | Baseline | Random variation only |
| SCN-A1 | Recipe comparison | VAR-001 and VAR-003 shaft groups split across recipe v1.0, v1.1-T (+2 degC) and v1.1-L (+25% light) |
| SCN-B1 | Gongju shortage | Days 20 to 49: GJ-01 SS 25% of rows unavailable, yield -10%; Namwon demand -10% |
| SCN-B2 | Regional demand shift | Days 20 to 79: Gongju area demand +20%, Sangju area -20% |
| SCN-S1 | Heatwave | 14 days from 25 July when the run covers it (otherwise days 30 to 43): outside temperature +8 degC at Namwon, Gyeongju, Miryang |
| SCN-S2 | Production disruption | Days 30 to 34: heating, ventilation and air conditioning failure in GJ-01-F01-SS-08-01 |
| SCN-S3 | Quality drop | Days 20 to 49: VAR-001 seed lots at GJ-01 test at 75% germination |
| SCN-S4 | Sales surge | Days 30 to 36: Miryang area demand x 1.5 |

Planning never sees a scenario in advance, so shortages and surpluses appear as they would in operation. Add a scenario by adding an entry to `saessak_sim/scenarios.py`.

## 5. Validation checks

V-01 harvest unit size, V-02 shaft capacity, V-03 module class match, V-04 module and LOT kept separate, V-05 mass balance, V-06 stock balance, V-07 LOT lineage closed, V-08 value classes not mixed, V-09 physical limits, V-10 synthetic flag, V-11 keys resolve, V-12 sales within stock, V-13 money consistent (labour in FACT-015 equals FACT-043), V-14 reproducible, V-15 one owner on every row, V-16 product LOT closed, V-17 request and signature, V-18 box trace (with `--boxes`). The checks run on the database, so the same checks can run on real data loaded into the same tables.

V-11 checks every foreign key of every fact (825 with the dimension keys in the dictionary) against its dimension and runs on every run. V-14 needs two extra runs, so it is SKIPPED unless `--check-repro` is given; then a 14-day copy is run twice with the same seed and the row counts and totals are compared. Last check (2027-01-02, 14 days of 2027, all hubs, AI on, with `--boxes` and `--check-repro`): V-01 to V-18 PASS. Runs with random events and with the staged opening pass as well.

## 6. Parameters and limits

* All numbers are in `saessak_sim/params.py`. Project values: SS 8 crates per shaft per day, 1.3 kg per crate (to verify in the pilot), production cost lines and headcount of the staffing plan (`finance.py`), supply price 7,500 KRW per kg, 1 USD = 1,350 KRW. Every other value is marked PLACEHOLDER and must be replaced by pilot measurements (germination, yield response to temperature and light, defects, failure rates, demand variation, CS costs, customer price markup).
* Demand is 85% of network capacity split by service area population (rule P-18). It is not a market forecast.
* Environment is written as daily averages per shaft group and growth stage (not hourly).
* Seoul delivery-only customers are not simulated in this version.
* Master data comes from `master/` (run MD-SYN-20261220-01). Replace those files to simulate another network layout.

## 7. Files

```
run_sim.py            command line entry point
run_sim.bat           Windows double-click launcher (baseline)
export_web.py         writes results to data/runs for the results page
requirements.txt
master/               88 master dimension files (CSV; LOT, product LOT, seed lot, substrate, treatment batch, flock and model run are filled by each run)
saessak_sim/
  engine.py           simulation
  parties.py          owner, holder and counterparty of every row
  boxes.py            content and scans of every box (--boxes)
  hygiene.py          seed, substrate and hygiene (separate random stream)
  downstream.py       POS, stores, kitchen and bakery, purchasing, poultry, fertilizer, logistics center (separate random stream)
  ai.py               AI prediction and decision models (--ai on)
  finance.py          profit and loss by entity
  valuation.py        real estate and enterprise value (results page)
  params.py           parameters
  scenarios.py        scenarios
  writer.py           SQLite OLAP database writer and views
  validate.py         checks V-01 to V-18
  report.py           summary workbook and scenario comparison
  schema.json         table and field definitions from the field dictionary
results/              outputs
```
