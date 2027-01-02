# Build scripts

These scripts produce the data structure files in `design/dictionary/` and `design/diagrams/`.

| Script | Produces |
|---|---|
| `dictionary_defs.py`, `dictionary_build.py` | OLAP field dictionary workbook |
| `master_gen.py`, `master_write.py` | Synthetic master data workbook and the CSV files in `simulator/master/` |
| `rules_build.py` | Synthetic data generation rules workbook |
| `gen.py`, `build.py` | Dimension map (HTML) |
| `cross_check.py` | Cross-check report: dictionary against SQL DDL, master data, simulator schema and SQLite output, generation rules, architecture documents and diagram |

Run every script from the repository root, in the order of the table. After `dictionary_build.py` also run `design/sql/tools/generate_ddl.py` and `make_schema_json.py`. `cross_check.py` reads a simulation run from `/tmp/xcheck_run`.
