# Changelog

Main changes to the public material of Saessak Holdings, newest first. Dates are Korea Standard Time. Every single change is in the Git history. All operating data is SYNTHETIC; no hub is in operation yet.

## 2027-01-02

* **Field dictionary v0.9:** an owner on every row, the holder and the counterparty where there is one; party (DIM-614), product LOT (DIM-124); production request and supply, box content and scans, delivery case, receipt, return, quality claim, LOT step count, energy production, delivery trip (FACT-048 to FACT-058). 88 dimensions, 58 facts, 2,696 fields, 825 foreign keys. 34 columns that could not hold the simulated data are corrected.
* **SQL:** indexes for each way in, eight facts split by month, and extracts for each party (`080_extracts.sql`).
* **Simulator:** product LOT from packing to sale, requests, trips, signatures, returns, and every box with `--boxes`. Checks V-15 to V-18 added. Harvest, sales and finance do not change; fertilizer sales have one line per batch.
* **Storage, index and extraction (19):** from proposal to built structure. Sensor values reach the warehouse as hourly values; the volume stated in 05 is corrected.

## 2027-01-01

* **Homepage:** every page has a content ID shared by English and Korean, and shows its version, date, basis (design, plan, simulated, fact) and source. All records are in `content.json`.
* **Homepage:** Korean pages at their own addresses under `/ko/`, news feeds, partner proposals page.
* **Homepage:** the quality page now says that AI proposes and a person approves, as in the architecture documents.
* **Field dictionary v0.6:** store and buffet reservations (FACT-041), not simulated. 82 dimensions, 41 facts, 2,101 fields, 575 foreign keys.
* **Toss integration (14):** premium store and buffet reservations added (proposal); no reservation screen yet.
* **Field dictionary v0.7:** seed purchase orders (FACT-042), with the order number on each seed receipt (FACT-024). 82 dimensions, 42 facts, 2,137 fields, 585 foreign keys.
* **Simulator:** seed is ordered ahead from the sowing plan and received against its order. Lead time, safety days and margin are placeholders. Harvest, sales and finance do not change.
* **Process flows (06):** seed supply as one flow across purchasing, inventory and sowing.
* **Master data:** Sangju service area 2.23 million people (was 2.10 million), the figure of the Integrated Operating Plan and the homepage. Simulation sets published before this date used 2.10 million.
* **Master data:** barley, oat and wheat named as bread varieties (VAR-018 to VAR-020). They have no recipe yet and are not simulated.
* **Documents:** version, status and date on documents 01 to 10 and 13; foreign key count corrected to 569; field dictionary workbook marked v0.5.
* **Architecture 16:** delivery and store receiving by barcode, each store supplied every two days (proposal).
* **Field dictionary v0.8:** labour cost by group (FACT-043), funding (FACT-044), fund use (FACT-045), asset balances (FACT-046), management accounts (FACT-047), four dimensions (DIM-308, DIM-611 to DIM-613) and value added tax fields. 86 dimensions, 47 facts, 2,334 fields, 634 foreign keys. One set of books per company, with results by division (`business_division`). Saessak Holdings Korea sells on consignment: the production company owns its goods until they are sold, and is paid once a month after commission (FACT-020, `v_producer_settlement`). Funding and fund use hold no amounts.
* **Finance and accounting (18):** labour cost from the hub crew to the sales company, monthly close on the platform, filing packs, access for finance, auditors and executives (proposal).
* **Simulator, correction:** the cost table (FACT-015) booked the whole cash cost of a microgreens crate as direct labour and then added electricity and water again. Cost is now posted line by line on the same basis as the profit by entity. Harvest, sales and the published profit do not change; cost tables, and "sales minus cost" per hub, of earlier simulation runs should not be used.

## 2026-12-31

* **Homepage:** Careers page, in preparation.

## 2026-12-30

* **AI:** Saessak AI v0.2, with trained models, 13 decision planners, a safety gate and public context files for outside readers.
* **Homepage:** AI Experience and Pilot pages.
* **Cultivation plan:** leafy greens at 31 and 61 days; models trained again.
* **Architecture:** no servers at the hubs, Saessak Holdings Korea decides for every hub (01, 03, 11, 12); AI models (13); Toss integration (14, proposal); public MCP kept apart from equipment control (15).

## 2026-12-29

* **Field dictionary v0.5:** homepage orders, payment fields and one order number from order to invoice. 82 dimensions, 40 facts, 2,073 fields.
* **Homepage:** one page became a directory of pages; architecture pages added.
* **Simulator:** buildings depreciated over 40 years and equipment over 20 (placeholder).

## 2026-12-28

* **Homepage:** moved to https://saessakholdings.com/; the simulation page moved to `/simulation/`.

## 2026-12-21 and 2026-12-22

* **Field dictionary v0.4:** purchasing, central kitchen and bakery, store POS, direct supply, poultry, fertilizer, Korea logistics center and AI by area.
* **Field dictionary v0.3:** floor-5 input, seed, substrate and hygiene.

## 2026-12-20

* First public version: 9-hub simulator, results page, field dictionary, platform architecture documents 01 to 10.
