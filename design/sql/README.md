# SQL schema

| File | Kind | Content |
|---|---|---|
| `000_schemas.sql` | Hand-written | Schemas `olap`, `meta`, `ingest`, `sec`; API batch landing table |
| `010_dimensions.sql` | Generated | 82 dimension tables (`olap.dim_*`) |
| `020_facts.sql` | Generated | 40 fact tables (`olap.fact_*`); FACT-004 and FACT-005 partitioned by month |
| `030_support.sql` | Generated | 6 support structures (`meta.*`): LOT lineage, audit log, data quality flags, event log, scenarios, simulation runs |
| `040_foreign_keys.sql` | Generated | Natural-key unique indexes, access-path indexes, 569 foreign keys |
| `050_roles_and_rls.sql` | Hand-written | Group roles, grants, row-level security by hub |
| `070_edge_hub.sql` | Hand-written | Site store tables (the small Physical AI store at each hub, no server): outbox, inbox, control log |
| `global/010_global_lake_tables.sql` | Generated | Athena / Iceberg tables of the global lake (every table plus `country_code`) |
| `global/020_global_reference_and_views.sql` | Hand-written | Group reference data, standards, decision and licence registers, cross-country views |

Run in order on PostgreSQL 16 (Aurora PostgreSQL-Compatible): 000, 010, 020, 030, 040, 050. 070 is for the site stores. The global files run in Athena in the global data account.

Regenerate after changing the dictionary:

```bash
pip install openpyxl
python design/sql/tools/generate_ddl.py design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx design/sql
```

Design notes are in [`docs/architecture/05-database-design.md`](../../docs/architecture/05-database-design.md).
