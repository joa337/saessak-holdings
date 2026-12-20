# Saessak Holdings

Data and simulation work for the Saessak Holdings gravity-descent vertical farm network.

| Folder | Contents |
|---|---|
| `simulator/` | 9-hub synthetic operation simulator: production LOTs, environment, quality, inventory, logistics, sales and cost, loaded into 22 OLAP (Online Analytical Processing) fact tables, with 14 validation checks and 8 scenarios. See `simulator/README.md`. |

## Results page

https://joa337.github.io/saessak-holdings/ shows every published simulation set: pick a set and a scenario to see key figures, daily charts, the scenario comparison, hub tables and validation results.

## Run a simulation in the browser

Actions tab → **Run simulation** → **Run workflow**, then set scenario (`all` or an ID such as `SCN-B1`), days, start date and seed. `years` (default `2028-2032`) runs the staged opening year by year (Gongju 2028; Namwon, Miryang 2029; Sangju, Gyeongju, North Yeoju 2030; Gyeonggi and Gangwon hubs 2031, PLACEHOLDER); clear it to run one period with all 9 hubs. When the run finishes, the results page updates by itself (about a minute later), and the summary and comparison workbooks can be downloaded from the run page under Artifacts.

All simulated data is SYNTHETIC. Parameters marked PLACEHOLDER in `simulator/saessak_sim/params.py` need pilot measurements.
