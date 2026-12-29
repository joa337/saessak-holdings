-- Saessak national data platform: schemas and extensions.
-- Run order: 000 -> 010 -> 020 -> 030 -> 040 -> 050. 070 is for the site stores of the hubs only.
-- Target: Amazon Aurora PostgreSQL-Compatible (PostgreSQL 16), one cluster per country, in that country's AWS account.

CREATE SCHEMA IF NOT EXISTS olap;   -- conformed dimensions and the 40 fact tables (star schema)
CREATE SCHEMA IF NOT EXISTS meta;   -- support structures: LOT lineage, audit log, data quality flags, event log, scenarios, runs
CREATE SCHEMA IF NOT EXISTS ingest; -- landing tables for API batches before they are validated into olap
CREATE SCHEMA IF NOT EXISTS sec;    -- access scope tables and functions used by row-level security

COMMENT ON SCHEMA olap IS 'Star schema generated from the OLAP field dictionary (design/dictionary). Do not edit tables by hand.';
COMMENT ON SCHEMA meta IS 'Support structures beside the facts: lineage, audit, data quality, event log, scenarios, simulation runs.';
COMMENT ON SCHEMA ingest IS 'Raw API batches. Every batch is idempotent on (source_id, batch_id).';
COMMENT ON SCHEMA sec IS 'Hub and entity scopes for row-level security.';

-- Raw batch landing: the Ingest API writes here first; a validation job moves rows into olap.
CREATE TABLE IF NOT EXISTS ingest.batch (
    source_id      VARCHAR(40)  NOT NULL,           -- e.g. edge-GJ-01, pos-ST-GJ-001
    batch_id       UUID         NOT NULL,
    fact_table     VARCHAR(40)  NOT NULL,           -- e.g. FACT-004
    record_count   INTEGER      NOT NULL,
    payload        JSONB        NOT NULL,
    received_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    status         VARCHAR(12)  NOT NULL DEFAULT 'RECEIVED', -- RECEIVED, VALIDATED, LOADED, REJECTED
    reject_reason  VARCHAR(400),
    loaded_at      TIMESTAMPTZ,
    CONSTRAINT pk_ingest_batch PRIMARY KEY (source_id, batch_id)
);
CREATE INDEX IF NOT EXISTS ix_ingest_batch_status ON ingest.batch (status, received_at);
