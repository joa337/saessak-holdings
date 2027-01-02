# Proposed SQL, not part of the run order

Design: [`docs/architecture/19-storage-index-extraction.md`](../../../docs/architecture/19-storage-index-extraction.md).

| File | Content |
|---|---|
| `045_party.sql` | One list of parties; owner, holder and counterparty on the facts; stops if a row has no owner |
| `046_box_link_test.sql` | Test only: product LOTs, box contents and box movements made from simulated data |
| `048_production_request_test.sql` | Test only: Korea's production request, rebuilt from the simulator's allocation decisions |
| `047_indexes_and_trace.sql` | Access paths and `olap.trace_box(box_id)`, from shaft to sale |
| `load_simulation.py` | Loads a simulator database into PostgreSQL |
| `check_column_types.py` | Lists dictionary columns that cannot hold the simulated data |

To repeat the test: run the simulator (`python simulator/run_sim.py --days 14 --ai on --out results`), create 000 to 030 in an empty PostgreSQL 16 database with the columns listed by `check_column_types.py` widened to TEXT (until step 1 of the design is done), load, run 040, then 045, 046, 048 and 047.
