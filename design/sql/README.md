# SQL schema

| File | Kind | Content |
|---|---|---|
| `000_schemas.sql` | Hand-written | Schemas `olap`, `meta`, `ingest`, `sec`; API batch landing table |
| `010_dimensions.sql` | Generated | 88 dimension tables (`olap.dim_*`) |
| `020_facts.sql` | Generated | 58 fact tables (`olap.fact_*`); FACT-002, 004, 005, 009, 011, 012, 050 and 051 partitioned by month (2027) |
| `030_support.sql` | Generated | 7 support structures (`meta.*`): LOT lineage, audit log, data quality flags, event log, scenarios, simulation runs; party tree (`olap.party_tree`) |
| `040_foreign_keys.sql` | Generated | Natural-key unique indexes, 420 indexes, 825 foreign keys |
| `050_roles_and_rls.sql` | Hand-written | Group roles, grants, row-level security by hub |
| `080_extracts.sql` | Hand-written | Schema `serve`: one view per question for each party, and the box trace |
| `070_edge_hub.sql` | Hand-written | Site store tables (the small Physical AI store at each hub, no server): outbox, inbox, control log |
| `global/010_global_lake_tables.sql` | Generated | Athena / Iceberg tables of the global lake (every table plus `country_code`) |
| `global/020_global_reference_and_views.sql` | Hand-written | Group reference data, standards, decision and licence registers, cross-country views |

Run in order on PostgreSQL 16 (Aurora PostgreSQL-Compatible): 000, 010, 020, 030, 040, 050, 080. 070 is for the site stores. The global files run in Athena in the global data account.

Regenerate after changing the dictionary:

```bash
pip install openpyxl
python design/sql/tools/generate_ddl.py design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx design/sql
```

Load a simulation run and check it (`psql` must be installed; the connection comes from the `PG*` variables):

```bash
python design/sql/tools/check_column_types.py <run>/saessak_olap.sqlite   # columns that cannot hold the data
python design/sql/tools/load_simulation.py <run>/saessak_olap.sqlite      # after 030, before 040
psql -f design/sql/tools/check_storage.sql                                # after 080: keys, owners, totals
```

Design notes are in [`docs/architecture/05-database-design.md`](../../docs/architecture/05-database-design.md).
