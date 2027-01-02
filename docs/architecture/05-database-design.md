# 05. Database design: where the data lives

**Status:** design for review, version 0.9, last updated 2027-01-02 (first version 2026-12-20). No hub is in operation yet.

The logical model is one star schema ([04](04-olap-data-model.md)). Physically it is spread over stores chosen for how each kind of data is written and read.

## Stores by layer

```mermaid
flowchart LR
  subgraph EDGE["Site store (each hub, no server)"]
    TS[("Record part<br/>recent sensor readings, results")]
    EDB[("Plans, inbox, outbox")]
  end
  subgraph CTRY["Country account (Seoul)"]
    RAW[("S3 raw<br/>every batch as received,<br/>kept for good")]
    ING[("ingest.batch<br/>landing table")]
    WH[("Aurora PostgreSQL<br/>olap + meta schemas<br/>national warehouse")]
    CUR[("S3 curated<br/>Iceberg copy of olap,<br/>daily")]
    ML[("S3 ML<br/>training snapshots, models")]
  end
  subgraph GLB["Global account (London)"]
    GL[("S3 global lake<br/>Iceberg, all countries")]
  end
  TS -- "hourly values, minutes around an alarm" --> EDB
  EDB -- "API batches" --> ING
  EDB -- "batch files" --> RAW
  ING -- "validate, resolve keys" --> WH
  WH -- "nightly export" --> CUR
  CUR -- "S3 replication" --> GL
  CUR --> ML
```

| Store | Technology | Holds | Retention |
|---|---|---|---|
| Site readings | Record part of the site store ([03](03-network.md)) | Recent raw readings at sensor frequency (seconds) | PLACEHOLDER days on site; hourly values go to the warehouse, 1-minute values to the lake |
| Site tables | Tables of [`070_edge_hub.sql`](../../design/sql/070_edge_hub.sql) in the site store; database engine open | Plans, recipes and limits in force, inbox, outbox, control log | Outbox rows deleted 30 days after acknowledgement |
| Raw zone | S3 (`saessak-kr-core-raw`), KMS encrypted, versioned | Every API batch and batch file exactly as received | Permanent (S3 Glacier after 1 year). This is the replay source if a loader bug is found |
| Landing | `ingest.batch` table in Aurora ([`000_schemas.sql`](../../design/sql/000_schemas.sql)) | Batches waiting for validation | 30 days |
| National warehouse | Amazon Aurora PostgreSQL-Compatible (PostgreSQL 16), Serverless v2, Multi-AZ | The full star schema: 88 dimensions, 58 facts, 7 support structures | Facts online for 3 years, older months detached to the curated lake |
| Curated zone | S3 (`saessak-kr-core-curated`), Apache Iceberg, queried with Athena | Nightly copy of every olap and meta table | Permanent |
| ML zone | S3 (`saessak-kr-ml`) | Frozen training snapshots, model artifacts, batch predictions | Permanent for snapshots behind any model in use |
| Global lake | S3 in London, Iceberg ([`global/010_global_lake_tables.sql`](../../design/sql/global/010_global_lake_tables.sql)) | Every country's curated tables with `country_code`, plus group reference data ([`global/020`](../../design/sql/global/020_global_reference_and_views.sql)) | Permanent |

## Why Aurora PostgreSQL for the national warehouse

* The volumes are moderate if sensor values come hourly. The 6,460 sensors of nine hubs give 57 million rows and about 14 GB a year as hourly average, lowest and highest. As 1-minute values they would give 3.4 billion rows and about 800 GB, so those stay in the lake, with the minutes around an alarm copied to the warehouse. Everything else, box scans included, stays in the tens of gigabytes a year.
* The same database serves the API (plans, orders, traceability lookups) and analytics, with row-level security for hub managers, which a columnar warehouse does not give as simply.
* Serverless v2 scales down at night and up for the nightly AI and export jobs.
* The heavy, wide analysis (multi-year, all countries) runs on Athena over the Iceberg copies, not on Aurora.

If a country grows past roughly 30 hubs, or analytical queries start to slow the API, add Amazon Redshift Serverless reading the same curated Iceberg tables. The schema does not change.

## Schemas in the national warehouse

| Schema | Content | Source |
|---|---|---|
| `olap` | 88 dimension tables, 58 fact tables and the party tree | Generated from the field dictionary: [`010_dimensions.sql`](../../design/sql/010_dimensions.sql), [`020_facts.sql`](../../design/sql/020_facts.sql) |
| `meta` | LOT lineage, audit log, data quality flags, event log, scenarios, simulation runs | Generated: [`030_support.sql`](../../design/sql/030_support.sql) |
| `ingest` | Raw batch landing | Hand-written: [`000_schemas.sql`](../../design/sql/000_schemas.sql) |
| `sec` | Hub scope table and functions for row-level security | Hand-written: [`050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql) |

Keys, indexes and foreign keys are in [`040_foreign_keys.sql`](../../design/sql/040_foreign_keys.sql): 825 foreign keys, natural-key unique indexes (with `valid_from` for dimensions that keep history), and one index for each way in: owner, holder, counterparty, location, module, warehouse, LOT, product LOT, box, shipment, trip and order, each with the date where a date range is usual (420 in all, [19](19-storage-index-extraction.md)).

Servers and people read through the extracts in schema `serve` ([`080_extracts.sql`](../../design/sql/080_extracts.sql)): one view per question, run with the rights of the caller.

### Rules the generated schema follows

* **Surrogate keys in facts, natural keys at the site.** Facts reference dimensions by `*_key` (BIGINT). Hubs and stores send natural IDs (`GJ-01-F01-SS-08-01`, `LOT-20261219-0001`); the loader resolves them to the dimension version valid at the event time.
* **History in dimensions (SCD type 2).** Dimensions with `valid_from`, `valid_to`, `is_current` keep every version. Only one current version per natural key is allowed (partial unique index).
* **Big facts are partitioned.** FACT-002, FACT-004, FACT-005, FACT-009, FACT-011, FACT-012, FACT-050 and FACT-051 are range-partitioned by `date_key`, one partition per month; old months are detached and kept in the lake.
* **Foreign keys are created `NOT VALID`** so bulk loads are fast; they are validated after each load window.
* **Lineage columns on every row:** `data_class`, `simulation_run_id`, `source_system`, `loaded_at`, `dq_flag_code`.

### Regenerating from the dictionary

The dictionary is the single source of truth. After changing it:

```bash
python design/sql/tools/generate_ddl.py design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx design/sql
```

This rewrites the generated files (010 to 040 and `global/010`). Apply changes to a running database through migrations, never by editing tables by hand.

The schema was tested by creating it on PostgreSQL 16 (all files in order, 100 tables and the foreign keys of that date, including partitions, 28 row-level security policies) and checking that a hub manager scoped to GJ-01 sees only GJ-01 rows while the global reader sees all.

## Loading

```mermaid
sequenceDiagram
  participant E as Site store
  participant A as National API
  participant R as S3 raw
  participant L as ingest.batch
  participant V as Loader (Lambda/ECS)
  participant W as olap.*
  E->>A: POST /hubs/GJ-01/batches (batchId, FACT-009, records)
  A->>R: store batch as received
  A->>L: insert (source_id, batch_id) - duplicate is ignored
  A-->>E: 202 ACCEPTED
  V->>L: pick RECEIVED batches
  V->>V: validate types, units, ranges, natural keys
  V->>W: resolve keys, insert facts
  V->>L: status LOADED or REJECTED with reasons
  E->>A: GET /hubs/GJ-01/batches/{id} (optional check)
```

Validation rejects a record, not the batch: good records load, bad ones are listed with the field and reason, and the hub manager sees them in the staff portal.

## Backup and recovery

| Store | Protection | Recovery point | Recovery time |
|---|---|---|---|
| Aurora | Continuous backup, 35-day point-in-time restore, daily snapshot copied to the log-archive account | 5 minutes | Under 1 hour |
| S3 raw and curated | Versioning, Object Lock on raw, replication of curated to London | 0 (raw) / 1 day (curated) | Hours |
| Team service databases ([11](11-operational-systems.md)) | Same as Aurora: one database per team service, continuous backup, 35-day point-in-time restore | 5 minutes | Under 1 hour |
| Site store | Plans can be written again from the national platform at any time; unsent records are kept on two drives (proposal) | Plans: 0; records: up to the last one stored | Spare unit at the hub, plans reloaded from the platform (time PLACEHOLDER) |

Because every raw batch is kept in S3, the whole warehouse can be rebuilt by replaying the raw zone through the loader.
