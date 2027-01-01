# Saessak Holdings

Official technical repository of Saessak Holdings: data, AI and simulation work for its planned gravity-descent vertical farm network.

Official website: https://saessakholdings.com/ (English) and https://saessakholdings.com/ko/ (Korean). The company is being incorporated; no hub is in operation yet.

| Folder | Contents |
|---|---|
| `index.html`, `technology/`, `business/`, `architecture/`, `experience/`, `pilot/`, `news/`, `company/`, `ko/` | Company homepage: 24 pages, each in English and in Korean (under `ko/`). Shared files are in `assets/` and `images/`; `content.json` lists every page with its ID, version, dates and sources. `home/` only forwards older links. |
| `simulation/` | Simulation results page. It reads the published sets in `data/`. |
| `simulator/` | 9-hub synthetic operation simulator: production LOTs, environment, quality, inventory, logistics, sales and cost, plus purchasing, central kitchen and bakery, store POS (point of sale), direct supply, poultry, fertilizer and the Korea logistics center, loaded into 40 OLAP (Online Analytical Processing) fact tables and 82 dimensions, with 14 validation checks and 8 scenarios. See `simulator/README.md`. |
| `ai/` | Saessak AI: trained prediction models, decision planners and safety gate on the OLAP data. See `ai/README.md`. |
| `context/`, `llms.txt` | Public context for outside readers and AI: field dictionary, growing standards and AI models as JSON, and a read-only MCP (Model Context Protocol) server. See `context/README.md`. |
| `docs/architecture/` | Platform architecture documents 01 to 17, with 17 as the map of the whole system; 04 is the OLAP data model. See `docs/architecture/README.md`. |
| `design/` | Field dictionary, generation rules and master data (`dictionary/`), dimension map (`diagrams/`), PostgreSQL DDL (`sql/`), API (`api/`), access control (`iam/`) and build and cross-check scripts (`tools/build/`). |

## Homepage

https://saessakholdings.com/ (opens in English; Korean at https://saessakholdings.com/ko/)

The site is a directory tree: `technology/`, `business/`, `architecture/`, `experience/`, `pilot/`, `news/` and `company/` grow from the root page. Every page has one content ID for both languages, and a line at the bottom shows its version, date and source.

## Changes

[`CHANGELOG.md`](CHANGELOG.md) lists the main changes to the data model, documents, simulator, AI and homepage. Every single change is in the Git history.

## Results page

https://saessakholdings.com/simulation/ shows every published simulation set: pick a set and a scenario to see key figures, daily charts, the scenario comparison, hub tables and validation results.

## Run a simulation in the browser

Actions tab → **Run simulation** → **Run workflow**, then set scenario (`all` or an ID such as `SCN-B1`), days, start date and seed. `years` (default `2028-2040`) runs the staged opening year by year (Gongju 2028; Namwon, Miryang 2029; Sangju, Gyeongju, North Yeoju 2030; Paju, Hwaseong, Pocheon 2031); clear it to run one period with all 9 hubs. When the run finishes, the results page updates by itself (about a minute later), and the summary and comparison workbooks can be downloaded from the run page under Artifacts.

All simulated data is SYNTHETIC. Parameters marked PLACEHOLDER in `simulator/saessak_sim/params.py` need real measurements: equipment timing from the pilot, yield and quality from the Gongju hub.
