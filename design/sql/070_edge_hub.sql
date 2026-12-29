-- Saessak site store: tables of the small Physical AI store at each hub (HBF structure, SSD for now). There is no server at a hub.
-- Written for PostgreSQL 16; whether the unit uses it or a smaller embedded database is open. "edge" in names means this unit.
-- The controllers keep running when the internet link is down. It holds:
--   * a read-only copy of the master data the hub needs (same olap.dim_* DDL as 010, filtered to this hub)
--   * an outbox of fact records waiting to go up to the country platform
--   * an inbox of plans, setpoints, recipes and AI decisions that came down from the country platform
-- Recent raw sensor readings stay in the record part of the store (see docs/architecture/03-network.md, 05-database-design.md);
-- only 1-minute aggregates and events go into the outbox.

CREATE SCHEMA IF NOT EXISTS edge;

CREATE TABLE IF NOT EXISTS edge.outbox (
    record_id      UUID         NOT NULL DEFAULT gen_random_uuid(),
    hub_id         VARCHAR(8)   NOT NULL,
    fact_table     VARCHAR(10)  NOT NULL,              -- FACT-002, FACT-004, ...
    event_ts       TIMESTAMPTZ  NOT NULL,
    payload        JSONB        NOT NULL,              -- one record in the Ingest API record shape
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    batch_id       UUID,                               -- set when the record is put in a batch
    sent_at        TIMESTAMPTZ,                        -- set when the country platform acknowledges the batch
    attempts       INTEGER      NOT NULL DEFAULT 0,
    last_error     VARCHAR(400),
    CONSTRAINT pk_edge_outbox PRIMARY KEY (record_id)
);
CREATE INDEX IF NOT EXISTS ix_edge_outbox_pending ON edge.outbox (fact_table, created_at) WHERE sent_at IS NULL;

CREATE TABLE IF NOT EXISTS edge.inbox (
    message_id     UUID         NOT NULL,              -- id given by the country platform (idempotency)
    message_type   VARCHAR(30)  NOT NULL,              -- PRODUCTION_PLAN, SETPOINT_CHANGE, RECIPE_RELEASE, AI_DECISION, MASTER_DATA
    valid_from     TIMESTAMPTZ  NOT NULL,
    payload        JSONB        NOT NULL,
    received_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    status         VARCHAR(12)  NOT NULL DEFAULT 'RECEIVED', -- RECEIVED, ACCEPTED, APPLIED, REJECTED, EXPIRED
    applied_at     TIMESTAMPTZ,
    decided_by     VARCHAR(40),                        -- operator who accepted or rejected (human in the loop)
    reject_reason  VARCHAR(400),
    CONSTRAINT pk_edge_inbox PRIMARY KEY (message_id)
);

-- Local control log: every command the edge sends to the PLC (Programmable Logic Controller),
-- including commands issued while offline and commands the controller refused. Rows are added and completed with their
-- result, never deleted before the platform has them. Mirrors FACT-005 and is shipped through the outbox.
CREATE TABLE IF NOT EXISTS edge.control_log (
    control_id     UUID         NOT NULL DEFAULT gen_random_uuid(),
    command_ts     TIMESTAMPTZ  NOT NULL,
    module_id      VARCHAR(20)  NOT NULL,
    shaft_group_id VARCHAR(8),
    parameter_code VARCHAR(20)  NOT NULL,
    command_value  NUMERIC(12,3),
    control_mode   VARCHAR(10)  NOT NULL,              -- AUTO, MANUAL, AI
    source_message UUID,                               -- edge.inbox message that caused it, if any
    executed_value NUMERIC(12,3),
    execution_status VARCHAR(12),                      -- Executed, Rejected, Failed, Timed out
    reject_reason  VARCHAR(400),                       -- why the controller refused, if it did
    issued_by      VARCHAR(40),                        -- operator for a manual command; empty when source_message is set
    CONSTRAINT pk_edge_control_log PRIMARY KEY (control_id)
);
