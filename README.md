# Saessak Holdings

Data and simulation work for the Saessak Holdings gravity-descent vertical farm network.

| Folder | Contents |
|---|---|
| `simulator/` | 9-hub synthetic operation simulator: production LOTs, environment, quality, inventory, logistics, sales and cost, loaded into 22 OLAP (Online Analytical Processing) fact tables, with 14 validation checks and 8 scenarios. See `simulator/README.md`. |

## Run a simulation in the browser

Actions tab → **Run simulation** → **Run workflow**, then set scenario (`all` or an ID such as `SCN-B1`), days, start date and seed. When the run finishes, download the results (summary and scenario comparison workbooks) from the run page under Artifacts.

All simulated data is SYNTHETIC. Parameters marked PLACEHOLDER in `simulator/saessak_sim/params.py` need pilot measurements.
