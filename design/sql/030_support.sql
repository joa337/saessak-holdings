-- GENERATED FILE. Do not edit by hand.
-- Source: Saessak_OLAP_Field_Dictionary_20261220.xlsx
-- Generator: design/sql/tools/generate_ddl.py
-- Target: PostgreSQL 16 (Amazon Aurora PostgreSQL-Compatible, Serverless v2)

-- SUP-001 LOT_Lineage: One link between a parent and a child LOT
CREATE TABLE IF NOT EXISTS meta.lot_lineage (
    lineage_id BIGINT NOT NULL,
    parent_lot_id VARCHAR(25) NOT NULL,
    parent_lot_type VARCHAR(12),
    child_lot_id VARCHAR(25) NOT NULL,
    child_lot_type VARCHAR(12),
    quantity_kg NUMERIC(12,3),
    link_event_ref VARCHAR(30),
    link_ts TIMESTAMPTZ,
    CONSTRAINT pk_lot_lineage PRIMARY KEY (lineage_id)
);

-- SUP-002 Audit_Log: One change to one field
CREATE TABLE IF NOT EXISTS meta.audit_log (
    audit_id BIGINT NOT NULL,
    table_name VARCHAR(40),
    record_key BIGINT,
    field_name VARCHAR(40),
    old_value VARCHAR(400),
    new_value VARCHAR(400),
    changed_by VARCHAR(12),
    changed_ts TIMESTAMPTZ,
    reason VARCHAR(200),
    CONSTRAINT pk_audit_log PRIMARY KEY (audit_id)
);

-- SUP-003 Data_Quality_Flag: One quality flag code
CREATE TABLE IF NOT EXISTS meta.data_quality_flag (
    dq_flag_code VARCHAR(16) NOT NULL,
    description VARCHAR(200),
    exclude_from_training BOOLEAN,
    CONSTRAINT pk_data_quality_flag PRIMARY KEY (dq_flag_code)
);

-- SUP-004 Event_Log: One operational event of any kind
CREATE TABLE IF NOT EXISTS meta.event_log (
    event_log_id BIGINT NOT NULL,
    entity_type VARCHAR(20),
    entity_id VARCHAR(30),
    event_name VARCHAR(40),
    event_ts TIMESTAMPTZ,
    actor VARCHAR(20),
    payload JSONB,
    CONSTRAINT pk_event_log PRIMARY KEY (event_log_id)
);

-- SUP-005 Scenario: One simulation scenario definition
CREATE TABLE IF NOT EXISTS meta.scenario (
    scenario_id VARCHAR(12) NOT NULL,
    scenario_name VARCHAR(60),
    scenario_type VARCHAR(12),
    affected_hubs VARCHAR(80),
    start_offset_days INTEGER,
    duration_days INTEGER,
    parameters JSONB,
    CONSTRAINT pk_scenario PRIMARY KEY (scenario_id)
);

-- SUP-006 Simulation_Run: One synthetic data generation run
CREATE TABLE IF NOT EXISTS meta.simulation_run (
    simulation_run_id VARCHAR(30) NOT NULL,
    scenario_id VARCHAR(12),
    random_seed BIGINT,
    sim_start_date DATE,
    sim_end_date DATE,
    generator_version VARCHAR(60),
    calibration_set VARCHAR(80),
    created_ts TIMESTAMPTZ,
    CONSTRAINT pk_simulation_run PRIMARY KEY (simulation_run_id)
);

-- SUP-007 Party_Tree: One pair of parties where the second is the first itself or stands below it
CREATE TABLE IF NOT EXISTS olap.party_tree (
    ancestor_key BIGINT NOT NULL,
    descendant_key BIGINT NOT NULL,
    same_company BOOLEAN,
    CONSTRAINT pk_party_tree PRIMARY KEY (ancestor_key, descendant_key)
);

COMMENT ON TABLE meta.lot_lineage IS 'SUP-001. Grain: One link between a parent and a child LOT';
COMMENT ON COLUMN meta.lot_lineage.lineage_id IS 'Link identifier';
COMMENT ON COLUMN meta.lot_lineage.parent_lot_id IS 'Parent LOT (production, product or shipment LOT)';
COMMENT ON COLUMN meta.lot_lineage.parent_lot_type IS 'PRODUCTION, PRODUCT, SHIPMENT';
COMMENT ON COLUMN meta.lot_lineage.child_lot_id IS 'Child LOT';
COMMENT ON COLUMN meta.lot_lineage.child_lot_type IS 'PRODUCTION, PRODUCT, SHIPMENT';
COMMENT ON COLUMN meta.lot_lineage.quantity_kg IS 'Weight passed from parent to child [unit: kg]';
COMMENT ON COLUMN meta.lot_lineage.link_event_ref IS 'Processing run, shipment or transfer that created the link';
COMMENT ON COLUMN meta.lot_lineage.link_ts IS 'Time of the link';

COMMENT ON TABLE meta.audit_log IS 'SUP-002. Grain: One change to one field';
COMMENT ON COLUMN meta.audit_log.audit_id IS 'Audit identifier';
COMMENT ON COLUMN meta.audit_log.table_name IS 'Table changed';
COMMENT ON COLUMN meta.audit_log.record_key IS 'Row changed';
COMMENT ON COLUMN meta.audit_log.field_name IS 'Field changed';
COMMENT ON COLUMN meta.audit_log.old_value IS 'Value before';
COMMENT ON COLUMN meta.audit_log.new_value IS 'Value after';
COMMENT ON COLUMN meta.audit_log.changed_by IS 'Pseudonymised user or system';
COMMENT ON COLUMN meta.audit_log.changed_ts IS 'Time of change';
COMMENT ON COLUMN meta.audit_log.reason IS 'Reason';

COMMENT ON TABLE meta.data_quality_flag IS 'SUP-003. Grain: One quality flag code';
COMMENT ON COLUMN meta.data_quality_flag.dq_flag_code IS 'OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED, LATE';
COMMENT ON COLUMN meta.data_quality_flag.description IS 'Meaning';
COMMENT ON COLUMN meta.data_quality_flag.exclude_from_training IS 'Rows with this flag are left out of training sets';

COMMENT ON TABLE meta.event_log IS 'SUP-004. Grain: One operational event of any kind';
COMMENT ON COLUMN meta.event_log.event_log_id IS 'Event identifier';
COMMENT ON COLUMN meta.event_log.entity_type IS 'LOT, module, equipment, order, transfer';
COMMENT ON COLUMN meta.event_log.entity_id IS 'ID of the object';
COMMENT ON COLUMN meta.event_log.event_name IS 'State change or action';
COMMENT ON COLUMN meta.event_log.event_ts IS 'Time';
COMMENT ON COLUMN meta.event_log.actor IS 'Person, system or AI model';
COMMENT ON COLUMN meta.event_log.payload IS 'Detail';

COMMENT ON TABLE meta.scenario IS 'SUP-005. Grain: One simulation scenario definition';
COMMENT ON COLUMN meta.scenario.scenario_id IS 'Scenario identifier (see Scenarios sheet)';
COMMENT ON COLUMN meta.scenario.scenario_name IS 'Name';
COMMENT ON COLUMN meta.scenario.scenario_type IS 'BASELINE, RECIPE, NETWORK, SHOCK';
COMMENT ON COLUMN meta.scenario.affected_hubs IS 'Hubs affected';
COMMENT ON COLUMN meta.scenario.start_offset_days IS 'Start day within the simulation [unit: day]';
COMMENT ON COLUMN meta.scenario.duration_days IS 'Length [unit: day]';
COMMENT ON COLUMN meta.scenario.parameters IS 'Shock size and shape (to be set per run)';

COMMENT ON TABLE meta.simulation_run IS 'SUP-006. Grain: One synthetic data generation run';
COMMENT ON COLUMN meta.simulation_run.simulation_run_id IS 'Run identifier written on every synthetic row';
COMMENT ON COLUMN meta.simulation_run.scenario_id IS 'Scenario applied';
COMMENT ON COLUMN meta.simulation_run.random_seed IS 'Seed, so the run can be repeated exactly';
COMMENT ON COLUMN meta.simulation_run.sim_start_date IS 'First simulated day';
COMMENT ON COLUMN meta.simulation_run.sim_end_date IS 'Last simulated day';
COMMENT ON COLUMN meta.simulation_run.generator_version IS 'Generator code version';
COMMENT ON COLUMN meta.simulation_run.calibration_set IS 'Coefficient set used (placeholder until pilot data exists)';
COMMENT ON COLUMN meta.simulation_run.created_ts IS 'Run time';

COMMENT ON TABLE olap.party_tree IS 'SUP-007. Grain: One pair of parties where the second is the first itself or stands below it';
COMMENT ON COLUMN olap.party_tree.ancestor_key IS 'Party above (DIM-614)';
COMMENT ON COLUMN olap.party_tree.descendant_key IS 'The same party, or one below it (DIM-614)';
COMMENT ON COLUMN olap.party_tree.same_company IS 'True while the path stays inside one company. Saessak Holdings Korea is a holding and an operating company: its daily work reads only pairs marked true, its holding role reads all';
