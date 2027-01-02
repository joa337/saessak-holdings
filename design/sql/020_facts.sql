-- GENERATED FILE. Do not edit by hand.
-- Source: Saessak_OLAP_Field_Dictionary_20261220.xlsx
-- Generator: design/sql/tools/generate_ddl.py
-- Target: PostgreSQL 16 (Amazon Aurora PostgreSQL-Compatible, Serverless v2)

-- FACT-001 Fact_Production_Plan: One plan line per module, variety, plan date and plan version
CREATE TABLE IF NOT EXISTS olap.fact_production_plan (
    production_plan_sk BIGINT NOT NULL,
    date_key INTEGER,
    plan_version VARCHAR(30) NOT NULL,
    location_key BIGINT,
    module_key BIGINT,
    crop_key BIGINT,
    variety_key BIGINT,
    product_key BIGINT,
    operating_profile_key BIGINT,
    shaft_configuration_key BIGINT,
    planned_rows INTEGER,
    planned_crates INTEGER,
    planned_output_kg NUMERIC(12,3),
    source_decision_id VARCHAR(40),
    request_id VARCHAR(40),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_production_plan PRIMARY KEY (production_plan_sk)
);

-- FACT-002 Fact_Production_Event: One event on one LOT
CREATE TABLE IF NOT EXISTS olap.fact_production_event (
    production_event_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    lot_key BIGINT,
    module_key BIGINT,
    position_key BIGINT,
    crop_key BIGINT,
    variety_key BIGINT,
    process_key BIGINT,
    operation_key BIGINT,
    employee_key BIGINT,
    equipment_key BIGINT,
    harvest_unit_id VARCHAR(40),
    crate_barcode VARCHAR(30),
    tier_no INTEGER,
    crate_count INTEGER,
    seed_input_g NUMERIC(10,2),
    production_status_key BIGINT,
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_production_event PRIMARY KEY (production_event_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-003 Fact_Growth_Observation: One observation of one LOT at one time and position
CREATE TABLE IF NOT EXISTS olap.fact_growth_observation (
    growth_observation_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    lot_key BIGINT,
    module_key BIGINT,
    position_key BIGINT,
    growth_stage_key BIGINT,
    recipe_key BIGINT,
    variety_key BIGINT,
    days_after_sowing INTEGER,
    canopy_height_mm NUMERIC(6,1),
    germination_rate_pct NUMERIC(5,2),
    sample_fresh_weight_g NUMERIC(8,2),
    color_index NUMERIC(6,3),
    observation_method VARCHAR(10),
    image_ref VARCHAR(200),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_growth_observation PRIMARY KEY (growth_observation_sk)
);

-- FACT-004 Fact_Environment: One sensor reading of one parameter
CREATE TABLE IF NOT EXISTS olap.fact_environment (
    environment_sk BIGINT NOT NULL,
    date_key INTEGER,
    reading_ts TIMESTAMPTZ,
    location_key BIGINT,
    module_key BIGINT,
    position_key BIGINT,
    segment_key BIGINT,
    sensor_key BIGINT,
    parameter_key BIGINT,
    actual_value NUMERIC(10,3),
    unit VARCHAR(12),
    aggregation_level VARCHAR(8),
    sample_count INTEGER,
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_environment PRIMARY KEY (environment_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-005 Fact_Control_Event: One control command and its result
CREATE TABLE IF NOT EXISTS olap.fact_control_event (
    control_event_sk BIGINT NOT NULL,
    date_key INTEGER,
    command_ts TIMESTAMPTZ,
    module_key BIGINT,
    position_key BIGINT,
    segment_key BIGINT,
    parameter_key BIGINT,
    setpoint_key BIGINT,
    control_device_key BIGINT,
    control_mode_key BIGINT,
    alarm_key BIGINT,
    decision_id VARCHAR(40),
    command_value NUMERIC(10,3),
    execution_status VARCHAR(12),
    executed_value NUMERIC(10,3),
    response_time_s NUMERIC(8,2),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_control_event PRIMARY KEY (control_event_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-006 Fact_Resource_Consumption: One resource use per module (or LOT) per metering period
CREATE TABLE IF NOT EXISTS olap.fact_resource_consumption (
    resource_consumption_sk BIGINT NOT NULL,
    date_key INTEGER,
    period_start_ts TIMESTAMPTZ,
    period_end_ts TIMESTAMPTZ,
    location_key BIGINT,
    module_key BIGINT,
    lot_key BIGINT,
    resource_type_key BIGINT,
    energy_type_key BIGINT,
    material_key BIGINT,
    supplier_key BIGINT,
    cost_category_key BIGINT,
    quantity NUMERIC(14,3),
    unit VARCHAR(8),
    metering_method VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_resource_consumption PRIMARY KEY (resource_consumption_sk)
);

-- FACT-007 Fact_Equipment_Status: One status period or maintenance job of one asset
CREATE TABLE IF NOT EXISTS olap.fact_equipment_status (
    equipment_status_sk BIGINT NOT NULL,
    date_key INTEGER,
    status_start_ts TIMESTAMPTZ,
    status_end_ts TIMESTAMPTZ,
    equipment_key BIGINT,
    facility_key BIGINT,
    module_key BIGINT,
    maintenance_key BIGINT,
    alarm_key BIGINT,
    status_code VARCHAR(10),
    run_hours NUMERIC(10,2),
    downtime_min NUMERIC(10,1),
    failure_code VARCHAR(12),
    maintenance_cost_usd NUMERIC(14,2),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_equipment_status PRIMARY KEY (equipment_status_sk)
);

-- FACT-008 Fact_Quality_Inspection: One inspection of one LOT (one defect per row when defects are found)
CREATE TABLE IF NOT EXISTS olap.fact_quality_inspection (
    quality_inspection_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    lot_key BIGINT,
    module_key BIGINT,
    crop_key BIGINT,
    variety_key BIGINT,
    quality_standard_key BIGINT,
    grade_key BIGINT,
    defect_type_key BIGINT,
    inspector_key BIGINT,
    sample_count INTEGER,
    sample_weight_g NUMERIC(10,2),
    defect_count INTEGER,
    defect_rate_pct NUMERIC(5,2),
    is_marketable BOOLEAN,
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_quality_inspection PRIMARY KEY (quality_inspection_sk)
);

-- FACT-009 Fact_Harvest: One harvest unit (8, 3, 2 or 1 crates of one shaft at one harvest step)
CREATE TABLE IF NOT EXISTS olap.fact_harvest (
    harvest_sk BIGINT NOT NULL,
    date_key INTEGER,
    harvest_start_ts TIMESTAMPTZ,
    harvest_end_ts TIMESTAMPTZ,
    location_key BIGINT,
    lot_key BIGINT,
    module_key BIGINT,
    position_key BIGINT,
    harvest_unit_id VARCHAR(40),
    operating_rule_key BIGINT,
    crop_key BIGINT,
    variety_key BIGINT,
    harvest_method_key BIGINT,
    product_key BIGINT,
    harvest_configuration_key BIGINT,
    harvest_spec_key BIGINT,
    tiers_harvested INTEGER,
    crates_harvested INTEGER,
    net_weight_kg NUMERIC(12,3),
    yield_per_crate_kg NUMERIC(8,3),
    labour_min NUMERIC(8,1),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_harvest PRIMARY KEY (harvest_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-010 Fact_Processing: One processing run
CREATE TABLE IF NOT EXISTS olap.fact_processing (
    processing_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    processing_run_id VARCHAR(30) NOT NULL,
    location_key BIGINT,
    processing_op_key BIGINT,
    packaging_key BIGINT,
    product_key BIGINT,
    input_lot_key BIGINT,
    output_product_lot_id VARCHAR(25),
    input_weight_kg NUMERIC(12,3),
    output_weight_kg NUMERIC(12,3),
    waste_kg NUMERIC(12,3),
    boxes_packed INTEGER,
    processing_yield_pct NUMERIC(5,2),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_processing PRIMARY KEY (processing_sk)
);

-- FACT-011 Fact_Inventory: One stock movement, or one daily snapshot, per warehouse and product LOT
CREATE TABLE IF NOT EXISTS olap.fact_inventory (
    inventory_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    warehouse_key BIGINT,
    legal_entity_key BIGINT,
    product_key BIGINT,
    lot_key BIGINT,
    product_lot_id VARCHAR(25),
    product_lot_key BIGINT,
    movement_type VARCHAR(10),
    quantity_boxes INTEGER,
    quantity_kg NUMERIC(12,3),
    storage_days INTEGER,
    storage_temp_c NUMERIC(5,2),
    storage_location_key BIGINT,
    owner_party_key BIGINT NOT NULL,
    holder_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_inventory PRIMARY KEY (inventory_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-012 Fact_Logistics: One shipment line
CREATE TABLE IF NOT EXISTS olap.fact_logistics (
    logistics_sk BIGINT NOT NULL,
    date_key INTEGER,
    shipment_id VARCHAR(30) NOT NULL,
    line_no INTEGER,
    from_warehouse_key BIGINT,
    to_site_key BIGINT,
    customer_key BIGINT,
    vehicle_key BIGINT,
    delivery_line_key BIGINT,
    distribution_channel_key BIGINT,
    product_key BIGINT,
    lot_key BIGINT,
    product_lot_key BIGINT,
    dispatch_ts TIMESTAMPTZ,
    arrival_ts TIMESTAMPTZ,
    boxes INTEGER,
    weight_kg NUMERIC(12,3),
    transit_min NUMERIC(8,1),
    cargo_temp_avg_c NUMERIC(5,2),
    cargo_temp_max_c NUMERIC(5,2),
    freight_cost_usd NUMERIC(14,2),
    wave_key BIGINT,
    order_id VARCHAR(25),
    order_line_no INTEGER,
    trip_id VARCHAR(40),
    receipt_id VARCHAR(40),
    accepted_boxes INTEGER,
    owner_party_key BIGINT NOT NULL,
    holder_party_key BIGINT,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_logistics PRIMARY KEY (logistics_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-013 Fact_Order: One order line
CREATE TABLE IF NOT EXISTS olap.fact_order (
    order_sk BIGINT NOT NULL,
    date_key INTEGER,
    order_ts TIMESTAMPTZ,
    order_id VARCHAR(30) NOT NULL,
    line_no INTEGER,
    customer_key BIGINT,
    product_key BIGINT,
    sales_channel_key BIGINT,
    market_key BIGINT,
    order_type_key BIGINT,
    supply_agreement_key BIGINT,
    requested_delivery_date DATE,
    ordered_qty NUMERIC(12,3),
    unit VARCHAR(8),
    order_status VARCHAR(20),
    location_key BIGINT,
    payment_method VARCHAR(16),
    payment_provider VARCHAR(20),
    payment_key VARCHAR(200),
    payment_status VARCHAR(12),
    wave_key BIGINT,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_order PRIMARY KEY (order_sk)
);

-- FACT-014 Fact_Sales: One sales line
CREATE TABLE IF NOT EXISTS olap.fact_sales (
    sales_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    sales_doc_id VARCHAR(30) NOT NULL,
    line_no INTEGER,
    legal_entity_key BIGINT,
    sale_basis VARCHAR(12),
    consignor_entity_key BIGINT,
    customer_key BIGINT,
    store_key BIGINT,
    product_key BIGINT,
    sales_channel_key BIGINT,
    location_key BIGINT,
    lot_key BIGINT,
    product_lot_key BIGINT,
    price_key BIGINT,
    quantity NUMERIC(12,3),
    unit_price_local NUMERIC(14,2),
    currency_code CHAR(3),
    sales_amount_local NUMERIC(16,2),
    fx_rate_to_usd NUMERIC(14,6),
    sales_amount_usd NUMERIC(16,2),
    vat_treatment VARCHAR(10),
    vat_amount_local NUMERIC(16,2),
    returned_qty NUMERIC(12,3),
    order_id VARCHAR(25),
    order_line_no INTEGER,
    shipment_id VARCHAR(30),
    owner_party_key BIGINT NOT NULL,
    holder_party_key BIGINT,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_sales PRIMARY KEY (sales_sk)
);

-- FACT-015 Fact_Cost: One cost entry per entity, cost category and period
CREATE TABLE IF NOT EXISTS olap.fact_cost (
    cost_sk BIGINT NOT NULL,
    date_key INTEGER,
    cost_entry_id VARCHAR(30) NOT NULL,
    legal_entity_key BIGINT,
    location_key BIGINT,
    module_key BIGINT,
    lot_key BIGINT,
    cost_category_key BIGINT,
    labor_cost_group_key BIGINT,
    account_key BIGINT,
    amount_local NUMERIC(16,2),
    currency_code CHAR(3),
    amount_usd NUMERIC(16,2),
    vat_treatment VARCHAR(10),
    vat_amount_local NUMERIC(16,2),
    allocation_basis VARCHAR(30),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_cost PRIMARY KEY (cost_sk)
);

-- FACT-016 Fact_Market_Demand: One actual demand figure per market, product and period
CREATE TABLE IF NOT EXISTS olap.fact_market_demand (
    market_demand_sk BIGINT NOT NULL,
    date_key INTEGER,
    market_key BIGINT,
    customer_key BIGINT,
    product_key BIGINT,
    sales_channel_key BIGINT,
    actual_demand_qty NUMERIC(14,3),
    lost_sales_qty NUMERIC(14,3),
    unit VARCHAR(8),
    data_source VARCHAR(30),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_market_demand PRIMARY KEY (market_demand_sk)
);

-- FACT-017 Fact_AI_Prediction: One prediction per model run and target
CREATE TABLE IF NOT EXISTS olap.fact_ai_prediction (
    ai_prediction_sk BIGINT NOT NULL,
    date_key INTEGER,
    run_key BIGINT,
    model_key BIGINT,
    prediction_type_key BIGINT,
    confidence_band_key BIGINT,
    location_key BIGINT,
    module_key BIGINT,
    lot_key BIGINT,
    variety_key BIGINT,
    product_key BIGINT,
    market_key BIGINT,
    predicted_value NUMERIC(14,4),
    lower_bound NUMERIC(14,4),
    upper_bound NUMERIC(14,4),
    horizon_days INTEGER,
    feature_snapshot_id VARCHAR(40),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_ai_prediction PRIMARY KEY (ai_prediction_sk)
);

-- FACT-018 Fact_AI_Decision: One decision and its execution status
CREATE TABLE IF NOT EXISTS olap.fact_ai_decision (
    ai_decision_sk BIGINT NOT NULL,
    date_key INTEGER,
    decision_ts TIMESTAMPTZ,
    decision_id VARCHAR(40) NOT NULL,
    run_key BIGINT,
    model_key BIGINT,
    decision_type_key BIGINT,
    optimization_target_key BIGINT,
    location_key BIGINT,
    module_key BIGINT,
    position_key BIGINT,
    based_on_prediction_id BIGINT,
    decision_value NUMERIC(14,4),
    decision_payload JSONB,
    approval_status VARCHAR(30),
    approved_by_key BIGINT,
    execution_ref VARCHAR(30),
    expected_benefit_usd NUMERIC(14,2),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_ai_decision PRIMARY KEY (ai_decision_sk)
);

-- FACT-019 Fact_Inter_Hub_Transfer: One transfer line per product LOT between two hubs
CREATE TABLE IF NOT EXISTS olap.fact_inter_hub_transfer (
    inter_hub_transfer_sk BIGINT NOT NULL,
    date_key INTEGER,
    transfer_id VARCHAR(30) NOT NULL,
    from_location_key BIGINT,
    to_location_key BIGINT,
    hub_relationship_key BIGINT,
    axis_key BIGINT,
    variety_key BIGINT,
    product_key BIGINT,
    lot_key BIGINT,
    product_lot_key BIGINT,
    vehicle_key BIGINT,
    trip_id VARCHAR(40),
    line_no INTEGER,
    transfer_reason VARCHAR(20),
    decision_id VARCHAR(40),
    planned_boxes INTEGER,
    shipped_boxes INTEGER,
    received_boxes INTEGER,
    shipped_kg NUMERIC(12,3),
    dispatch_ts TIMESTAMPTZ,
    receipt_ts TIMESTAMPTZ,
    transfer_cost_usd NUMERIC(14,2),
    owner_party_key BIGINT NOT NULL,
    holder_party_key BIGINT,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_inter_hub_transfer PRIMARY KEY (inter_hub_transfer_sk)
);

-- FACT-020 Fact_Intercompany_Transaction: One line of the account between two group companies: consigned sales, commission, goods bought for own use, unsold goods returned
CREATE TABLE IF NOT EXISTS olap.fact_intercompany_transaction (
    intercompany_transaction_sk BIGINT NOT NULL,
    date_key INTEGER,
    invoice_id VARCHAR(30) NOT NULL,
    line_no INTEGER,
    transaction_type_key BIGINT,
    seller_entity_key BIGINT,
    buyer_entity_key BIGINT,
    from_site_key BIGINT,
    to_site_key BIGINT,
    product_key BIGINT,
    lot_key BIGINT,
    price_key BIGINT,
    quantity_boxes INTEGER,
    quantity_kg NUMERIC(12,3),
    unit_price_local NUMERIC(14,2),
    currency_code CHAR(3),
    amount_local NUMERIC(16,2),
    amount_usd NUMERIC(16,2),
    vat_treatment VARCHAR(10),
    vat_amount_local NUMERIC(16,2),
    settlement_id VARCHAR(20),
    contract_id VARCHAR(30),
    commission_rate_pct NUMERIC(6,3),
    tax_document_type VARCHAR(12),
    settlement_due_date DATE,
    paid_date DATE,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_intercompany_transaction PRIMARY KEY (intercompany_transaction_sk)
);

-- FACT-021 Fact_Cross_Axis_Material_Transfer: One bulk transfer line of a regional material
CREATE TABLE IF NOT EXISTS olap.fact_cross_axis_material_transfer (
    cross_axis_material_transfer_sk BIGINT NOT NULL,
    date_key INTEGER,
    transfer_id VARCHAR(30) NOT NULL,
    from_axis_key BIGINT,
    to_axis_key BIGINT,
    origin_location_key BIGINT,
    receiving_location_key BIGINT,
    regional_material_key BIGINT,
    supplier_key BIGINT,
    vehicle_key BIGINT,
    quantity NUMERIC(14,3),
    unit VARCHAR(8),
    onward_split_count INTEGER,
    transfer_cost_usd NUMERIC(14,2),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_cross_axis_material_transfer PRIMARY KEY (cross_axis_material_transfer_sk)
);

-- FACT-022 Fact_Hub_Capacity: One snapshot per hub, module and day
CREATE TABLE IF NOT EXISTS olap.fact_hub_capacity (
    hub_capacity_sk BIGINT NOT NULL,
    date_key INTEGER,
    location_key BIGINT,
    hub_grade_key BIGINT,
    module_key BIGINT,
    service_area_key BIGINT,
    operating_profile_key BIGINT,
    installed_rows INTEGER,
    active_rows INTEGER,
    active_shafts INTEGER,
    planned_output_kg NUMERIC(12,3),
    actual_output_kg NUMERIC(12,3),
    row_utilization_pct NUMERIC(5,2),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_hub_capacity PRIMARY KEY (hub_capacity_sk)
);

-- FACT-023 Fact_Bundle_Transfer: One AMR dispatch: the bundles for up to 5 rows of one column, placed at the same time on floor 5
CREATE TABLE IF NOT EXISTS olap.fact_bundle_transfer (
    bundle_transfer_sk BIGINT NOT NULL,
    date_key INTEGER,
    transfer_id VARCHAR(30) NOT NULL,
    location_key BIGINT,
    facility_key BIGINT,
    module_key BIGINT,
    lot_key BIGINT,
    variety_key BIGINT,
    lift_equipment_key BIGINT,
    column_no INTEGER,
    row_from INTEGER,
    row_to INTEGER,
    bundle_count INTEGER,
    tiers_per_bundle INTEGER,
    frame_count INTEGER,
    lift_start_ts TIMESTAMPTZ,
    group_ready_ts TIMESTAMPTZ,
    placed_ts TIMESTAMPTZ,
    wait_min NUMERIC(8,2),
    amr_cycle_min NUMERIC(8,2),
    result_code VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_bundle_transfer PRIMARY KEY (bundle_transfer_sk)
);

-- FACT-024 Fact_Material_Receipt: One receipt of one seed lot or one substrate batch at one hub, with the receiving inspection
CREATE TABLE IF NOT EXISTS olap.fact_material_receipt (
    material_receipt_sk BIGINT NOT NULL,
    date_key INTEGER,
    receipt_id VARCHAR(30) NOT NULL,
    seed_order_id VARCHAR(30),
    item_type VARCHAR(10),
    location_key BIGINT,
    seed_lot_key BIGINT,
    substrate_key BIGINT,
    material_key BIGINT,
    variety_key BIGINT,
    supplier_key BIGINT,
    inspector_key BIGINT,
    received_qty NUMERIC(12,3),
    unit VARCHAR(4),
    germination_test_pct NUMERIC(5,2),
    thousand_seed_weight_g NUMERIC(8,2),
    purity_pct NUMERIC(5,2),
    ph NUMERIC(4,2),
    ec_ds_m NUMERIC(5,2),
    moisture_pct NUMERIC(5,2),
    amount_usd NUMERIC(12,2),
    result_code VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_material_receipt PRIMARY KEY (material_receipt_sk)
);

-- FACT-025 Fact_Material_Stock: One daily stock line per hub and seed lot or substrate batch; use per crate is back-calculated from stock
CREATE TABLE IF NOT EXISTS olap.fact_material_stock (
    material_stock_sk BIGINT NOT NULL,
    date_key INTEGER,
    item_type VARCHAR(10),
    location_key BIGINT,
    seed_lot_key BIGINT,
    substrate_key BIGINT,
    material_key BIGINT,
    variety_key BIGINT,
    unit VARCHAR(4),
    opening_qty NUMERIC(14,3),
    received_qty NUMERIC(14,3),
    closing_qty NUMERIC(14,3),
    adjustment_qty NUMERIC(14,3),
    consumed_qty NUMERIC(14,3),
    crates_sown INTEGER,
    use_per_crate NUMERIC(10,3),
    seed_count_per_crate INTEGER,
    standard_use_per_crate NUMERIC(10,3),
    variance_pct NUMERIC(6,2),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_material_stock PRIMARY KEY (material_stock_sk)
);

-- FACT-026 Fact_Sanitation_Event: One sanitation job: seed disinfection, substrate sterilization, water treatment, crate or frame washing, surface or pipe cleaning, waste disposal
CREATE TABLE IF NOT EXISTS olap.fact_sanitation_event (
    sanitation_event_sk BIGINT NOT NULL,
    date_key INTEGER,
    sanitation_event_id VARCHAR(30) NOT NULL,
    start_ts TIMESTAMPTZ,
    end_ts TIMESTAMPTZ,
    target_type VARCHAR(10),
    method_key BIGINT,
    location_key BIGINT,
    facility_key BIGINT,
    zone_key BIGINT,
    module_key BIGINT,
    treatment_batch_key BIGINT,
    seed_lot_key BIGINT,
    substrate_key BIGINT,
    equipment_key BIGINT,
    employee_key BIGINT,
    item_id VARCHAR(30),
    item_count INTEGER,
    avg_reuse_count NUMERIC(8,1),
    quantity NUMERIC(12,3),
    unit VARCHAR(4),
    actual_concentration_ppm NUMERIC(10,1),
    actual_temp_c NUMERIC(5,1),
    contact_min NUMERIC(6,1),
    soak_min NUMERIC(6,1),
    dry_min NUMERIC(6,1),
    agent_used_l NUMERIC(10,2),
    result_code VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_sanitation_event PRIMARY KEY (sanitation_event_sk)
);

-- FACT-027 Fact_Hygiene_Test: One sample tested for one hazard; before and after samples link to the sanitation job
CREATE TABLE IF NOT EXISTS olap.fact_hygiene_test (
    hygiene_test_sk BIGINT NOT NULL,
    date_key INTEGER,
    sample_id VARCHAR(30) NOT NULL,
    sample_ts TIMESTAMPTZ,
    sample_type VARCHAR(12),
    sample_stage VARCHAR(8),
    sanitation_event_id VARCHAR(30),
    location_key BIGINT,
    zone_key BIGINT,
    module_key BIGINT,
    position_key BIGINT,
    equipment_key BIGINT,
    hazard_key BIGINT,
    lot_key BIGINT,
    seed_lot_key BIGINT,
    substrate_key BIGINT,
    result_value NUMERIC(10,3),
    is_detected BOOLEAN,
    exceeds_limit BOOLEAN,
    log_reduction NUMERIC(6,2),
    result_code VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_hygiene_test PRIMARY KEY (hygiene_test_sk)
);

-- FACT-028 Fact_Zone_Movement: One move of one person from one hygiene zone to another
CREATE TABLE IF NOT EXISTS olap.fact_zone_movement (
    zone_movement_sk BIGINT NOT NULL,
    date_key INTEGER,
    move_ts TIMESTAMPTZ,
    employee_key BIGINT,
    location_key BIGINT,
    from_zone_key BIGINT,
    to_zone_key BIGINT,
    hand_wash_done BOOLEAN,
    gowning_done BOOLEAN,
    is_allowed_route BOOLEAN,
    result_code VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_zone_movement PRIMARY KEY (zone_movement_sk)
);

-- FACT-029 Fact_Purchase_Receipt: One received line of a purchased material (food ingredient, feed, chicks, packaging) at a Saessak Holdings Korea or production company site
CREATE TABLE IF NOT EXISTS olap.fact_purchase_receipt (
    purchase_receipt_sk BIGINT NOT NULL,
    date_key INTEGER,
    receipt_ts TIMESTAMPTZ,
    receipt_id VARCHAR(30) NOT NULL,
    line_no INTEGER,
    legal_entity_key BIGINT,
    site_key BIGINT,
    warehouse_key BIGINT,
    supplier_key BIGINT,
    material_key BIGINT,
    regional_material_key BIGINT,
    supplier_lot_no VARCHAR(30),
    received_qty NUMERIC(12,3),
    unit VARCHAR(8),
    unit_price_local NUMERIC(12,2),
    currency_code CHAR(3),
    amount_local NUMERIC(14,2),
    amount_usd NUMERIC(14,2),
    vat_treatment VARCHAR(10),
    vat_amount_local NUMERIC(16,2),
    receipt_temp_c NUMERIC(5,1),
    inspection_result VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_purchase_receipt PRIMARY KEY (purchase_receipt_sk)
);

-- FACT-030 Fact_Ingredient_Stock: One daily stock line per site, store room and purchased material
CREATE TABLE IF NOT EXISTS olap.fact_ingredient_stock (
    ingredient_stock_sk BIGINT NOT NULL,
    date_key INTEGER,
    site_key BIGINT,
    warehouse_key BIGINT,
    material_key BIGINT,
    opening_qty NUMERIC(12,3),
    received_qty NUMERIC(12,3),
    issued_qty NUMERIC(12,3),
    waste_qty NUMERIC(12,3),
    closing_qty NUMERIC(12,3),
    unit VARCHAR(8),
    days_of_cover NUMERIC(6,1),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_ingredient_stock PRIMARY KEY (ingredient_stock_sk)
);

-- FACT-031 Fact_Kitchen_Batch: One production batch at a central kitchen or bakery (kimchi, sauce, bread)
CREATE TABLE IF NOT EXISTS olap.fact_kitchen_batch (
    kitchen_batch_sk BIGINT NOT NULL,
    date_key INTEGER,
    start_ts TIMESTAMPTZ,
    end_ts TIMESTAMPTZ,
    batch_id VARCHAR(30) NOT NULL,
    site_key BIGINT,
    bom_key BIGINT,
    product_key BIGINT,
    processing_operation_key BIGINT,
    planned_qty NUMERIC(12,3),
    produced_qty NUMERIC(12,3),
    unit VARCHAR(8),
    yield_pct NUMERIC(5,1),
    waste_qty NUMERIC(12,3),
    staff_count INTEGER,
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_kitchen_batch PRIMARY KEY (kitchen_batch_sk)
);

-- FACT-032 Fact_Batch_Component_Use: One component used in one kitchen or bakery batch; links bread and kimchi back to sprout LOTs and flocks
CREATE TABLE IF NOT EXISTS olap.fact_batch_component_use (
    batch_component_use_sk BIGINT NOT NULL,
    date_key INTEGER,
    batch_id VARCHAR(30) NOT NULL,
    bom_key BIGINT,
    site_key BIGINT,
    product_key BIGINT,
    material_key BIGINT,
    lot_key BIGINT,
    flock_key BIGINT,
    standard_qty NUMERIC(12,4),
    actual_qty NUMERIC(12,4),
    unit VARCHAR(8),
    variance_pct NUMERIC(6,1),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_batch_component_use PRIMARY KEY (batch_component_use_sk)
);

-- FACT-033 Fact_POS_Sales: One POS summary line per store, menu item, day part and payment type (receipt-level lines stay in the store POS system)
CREATE TABLE IF NOT EXISTS olap.fact_pos_sales (
    pos_sales_sk BIGINT NOT NULL,
    date_key INTEGER,
    store_key BIGINT,
    menu_item_key BIGINT,
    legal_entity_key BIGINT,
    sale_basis VARCHAR(12),
    day_part VARCHAR(10),
    order_channel VARCHAR(12),
    payment_type VARCHAR(12),
    receipts INTEGER,
    items_sold INTEGER,
    gross_amount_local NUMERIC(14,0),
    discount_local NUMERIC(14,0),
    net_amount_local NUMERIC(14,0),
    net_amount_usd NUMERIC(14,2),
    vat_treatment VARCHAR(10),
    vat_amount_local NUMERIC(16,2),
    owner_party_key BIGINT NOT NULL,
    holder_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_pos_sales PRIMARY KEY (pos_sales_sk)
);

-- FACT-034 Fact_Store_Stock: One daily stock line per store and item (own product or purchased ingredient)
CREATE TABLE IF NOT EXISTS olap.fact_store_stock (
    store_stock_sk BIGINT NOT NULL,
    date_key INTEGER,
    store_key BIGINT,
    product_key BIGINT,
    material_key BIGINT,
    opening_qty NUMERIC(12,3),
    delivered_qty NUMERIC(12,3),
    used_qty NUMERIC(12,3),
    waste_qty NUMERIC(12,3),
    returned_feed_qty NUMERIC(12,3),
    closing_qty NUMERIC(12,3),
    unit VARCHAR(8),
    count_variance NUMERIC(12,3),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_store_stock PRIMARY KEY (store_stock_sk)
);

-- FACT-035 Fact_Flock_Daily: One day of one flock in one poultry house
CREATE TABLE IF NOT EXISTS olap.fact_flock_daily (
    flock_daily_sk BIGINT NOT NULL,
    date_key INTEGER,
    house_key BIGINT,
    flock_key BIGINT,
    location_key BIGINT,
    birds_start INTEGER,
    mortality INTEGER,
    culled INTEGER,
    birds_end INTEGER,
    eggs_collected INTEGER,
    floor_eggs INTEGER,
    feed_kg NUMERIC(10,1),
    sprout_feed_kg NUMERIC(10,1),
    water_l NUMERIC(10,1),
    range_hours NUMERIC(4,1),
    house_temp_avg_c NUMERIC(5,1),
    range_status VARCHAR(12),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_flock_daily PRIMARY KEY (flock_daily_sk)
);

-- FACT-036 Fact_Egg_Lot: One daily egg lot per poultry farm, graded and sent through the production company to Korea
CREATE TABLE IF NOT EXISTS olap.fact_egg_lot (
    egg_lot_sk BIGINT NOT NULL,
    date_key INTEGER,
    egg_lot_id VARCHAR(30) NOT NULL,
    site_key BIGINT,
    location_key BIGINT,
    product_key BIGINT,
    eggs_graded INTEGER,
    eggs_grade_a INTEGER,
    eggs_rejected INTEGER,
    eggs_to_korea INTEGER,
    shell_code VARCHAR(2),
    range_label VARCHAR(60),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_egg_lot PRIMARY KEY (egg_lot_sk)
);

-- FACT-037 Fact_Residue_Transfer: One transfer of a residue inside the resource loop (spent substrate, manure, leftover sprouts)
CREATE TABLE IF NOT EXISTS olap.fact_residue_transfer (
    residue_transfer_sk BIGINT NOT NULL,
    date_key INTEGER,
    transfer_ts TIMESTAMPTZ,
    transfer_id VARCHAR(30) NOT NULL,
    from_site_key BIGINT,
    to_site_key BIGINT,
    location_key BIGINT,
    residue_type VARCHAR(20),
    purpose VARCHAR(16),
    lot_key BIGINT,
    house_key BIGINT,
    weight_kg NUMERIC(12,1),
    crate_count INTEGER,
    owner_party_key BIGINT NOT NULL,
    holder_party_key BIGINT,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_residue_transfer PRIMARY KEY (residue_transfer_sk)
);

-- FACT-038 Fact_Fertilizer_Batch: One fertilizer production batch at a hub fertilizer plant
CREATE TABLE IF NOT EXISTS olap.fact_fertilizer_batch (
    fertilizer_batch_sk BIGINT NOT NULL,
    date_key INTEGER,
    start_ts TIMESTAMPTZ,
    fert_batch_id VARCHAR(30) NOT NULL,
    site_key BIGINT,
    location_key BIGINT,
    product_key BIGINT,
    manure_bedding_kg NUMERIC(12,1),
    spent_coco_kg NUMERIC(12,1),
    spent_peat_perlite_kg NUMERIC(12,1),
    output_kg NUMERIC(12,1),
    bags_20kg INTEGER,
    moisture_pct NUMERIC(5,1),
    nitrogen_pct NUMERIC(5,2),
    quality_result VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_fertilizer_batch PRIMARY KEY (fertilizer_batch_sk)
);

-- FACT-039 Fact_LC_Task: One warehouse task at a logistics center: receive, put away, pick, stage or load
CREATE TABLE IF NOT EXISTS olap.fact_lc_task (
    lc_task_sk BIGINT NOT NULL,
    date_key INTEGER,
    task_id VARCHAR(30) NOT NULL,
    warehouse_key BIGINT,
    from_location_key BIGINT,
    to_location_key BIGINT,
    wave_key BIGINT,
    task_type VARCHAR(10),
    product_key BIGINT,
    material_key BIGINT,
    lot_key BIGINT,
    to_site_key BIGINT,
    customer_key BIGINT,
    executor_type VARCHAR(8),
    equipment_key BIGINT,
    employee_key BIGINT,
    decision_id VARCHAR(40),
    start_ts TIMESTAMPTZ,
    end_ts TIMESTAMPTZ,
    quantity NUMERIC(12,3),
    unit VARCHAR(8),
    duration_min NUMERIC(8,2),
    zone_temp_c NUMERIC(5,2),
    result_code VARCHAR(10),
    order_id VARCHAR(25),
    order_line_no INTEGER,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_lc_task PRIMARY KEY (lc_task_sk)
);

-- FACT-040 Fact_Delivery_Wave_Run: One run of one delivery wave on one day: plan against actual
CREATE TABLE IF NOT EXISTS olap.fact_delivery_wave_run (
    delivery_wave_run_sk BIGINT NOT NULL,
    date_key INTEGER,
    wave_key BIGINT,
    warehouse_key BIGINT,
    service_area_key BIGINT,
    planned_stops INTEGER,
    actual_stops INTEGER,
    order_lines INTEGER,
    short_lines INTEGER,
    fill_rate_pct NUMERIC(5,1),
    vehicles_used INTEGER,
    pick_tasks_amr INTEGER,
    pick_tasks_person INTEGER,
    pick_end_ts TIMESTAMPTZ,
    dispatch_ts TIMESTAMPTZ,
    last_arrival_ts TIMESTAMPTZ,
    on_time_pct NUMERIC(5,1),
    weight_kg NUMERIC(12,1),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_delivery_wave_run PRIMARY KEY (delivery_wave_run_sk)
);

-- FACT-041 Fact_Reservation: One reserved menu item of one store or buffet reservation; a change closes the line and opens a new one
CREATE TABLE IF NOT EXISTS olap.fact_reservation (
    reservation_sk BIGINT NOT NULL,
    date_key INTEGER,
    reservation_id VARCHAR(30) NOT NULL,
    line_no INTEGER,
    store_key BIGINT,
    menu_item_key BIGINT,
    legal_entity_key BIGINT,
    reservation_type VARCHAR(10),
    booking_channel VARCHAR(12),
    seat_type VARCHAR(12),
    visit_ts TIMESTAMPTZ,
    booked_ts TIMESTAMPTZ,
    cancelled_ts TIMESTAMPTZ,
    arrived_ts TIMESTAMPTZ,
    reservation_status VARCHAR(10),
    covers_booked INTEGER,
    covers_arrived INTEGER,
    prepaid_amount_local NUMERIC(14,0),
    refund_amount_local NUMERIC(14,0),
    payment_provider VARCHAR(20),
    payment_key VARCHAR(200),
    payment_status VARCHAR(12),
    till_order_no VARCHAR(64),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_reservation PRIMARY KEY (reservation_sk)
);

-- FACT-042 Fact_Seed_Purchase_Order: One seed purchase order for one variety at one hub, from order request to receipt; the buyer approves, one order can have several receipts (FACT-024)
CREATE TABLE IF NOT EXISTS olap.fact_seed_purchase_order (
    seed_purchase_order_sk BIGINT NOT NULL,
    date_key INTEGER,
    seed_order_id VARCHAR(30) NOT NULL,
    location_key BIGINT,
    variety_key BIGINT,
    supplier_key BIGINT,
    seed_lot_key BIGINT,
    requester_key BIGINT,
    approver_key BIGINT,
    decision_id VARCHAR(40),
    order_type VARCHAR(10),
    order_status VARCHAR(15),
    requested_ts TIMESTAMPTZ,
    approved_ts TIMESTAMPTZ,
    ordered_ts TIMESTAMPTZ,
    needed_date DATE,
    due_date DATE,
    received_ts TIMESTAMPTZ,
    forecast_use_kg NUMERIC(12,3),
    cover_days INTEGER,
    on_hand_kg NUMERIC(12,3),
    on_order_kg NUMERIC(12,3),
    reorder_point_kg NUMERIC(12,3),
    proposed_qty_kg NUMERIC(12,3),
    ordered_qty_kg NUMERIC(12,3),
    received_qty_kg NUMERIC(12,3),
    lead_time_days INTEGER,
    unit_price_local NUMERIC(14,2),
    currency_code CHAR(3),
    amount_usd NUMERIC(12,2),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_seed_purchase_order PRIMARY KEY (seed_purchase_order_sk)
);

-- FACT-043 Fact_Labor_Cost: One month of one labour cost group in one organization unit; never one person
CREATE TABLE IF NOT EXISTS olap.fact_labor_cost (
    labor_cost_sk BIGINT NOT NULL,
    date_key INTEGER,
    labor_cost_id VARCHAR(30) NOT NULL,
    legal_entity_key BIGINT,
    charged_entity_key BIGINT,
    location_key BIGINT,
    org_unit_key BIGINT,
    labor_cost_group_key BIGINT,
    cost_category_key BIGINT,
    amount_basis VARCHAR(10),
    headcount_fte NUMERIC(8,2),
    paid_hours NUMERIC(10,1),
    base_pay_local NUMERIC(16,2),
    bonus_local NUMERIC(16,2),
    holiday_work_local NUMERIC(16,2),
    social_insurance_local NUMERIC(16,2),
    severance_local NUMERIC(16,2),
    amount_local NUMERIC(16,2),
    currency_code CHAR(3),
    amount_usd NUMERIC(16,2),
    is_small_group BOOLEAN,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_labor_cost PRIMARY KEY (labor_cost_sk)
);

-- FACT-044 Fact_Funding: One movement of funds into the group or between its entities, by funding stage; totals only, no investor is named
CREATE TABLE IF NOT EXISTS olap.fact_funding (
    funding_sk BIGINT NOT NULL,
    date_key INTEGER,
    funding_id VARCHAR(30) NOT NULL,
    funding_stage_key BIGINT,
    receiving_entity_key BIGINT,
    paying_entity_key BIGINT,
    funding_type VARCHAR(15),
    entry_type VARCHAR(10),
    amount_local NUMERIC(18,2),
    currency_code CHAR(3),
    fx_rate_to_usd NUMERIC(14,6),
    amount_usd NUMERIC(18,2),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_funding PRIMARY KEY (funding_sk)
);

-- FACT-045 Fact_Fund_Use: One budget, commitment or payment line of a funding stage
CREATE TABLE IF NOT EXISTS olap.fact_fund_use (
    fund_use_sk BIGINT NOT NULL,
    date_key INTEGER,
    fund_use_id VARCHAR(30) NOT NULL,
    funding_stage_key BIGINT,
    legal_entity_key BIGINT,
    location_key BIGINT,
    site_key BIGINT,
    asset_key BIGINT,
    supplier_key BIGINT,
    account_key BIGINT,
    entry_type VARCHAR(10),
    use_type VARCHAR(15),
    budget_version VARCHAR(10),
    amount_local NUMERIC(18,2),
    currency_code CHAR(3),
    fx_rate_to_usd NUMERIC(14,6),
    amount_usd NUMERIC(18,2),
    vat_treatment VARCHAR(10),
    vat_amount_local NUMERIC(16,2),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_fund_use PRIMARY KEY (fund_use_sk)
);

-- FACT-046 Fact_Asset_Balance: One asset at one month end
CREATE TABLE IF NOT EXISTS olap.fact_asset_balance (
    asset_balance_sk BIGINT NOT NULL,
    date_key INTEGER,
    asset_key BIGINT,
    legal_entity_key BIGINT,
    location_key BIGINT,
    acquisition_cost_local NUMERIC(18,2),
    additions_local NUMERIC(18,2),
    depreciation_local NUMERIC(18,2),
    accumulated_depreciation_local NUMERIC(18,2),
    book_value_local NUMERIC(18,2),
    currency_code CHAR(3),
    depreciation_usd NUMERIC(18,2),
    book_value_usd NUMERIC(18,2),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_asset_balance PRIMARY KEY (asset_balance_sk)
);

-- FACT-047 Fact_Management_Account: One management account of one entity, division (and hub) in one month, as closed on the platform
CREATE TABLE IF NOT EXISTS olap.fact_management_account (
    management_account_sk BIGINT NOT NULL,
    date_key INTEGER,
    legal_entity_key BIGINT,
    location_key BIGINT,
    account_key BIGINT,
    business_division VARCHAR(16),
    close_version INTEGER,
    close_status VARCHAR(10),
    closed_ts TIMESTAMPTZ,
    amount_local NUMERIC(18,2),
    balance_local NUMERIC(18,2),
    budget_local NUMERIC(18,2),
    currency_code CHAR(3),
    amount_usd NUMERIC(18,2),
    external_amount_local NUMERIC(18,2),
    external_difference_local NUMERIC(18,2),
    reconciliation_status VARCHAR(15),
    difference_reason VARCHAR(120),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_management_account PRIMARY KEY (management_account_sk)
);

-- FACT-048 Fact_Production_Request: One request of Saessak Holdings Korea to one farming corporation for one variety, needed date and version
CREATE TABLE IF NOT EXISTS olap.fact_production_request (
    production_request_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    request_id VARCHAR(40) NOT NULL,
    request_version INTEGER,
    location_key BIGINT,
    variety_key BIGINT,
    product_key BIGINT,
    needed_date DATE,
    requested_kg NUMERIC(12,3),
    accepted_kg NUMERIC(12,3),
    request_status VARCHAR(10),
    answered_ts TIMESTAMPTZ,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_production_request PRIMARY KEY (production_request_sk)
);

-- FACT-049 Fact_Production_Supply: One product LOT handed over by a farming corporation to the logistics center
CREATE TABLE IF NOT EXISTS olap.fact_production_supply (
    production_supply_sk BIGINT NOT NULL,
    date_key INTEGER,
    supply_id VARCHAR(40) NOT NULL,
    request_id VARCHAR(40),
    location_key BIGINT,
    variety_key BIGINT,
    product_key BIGINT,
    product_lot_key BIGINT,
    grade_key BIGINT,
    planned_kg NUMERIC(12,3),
    harvested_kg NUMERIC(12,3),
    packed_kg NUMERIC(12,3),
    rejected_kg NUMERIC(12,3),
    boxes_handed_over INTEGER,
    handover_ts TIMESTAMPTZ,
    boxes_accepted INTEGER,
    accepted_ts TIMESTAMPTZ,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_production_supply PRIMARY KEY (production_supply_sk)
);

-- FACT-050 Fact_Box_Content: One harvest unit in one box
CREATE TABLE IF NOT EXISTS olap.fact_box_content (
    box_content_sk BIGINT NOT NULL,
    date_key INTEGER,
    packed_ts TIMESTAMPTZ,
    location_key BIGINT,
    box_id VARCHAR(25),
    harvest_unit_id VARCHAR(40),
    position_key BIGINT,
    lot_key BIGINT,
    product_lot_key BIGINT,
    product_key BIGINT,
    weight_kg NUMERIC(8,3),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_box_content PRIMARY KEY (box_content_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-051 Fact_Box_Scan: One scan of one box at one step
CREATE TABLE IF NOT EXISTS olap.fact_box_scan (
    box_scan_sk BIGINT NOT NULL,
    date_key INTEGER,
    scan_id VARCHAR(50) NOT NULL,
    box_id VARCHAR(25),
    scan_step VARCHAR(10),
    scan_ts TIMESTAMPTZ,
    received_ts TIMESTAMPTZ,
    location_key BIGINT,
    product_lot_key BIGINT,
    product_key BIGINT,
    lot_key BIGINT,
    trip_id VARCHAR(40),
    shipment_id VARCHAR(30),
    order_id VARCHAR(25),
    order_line_no INTEGER,
    transfer_id VARCHAR(30),
    warehouse_key BIGINT,
    site_key BIGINT,
    store_key BIGINT,
    vehicle_key BIGINT,
    wave_key BIGINT,
    employee_key BIGINT,
    device_id VARCHAR(30),
    input_method VARCHAR(10),
    condition_code VARCHAR(12),
    owner_party_key BIGINT NOT NULL,
    holder_party_key BIGINT,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_box_scan PRIMARY KEY (box_scan_sk, date_key)
) PARTITION BY RANGE (date_key);

-- FACT-052 Fact_Delivery_Case: One difference between two counts, from opening to closing
CREATE TABLE IF NOT EXISTS olap.fact_delivery_case (
    delivery_case_sk BIGINT NOT NULL,
    date_key INTEGER,
    case_id VARCHAR(40) NOT NULL,
    from_location_key BIGINT,
    to_location_key BIGINT,
    shipment_id VARCHAR(30),
    order_id VARCHAR(25),
    order_line_no INTEGER,
    box_id VARCHAR(25),
    product_lot_key BIGINT,
    gap_step VARCHAR(12),
    quantity_boxes INTEGER,
    opened_ts TIMESTAMPTZ,
    due_ts TIMESTAMPTZ,
    closed_ts TIMESTAMPTZ,
    case_status VARCHAR(10),
    cause_code VARCHAR(20),
    linked_case_id VARCHAR(40),
    closed_by_key BIGINT,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_delivery_case PRIMARY KEY (delivery_case_sk)
);

-- FACT-053 Fact_Delivery_Receipt: One signature or confirmation of one shipment at its stop; it ends the delivery
CREATE TABLE IF NOT EXISTS olap.fact_delivery_receipt (
    delivery_receipt_sk BIGINT NOT NULL,
    date_key INTEGER,
    receipt_id VARCHAR(40) NOT NULL,
    shipment_id VARCHAR(30),
    trip_id VARCHAR(40),
    location_key BIGINT,
    signed_ts TIMESTAMPTZ,
    signer_party_key BIGINT,
    signer_role VARCHAR(20),
    sign_method VARCHAR(12),
    accepted_boxes INTEGER,
    refused_boxes INTEGER,
    accepted_kg NUMERIC(12,3),
    signature_ref VARCHAR(40),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_delivery_receipt PRIMARY KEY (delivery_receipt_sk)
);

-- FACT-054 Fact_Return: One box or product LOT that comes back from a stop
CREATE TABLE IF NOT EXISTS olap.fact_return (
    return_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    return_id VARCHAR(40) NOT NULL,
    location_key BIGINT,
    receipt_id VARCHAR(40),
    trip_id VARCHAR(40),
    box_id VARCHAR(25),
    product_key BIGINT,
    product_lot_key BIGINT,
    return_reason VARCHAR(12),
    return_result VARCHAR(10),
    quantity_boxes INTEGER,
    quantity_kg NUMERIC(12,3),
    sales_doc_id VARCHAR(30),
    settlement_id VARCHAR(20),
    claim_id VARCHAR(40),
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_return PRIMARY KEY (return_sk)
);

-- FACT-055 Fact_Quality_Claim: One product LOT, day and reason that customers refused or returned, reported to the farming corporation without naming a customer
CREATE TABLE IF NOT EXISTS olap.fact_quality_claim (
    quality_claim_sk BIGINT NOT NULL,
    date_key INTEGER,
    claim_id VARCHAR(40) NOT NULL,
    location_key BIGINT,
    product_key BIGINT,
    product_lot_key BIGINT,
    claim_reason VARCHAR(12),
    defect_type_key BIGINT,
    quantity_boxes INTEGER,
    quantity_kg NUMERIC(12,3),
    claim_status VARCHAR(10),
    answered_ts TIMESTAMPTZ,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_quality_claim PRIMARY KEY (quality_claim_sk)
);

-- FACT-056 Fact_LOT_Step_Count: One production LOT at one of the 13 process steps
CREATE TABLE IF NOT EXISTS olap.fact_lot_step_count (
    lot_step_count_sk BIGINT NOT NULL,
    date_key INTEGER,
    event_ts TIMESTAMPTZ,
    location_key BIGINT,
    module_key BIGINT,
    lot_key BIGINT,
    process_key BIGINT,
    crates_in INTEGER,
    crates_out INTEGER,
    crates_rejected INTEGER,
    defect_type_key BIGINT,
    count_method VARCHAR(10),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_lot_step_count PRIMARY KEY (lot_step_count_sk)
);

-- FACT-057 Fact_Energy_Production: One energy source of one site in one hour
CREATE TABLE IF NOT EXISTS olap.fact_energy_production (
    energy_production_sk BIGINT NOT NULL,
    date_key INTEGER,
    period_start_ts TIMESTAMPTZ,
    location_key BIGINT,
    site_key BIGINT,
    energy_type_key BIGINT,
    equipment_key BIGINT,
    produced_kwh NUMERIC(14,3),
    used_on_site_kwh NUMERIC(14,3),
    sent_out_kwh NUMERIC(14,3),
    by_product_input_kg NUMERIC(12,3),
    owner_party_key BIGINT NOT NULL,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_energy_production PRIMARY KEY (energy_production_sk)
);

-- FACT-058 Fact_Delivery_Trip: One trip: one vehicle, one driver and its stops, from departure to return
CREATE TABLE IF NOT EXISTS olap.fact_delivery_trip (
    delivery_trip_sk BIGINT NOT NULL,
    date_key INTEGER,
    trip_id VARCHAR(40) NOT NULL,
    trip_type VARCHAR(10),
    location_key BIGINT,
    warehouse_key BIGINT,
    to_location_key BIGINT,
    wave_key BIGINT,
    vehicle_key BIGINT,
    employee_key BIGINT,
    stop_count INTEGER,
    load_kg NUMERIC(12,3),
    depart_ts TIMESTAMPTZ,
    last_stop_ts TIMESTAMPTZ,
    return_ts TIMESTAMPTZ,
    distance_km NUMERIC(10,1),
    carriers_out INTEGER,
    carriers_back INTEGER,
    owner_party_key BIGINT NOT NULL,
    counter_party_key BIGINT,
    dq_flag_code VARCHAR(16),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_fact_delivery_trip PRIMARY KEY (delivery_trip_sk)
);

-- Monthly partitions for olap.fact_production_event. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_01 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_02 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_03 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_04 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_05 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_06 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_07 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_08 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_09 PARTITION OF olap.fact_production_event FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_10 PARTITION OF olap.fact_production_event FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_11 PARTITION OF olap.fact_production_event FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_2027_12 PARTITION OF olap.fact_production_event FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_production_event_default PARTITION OF olap.fact_production_event DEFAULT;

-- Monthly partitions for olap.fact_environment. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_01 PARTITION OF olap.fact_environment FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_02 PARTITION OF olap.fact_environment FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_03 PARTITION OF olap.fact_environment FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_04 PARTITION OF olap.fact_environment FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_05 PARTITION OF olap.fact_environment FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_06 PARTITION OF olap.fact_environment FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_07 PARTITION OF olap.fact_environment FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_08 PARTITION OF olap.fact_environment FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_09 PARTITION OF olap.fact_environment FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_10 PARTITION OF olap.fact_environment FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_11 PARTITION OF olap.fact_environment FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_environment_2027_12 PARTITION OF olap.fact_environment FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_environment_default PARTITION OF olap.fact_environment DEFAULT;

-- Monthly partitions for olap.fact_control_event. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_01 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_02 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_03 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_04 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_05 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_06 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_07 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_08 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_09 PARTITION OF olap.fact_control_event FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_10 PARTITION OF olap.fact_control_event FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_11 PARTITION OF olap.fact_control_event FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_2027_12 PARTITION OF olap.fact_control_event FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_control_event_default PARTITION OF olap.fact_control_event DEFAULT;

-- Monthly partitions for olap.fact_harvest. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_01 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_02 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_03 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_04 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_05 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_06 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_07 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_08 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_09 PARTITION OF olap.fact_harvest FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_10 PARTITION OF olap.fact_harvest FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_11 PARTITION OF olap.fact_harvest FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_2027_12 PARTITION OF olap.fact_harvest FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_harvest_default PARTITION OF olap.fact_harvest DEFAULT;

-- Monthly partitions for olap.fact_inventory. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_01 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_02 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_03 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_04 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_05 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_06 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_07 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_08 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_09 PARTITION OF olap.fact_inventory FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_10 PARTITION OF olap.fact_inventory FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_11 PARTITION OF olap.fact_inventory FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_2027_12 PARTITION OF olap.fact_inventory FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_inventory_default PARTITION OF olap.fact_inventory DEFAULT;

-- Monthly partitions for olap.fact_logistics. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_01 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_02 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_03 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_04 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_05 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_06 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_07 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_08 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_09 PARTITION OF olap.fact_logistics FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_10 PARTITION OF olap.fact_logistics FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_11 PARTITION OF olap.fact_logistics FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_2027_12 PARTITION OF olap.fact_logistics FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_logistics_default PARTITION OF olap.fact_logistics DEFAULT;

-- Monthly partitions for olap.fact_box_content. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_01 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_02 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_03 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_04 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_05 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_06 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_07 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_08 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_09 PARTITION OF olap.fact_box_content FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_10 PARTITION OF olap.fact_box_content FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_11 PARTITION OF olap.fact_box_content FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_2027_12 PARTITION OF olap.fact_box_content FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_box_content_default PARTITION OF olap.fact_box_content DEFAULT;

-- Monthly partitions for olap.fact_box_scan. Create next month's partition ahead of time (pg_partman or a scheduled job).
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_01 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270101) TO (20270201);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_02 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270201) TO (20270301);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_03 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270301) TO (20270401);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_04 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270401) TO (20270501);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_05 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270501) TO (20270601);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_06 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270601) TO (20270701);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_07 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270701) TO (20270801);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_08 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270801) TO (20270901);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_09 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20270901) TO (20271001);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_10 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20271001) TO (20271101);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_11 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20271101) TO (20271201);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_2027_12 PARTITION OF olap.fact_box_scan FOR VALUES FROM (20271201) TO (20280101);
CREATE TABLE IF NOT EXISTS olap.fact_box_scan_default PARTITION OF olap.fact_box_scan DEFAULT;

COMMENT ON TABLE olap.fact_production_plan IS 'FACT-001. Grain: One plan line per module, variety, plan date and plan version';
COMMENT ON COLUMN olap.fact_production_plan.production_plan_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_production_plan.date_key IS 'Planned production date';
COMMENT ON COLUMN olap.fact_production_plan.plan_version IS 'Plan version; earlier versions are kept';
COMMENT ON COLUMN olap.fact_production_plan.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_production_plan.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_production_plan.crop_key IS 'Crop';
COMMENT ON COLUMN olap.fact_production_plan.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_production_plan.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_production_plan.operating_profile_key IS 'Operating profile';
COMMENT ON COLUMN olap.fact_production_plan.shaft_configuration_key IS 'Shaft set-up planned';
COMMENT ON COLUMN olap.fact_production_plan.planned_rows IS 'Rows allocated to the variety [unit: row]';
COMMENT ON COLUMN olap.fact_production_plan.planned_crates IS 'Crates to sow [unit: crate]';
COMMENT ON COLUMN olap.fact_production_plan.planned_output_kg IS 'Planned harvest weight [unit: kg]';
COMMENT ON COLUMN olap.fact_production_plan.source_decision_id IS 'AI decision the plan came from, if any';
COMMENT ON COLUMN olap.fact_production_plan.request_id IS 'Production request the plan answers (FACT-048)';
COMMENT ON COLUMN olap.fact_production_plan.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_production_plan.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_production_plan.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_production_plan.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_production_plan.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_production_plan.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_production_event IS 'FACT-002. Grain: One event on one LOT';
COMMENT ON COLUMN olap.fact_production_event.production_event_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_production_event.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_production_event.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_production_event.lot_key IS 'Production LOT';
COMMENT ON COLUMN olap.fact_production_event.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_production_event.position_key IS 'Position (column, row, shaft)';
COMMENT ON COLUMN olap.fact_production_event.crop_key IS 'Crop';
COMMENT ON COLUMN olap.fact_production_event.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_production_event.process_key IS 'Process step';
COMMENT ON COLUMN olap.fact_production_event.operation_key IS 'Work operation';
COMMENT ON COLUMN olap.fact_production_event.employee_key IS 'Operator';
COMMENT ON COLUMN olap.fact_production_event.equipment_key IS 'Equipment used';
COMMENT ON COLUMN olap.fact_production_event.harvest_unit_id IS 'Harvest unit: the 8, 3, 2 or 1 crates that move and are harvested together (shaft + date + step)';
COMMENT ON COLUMN olap.fact_production_event.crate_barcode IS 'Crate (tray) barcode; crates move, so they are recorded here, not in a dimension';
COMMENT ON COLUMN olap.fact_production_event.tier_no IS 'Tier the crate is on at the event';
COMMENT ON COLUMN olap.fact_production_event.crate_count IS 'Crates handled in the event [unit: crate]';
COMMENT ON COLUMN olap.fact_production_event.seed_input_g IS 'Seed weight put in (seed input events only) [unit: g]';
COMMENT ON COLUMN olap.fact_production_event.production_status_key IS 'LOT status after the event';
COMMENT ON COLUMN olap.fact_production_event.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_production_event.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_production_event.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_production_event.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_production_event.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_production_event.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_growth_observation IS 'FACT-003. Grain: One observation of one LOT at one time and position';
COMMENT ON COLUMN olap.fact_growth_observation.growth_observation_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_growth_observation.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_growth_observation.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_growth_observation.lot_key IS 'Production LOT';
COMMENT ON COLUMN olap.fact_growth_observation.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_growth_observation.position_key IS 'Position observed';
COMMENT ON COLUMN olap.fact_growth_observation.growth_stage_key IS 'Growth stage';
COMMENT ON COLUMN olap.fact_growth_observation.recipe_key IS 'Recipe version';
COMMENT ON COLUMN olap.fact_growth_observation.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_growth_observation.days_after_sowing IS 'Days since sowing [unit: day]';
COMMENT ON COLUMN olap.fact_growth_observation.canopy_height_mm IS 'Average plant height [unit: mm]';
COMMENT ON COLUMN olap.fact_growth_observation.germination_rate_pct IS 'Share of seeds germinated [unit: %]';
COMMENT ON COLUMN olap.fact_growth_observation.sample_fresh_weight_g IS 'Fresh weight of a standard sample [unit: g]';
COMMENT ON COLUMN olap.fact_growth_observation.color_index IS 'Colour index from image analysis [unit: index]';
COMMENT ON COLUMN olap.fact_growth_observation.observation_method IS 'Camera or manual';
COMMENT ON COLUMN olap.fact_growth_observation.image_ref IS 'Link to the stored image';
COMMENT ON COLUMN olap.fact_growth_observation.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_growth_observation.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_growth_observation.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_growth_observation.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_growth_observation.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_growth_observation.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_environment IS 'FACT-004. Grain: One sensor reading of one parameter';
COMMENT ON COLUMN olap.fact_environment.environment_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_environment.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_environment.reading_ts IS 'Time of the reading (UTC)';
COMMENT ON COLUMN olap.fact_environment.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_environment.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_environment.position_key IS 'Position (carries the shaft group)';
COMMENT ON COLUMN olap.fact_environment.segment_key IS 'Control segment (floor x shaft group)';
COMMENT ON COLUMN olap.fact_environment.sensor_key IS 'Sensor';
COMMENT ON COLUMN olap.fact_environment.parameter_key IS 'Parameter';
COMMENT ON COLUMN olap.fact_environment.actual_value IS 'Measured value only; setpoints are never stored here [unit: by parameter]';
COMMENT ON COLUMN olap.fact_environment.unit IS 'Unit of the value (must match the parameter standard unit)';
COMMENT ON COLUMN olap.fact_environment.aggregation_level IS 'RAW, HOUR or DAY';
COMMENT ON COLUMN olap.fact_environment.sample_count IS 'Readings behind an aggregate row [unit: count]';
COMMENT ON COLUMN olap.fact_environment.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_environment.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_environment.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_environment.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_environment.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_environment.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_control_event IS 'FACT-005. Grain: One control command and its result';
COMMENT ON COLUMN olap.fact_control_event.control_event_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_control_event.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_control_event.command_ts IS 'Time the command was sent';
COMMENT ON COLUMN olap.fact_control_event.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_control_event.position_key IS 'Shaft group controlled';
COMMENT ON COLUMN olap.fact_control_event.segment_key IS 'Control segment (floor x shaft group)';
COMMENT ON COLUMN olap.fact_control_event.parameter_key IS 'Parameter';
COMMENT ON COLUMN olap.fact_control_event.setpoint_key IS 'Setpoint in force; the value itself stays in DIM-202';
COMMENT ON COLUMN olap.fact_control_event.control_device_key IS 'Device';
COMMENT ON COLUMN olap.fact_control_event.control_mode_key IS 'Auto, manual or AI';
COMMENT ON COLUMN olap.fact_control_event.alarm_key IS 'Alarm that triggered the command, if any';
COMMENT ON COLUMN olap.fact_control_event.decision_id IS 'AI decision behind the command, if any';
COMMENT ON COLUMN olap.fact_control_event.command_value IS 'Value sent to the device (for example fan speed %) [unit: by device]';
COMMENT ON COLUMN olap.fact_control_event.execution_status IS 'Executed, Rejected (outside the allowed range or blocked by a safety interlock in the PLC or controller), Failed, Timed out';
COMMENT ON COLUMN olap.fact_control_event.executed_value IS 'Value the device reports it reached [unit: by device]';
COMMENT ON COLUMN olap.fact_control_event.response_time_s IS 'Time from command to execution [unit: s]';
COMMENT ON COLUMN olap.fact_control_event.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_control_event.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_control_event.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_control_event.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_control_event.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_control_event.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_resource_consumption IS 'FACT-006. Grain: One resource use per module (or LOT) per metering period';
COMMENT ON COLUMN olap.fact_resource_consumption.resource_consumption_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_resource_consumption.date_key IS 'Day of the period';
COMMENT ON COLUMN olap.fact_resource_consumption.period_start_ts IS 'Start of the metering period';
COMMENT ON COLUMN olap.fact_resource_consumption.period_end_ts IS 'End of the metering period';
COMMENT ON COLUMN olap.fact_resource_consumption.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_resource_consumption.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_resource_consumption.lot_key IS 'LOT, when use can be tied to one';
COMMENT ON COLUMN olap.fact_resource_consumption.resource_type_key IS 'Resource';
COMMENT ON COLUMN olap.fact_resource_consumption.energy_type_key IS 'Energy type (energy rows)';
COMMENT ON COLUMN olap.fact_resource_consumption.material_key IS 'Material (material rows)';
COMMENT ON COLUMN olap.fact_resource_consumption.supplier_key IS 'Supplier';
COMMENT ON COLUMN olap.fact_resource_consumption.cost_category_key IS 'Cost category';
COMMENT ON COLUMN olap.fact_resource_consumption.quantity IS 'Quantity used [unit: by resource]';
COMMENT ON COLUMN olap.fact_resource_consumption.unit IS 'Unit of the quantity';
COMMENT ON COLUMN olap.fact_resource_consumption.metering_method IS 'METERED or ALLOCATED';
COMMENT ON COLUMN olap.fact_resource_consumption.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_resource_consumption.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_resource_consumption.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_resource_consumption.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_resource_consumption.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_resource_consumption.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_resource_consumption.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_equipment_status IS 'FACT-007. Grain: One status period or maintenance job of one asset';
COMMENT ON COLUMN olap.fact_equipment_status.equipment_status_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_equipment_status.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_equipment_status.status_start_ts IS 'Status start';
COMMENT ON COLUMN olap.fact_equipment_status.status_end_ts IS 'Status end';
COMMENT ON COLUMN olap.fact_equipment_status.equipment_key IS 'Asset';
COMMENT ON COLUMN olap.fact_equipment_status.facility_key IS 'Facility';
COMMENT ON COLUMN olap.fact_equipment_status.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_equipment_status.maintenance_key IS 'Maintenance type, if a maintenance job';
COMMENT ON COLUMN olap.fact_equipment_status.alarm_key IS 'Alarm, if any';
COMMENT ON COLUMN olap.fact_equipment_status.status_code IS 'Running, idle, fault, maintenance';
COMMENT ON COLUMN olap.fact_equipment_status.run_hours IS 'Operating hours in the period [unit: h]';
COMMENT ON COLUMN olap.fact_equipment_status.downtime_min IS 'Unplanned downtime [unit: min]';
COMMENT ON COLUMN olap.fact_equipment_status.failure_code IS 'Failure code, if any';
COMMENT ON COLUMN olap.fact_equipment_status.maintenance_cost_usd IS 'Cost of the job [unit: USD]';
COMMENT ON COLUMN olap.fact_equipment_status.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_equipment_status.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_equipment_status.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_equipment_status.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_equipment_status.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_equipment_status.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_quality_inspection IS 'FACT-008. Grain: One inspection of one LOT (one defect per row when defects are found)';
COMMENT ON COLUMN olap.fact_quality_inspection.quality_inspection_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_quality_inspection.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_quality_inspection.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_quality_inspection.lot_key IS 'LOT';
COMMENT ON COLUMN olap.fact_quality_inspection.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_quality_inspection.crop_key IS 'Crop';
COMMENT ON COLUMN olap.fact_quality_inspection.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_quality_inspection.quality_standard_key IS 'Standard version';
COMMENT ON COLUMN olap.fact_quality_inspection.grade_key IS 'Grade given';
COMMENT ON COLUMN olap.fact_quality_inspection.defect_type_key IS 'Defect found, if any';
COMMENT ON COLUMN olap.fact_quality_inspection.inspector_key IS 'Inspector';
COMMENT ON COLUMN olap.fact_quality_inspection.sample_count IS 'Crates sampled [unit: crate]';
COMMENT ON COLUMN olap.fact_quality_inspection.sample_weight_g IS 'Weight of the sample [unit: g]';
COMMENT ON COLUMN olap.fact_quality_inspection.defect_count IS 'Defective units found [unit: count]';
COMMENT ON COLUMN olap.fact_quality_inspection.defect_rate_pct IS 'Defect count over sample [unit: %]';
COMMENT ON COLUMN olap.fact_quality_inspection.is_marketable IS 'Passed for sale';
COMMENT ON COLUMN olap.fact_quality_inspection.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_quality_inspection.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_quality_inspection.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_quality_inspection.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_quality_inspection.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_quality_inspection.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_harvest IS 'FACT-009. Grain: One harvest unit (8, 3, 2 or 1 crates of one shaft at one harvest step)';
COMMENT ON COLUMN olap.fact_harvest.harvest_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_harvest.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_harvest.harvest_start_ts IS 'Harvest start';
COMMENT ON COLUMN olap.fact_harvest.harvest_end_ts IS 'Harvest end';
COMMENT ON COLUMN olap.fact_harvest.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_harvest.lot_key IS 'LOT';
COMMENT ON COLUMN olap.fact_harvest.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_harvest.position_key IS 'Shaft harvested';
COMMENT ON COLUMN olap.fact_harvest.harvest_unit_id IS 'Harvest unit harvested (one row per harvest unit)';
COMMENT ON COLUMN olap.fact_harvest.operating_rule_key IS 'Operating rule in force';
COMMENT ON COLUMN olap.fact_harvest.crop_key IS 'Crop';
COMMENT ON COLUMN olap.fact_harvest.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_harvest.harvest_method_key IS 'Harvest method';
COMMENT ON COLUMN olap.fact_harvest.product_key IS 'Product made';
COMMENT ON COLUMN olap.fact_harvest.harvest_configuration_key IS 'Harvest configuration (8, 3, 2 or 1)';
COMMENT ON COLUMN olap.fact_harvest.harvest_spec_key IS 'Harvest specification';
COMMENT ON COLUMN olap.fact_harvest.tiers_harvested IS 'Tiers harvested in the operation [unit: tier]';
COMMENT ON COLUMN olap.fact_harvest.crates_harvested IS 'Crates harvested [unit: crate]';
COMMENT ON COLUMN olap.fact_harvest.net_weight_kg IS 'Harvested weight after trimming [unit: kg]';
COMMENT ON COLUMN olap.fact_harvest.yield_per_crate_kg IS 'Net weight over crates [unit: kg]';
COMMENT ON COLUMN olap.fact_harvest.labour_min IS 'Labour time [unit: min]';
COMMENT ON COLUMN olap.fact_harvest.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_harvest.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_harvest.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_harvest.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_harvest.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_harvest.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_processing IS 'FACT-010. Grain: One processing run';
COMMENT ON COLUMN olap.fact_processing.processing_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_processing.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_processing.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_processing.processing_run_id IS 'Processing run identifier';
COMMENT ON COLUMN olap.fact_processing.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_processing.processing_op_key IS 'Operation';
COMMENT ON COLUMN olap.fact_processing.packaging_key IS 'Packaging';
COMMENT ON COLUMN olap.fact_processing.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_processing.input_lot_key IS 'Main input LOT (all inputs in LOT lineage)';
COMMENT ON COLUMN olap.fact_processing.output_product_lot_id IS 'Product LOT created';
COMMENT ON COLUMN olap.fact_processing.input_weight_kg IS 'Input weight [unit: kg]';
COMMENT ON COLUMN olap.fact_processing.output_weight_kg IS 'Output weight [unit: kg]';
COMMENT ON COLUMN olap.fact_processing.waste_kg IS 'Waste weight [unit: kg]';
COMMENT ON COLUMN olap.fact_processing.boxes_packed IS '5 kg boxes packed [unit: box]';
COMMENT ON COLUMN olap.fact_processing.processing_yield_pct IS 'Output over input [unit: %]';
COMMENT ON COLUMN olap.fact_processing.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_processing.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_processing.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_processing.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_processing.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_processing.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_inventory IS 'FACT-011. Grain: One stock movement, or one daily snapshot, per warehouse and product LOT';
COMMENT ON COLUMN olap.fact_inventory.inventory_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_inventory.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_inventory.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_inventory.warehouse_key IS 'Warehouse';
COMMENT ON COLUMN olap.fact_inventory.legal_entity_key IS 'Owner of the stock: the production company until the goods are sold or taken into use by Saessak Holdings Korea';
COMMENT ON COLUMN olap.fact_inventory.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_inventory.lot_key IS 'Production LOT';
COMMENT ON COLUMN olap.fact_inventory.product_lot_id IS 'Product LOT on the box barcode';
COMMENT ON COLUMN olap.fact_inventory.product_lot_key IS 'Product LOT moved or on hand; on every row of produce, eggs and fertilizer';
COMMENT ON COLUMN olap.fact_inventory.movement_type IS 'RECEIPT, ISSUE, ADJUST or SNAPSHOT';
COMMENT ON COLUMN olap.fact_inventory.quantity_boxes IS 'Boxes moved or on hand [unit: box]';
COMMENT ON COLUMN olap.fact_inventory.quantity_kg IS 'Weight moved or on hand [unit: kg]';
COMMENT ON COLUMN olap.fact_inventory.storage_days IS 'Days since harvest [unit: day]';
COMMENT ON COLUMN olap.fact_inventory.storage_temp_c IS 'Store temperature at the snapshot [unit: degC]';
COMMENT ON COLUMN olap.fact_inventory.storage_location_key IS 'Zone or slot in the warehouse';
COMMENT ON COLUMN olap.fact_inventory.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_inventory.holder_party_key IS 'Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads';
COMMENT ON COLUMN olap.fact_inventory.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_inventory.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_inventory.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_inventory.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_inventory.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_logistics IS 'FACT-012. Grain: One shipment line';
COMMENT ON COLUMN olap.fact_logistics.logistics_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_logistics.date_key IS 'Dispatch date';
COMMENT ON COLUMN olap.fact_logistics.shipment_id IS 'Shipment identifier';
COMMENT ON COLUMN olap.fact_logistics.line_no IS 'Line within the shipment';
COMMENT ON COLUMN olap.fact_logistics.from_warehouse_key IS 'Warehouse shipped from';
COMMENT ON COLUMN olap.fact_logistics.to_site_key IS 'Site delivered to';
COMMENT ON COLUMN olap.fact_logistics.customer_key IS 'Customer, if external';
COMMENT ON COLUMN olap.fact_logistics.vehicle_key IS 'Vehicle';
COMMENT ON COLUMN olap.fact_logistics.delivery_line_key IS 'Delivery line';
COMMENT ON COLUMN olap.fact_logistics.distribution_channel_key IS 'Distribution channel';
COMMENT ON COLUMN olap.fact_logistics.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_logistics.lot_key IS 'Production LOT (from box barcode)';
COMMENT ON COLUMN olap.fact_logistics.product_lot_key IS 'Product LOT delivered';
COMMENT ON COLUMN olap.fact_logistics.dispatch_ts IS 'Dispatch time';
COMMENT ON COLUMN olap.fact_logistics.arrival_ts IS 'Arrival time';
COMMENT ON COLUMN olap.fact_logistics.boxes IS 'Boxes shipped [unit: box]';
COMMENT ON COLUMN olap.fact_logistics.weight_kg IS 'Weight shipped [unit: kg]';
COMMENT ON COLUMN olap.fact_logistics.transit_min IS 'Arrival minus dispatch [unit: min]';
COMMENT ON COLUMN olap.fact_logistics.cargo_temp_avg_c IS 'Average cargo temperature [unit: degC]';
COMMENT ON COLUMN olap.fact_logistics.cargo_temp_max_c IS 'Highest cargo temperature [unit: degC]';
COMMENT ON COLUMN olap.fact_logistics.freight_cost_usd IS 'Freight cost allocated to the line [unit: USD]';
COMMENT ON COLUMN olap.fact_logistics.wave_key IS 'Delivery wave of the logistics center';
COMMENT ON COLUMN olap.fact_logistics.order_id IS 'Order the shipment line delivers (FACT-013); empty for transfers and internal supply';
COMMENT ON COLUMN olap.fact_logistics.order_line_no IS 'Line of that order';
COMMENT ON COLUMN olap.fact_logistics.trip_id IS 'Trip that carried the line (FACT-058)';
COMMENT ON COLUMN olap.fact_logistics.receipt_id IS 'Signature or confirmation at the stop (FACT-053); empty while the delivery is open';
COMMENT ON COLUMN olap.fact_logistics.accepted_boxes IS 'Boxes the receiver signed for [unit: box]';
COMMENT ON COLUMN olap.fact_logistics.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_logistics.holder_party_key IS 'Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads';
COMMENT ON COLUMN olap.fact_logistics.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_logistics.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_logistics.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_logistics.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_logistics.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_logistics.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_order IS 'FACT-013. Grain: One order line';
COMMENT ON COLUMN olap.fact_order.order_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_order.date_key IS 'Order date';
COMMENT ON COLUMN olap.fact_order.order_ts IS 'Order time';
COMMENT ON COLUMN olap.fact_order.order_id IS 'Order identifier';
COMMENT ON COLUMN olap.fact_order.line_no IS 'Line number';
COMMENT ON COLUMN olap.fact_order.customer_key IS 'Customer';
COMMENT ON COLUMN olap.fact_order.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_order.sales_channel_key IS 'Sales channel';
COMMENT ON COLUMN olap.fact_order.market_key IS 'Market';
COMMENT ON COLUMN olap.fact_order.order_type_key IS 'Order type';
COMMENT ON COLUMN olap.fact_order.supply_agreement_key IS 'Direct supply agreement, if any';
COMMENT ON COLUMN olap.fact_order.requested_delivery_date IS 'Requested delivery date';
COMMENT ON COLUMN olap.fact_order.ordered_qty IS 'Quantity ordered [unit: by unit]';
COMMENT ON COLUMN olap.fact_order.unit IS 'Order unit';
COMMENT ON COLUMN olap.fact_order.order_status IS 'Open, confirmed, delivered, partly delivered, not delivered, cancelled';
COMMENT ON COLUMN olap.fact_order.location_key IS 'Hub responsible for the order (its service area); stock a neighbour sends in is in FACT-019, and the LOT shows where it was grown';
COMMENT ON COLUMN olap.fact_order.payment_method IS 'Invoice (business customers) or online payment (homepage orders)';
COMMENT ON COLUMN olap.fact_order.payment_provider IS 'Payment provider for online orders; empty for invoice orders';
COMMENT ON COLUMN olap.fact_order.payment_key IS 'Transaction key returned by the payment provider; empty for invoice orders';
COMMENT ON COLUMN olap.fact_order.payment_status IS 'Not required, ready, approved, cancelled, refunded';
COMMENT ON COLUMN olap.fact_order.wave_key IS 'Delivery wave planned to serve the order';
COMMENT ON COLUMN olap.fact_order.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_order.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_order.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_order.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_order.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_order.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_order.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_sales IS 'FACT-014. Grain: One sales line';
COMMENT ON COLUMN olap.fact_sales.sales_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_sales.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_sales.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_sales.sales_doc_id IS 'Receipt or invoice number';
COMMENT ON COLUMN olap.fact_sales.line_no IS 'Line number';
COMMENT ON COLUMN olap.fact_sales.legal_entity_key IS 'Entity that sells and invoices: always Saessak Holdings Korea';
COMMENT ON COLUMN olap.fact_sales.sale_basis IS 'CONSIGNMENT (goods of a producer, sold on commission) or OWN (goods of the seller, including supply to its own stores and kitchens)';
COMMENT ON COLUMN olap.fact_sales.consignor_entity_key IS 'Production company that owned the goods until this sale; empty for own goods';
COMMENT ON COLUMN olap.fact_sales.customer_key IS 'Customer';
COMMENT ON COLUMN olap.fact_sales.store_key IS 'Store, if store sale';
COMMENT ON COLUMN olap.fact_sales.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_sales.sales_channel_key IS 'Sales channel';
COMMENT ON COLUMN olap.fact_sales.location_key IS 'Hub that delivered the order; the LOT shows the hub that grew it';
COMMENT ON COLUMN olap.fact_sales.lot_key IS 'Production LOT (traced through the box barcode)';
COMMENT ON COLUMN olap.fact_sales.product_lot_key IS 'Product LOT sold; it names the farming corporation to be paid';
COMMENT ON COLUMN olap.fact_sales.price_key IS 'Price list entry used';
COMMENT ON COLUMN olap.fact_sales.quantity IS 'Quantity sold [unit: by unit]';
COMMENT ON COLUMN olap.fact_sales.unit_price_local IS 'Unit price charged [unit: local currency]';
COMMENT ON COLUMN olap.fact_sales.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_sales.sales_amount_local IS 'Net sales amount [unit: local currency]';
COMMENT ON COLUMN olap.fact_sales.fx_rate_to_usd IS 'Exchange rate used [unit: rate]';
COMMENT ON COLUMN olap.fact_sales.sales_amount_usd IS 'Net sales in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_sales.vat_treatment IS 'Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line';
COMMENT ON COLUMN olap.fact_sales.vat_amount_local IS 'Value added tax charged on top of the net sales amount [unit: local currency]';
COMMENT ON COLUMN olap.fact_sales.returned_qty IS 'Quantity returned by the customer [unit: by unit]';
COMMENT ON COLUMN olap.fact_sales.order_id IS 'Order the sales line bills (FACT-013); empty for store menu sales and fertilizer';
COMMENT ON COLUMN olap.fact_sales.order_line_no IS 'Line of that order';
COMMENT ON COLUMN olap.fact_sales.shipment_id IS 'Shipment that delivered the goods (FACT-012)';
COMMENT ON COLUMN olap.fact_sales.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_sales.holder_party_key IS 'Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads';
COMMENT ON COLUMN olap.fact_sales.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_sales.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_sales.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_sales.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_sales.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_sales.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_cost IS 'FACT-015. Grain: One cost entry per entity, cost category and period';
COMMENT ON COLUMN olap.fact_cost.cost_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_cost.date_key IS 'Last day of the period';
COMMENT ON COLUMN olap.fact_cost.cost_entry_id IS 'Cost entry identifier';
COMMENT ON COLUMN olap.fact_cost.legal_entity_key IS 'Entity';
COMMENT ON COLUMN olap.fact_cost.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_cost.module_key IS 'Module, if allocated';
COMMENT ON COLUMN olap.fact_cost.lot_key IS 'LOT, if allocated';
COMMENT ON COLUMN olap.fact_cost.cost_category_key IS 'Cost category';
COMMENT ON COLUMN olap.fact_cost.labor_cost_group_key IS 'Labour cost group (labour entries only)';
COMMENT ON COLUMN olap.fact_cost.account_key IS 'Management account';
COMMENT ON COLUMN olap.fact_cost.amount_local IS 'Cost amount [unit: local currency]';
COMMENT ON COLUMN olap.fact_cost.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_cost.amount_usd IS 'Cost amount in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_cost.vat_treatment IS 'Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line';
COMMENT ON COLUMN olap.fact_cost.vat_amount_local IS 'Value added tax paid on top of the cost amount (input tax) [unit: local currency]';
COMMENT ON COLUMN olap.fact_cost.allocation_basis IS 'Direct, by crate, by kWh, by labour hour';
COMMENT ON COLUMN olap.fact_cost.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_cost.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_cost.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_cost.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_cost.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_cost.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_market_demand IS 'FACT-016. Grain: One actual demand figure per market, product and period';
COMMENT ON COLUMN olap.fact_market_demand.market_demand_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_market_demand.date_key IS 'Last day of the period';
COMMENT ON COLUMN olap.fact_market_demand.market_key IS 'Market';
COMMENT ON COLUMN olap.fact_market_demand.customer_key IS 'Customer, if customer level';
COMMENT ON COLUMN olap.fact_market_demand.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_market_demand.sales_channel_key IS 'Sales channel';
COMMENT ON COLUMN olap.fact_market_demand.actual_demand_qty IS 'Demand that occurred (orders plus measured lost sales); forecasts go to FACT-017 [unit: by unit]';
COMMENT ON COLUMN olap.fact_market_demand.lost_sales_qty IS 'Demand not served (stock-outs) [unit: by unit]';
COMMENT ON COLUMN olap.fact_market_demand.unit IS 'Unit';
COMMENT ON COLUMN olap.fact_market_demand.data_source IS 'Orders, POS, market survey';
COMMENT ON COLUMN olap.fact_market_demand.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_market_demand.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_market_demand.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_market_demand.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_market_demand.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_market_demand.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_market_demand.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_ai_prediction IS 'FACT-017. Grain: One prediction per model run and target';
COMMENT ON COLUMN olap.fact_ai_prediction.ai_prediction_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_ai_prediction.date_key IS 'Date the prediction is for';
COMMENT ON COLUMN olap.fact_ai_prediction.run_key IS 'Model run';
COMMENT ON COLUMN olap.fact_ai_prediction.model_key IS 'Model version';
COMMENT ON COLUMN olap.fact_ai_prediction.prediction_type_key IS 'Prediction type';
COMMENT ON COLUMN olap.fact_ai_prediction.confidence_band_key IS 'Confidence band';
COMMENT ON COLUMN olap.fact_ai_prediction.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_ai_prediction.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_ai_prediction.lot_key IS 'LOT';
COMMENT ON COLUMN olap.fact_ai_prediction.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_ai_prediction.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_ai_prediction.market_key IS 'Market';
COMMENT ON COLUMN olap.fact_ai_prediction.predicted_value IS 'Predicted value; never written back into measured fields [unit: by target]';
COMMENT ON COLUMN olap.fact_ai_prediction.lower_bound IS 'Lower bound of the interval [unit: by target]';
COMMENT ON COLUMN olap.fact_ai_prediction.upper_bound IS 'Upper bound of the interval [unit: by target]';
COMMENT ON COLUMN olap.fact_ai_prediction.horizon_days IS 'Days between run and target date [unit: day]';
COMMENT ON COLUMN olap.fact_ai_prediction.feature_snapshot_id IS 'Frozen inputs used, for audit and retraining';
COMMENT ON COLUMN olap.fact_ai_prediction.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_ai_prediction.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_ai_prediction.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_ai_prediction.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_ai_prediction.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_ai_prediction.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_ai_decision IS 'FACT-018. Grain: One decision and its execution status';
COMMENT ON COLUMN olap.fact_ai_decision.ai_decision_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_ai_decision.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_ai_decision.decision_ts IS 'Decision time';
COMMENT ON COLUMN olap.fact_ai_decision.decision_id IS 'Decision identifier';
COMMENT ON COLUMN olap.fact_ai_decision.run_key IS 'Model run';
COMMENT ON COLUMN olap.fact_ai_decision.model_key IS 'Model version';
COMMENT ON COLUMN olap.fact_ai_decision.decision_type_key IS 'Decision type';
COMMENT ON COLUMN olap.fact_ai_decision.optimization_target_key IS 'Optimization target';
COMMENT ON COLUMN olap.fact_ai_decision.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_ai_decision.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_ai_decision.position_key IS 'Shaft group, if any';
COMMENT ON COLUMN olap.fact_ai_decision.based_on_prediction_id IS 'Prediction the decision used';
COMMENT ON COLUMN olap.fact_ai_decision.decision_value IS 'Decided quantity or value (for example rows to allocate) [unit: by decision]';
COMMENT ON COLUMN olap.fact_ai_decision.decision_payload IS 'Full decision detail';
COMMENT ON COLUMN olap.fact_ai_decision.approval_status IS 'Auto-approved, approved, rejected, pending';
COMMENT ON COLUMN olap.fact_ai_decision.approved_by_key IS 'Person who approved';
COMMENT ON COLUMN olap.fact_ai_decision.execution_ref IS 'ID of the plan line, control event or transfer that executed it';
COMMENT ON COLUMN olap.fact_ai_decision.expected_benefit_usd IS 'Benefit the model expected [unit: USD]';
COMMENT ON COLUMN olap.fact_ai_decision.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_ai_decision.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_ai_decision.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_ai_decision.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_ai_decision.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_ai_decision.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_inter_hub_transfer IS 'FACT-019. Grain: One transfer line per product LOT between two hubs';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.inter_hub_transfer_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.date_key IS 'Dispatch date';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.transfer_id IS 'Transfer identifier';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.from_location_key IS 'Sending hub';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.to_location_key IS 'Receiving hub';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.hub_relationship_key IS 'Complement relationship used';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.axis_key IS 'Axis';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.lot_key IS 'Production LOT';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.product_lot_key IS 'Product LOT moved; one line per product LOT';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.vehicle_key IS 'Vehicle';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.trip_id IS 'Trip that carried the line (FACT-058)';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.line_no IS 'Line of the transfer';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.transfer_reason IS 'Shortage, surplus, backup production';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.decision_id IS 'AI decision behind the transfer, if any';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.planned_boxes IS 'Boxes planned [unit: box]';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.shipped_boxes IS 'Boxes shipped [unit: box]';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.received_boxes IS 'Boxes received [unit: box]';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.shipped_kg IS 'Weight shipped [unit: kg]';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.dispatch_ts IS 'Dispatch time';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.receipt_ts IS 'Receipt time';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.transfer_cost_usd IS 'Transport cost [unit: USD]';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.holder_party_key IS 'Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_inter_hub_transfer.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_intercompany_transaction IS 'FACT-020. Grain: One line of the account between two group companies: consigned sales, commission, goods bought for own use, unsold goods returned';
COMMENT ON COLUMN olap.fact_intercompany_transaction.intercompany_transaction_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_intercompany_transaction.date_key IS 'Date of the sale, purchase or return';
COMMENT ON COLUMN olap.fact_intercompany_transaction.invoice_id IS 'Line document identifier';
COMMENT ON COLUMN olap.fact_intercompany_transaction.line_no IS 'Line number';
COMMENT ON COLUMN olap.fact_intercompany_transaction.transaction_type_key IS 'What the line is: consigned sale, commission, own-use purchase, return and so on';
COMMENT ON COLUMN olap.fact_intercompany_transaction.seller_entity_key IS 'Seller; for a consigned sale the production company that owned the goods';
COMMENT ON COLUMN olap.fact_intercompany_transaction.buyer_entity_key IS 'Buyer; for a consigned sale Saessak Holdings Korea, which collected the money and passes it on';
COMMENT ON COLUMN olap.fact_intercompany_transaction.from_site_key IS 'Site handed over from';
COMMENT ON COLUMN olap.fact_intercompany_transaction.to_site_key IS 'Site handed over to';
COMMENT ON COLUMN olap.fact_intercompany_transaction.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_intercompany_transaction.lot_key IS 'Production LOT';
COMMENT ON COLUMN olap.fact_intercompany_transaction.price_key IS 'Price entry; empty when the line adds up several customer prices';
COMMENT ON COLUMN olap.fact_intercompany_transaction.quantity_boxes IS 'Boxes [unit: box]';
COMMENT ON COLUMN olap.fact_intercompany_transaction.quantity_kg IS 'Weight [unit: kg]';
COMMENT ON COLUMN olap.fact_intercompany_transaction.unit_price_local IS 'Unit price [unit: local currency]';
COMMENT ON COLUMN olap.fact_intercompany_transaction.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_intercompany_transaction.amount_local IS 'Line amount [unit: local currency]';
COMMENT ON COLUMN olap.fact_intercompany_transaction.amount_usd IS 'Line amount in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_intercompany_transaction.vat_treatment IS 'Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line';
COMMENT ON COLUMN olap.fact_intercompany_transaction.vat_amount_local IS 'Value added tax charged on top of the line amount [unit: local currency]';
COMMENT ON COLUMN olap.fact_intercompany_transaction.settlement_id IS 'Monthly statement of the production company that shows the line; one payment per statement';
COMMENT ON COLUMN olap.fact_intercompany_transaction.contract_id IS 'Consignment contract that sets the rate, who bears spoilage and the payment day; the contract itself is on the finance server';
COMMENT ON COLUMN olap.fact_intercompany_transaction.commission_rate_pct IS 'Commission rate agreed for the line (consigned sales and commission lines) [unit: %]';
COMMENT ON COLUMN olap.fact_intercompany_transaction.tax_document_type IS 'STATEMENT (the customer invoice is the tax document), INVOICE (exempt goods), TAX_INVOICE (commission), NONE; the approval number is on the finance server';
COMMENT ON COLUMN olap.fact_intercompany_transaction.settlement_due_date IS 'Day the month is paid out';
COMMENT ON COLUMN olap.fact_intercompany_transaction.paid_date IS 'Day it was paid; empty until then';
COMMENT ON COLUMN olap.fact_intercompany_transaction.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_intercompany_transaction.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_intercompany_transaction.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_intercompany_transaction.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_intercompany_transaction.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_intercompany_transaction.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_intercompany_transaction.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_cross_axis_material_transfer IS 'FACT-021. Grain: One bulk transfer line of a regional material';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.cross_axis_material_transfer_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.date_key IS 'Dispatch date';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.transfer_id IS 'Transfer identifier';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.from_axis_key IS 'Sending axis';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.to_axis_key IS 'Receiving axis';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.origin_location_key IS 'Origin hub';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.receiving_location_key IS 'Receiving hub';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.regional_material_key IS 'Regional material';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.supplier_key IS 'Supplier';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.vehicle_key IS 'Vehicle';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.quantity IS 'Quantity moved [unit: by material]';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.unit IS 'Unit';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.onward_split_count IS 'Hubs it is split to along the receiving axis [unit: hub]';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.transfer_cost_usd IS 'Transport cost [unit: USD]';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_cross_axis_material_transfer.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_hub_capacity IS 'FACT-022. Grain: One snapshot per hub, module and day';
COMMENT ON COLUMN olap.fact_hub_capacity.hub_capacity_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_hub_capacity.date_key IS 'Snapshot date';
COMMENT ON COLUMN olap.fact_hub_capacity.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_hub_capacity.hub_grade_key IS 'Grade at the date';
COMMENT ON COLUMN olap.fact_hub_capacity.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_hub_capacity.service_area_key IS 'Service area';
COMMENT ON COLUMN olap.fact_hub_capacity.operating_profile_key IS 'Operating profile, one row per profile in use';
COMMENT ON COLUMN olap.fact_hub_capacity.installed_rows IS 'Rows installed [unit: row]';
COMMENT ON COLUMN olap.fact_hub_capacity.active_rows IS 'Rows in production [unit: row]';
COMMENT ON COLUMN olap.fact_hub_capacity.active_shafts IS 'Shafts in production [unit: shaft]';
COMMENT ON COLUMN olap.fact_hub_capacity.planned_output_kg IS 'Planned output for the day [unit: kg]';
COMMENT ON COLUMN olap.fact_hub_capacity.actual_output_kg IS 'Harvested output for the day (sum of FACT-009) [unit: kg]';
COMMENT ON COLUMN olap.fact_hub_capacity.row_utilization_pct IS 'Active over installed rows [unit: %]';
COMMENT ON COLUMN olap.fact_hub_capacity.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_hub_capacity.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_hub_capacity.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_hub_capacity.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_hub_capacity.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_hub_capacity.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_bundle_transfer IS 'FACT-023. Grain: One AMR dispatch: the bundles for up to 5 rows of one column, placed at the same time on floor 5';
COMMENT ON COLUMN olap.fact_bundle_transfer.bundle_transfer_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_bundle_transfer.date_key IS 'Placement date';
COMMENT ON COLUMN olap.fact_bundle_transfer.transfer_id IS 'Dispatch identifier';
COMMENT ON COLUMN olap.fact_bundle_transfer.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_bundle_transfer.facility_key IS 'Facility';
COMMENT ON COLUMN olap.fact_bundle_transfer.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_bundle_transfer.lot_key IS 'Production LOT of the bundles';
COMMENT ON COLUMN olap.fact_bundle_transfer.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_bundle_transfer.lift_equipment_key IS 'Inter-floor lift that carried the last frame';
COMMENT ON COLUMN olap.fact_bundle_transfer.column_no IS 'Column of the module';
COMMENT ON COLUMN olap.fact_bundle_transfer.row_from IS 'First row of the group';
COMMENT ON COLUMN olap.fact_bundle_transfer.row_to IS 'Last row of the group';
COMMENT ON COLUMN olap.fact_bundle_transfer.bundle_count IS 'Bundles placed together (one per row, up to 5; one AMR each) [unit: bundle]';
COMMENT ON COLUMN olap.fact_bundle_transfer.tiers_per_bundle IS 'Frames stacked per bundle = tiers per harvest of the module class (SS 8, CS-03 3, CS-02 2, CS-01 1) [unit: tier]';
COMMENT ON COLUMN olap.fact_bundle_transfer.frame_count IS 'bundle_count x tiers_per_bundle [unit: frame]';
COMMENT ON COLUMN olap.fact_bundle_transfer.lift_start_ts IS 'First frame of the group leaves floor 1';
COMMENT ON COLUMN olap.fact_bundle_transfer.group_ready_ts IS 'Last bundle of the group stacked on floor 5';
COMMENT ON COLUMN olap.fact_bundle_transfer.placed_ts IS 'All bundles of the group placed in their shafts';
COMMENT ON COLUMN olap.fact_bundle_transfer.wait_min IS 'Time the ready group waited for the AMR fleet [unit: min]';
COMMENT ON COLUMN olap.fact_bundle_transfer.amr_cycle_min IS 'AMR travel, placement and return [unit: min]';
COMMENT ON COLUMN olap.fact_bundle_transfer.result_code IS 'OK, LATE (not placed before the next day descent, 24 h), FAILED';
COMMENT ON COLUMN olap.fact_bundle_transfer.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_bundle_transfer.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_bundle_transfer.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_bundle_transfer.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_bundle_transfer.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_bundle_transfer.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_material_receipt IS 'FACT-024. Grain: One receipt of one seed lot or one substrate batch at one hub, with the receiving inspection';
COMMENT ON COLUMN olap.fact_material_receipt.material_receipt_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_material_receipt.date_key IS 'Receipt date';
COMMENT ON COLUMN olap.fact_material_receipt.receipt_id IS 'Receipt identifier';
COMMENT ON COLUMN olap.fact_material_receipt.seed_order_id IS 'Seed purchase order the receipt belongs to (FACT-042); empty for substrate';
COMMENT ON COLUMN olap.fact_material_receipt.item_type IS 'SEED or SUBSTRATE';
COMMENT ON COLUMN olap.fact_material_receipt.location_key IS 'Receiving hub';
COMMENT ON COLUMN olap.fact_material_receipt.seed_lot_key IS 'Seed lot (seed receipts)';
COMMENT ON COLUMN olap.fact_material_receipt.substrate_key IS 'Substrate batch (substrate receipts)';
COMMENT ON COLUMN olap.fact_material_receipt.material_key IS 'Substrate material (substrate receipts)';
COMMENT ON COLUMN olap.fact_material_receipt.variety_key IS 'Variety (seed receipts)';
COMMENT ON COLUMN olap.fact_material_receipt.supplier_key IS 'Supplier';
COMMENT ON COLUMN olap.fact_material_receipt.inspector_key IS 'Person who inspected the receipt';
COMMENT ON COLUMN olap.fact_material_receipt.received_qty IS 'Quantity received: seed in kg, substrate in L [unit: kg or L]';
COMMENT ON COLUMN olap.fact_material_receipt.unit IS 'kg or L';
COMMENT ON COLUMN olap.fact_material_receipt.germination_test_pct IS 'Seed: germination test [unit: %]';
COMMENT ON COLUMN olap.fact_material_receipt.thousand_seed_weight_g IS 'Seed: thousand-seed weight [unit: g]';
COMMENT ON COLUMN olap.fact_material_receipt.purity_pct IS 'Seed: physical purity [unit: %]';
COMMENT ON COLUMN olap.fact_material_receipt.ph IS 'Substrate: pH [unit: pH]';
COMMENT ON COLUMN olap.fact_material_receipt.ec_ds_m IS 'Substrate: electrical conductivity [unit: dS/m]';
COMMENT ON COLUMN olap.fact_material_receipt.moisture_pct IS 'Substrate: moisture [unit: %]';
COMMENT ON COLUMN olap.fact_material_receipt.amount_usd IS 'Purchase amount [unit: USD]';
COMMENT ON COLUMN olap.fact_material_receipt.result_code IS 'ACCEPT, HOLD, REJECT';
COMMENT ON COLUMN olap.fact_material_receipt.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_material_receipt.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_material_receipt.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_material_receipt.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_material_receipt.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_material_receipt.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_material_receipt.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_material_stock IS 'FACT-025. Grain: One daily stock line per hub and seed lot or substrate batch; use per crate is back-calculated from stock';
COMMENT ON COLUMN olap.fact_material_stock.material_stock_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_material_stock.date_key IS 'Stock date';
COMMENT ON COLUMN olap.fact_material_stock.item_type IS 'SEED or SUBSTRATE';
COMMENT ON COLUMN olap.fact_material_stock.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_material_stock.seed_lot_key IS 'Seed lot';
COMMENT ON COLUMN olap.fact_material_stock.substrate_key IS 'Substrate batch';
COMMENT ON COLUMN olap.fact_material_stock.material_key IS 'Substrate material';
COMMENT ON COLUMN olap.fact_material_stock.variety_key IS 'Variety (seed lines)';
COMMENT ON COLUMN olap.fact_material_stock.unit IS 'kg (seed) or L (substrate)';
COMMENT ON COLUMN olap.fact_material_stock.opening_qty IS 'Stock at the start of the day [unit: kg or L]';
COMMENT ON COLUMN olap.fact_material_stock.received_qty IS 'Received during the day [unit: kg or L]';
COMMENT ON COLUMN olap.fact_material_stock.closing_qty IS 'Stock counted at the end of the day [unit: kg or L]';
COMMENT ON COLUMN olap.fact_material_stock.adjustment_qty IS 'Written off, returned or moved out (leftover of a lot that is closed) [unit: kg or L]';
COMMENT ON COLUMN olap.fact_material_stock.consumed_qty IS 'opening + received - adjustment - closing [unit: kg or L]';
COMMENT ON COLUMN olap.fact_material_stock.crates_sown IS 'Crates sown or filled with the item during the day [unit: crate]';
COMMENT ON COLUMN olap.fact_material_stock.use_per_crate IS 'Seed g per crate or substrate L per crate = consumed / crates (back-calculated) [unit: g or L]';
COMMENT ON COLUMN olap.fact_material_stock.seed_count_per_crate IS 'Seed lines: use_per_crate / thousand-seed weight x 1,000 [unit: seeds]';
COMMENT ON COLUMN olap.fact_material_stock.standard_use_per_crate IS 'Seed rate of the variety, or mix volume x component share [unit: g or L]';
COMMENT ON COLUMN olap.fact_material_stock.variance_pct IS 'Back-calculated use against standard [unit: %]';
COMMENT ON COLUMN olap.fact_material_stock.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_material_stock.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_material_stock.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_material_stock.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_material_stock.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_material_stock.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_sanitation_event IS 'FACT-026. Grain: One sanitation job: seed disinfection, substrate sterilization, water treatment, crate or frame washing, surface or pipe cleaning, waste disposal';
COMMENT ON COLUMN olap.fact_sanitation_event.sanitation_event_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_sanitation_event.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_sanitation_event.sanitation_event_id IS 'Job identifier';
COMMENT ON COLUMN olap.fact_sanitation_event.start_ts IS 'Job start';
COMMENT ON COLUMN olap.fact_sanitation_event.end_ts IS 'Job end (seed: soak end)';
COMMENT ON COLUMN olap.fact_sanitation_event.target_type IS 'SEED, SUBSTRATE, WATER, CRATE, FRAME, SURFACE, PIPE, AIR, WASTE';
COMMENT ON COLUMN olap.fact_sanitation_event.method_key IS 'Method selected';
COMMENT ON COLUMN olap.fact_sanitation_event.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_sanitation_event.facility_key IS 'Facility';
COMMENT ON COLUMN olap.fact_sanitation_event.zone_key IS 'Hygiene zone where the job was done';
COMMENT ON COLUMN olap.fact_sanitation_event.module_key IS 'Module (crates, frames, pipes)';
COMMENT ON COLUMN olap.fact_sanitation_event.treatment_batch_key IS 'Seed or substrate batch';
COMMENT ON COLUMN olap.fact_sanitation_event.seed_lot_key IS 'Seed lot';
COMMENT ON COLUMN olap.fact_sanitation_event.substrate_key IS 'Substrate batch';
COMMENT ON COLUMN olap.fact_sanitation_event.equipment_key IS 'Tank, washer, pipe section or filter';
COMMENT ON COLUMN olap.fact_sanitation_event.employee_key IS 'Operator';
COMMENT ON COLUMN olap.fact_sanitation_event.item_id IS 'Crate or frame barcode for item-level records (empty for module-day totals)';
COMMENT ON COLUMN olap.fact_sanitation_event.item_count IS 'Crates, frames or items treated [unit: each]';
COMMENT ON COLUMN olap.fact_sanitation_event.avg_reuse_count IS 'Average times the crates or frames have been reused [unit: cycles]';
COMMENT ON COLUMN olap.fact_sanitation_event.quantity IS 'Seed kg, substrate L, water m3 or waste kg treated [unit: kg, L or m3]';
COMMENT ON COLUMN olap.fact_sanitation_event.unit IS 'kg, L, m3';
COMMENT ON COLUMN olap.fact_sanitation_event.actual_concentration_ppm IS 'Measured concentration [unit: ppm]';
COMMENT ON COLUMN olap.fact_sanitation_event.actual_temp_c IS 'Measured temperature [unit: degC]';
COMMENT ON COLUMN olap.fact_sanitation_event.contact_min IS 'Actual contact time [unit: min]';
COMMENT ON COLUMN olap.fact_sanitation_event.soak_min IS 'Seed: soaking time [unit: min]';
COMMENT ON COLUMN olap.fact_sanitation_event.dry_min IS 'Crate or frame: drying time [unit: min]';
COMMENT ON COLUMN olap.fact_sanitation_event.agent_used_l IS 'Agent solution used [unit: L]';
COMMENT ON COLUMN olap.fact_sanitation_event.result_code IS 'DONE, RELEASED, RETREAT, DISCARDED';
COMMENT ON COLUMN olap.fact_sanitation_event.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_sanitation_event.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_sanitation_event.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_sanitation_event.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_sanitation_event.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_sanitation_event.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_hygiene_test IS 'FACT-027. Grain: One sample tested for one hazard; before and after samples link to the sanitation job';
COMMENT ON COLUMN olap.fact_hygiene_test.hygiene_test_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_hygiene_test.date_key IS 'Sampling date';
COMMENT ON COLUMN olap.fact_hygiene_test.sample_id IS 'Sample identifier';
COMMENT ON COLUMN olap.fact_hygiene_test.sample_ts IS 'Sampling time';
COMMENT ON COLUMN olap.fact_hygiene_test.sample_type IS 'SEED, SUBSTRATE, WATER, SURFACE_SWAB, AIR, PRODUCT, PEST_TRAP';
COMMENT ON COLUMN olap.fact_hygiene_test.sample_stage IS 'BEFORE or AFTER a sanitation job, or ROUTINE';
COMMENT ON COLUMN olap.fact_hygiene_test.sanitation_event_id IS 'Sanitation job the sample checks (before and after pairs)';
COMMENT ON COLUMN olap.fact_hygiene_test.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_hygiene_test.zone_key IS 'Hygiene zone sampled';
COMMENT ON COLUMN olap.fact_hygiene_test.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_hygiene_test.position_key IS 'Shaft position sampled';
COMMENT ON COLUMN olap.fact_hygiene_test.equipment_key IS 'Sampling point (tank, nozzle, filter, washer)';
COMMENT ON COLUMN olap.fact_hygiene_test.hazard_key IS 'Hazard tested';
COMMENT ON COLUMN olap.fact_hygiene_test.lot_key IS 'Production LOT (product samples)';
COMMENT ON COLUMN olap.fact_hygiene_test.seed_lot_key IS 'Seed lot (seed samples)';
COMMENT ON COLUMN olap.fact_hygiene_test.substrate_key IS 'Substrate batch (substrate samples)';
COMMENT ON COLUMN olap.fact_hygiene_test.result_value IS 'Result in the hazard limit unit [unit: by hazard]';
COMMENT ON COLUMN olap.fact_hygiene_test.is_detected IS 'Hazard detected [unit: flag]';
COMMENT ON COLUMN olap.fact_hygiene_test.exceeds_limit IS 'result_value at or above the action limit [unit: flag]';
COMMENT ON COLUMN olap.fact_hygiene_test.log_reduction IS 'AFTER samples: log10 drop against the BEFORE sample of the same job (verifies the sanitation) [unit: log]';
COMMENT ON COLUMN olap.fact_hygiene_test.result_code IS 'PASS, ACTION, NOT_TESTED';
COMMENT ON COLUMN olap.fact_hygiene_test.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_hygiene_test.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_hygiene_test.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_hygiene_test.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_hygiene_test.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_hygiene_test.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_zone_movement IS 'FACT-028. Grain: One move of one person from one hygiene zone to another';
COMMENT ON COLUMN olap.fact_zone_movement.zone_movement_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_zone_movement.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_zone_movement.move_ts IS 'Time of the move';
COMMENT ON COLUMN olap.fact_zone_movement.employee_key IS 'Person (pseudonymised)';
COMMENT ON COLUMN olap.fact_zone_movement.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_zone_movement.from_zone_key IS 'Zone left';
COMMENT ON COLUMN olap.fact_zone_movement.to_zone_key IS 'Zone entered';
COMMENT ON COLUMN olap.fact_zone_movement.hand_wash_done IS 'Hand wash recorded at the door [unit: flag]';
COMMENT ON COLUMN olap.fact_zone_movement.gowning_done IS 'Gowning recorded [unit: flag]';
COMMENT ON COLUMN olap.fact_zone_movement.is_allowed_route IS 'Move from a dirtier to a cleaner zone only with the hygiene steps done [unit: flag]';
COMMENT ON COLUMN olap.fact_zone_movement.result_code IS 'OK or BREACH';
COMMENT ON COLUMN olap.fact_zone_movement.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_zone_movement.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_zone_movement.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_zone_movement.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_zone_movement.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_zone_movement.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_purchase_receipt IS 'FACT-029. Grain: One received line of a purchased material (food ingredient, feed, chicks, packaging) at a Saessak Holdings Korea or production company site';
COMMENT ON COLUMN olap.fact_purchase_receipt.purchase_receipt_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_purchase_receipt.date_key IS 'Receipt date';
COMMENT ON COLUMN olap.fact_purchase_receipt.receipt_ts IS 'Receipt time';
COMMENT ON COLUMN olap.fact_purchase_receipt.receipt_id IS 'Receipt identifier';
COMMENT ON COLUMN olap.fact_purchase_receipt.line_no IS 'Line number';
COMMENT ON COLUMN olap.fact_purchase_receipt.legal_entity_key IS 'Buying entity (Korea for food, production company for feed, chicks and bags)';
COMMENT ON COLUMN olap.fact_purchase_receipt.site_key IS 'Receiving site (logistics center, central kitchen, bakery, poultry farm, fertilizer plant)';
COMMENT ON COLUMN olap.fact_purchase_receipt.warehouse_key IS 'Store room it goes into';
COMMENT ON COLUMN olap.fact_purchase_receipt.supplier_key IS 'Supplier (farms are bought from directly)';
COMMENT ON COLUMN olap.fact_purchase_receipt.material_key IS 'Material received';
COMMENT ON COLUMN olap.fact_purchase_receipt.regional_material_key IS 'Regional raw material, if bought as one';
COMMENT ON COLUMN olap.fact_purchase_receipt.supplier_lot_no IS 'Supplier lot or delivery note number';
COMMENT ON COLUMN olap.fact_purchase_receipt.received_qty IS 'Quantity received [unit: by unit]';
COMMENT ON COLUMN olap.fact_purchase_receipt.unit IS 'Unit';
COMMENT ON COLUMN olap.fact_purchase_receipt.unit_price_local IS 'Unit price [unit: KRW]';
COMMENT ON COLUMN olap.fact_purchase_receipt.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_purchase_receipt.amount_local IS 'Quantity x unit price [unit: KRW]';
COMMENT ON COLUMN olap.fact_purchase_receipt.amount_usd IS 'Amount in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_purchase_receipt.vat_treatment IS 'Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line';
COMMENT ON COLUMN olap.fact_purchase_receipt.vat_amount_local IS 'Value added tax paid on top of the amount (input tax) [unit: local currency]';
COMMENT ON COLUMN olap.fact_purchase_receipt.receipt_temp_c IS 'Product temperature at receipt (chilled and frozen goods) [unit: degC]';
COMMENT ON COLUMN olap.fact_purchase_receipt.inspection_result IS 'ACCEPTED, REJECTED, PARTIAL';
COMMENT ON COLUMN olap.fact_purchase_receipt.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_purchase_receipt.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_purchase_receipt.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_purchase_receipt.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_purchase_receipt.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_purchase_receipt.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_purchase_receipt.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_ingredient_stock IS 'FACT-030. Grain: One daily stock line per site, store room and purchased material';
COMMENT ON COLUMN olap.fact_ingredient_stock.ingredient_stock_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_ingredient_stock.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_ingredient_stock.site_key IS 'Site';
COMMENT ON COLUMN olap.fact_ingredient_stock.warehouse_key IS 'Store room';
COMMENT ON COLUMN olap.fact_ingredient_stock.material_key IS 'Material';
COMMENT ON COLUMN olap.fact_ingredient_stock.opening_qty IS 'Stock at start of day [unit: by unit]';
COMMENT ON COLUMN olap.fact_ingredient_stock.received_qty IS 'Received (FACT-029) [unit: by unit]';
COMMENT ON COLUMN olap.fact_ingredient_stock.issued_qty IS 'Issued to kitchen, bakery, stores, poultry houses or fertilizer batches [unit: by unit]';
COMMENT ON COLUMN olap.fact_ingredient_stock.waste_qty IS 'Written off (expired, damaged) [unit: by unit]';
COMMENT ON COLUMN olap.fact_ingredient_stock.closing_qty IS 'Counted stock at end of day [unit: by unit]';
COMMENT ON COLUMN olap.fact_ingredient_stock.unit IS 'Unit';
COMMENT ON COLUMN olap.fact_ingredient_stock.days_of_cover IS 'Closing stock / average daily issue [unit: day]';
COMMENT ON COLUMN olap.fact_ingredient_stock.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_ingredient_stock.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_ingredient_stock.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_ingredient_stock.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_ingredient_stock.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_ingredient_stock.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_kitchen_batch IS 'FACT-031. Grain: One production batch at a central kitchen or bakery (kimchi, sauce, bread)';
COMMENT ON COLUMN olap.fact_kitchen_batch.kitchen_batch_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_kitchen_batch.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_kitchen_batch.start_ts IS 'Batch start';
COMMENT ON COLUMN olap.fact_kitchen_batch.end_ts IS 'Batch end';
COMMENT ON COLUMN olap.fact_kitchen_batch.batch_id IS 'Batch identifier (printed on the containers)';
COMMENT ON COLUMN olap.fact_kitchen_batch.site_key IS 'Central kitchen or bakery';
COMMENT ON COLUMN olap.fact_kitchen_batch.bom_key IS 'Recipe';
COMMENT ON COLUMN olap.fact_kitchen_batch.product_key IS 'Product made';
COMMENT ON COLUMN olap.fact_kitchen_batch.processing_operation_key IS 'Main operation (kimchi, sauce, bake)';
COMMENT ON COLUMN olap.fact_kitchen_batch.planned_qty IS 'Planned output (from tomorrow store need) [unit: by unit]';
COMMENT ON COLUMN olap.fact_kitchen_batch.produced_qty IS 'Output [unit: by unit]';
COMMENT ON COLUMN olap.fact_kitchen_batch.unit IS 'Unit';
COMMENT ON COLUMN olap.fact_kitchen_batch.yield_pct IS 'Output against the recipe standard for the inputs used [unit: %]';
COMMENT ON COLUMN olap.fact_kitchen_batch.waste_qty IS 'Rejected or wasted output [unit: by unit]';
COMMENT ON COLUMN olap.fact_kitchen_batch.staff_count IS 'People on the batch [unit: person]';
COMMENT ON COLUMN olap.fact_kitchen_batch.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_kitchen_batch.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_kitchen_batch.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_kitchen_batch.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_kitchen_batch.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_kitchen_batch.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_batch_component_use IS 'FACT-032. Grain: One component used in one kitchen or bakery batch; links bread and kimchi back to sprout LOTs and flocks';
COMMENT ON COLUMN olap.fact_batch_component_use.batch_component_use_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_batch_component_use.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_batch_component_use.batch_id IS 'Batch (FACT-031)';
COMMENT ON COLUMN olap.fact_batch_component_use.bom_key IS 'Recipe';
COMMENT ON COLUMN olap.fact_batch_component_use.site_key IS 'Site';
COMMENT ON COLUMN olap.fact_batch_component_use.product_key IS 'Own product used (sprouts, eggs)';
COMMENT ON COLUMN olap.fact_batch_component_use.material_key IS 'Purchased ingredient used';
COMMENT ON COLUMN olap.fact_batch_component_use.lot_key IS 'Sprout production LOT (from the box barcode)';
COMMENT ON COLUMN olap.fact_batch_component_use.flock_key IS 'Flock the eggs came from';
COMMENT ON COLUMN olap.fact_batch_component_use.standard_qty IS 'Recipe quantity for the output made [unit: by unit]';
COMMENT ON COLUMN olap.fact_batch_component_use.actual_qty IS 'Quantity actually used [unit: by unit]';
COMMENT ON COLUMN olap.fact_batch_component_use.unit IS 'Unit';
COMMENT ON COLUMN olap.fact_batch_component_use.variance_pct IS 'Actual against standard [unit: %]';
COMMENT ON COLUMN olap.fact_batch_component_use.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_batch_component_use.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_batch_component_use.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_batch_component_use.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_batch_component_use.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_batch_component_use.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_pos_sales IS 'FACT-033. Grain: One POS summary line per store, menu item, day part and payment type (receipt-level lines stay in the store POS system)';
COMMENT ON COLUMN olap.fact_pos_sales.pos_sales_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_pos_sales.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_pos_sales.store_key IS 'Store';
COMMENT ON COLUMN olap.fact_pos_sales.menu_item_key IS 'Menu item';
COMMENT ON COLUMN olap.fact_pos_sales.legal_entity_key IS 'Selling entity';
COMMENT ON COLUMN olap.fact_pos_sales.sale_basis IS 'CONSIGNMENT (sold unprocessed for a producer, for example egg packs) or OWN (meals, bread, bought goods)';
COMMENT ON COLUMN olap.fact_pos_sales.day_part IS 'BREAKFAST, LUNCH, AFTERNOON, DINNER';
COMMENT ON COLUMN olap.fact_pos_sales.order_channel IS 'DINE_IN, TAKEOUT, DELIVERY, RESERVATION (prepaid buffet), OTHER';
COMMENT ON COLUMN olap.fact_pos_sales.payment_type IS 'CARD, MOBILE, CASH, PREPAID, TRANSFER, STAFF_CARD (deferred staff meal settlement), OTHER';
COMMENT ON COLUMN olap.fact_pos_sales.receipts IS 'Receipts with the item [unit: receipt]';
COMMENT ON COLUMN olap.fact_pos_sales.items_sold IS 'Units sold [unit: unit]';
COMMENT ON COLUMN olap.fact_pos_sales.gross_amount_local IS 'List price x units [unit: KRW]';
COMMENT ON COLUMN olap.fact_pos_sales.discount_local IS 'Discounts and event items [unit: KRW]';
COMMENT ON COLUMN olap.fact_pos_sales.net_amount_local IS 'Gross - discount [unit: KRW]';
COMMENT ON COLUMN olap.fact_pos_sales.net_amount_usd IS 'Net amount in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_pos_sales.vat_treatment IS 'Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line';
COMMENT ON COLUMN olap.fact_pos_sales.vat_amount_local IS 'Value added tax contained in the net amount (menu prices include it) [unit: local currency]';
COMMENT ON COLUMN olap.fact_pos_sales.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_pos_sales.holder_party_key IS 'Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads';
COMMENT ON COLUMN olap.fact_pos_sales.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_pos_sales.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_pos_sales.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_pos_sales.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_pos_sales.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_store_stock IS 'FACT-034. Grain: One daily stock line per store and item (own product or purchased ingredient)';
COMMENT ON COLUMN olap.fact_store_stock.store_stock_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_store_stock.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_store_stock.store_key IS 'Store';
COMMENT ON COLUMN olap.fact_store_stock.product_key IS 'Own product (sprouts, eggs, kimchi, sauce, bread)';
COMMENT ON COLUMN olap.fact_store_stock.material_key IS 'Purchased ingredient';
COMMENT ON COLUMN olap.fact_store_stock.opening_qty IS 'Stock at start of day [unit: by unit]';
COMMENT ON COLUMN olap.fact_store_stock.delivered_qty IS 'Delivered by the logistics center (stores do not order on their own) [unit: by unit]';
COMMENT ON COLUMN olap.fact_store_stock.used_qty IS 'Used = POS units x recipe quantity (back-calculated) [unit: by unit]';
COMMENT ON COLUMN olap.fact_store_stock.waste_qty IS 'Wasted in the store [unit: by unit]';
COMMENT ON COLUMN olap.fact_store_stock.returned_feed_qty IS 'Leftover sprouts sent back as poultry feed [unit: by unit]';
COMMENT ON COLUMN olap.fact_store_stock.closing_qty IS 'Counted stock at closing [unit: by unit]';
COMMENT ON COLUMN olap.fact_store_stock.unit IS 'Unit';
COMMENT ON COLUMN olap.fact_store_stock.count_variance IS 'Counted - (opening + delivered - used - waste - returned) [unit: by unit]';
COMMENT ON COLUMN olap.fact_store_stock.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_store_stock.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_store_stock.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_store_stock.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_store_stock.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_store_stock.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_flock_daily IS 'FACT-035. Grain: One day of one flock in one poultry house';
COMMENT ON COLUMN olap.fact_flock_daily.flock_daily_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_flock_daily.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_flock_daily.house_key IS 'Poultry house';
COMMENT ON COLUMN olap.fact_flock_daily.flock_key IS 'Flock';
COMMENT ON COLUMN olap.fact_flock_daily.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_flock_daily.birds_start IS 'Birds at start of day [unit: bird]';
COMMENT ON COLUMN olap.fact_flock_daily.mortality IS 'Birds died [unit: bird]';
COMMENT ON COLUMN olap.fact_flock_daily.culled IS 'Birds culled [unit: bird]';
COMMENT ON COLUMN olap.fact_flock_daily.birds_end IS 'Birds at end of day [unit: bird]';
COMMENT ON COLUMN olap.fact_flock_daily.eggs_collected IS 'Eggs collected from nests (collection 10:00) [unit: egg]';
COMMENT ON COLUMN olap.fact_flock_daily.floor_eggs IS 'Eggs laid on the floor [unit: egg]';
COMMENT ON COLUMN olap.fact_flock_daily.feed_kg IS 'Purchased feed given (one afternoon feeding) [unit: kg]';
COMMENT ON COLUMN olap.fact_flock_daily.sprout_feed_kg IS 'Unsold or under-grown sprouts fed [unit: kg]';
COMMENT ON COLUMN olap.fact_flock_daily.water_l IS 'Water drunk [unit: L]';
COMMENT ON COLUMN olap.fact_flock_daily.range_hours IS 'Hours on the free range (0 in an avian influenza special period) [unit: h]';
COMMENT ON COLUMN olap.fact_flock_daily.house_temp_avg_c IS 'Average house temperature [unit: degC]';
COMMENT ON COLUMN olap.fact_flock_daily.range_status IS 'FREE_RANGE or HOUSED (avian influenza special period)';
COMMENT ON COLUMN olap.fact_flock_daily.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_flock_daily.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_flock_daily.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_flock_daily.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_flock_daily.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_flock_daily.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_egg_lot IS 'FACT-036. Grain: One daily egg lot per poultry farm, graded and sent through the production company to Korea';
COMMENT ON COLUMN olap.fact_egg_lot.egg_lot_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_egg_lot.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_egg_lot.egg_lot_id IS 'Egg lot identifier';
COMMENT ON COLUMN olap.fact_egg_lot.site_key IS 'Poultry farm';
COMMENT ON COLUMN olap.fact_egg_lot.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_egg_lot.product_key IS 'Egg product';
COMMENT ON COLUMN olap.fact_egg_lot.eggs_graded IS 'Eggs graded [unit: egg]';
COMMENT ON COLUMN olap.fact_egg_lot.eggs_grade_a IS 'Grade A eggs [unit: egg]';
COMMENT ON COLUMN olap.fact_egg_lot.eggs_rejected IS 'Cracked, dirty or floor eggs rejected [unit: egg]';
COMMENT ON COLUMN olap.fact_egg_lot.eggs_to_korea IS 'Eggs sent to Saessak Holdings Korea [unit: egg]';
COMMENT ON COLUMN olap.fact_egg_lot.shell_code IS 'Housing code printed on the shell; 1 = free range';
COMMENT ON COLUMN olap.fact_egg_lot.range_label IS 'Pack label in an avian influenza special period (housed, code 1 kept)';
COMMENT ON COLUMN olap.fact_egg_lot.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_egg_lot.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_egg_lot.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_egg_lot.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_egg_lot.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_egg_lot.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_residue_transfer IS 'FACT-037. Grain: One transfer of a residue inside the resource loop (spent substrate, manure, leftover sprouts)';
COMMENT ON COLUMN olap.fact_residue_transfer.residue_transfer_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_residue_transfer.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_residue_transfer.transfer_ts IS 'Transfer time';
COMMENT ON COLUMN olap.fact_residue_transfer.transfer_id IS 'Transfer identifier';
COMMENT ON COLUMN olap.fact_residue_transfer.from_site_key IS 'Site it comes from';
COMMENT ON COLUMN olap.fact_residue_transfer.to_site_key IS 'Site it goes to';
COMMENT ON COLUMN olap.fact_residue_transfer.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_residue_transfer.residue_type IS 'SPENT_COCO, SPENT_PEAT_PERLITE, MANURE_BEDDING, LEFTOVER_SPROUT';
COMMENT ON COLUMN olap.fact_residue_transfer.purpose IS 'BEDDING, FEED, FERTILIZER_INPUT, ENERGY_INPUT';
COMMENT ON COLUMN olap.fact_residue_transfer.lot_key IS 'Production LOT the substrate or sprouts came from, if known';
COMMENT ON COLUMN olap.fact_residue_transfer.house_key IS 'Poultry house (bedding in, manure out)';
COMMENT ON COLUMN olap.fact_residue_transfer.weight_kg IS 'Weight moved [unit: kg]';
COMMENT ON COLUMN olap.fact_residue_transfer.crate_count IS 'Spent substrate crates emptied [unit: crate]';
COMMENT ON COLUMN olap.fact_residue_transfer.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_residue_transfer.holder_party_key IS 'Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads';
COMMENT ON COLUMN olap.fact_residue_transfer.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_residue_transfer.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_residue_transfer.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_residue_transfer.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_residue_transfer.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_residue_transfer.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_fertilizer_batch IS 'FACT-038. Grain: One fertilizer production batch at a hub fertilizer plant';
COMMENT ON COLUMN olap.fact_fertilizer_batch.fertilizer_batch_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_fertilizer_batch.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_fertilizer_batch.start_ts IS 'Batch start';
COMMENT ON COLUMN olap.fact_fertilizer_batch.fert_batch_id IS 'Batch identifier (printed on the bags)';
COMMENT ON COLUMN olap.fact_fertilizer_batch.site_key IS 'Fertilizer plant';
COMMENT ON COLUMN olap.fact_fertilizer_batch.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_fertilizer_batch.product_key IS 'Fertilizer product';
COMMENT ON COLUMN olap.fact_fertilizer_batch.manure_bedding_kg IS 'Manure with coco bedding used [unit: kg]';
COMMENT ON COLUMN olap.fact_fertilizer_batch.spent_coco_kg IS 'Spent coco peat used [unit: kg]';
COMMENT ON COLUMN olap.fact_fertilizer_batch.spent_peat_perlite_kg IS 'Spent CS peat moss and perlite used [unit: kg]';
COMMENT ON COLUMN olap.fact_fertilizer_batch.output_kg IS 'Fertilizer made [unit: kg]';
COMMENT ON COLUMN olap.fact_fertilizer_batch.bags_20kg IS '20 kg bags filled [unit: bag]';
COMMENT ON COLUMN olap.fact_fertilizer_batch.moisture_pct IS 'Moisture of the product [unit: %]';
COMMENT ON COLUMN olap.fact_fertilizer_batch.nitrogen_pct IS 'Total nitrogen (PLACEHOLDER until lab results) [unit: %]';
COMMENT ON COLUMN olap.fact_fertilizer_batch.quality_result IS 'PASS or HOLD';
COMMENT ON COLUMN olap.fact_fertilizer_batch.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_fertilizer_batch.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_fertilizer_batch.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_fertilizer_batch.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_fertilizer_batch.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_fertilizer_batch.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_lc_task IS 'FACT-039. Grain: One warehouse task at a logistics center: receive, put away, pick, stage or load';
COMMENT ON COLUMN olap.fact_lc_task.lc_task_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_lc_task.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_lc_task.task_id IS 'Task identifier';
COMMENT ON COLUMN olap.fact_lc_task.warehouse_key IS 'Logistics center';
COMMENT ON COLUMN olap.fact_lc_task.from_location_key IS 'Zone or slot the goods leave';
COMMENT ON COLUMN olap.fact_lc_task.to_location_key IS 'Zone or slot the goods go to';
COMMENT ON COLUMN olap.fact_lc_task.wave_key IS 'Delivery wave (pick, stage and load tasks)';
COMMENT ON COLUMN olap.fact_lc_task.task_type IS 'RECEIVE, PUTAWAY, PICK, STAGE, LOAD';
COMMENT ON COLUMN olap.fact_lc_task.product_key IS 'Own product';
COMMENT ON COLUMN olap.fact_lc_task.material_key IS 'Purchased ingredient';
COMMENT ON COLUMN olap.fact_lc_task.lot_key IS 'Production LOT (from the box barcode)';
COMMENT ON COLUMN olap.fact_lc_task.to_site_key IS 'Store, kitchen or customer site the pick is for';
COMMENT ON COLUMN olap.fact_lc_task.customer_key IS 'Customer the pick is for';
COMMENT ON COLUMN olap.fact_lc_task.executor_type IS 'PERSON or AMR';
COMMENT ON COLUMN olap.fact_lc_task.equipment_key IS 'AMR or lift that did the task';
COMMENT ON COLUMN olap.fact_lc_task.employee_key IS 'Person who did or checked the task';
COMMENT ON COLUMN olap.fact_lc_task.decision_id IS 'AI decision that assigned the task, if any';
COMMENT ON COLUMN olap.fact_lc_task.start_ts IS 'Task start';
COMMENT ON COLUMN olap.fact_lc_task.end_ts IS 'Task end';
COMMENT ON COLUMN olap.fact_lc_task.quantity IS 'Quantity handled [unit: by unit]';
COMMENT ON COLUMN olap.fact_lc_task.unit IS 'box, kg, each, tray';
COMMENT ON COLUMN olap.fact_lc_task.duration_min IS 'End - start [unit: min]';
COMMENT ON COLUMN olap.fact_lc_task.zone_temp_c IS 'Zone temperature during the task [unit: degC]';
COMMENT ON COLUMN olap.fact_lc_task.result_code IS 'OK, SHORT (less than asked), DAMAGED, BLOCKED (safety stop)';
COMMENT ON COLUMN olap.fact_lc_task.order_id IS 'Order line the task serves when it serves one line; empty for a batch pick across the wave';
COMMENT ON COLUMN olap.fact_lc_task.order_line_no IS 'Line of that order';
COMMENT ON COLUMN olap.fact_lc_task.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_lc_task.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_lc_task.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_lc_task.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_lc_task.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_lc_task.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_lc_task.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_delivery_wave_run IS 'FACT-040. Grain: One run of one delivery wave on one day: plan against actual';
COMMENT ON COLUMN olap.fact_delivery_wave_run.delivery_wave_run_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_delivery_wave_run.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_delivery_wave_run.wave_key IS 'Delivery wave';
COMMENT ON COLUMN olap.fact_delivery_wave_run.warehouse_key IS 'Logistics center';
COMMENT ON COLUMN olap.fact_delivery_wave_run.service_area_key IS 'Service area';
COMMENT ON COLUMN olap.fact_delivery_wave_run.planned_stops IS 'Stops in the plan [unit: stop]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.actual_stops IS 'Stops served [unit: stop]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.order_lines IS 'Order lines in the wave [unit: line]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.short_lines IS 'Lines picked short [unit: line]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.fill_rate_pct IS 'Quantity shipped over quantity ordered [unit: %]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.vehicles_used IS 'Vehicles that left [unit: vehicle]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.pick_tasks_amr IS 'Pick tasks done by AMR [unit: task]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.pick_tasks_person IS 'Pick tasks done by people [unit: task]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.pick_end_ts IS 'Last pick finished';
COMMENT ON COLUMN olap.fact_delivery_wave_run.dispatch_ts IS 'Last vehicle left';
COMMENT ON COLUMN olap.fact_delivery_wave_run.last_arrival_ts IS 'Last stop reached';
COMMENT ON COLUMN olap.fact_delivery_wave_run.on_time_pct IS 'Stops reached by the latest arrival time [unit: %]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.weight_kg IS 'Weight shipped in the wave [unit: kg]';
COMMENT ON COLUMN olap.fact_delivery_wave_run.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_delivery_wave_run.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_delivery_wave_run.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_delivery_wave_run.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_delivery_wave_run.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_delivery_wave_run.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_reservation IS 'FACT-041. Grain: One reserved menu item of one store or buffet reservation; a change closes the line and opens a new one';
COMMENT ON COLUMN olap.fact_reservation.reservation_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_reservation.date_key IS 'Visit date';
COMMENT ON COLUMN olap.fact_reservation.reservation_id IS 'Reservation identifier; the buyer name and phone stay on the order and customer server';
COMMENT ON COLUMN olap.fact_reservation.line_no IS 'Line number';
COMMENT ON COLUMN olap.fact_reservation.store_key IS 'Store or buffet visited';
COMMENT ON COLUMN olap.fact_reservation.menu_item_key IS 'Menu item reserved; empty when only seats are reserved';
COMMENT ON COLUMN olap.fact_reservation.legal_entity_key IS 'Selling entity';
COMMENT ON COLUMN olap.fact_reservation.reservation_type IS 'BUFFET, PREMIUM';
COMMENT ON COLUMN olap.fact_reservation.booking_channel IS 'HOMEPAGE, PHONE, STORE';
COMMENT ON COLUMN olap.fact_reservation.seat_type IS 'HALL (tables for 2 or 4), ROOM_8, ROOM_10, ROOM_20, COMBINED (joined rooms)';
COMMENT ON COLUMN olap.fact_reservation.visit_ts IS 'Reserved visit time';
COMMENT ON COLUMN olap.fact_reservation.booked_ts IS 'Time the reservation was confirmed';
COMMENT ON COLUMN olap.fact_reservation.cancelled_ts IS 'Time it was cancelled or changed; empty if not';
COMMENT ON COLUMN olap.fact_reservation.arrived_ts IS 'Time the guests arrived; empty if not';
COMMENT ON COLUMN olap.fact_reservation.reservation_status IS 'BOOKED, ARRIVED, NO_SHOW, CANCELLED, CHANGED (replaced by a new line)';
COMMENT ON COLUMN olap.fact_reservation.covers_booked IS 'Guests reserved [unit: person]';
COMMENT ON COLUMN olap.fact_reservation.covers_arrived IS 'Guests who came [unit: person]';
COMMENT ON COLUMN olap.fact_reservation.prepaid_amount_local IS 'Amount paid in advance; 0 when the guest pays at the till [unit: KRW]';
COMMENT ON COLUMN olap.fact_reservation.refund_amount_local IS 'Amount refunded after a cancellation or no-show [unit: KRW]';
COMMENT ON COLUMN olap.fact_reservation.payment_provider IS 'Payment provider of the advance payment; empty if none';
COMMENT ON COLUMN olap.fact_reservation.payment_key IS 'Transaction key returned by the payment provider; empty if none';
COMMENT ON COLUMN olap.fact_reservation.payment_status IS 'Not required, ready, approved, cancelled, refunded';
COMMENT ON COLUMN olap.fact_reservation.till_order_no IS 'Order number at the store till for this visit, when matched; empty for the prepaid buffet';
COMMENT ON COLUMN olap.fact_reservation.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_reservation.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_reservation.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_reservation.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_reservation.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_reservation.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_seed_purchase_order IS 'FACT-042. Grain: One seed purchase order for one variety at one hub, from order request to receipt; the buyer approves, one order can have several receipts (FACT-024)';
COMMENT ON COLUMN olap.fact_seed_purchase_order.seed_purchase_order_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_seed_purchase_order.date_key IS 'Order request date';
COMMENT ON COLUMN olap.fact_seed_purchase_order.seed_order_id IS 'Seed purchase order identifier';
COMMENT ON COLUMN olap.fact_seed_purchase_order.location_key IS 'Hub the seed is delivered to';
COMMENT ON COLUMN olap.fact_seed_purchase_order.variety_key IS 'Variety ordered';
COMMENT ON COLUMN olap.fact_seed_purchase_order.supplier_key IS 'Seed supplier';
COMMENT ON COLUMN olap.fact_seed_purchase_order.seed_lot_key IS 'Seed lot received against the order; empty until it arrives';
COMMENT ON COLUMN olap.fact_seed_purchase_order.requester_key IS 'Person who requested the order; empty when the rule raised it';
COMMENT ON COLUMN olap.fact_seed_purchase_order.approver_key IS 'Buyer who approved the order';
COMMENT ON COLUMN olap.fact_seed_purchase_order.decision_id IS 'AI proposal behind the order (type PO_REORDER); empty when a rule or a person raised it';
COMMENT ON COLUMN olap.fact_seed_purchase_order.order_type IS 'STOCK (normal lead time), EXPEDITE (stock too low to wait the normal lead time)';
COMMENT ON COLUMN olap.fact_seed_purchase_order.order_status IS 'REQUESTED, APPROVED, ORDERED, PART_RECEIVED, RECEIVED, REJECTED (by the buyer), CANCELLED';
COMMENT ON COLUMN olap.fact_seed_purchase_order.requested_ts IS 'Time the order was requested';
COMMENT ON COLUMN olap.fact_seed_purchase_order.approved_ts IS 'Time the buyer approved it; empty while waiting';
COMMENT ON COLUMN olap.fact_seed_purchase_order.ordered_ts IS 'Time the order was placed with the supplier';
COMMENT ON COLUMN olap.fact_seed_purchase_order.needed_date IS 'First sowing day the seed is needed for';
COMMENT ON COLUMN olap.fact_seed_purchase_order.due_date IS 'Delivery date agreed with the supplier';
COMMENT ON COLUMN olap.fact_seed_purchase_order.received_ts IS 'Time of the last receipt; empty until it arrives';
COMMENT ON COLUMN olap.fact_seed_purchase_order.forecast_use_kg IS 'Seed the sowing plan needs over the days the order covers [unit: kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.cover_days IS 'Sowing days the order covers [unit: day]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.on_hand_kg IS 'Usable stock of the variety for those days when the order was requested [unit: kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.on_order_kg IS 'Quantity already ordered and not yet received [unit: kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.reorder_point_kg IS 'Stock level that triggers an order: use over the lead time and the safety days [unit: kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.proposed_qty_kg IS 'Quantity proposed by the rule or the AI [unit: kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.ordered_qty_kg IS 'Quantity the buyer approved and ordered [unit: kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.received_qty_kg IS 'Quantity received so far (sum of the receipts) [unit: kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.lead_time_days IS 'Days from order to delivery agreed with the supplier [unit: day]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.unit_price_local IS 'Agreed price; empty until a supplier quote exists [unit: local currency per kg]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.currency_code IS 'Currency of the price; empty until a supplier quote exists';
COMMENT ON COLUMN olap.fact_seed_purchase_order.amount_usd IS 'Order amount; empty until a supplier quote exists [unit: USD]';
COMMENT ON COLUMN olap.fact_seed_purchase_order.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_seed_purchase_order.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_seed_purchase_order.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_seed_purchase_order.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_seed_purchase_order.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_seed_purchase_order.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_seed_purchase_order.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_labor_cost IS 'FACT-043. Grain: One month of one labour cost group in one organization unit; never one person';
COMMENT ON COLUMN olap.fact_labor_cost.labor_cost_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_labor_cost.date_key IS 'Last day of the period';
COMMENT ON COLUMN olap.fact_labor_cost.labor_cost_id IS 'Labour cost line identifier';
COMMENT ON COLUMN olap.fact_labor_cost.legal_entity_key IS 'Employer';
COMMENT ON COLUMN olap.fact_labor_cost.charged_entity_key IS 'Entity that bears the cost in the end, when the employer charges it on (service charge, FACT-020)';
COMMENT ON COLUMN olap.fact_labor_cost.location_key IS 'Hub; empty for country and group staff';
COMMENT ON COLUMN olap.fact_labor_cost.org_unit_key IS 'Organization unit';
COMMENT ON COLUMN olap.fact_labor_cost.labor_cost_group_key IS 'Labour cost group';
COMMENT ON COLUMN olap.fact_labor_cost.cost_category_key IS 'Cost category the line is posted to';
COMMENT ON COLUMN olap.fact_labor_cost.amount_basis IS 'PLAN (staffing plan) or PAYROLL (total sent by the finance server)';
COMMENT ON COLUMN olap.fact_labor_cost.headcount_fte IS 'People in full-time equivalents [unit: person]';
COMMENT ON COLUMN olap.fact_labor_cost.paid_hours IS 'Hours paid, when the time system reports them [unit: hour]';
COMMENT ON COLUMN olap.fact_labor_cost.base_pay_local IS 'Salaries and wages of the group; empty for a plan total [unit: local currency]';
COMMENT ON COLUMN olap.fact_labor_cost.bonus_local IS 'Holiday and performance bonuses; empty for a plan total [unit: local currency]';
COMMENT ON COLUMN olap.fact_labor_cost.holiday_work_local IS 'Public holiday and overtime allowances; empty for a plan total [unit: local currency]';
COMMENT ON COLUMN olap.fact_labor_cost.social_insurance_local IS 'Employer share of social insurance; empty for a plan total [unit: local currency]';
COMMENT ON COLUMN olap.fact_labor_cost.severance_local IS 'Severance provision; empty for a plan total [unit: local currency]';
COMMENT ON COLUMN olap.fact_labor_cost.amount_local IS 'Total labour cost of the group [unit: local currency]';
COMMENT ON COLUMN olap.fact_labor_cost.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_labor_cost.amount_usd IS 'Total labour cost in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_labor_cost.is_small_group IS 'Fewer than 5 people: shown only merged with another group, so that no salary can be worked out (limit is PLACEHOLDER)';
COMMENT ON COLUMN olap.fact_labor_cost.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_labor_cost.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_labor_cost.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_labor_cost.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_labor_cost.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_labor_cost.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_labor_cost.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_funding IS 'FACT-044. Grain: One movement of funds into the group or between its entities, by funding stage; totals only, no investor is named';
COMMENT ON COLUMN olap.fact_funding.funding_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_funding.date_key IS 'Value date';
COMMENT ON COLUMN olap.fact_funding.funding_id IS 'Funding movement identifier';
COMMENT ON COLUMN olap.fact_funding.funding_stage_key IS 'Funding stage';
COMMENT ON COLUMN olap.fact_funding.receiving_entity_key IS 'Entity that receives the money';
COMMENT ON COLUMN olap.fact_funding.paying_entity_key IS 'Group entity that pays; empty when the money comes from outside the group';
COMMENT ON COLUMN olap.fact_funding.funding_type IS 'EQUITY, GROUP_EQUITY, GROUP_LOAN, BANK_LOAN, REPAYMENT';
COMMENT ON COLUMN olap.fact_funding.entry_type IS 'PLANNED, COMMITTED, RECEIVED';
COMMENT ON COLUMN olap.fact_funding.amount_local IS 'Amount; a repayment is negative [unit: local currency]';
COMMENT ON COLUMN olap.fact_funding.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_funding.fx_rate_to_usd IS 'Exchange rate used [unit: rate]';
COMMENT ON COLUMN olap.fact_funding.amount_usd IS 'Amount in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_funding.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_funding.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_funding.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_funding.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_funding.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_funding.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_funding.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_fund_use IS 'FACT-045. Grain: One budget, commitment or payment line of a funding stage';
COMMENT ON COLUMN olap.fact_fund_use.fund_use_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_fund_use.date_key IS 'Budget, contract or payment date';
COMMENT ON COLUMN olap.fact_fund_use.fund_use_id IS 'Fund use identifier';
COMMENT ON COLUMN olap.fact_fund_use.funding_stage_key IS 'Funding stage that pays';
COMMENT ON COLUMN olap.fact_fund_use.legal_entity_key IS 'Entity that spends';
COMMENT ON COLUMN olap.fact_fund_use.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_fund_use.site_key IS 'Site';
COMMENT ON COLUMN olap.fact_fund_use.asset_key IS 'Asset the spending builds or buys; empty for running costs';
COMMENT ON COLUMN olap.fact_fund_use.supplier_key IS 'Supplier or contractor';
COMMENT ON COLUMN olap.fact_fund_use.account_key IS 'Management account';
COMMENT ON COLUMN olap.fact_fund_use.entry_type IS 'BUDGET, COMMITTED (contract signed), PAID';
COMMENT ON COLUMN olap.fact_fund_use.use_type IS 'LAND, DESIGN, PERMIT, CONSTRUCTION, EQUIPMENT, PILOT, OPERATION';
COMMENT ON COLUMN olap.fact_fund_use.budget_version IS 'Budget version; earlier versions are kept';
COMMENT ON COLUMN olap.fact_fund_use.amount_local IS 'Amount without value added tax [unit: local currency]';
COMMENT ON COLUMN olap.fact_fund_use.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_fund_use.fx_rate_to_usd IS 'Exchange rate used [unit: rate]';
COMMENT ON COLUMN olap.fact_fund_use.amount_usd IS 'Amount in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_fund_use.vat_treatment IS 'Value added tax: TAXABLE, ZERO_RATED, EXEMPT; empty until the tax accountant has classified the line';
COMMENT ON COLUMN olap.fact_fund_use.vat_amount_local IS 'Value added tax paid on top of the amount (input tax) [unit: local currency]';
COMMENT ON COLUMN olap.fact_fund_use.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_fund_use.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_fund_use.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_fund_use.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_fund_use.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_fund_use.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_fund_use.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_asset_balance IS 'FACT-046. Grain: One asset at one month end';
COMMENT ON COLUMN olap.fact_asset_balance.asset_balance_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_asset_balance.date_key IS 'Last day of the period';
COMMENT ON COLUMN olap.fact_asset_balance.asset_key IS 'Asset';
COMMENT ON COLUMN olap.fact_asset_balance.legal_entity_key IS 'Owner';
COMMENT ON COLUMN olap.fact_asset_balance.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_asset_balance.acquisition_cost_local IS 'Cost of the asset at the period end [unit: local currency]';
COMMENT ON COLUMN olap.fact_asset_balance.additions_local IS 'Cost added in the period [unit: local currency]';
COMMENT ON COLUMN olap.fact_asset_balance.depreciation_local IS 'Depreciation of the period [unit: local currency]';
COMMENT ON COLUMN olap.fact_asset_balance.accumulated_depreciation_local IS 'Depreciation since the start of service [unit: local currency]';
COMMENT ON COLUMN olap.fact_asset_balance.book_value_local IS 'Cost minus accumulated depreciation [unit: local currency]';
COMMENT ON COLUMN olap.fact_asset_balance.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_asset_balance.depreciation_usd IS 'Depreciation of the period in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_asset_balance.book_value_usd IS 'Book value in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_asset_balance.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_asset_balance.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_asset_balance.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_asset_balance.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_asset_balance.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_asset_balance.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_management_account IS 'FACT-047. Grain: One management account of one entity, division (and hub) in one month, as closed on the platform';
COMMENT ON COLUMN olap.fact_management_account.management_account_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_management_account.date_key IS 'Last day of the period';
COMMENT ON COLUMN olap.fact_management_account.legal_entity_key IS 'Entity';
COMMENT ON COLUMN olap.fact_management_account.location_key IS 'Hub; empty for country and group amounts';
COMMENT ON COLUMN olap.fact_management_account.account_key IS 'Management account';
COMMENT ON COLUMN olap.fact_management_account.business_division IS 'Division within the entity: one set of books per entity, results by division. Farming corporation: CROPS, LIVESTOCK, FERTILIZER, SHARED. Saessak Holdings Korea: DISTRIBUTION, STORES, FOOD_PROCESSING, SHARED';
COMMENT ON COLUMN olap.fact_management_account.close_version IS 'Version of the monthly close; earlier versions are kept';
COMMENT ON COLUMN olap.fact_management_account.close_status IS 'OPEN, CLOSED, CORRECTED';
COMMENT ON COLUMN olap.fact_management_account.closed_ts IS 'Time the month was closed';
COMMENT ON COLUMN olap.fact_management_account.amount_local IS 'Amount of the month, added up from the source facts of the account [unit: local currency]';
COMMENT ON COLUMN olap.fact_management_account.balance_local IS 'Balance at the month end (balance sheet accounts only) [unit: local currency]';
COMMENT ON COLUMN olap.fact_management_account.budget_local IS 'Budget of the month [unit: local currency]';
COMMENT ON COLUMN olap.fact_management_account.currency_code IS 'Currency';
COMMENT ON COLUMN olap.fact_management_account.amount_usd IS 'Amount of the month in USD [unit: USD]';
COMMENT ON COLUMN olap.fact_management_account.external_amount_local IS 'Amount of the same account in the statutory books; empty until the tax accountant returns them [unit: local currency]';
COMMENT ON COLUMN olap.fact_management_account.external_difference_local IS 'Statutory amount minus platform amount [unit: local currency]';
COMMENT ON COLUMN olap.fact_management_account.reconciliation_status IS 'NOT_COMPARED, MATCHED, EXPLAINED (known difference, for example tax depreciation), OPEN';
COMMENT ON COLUMN olap.fact_management_account.difference_reason IS 'Why the two amounts differ';
COMMENT ON COLUMN olap.fact_management_account.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_management_account.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_management_account.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_management_account.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_management_account.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_management_account.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_production_request IS 'FACT-048. Grain: One request of Saessak Holdings Korea to one farming corporation for one variety, needed date and version';
COMMENT ON COLUMN olap.fact_production_request.production_request_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_production_request.date_key IS 'Date of the request';
COMMENT ON COLUMN olap.fact_production_request.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_production_request.request_id IS 'Request identifier';
COMMENT ON COLUMN olap.fact_production_request.request_version IS 'Version; earlier versions are kept';
COMMENT ON COLUMN olap.fact_production_request.location_key IS 'Hub asked to produce';
COMMENT ON COLUMN olap.fact_production_request.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_production_request.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_production_request.needed_date IS 'Date the produce is needed';
COMMENT ON COLUMN olap.fact_production_request.requested_kg IS 'Weight needed. The request names no customer, order, price or forecast [unit: kg]';
COMMENT ON COLUMN olap.fact_production_request.accepted_kg IS 'Weight the farming corporation expects to deliver from its plan, never more than requested; its answer to the request [unit: kg]';
COMMENT ON COLUMN olap.fact_production_request.request_status IS 'OPEN, ACCEPTED, PARTLY, DECLINED, REPLACED';
COMMENT ON COLUMN olap.fact_production_request.answered_ts IS 'Time of the answer';
COMMENT ON COLUMN olap.fact_production_request.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_production_request.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_production_request.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_production_request.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_production_request.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_production_request.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_production_request.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_production_supply IS 'FACT-049. Grain: One product LOT handed over by a farming corporation to the logistics center';
COMMENT ON COLUMN olap.fact_production_supply.production_supply_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_production_supply.date_key IS 'Date of the handover';
COMMENT ON COLUMN olap.fact_production_supply.supply_id IS 'Handover identifier';
COMMENT ON COLUMN olap.fact_production_supply.request_id IS 'Production request it answers (FACT-048)';
COMMENT ON COLUMN olap.fact_production_supply.location_key IS 'Hub that grew it';
COMMENT ON COLUMN olap.fact_production_supply.variety_key IS 'Variety';
COMMENT ON COLUMN olap.fact_production_supply.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_production_supply.product_lot_key IS 'Product LOT';
COMMENT ON COLUMN olap.fact_production_supply.grade_key IS 'Quality grade: the lowest grade of the production LOTs in it';
COMMENT ON COLUMN olap.fact_production_supply.planned_kg IS 'Weight planned at sowing for the LOTs in it [unit: kg]';
COMMENT ON COLUMN olap.fact_production_supply.harvested_kg IS 'Weight harvested [unit: kg]';
COMMENT ON COLUMN olap.fact_production_supply.packed_kg IS 'Weight packed [unit: kg]';
COMMENT ON COLUMN olap.fact_production_supply.rejected_kg IS 'Harvested minus packed [unit: kg]';
COMMENT ON COLUMN olap.fact_production_supply.boxes_handed_over IS 'Boxes the farming corporation scanned out [unit: box]';
COMMENT ON COLUMN olap.fact_production_supply.handover_ts IS 'Time handed over';
COMMENT ON COLUMN olap.fact_production_supply.boxes_accepted IS 'Boxes the logistics center scanned in; Saessak Holdings Korea answers for this count [unit: box]';
COMMENT ON COLUMN olap.fact_production_supply.accepted_ts IS 'Time accepted';
COMMENT ON COLUMN olap.fact_production_supply.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_production_supply.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_production_supply.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_production_supply.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_production_supply.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_production_supply.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_production_supply.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_box_content IS 'FACT-050. Grain: One harvest unit in one box';
COMMENT ON COLUMN olap.fact_box_content.box_content_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_box_content.date_key IS 'Packing date';
COMMENT ON COLUMN olap.fact_box_content.packed_ts IS 'Time packed';
COMMENT ON COLUMN olap.fact_box_content.location_key IS 'Hub that packed it';
COMMENT ON COLUMN olap.fact_box_content.box_id IS 'Box number on the label: product LOT and serial number';
COMMENT ON COLUMN olap.fact_box_content.harvest_unit_id IS 'Harvest unit in the box (FACT-009)';
COMMENT ON COLUMN olap.fact_box_content.position_key IS 'Shaft it came from';
COMMENT ON COLUMN olap.fact_box_content.lot_key IS 'Production LOT';
COMMENT ON COLUMN olap.fact_box_content.product_lot_key IS 'Product LOT';
COMMENT ON COLUMN olap.fact_box_content.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_box_content.weight_kg IS 'Weight of this harvest unit in the box [unit: kg]';
COMMENT ON COLUMN olap.fact_box_content.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_box_content.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_box_content.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_box_content.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_box_content.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_box_content.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_box_scan IS 'FACT-051. Grain: One scan of one box at one step';
COMMENT ON COLUMN olap.fact_box_scan.box_scan_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_box_scan.date_key IS 'Date of the scan';
COMMENT ON COLUMN olap.fact_box_scan.scan_id IS 'Scan number made on the device; a repeat is ignored';
COMMENT ON COLUMN olap.fact_box_scan.box_id IS 'Box number on the label';
COMMENT ON COLUMN olap.fact_box_scan.scan_step IS 'PACK, CENTER_IN, LOAD, HANDOVER, RECEIVE, OPEN, LEFTOVER or RETURN. PACK is the scan of the farming corporation, CENTER_IN that of the logistics center';
COMMENT ON COLUMN olap.fact_box_scan.scan_ts IS 'Time on the device';
COMMENT ON COLUMN olap.fact_box_scan.received_ts IS 'Time at the platform';
COMMENT ON COLUMN olap.fact_box_scan.location_key IS 'Hub whose center or store made the scan';
COMMENT ON COLUMN olap.fact_box_scan.product_lot_key IS 'Product LOT';
COMMENT ON COLUMN olap.fact_box_scan.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_box_scan.lot_key IS 'Main production LOT';
COMMENT ON COLUMN olap.fact_box_scan.trip_id IS 'Trip (FACT-058)';
COMMENT ON COLUMN olap.fact_box_scan.shipment_id IS 'Stop (FACT-012); empty for an extra box';
COMMENT ON COLUMN olap.fact_box_scan.order_id IS 'Order (FACT-013)';
COMMENT ON COLUMN olap.fact_box_scan.order_line_no IS 'Line of that order';
COMMENT ON COLUMN olap.fact_box_scan.transfer_id IS 'Transfer between hubs (FACT-019)';
COMMENT ON COLUMN olap.fact_box_scan.warehouse_key IS 'Warehouse of the scan';
COMMENT ON COLUMN olap.fact_box_scan.site_key IS 'Site of the scan';
COMMENT ON COLUMN olap.fact_box_scan.store_key IS 'Store of the scan';
COMMENT ON COLUMN olap.fact_box_scan.vehicle_key IS 'Vehicle';
COMMENT ON COLUMN olap.fact_box_scan.wave_key IS 'Delivery wave';
COMMENT ON COLUMN olap.fact_box_scan.employee_key IS 'Who scanned (role-limited)';
COMMENT ON COLUMN olap.fact_box_scan.device_id IS 'Device';
COMMENT ON COLUMN olap.fact_box_scan.input_method IS 'SCANNER, CAMERA or MANUAL';
COMMENT ON COLUMN olap.fact_box_scan.condition_code IS 'OK, DAMAGED, WARM or WRONG_ITEM';
COMMENT ON COLUMN olap.fact_box_scan.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_box_scan.holder_party_key IS 'Party that has the goods, or acts, for the owner; empty when that is the owner. The holder writes, the owner reads';
COMMENT ON COLUMN olap.fact_box_scan.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_box_scan.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_box_scan.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_box_scan.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_box_scan.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_box_scan.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_delivery_case IS 'FACT-052. Grain: One difference between two counts, from opening to closing';
COMMENT ON COLUMN olap.fact_delivery_case.delivery_case_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_delivery_case.date_key IS 'Date opened';
COMMENT ON COLUMN olap.fact_delivery_case.case_id IS 'Case number';
COMMENT ON COLUMN olap.fact_delivery_case.from_location_key IS 'Hub that sent';
COMMENT ON COLUMN olap.fact_delivery_case.to_location_key IS 'Hub that receives; the same for a store delivery';
COMMENT ON COLUMN olap.fact_delivery_case.shipment_id IS 'Stop (FACT-012)';
COMMENT ON COLUMN olap.fact_delivery_case.order_id IS 'Order (FACT-013)';
COMMENT ON COLUMN olap.fact_delivery_case.order_line_no IS 'Line of that order';
COMMENT ON COLUMN olap.fact_delivery_case.box_id IS 'The box; empty when it was never loaded';
COMMENT ON COLUMN olap.fact_delivery_case.product_lot_key IS 'Product LOT, when known';
COMMENT ON COLUMN olap.fact_delivery_case.gap_step IS 'PRODUCTION, PACKING, CENTER_IN, LOADING, TRANSIT, HANDOVER, CONDITION or EXTRA';
COMMENT ON COLUMN olap.fact_delivery_case.quantity_boxes IS 'Boxes missing, extra or refused [unit: box]';
COMMENT ON COLUMN olap.fact_delivery_case.opened_ts IS 'Time opened';
COMMENT ON COLUMN olap.fact_delivery_case.due_ts IS 'Time it has to be closed';
COMMENT ON COLUMN olap.fact_delivery_case.closed_ts IS 'Time closed';
COMMENT ON COLUMN olap.fact_delivery_case.case_status IS 'OPEN, CHECKING, LEAD or CLOSED';
COMMENT ON COLUMN olap.fact_delivery_case.cause_code IS 'Cause found (document 16)';
COMMENT ON COLUMN olap.fact_delivery_case.linked_case_id IS 'Missing box matched with an extra one elsewhere';
COMMENT ON COLUMN olap.fact_delivery_case.closed_by_key IS 'Who closed it';
COMMENT ON COLUMN olap.fact_delivery_case.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_delivery_case.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_delivery_case.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_delivery_case.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_delivery_case.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_delivery_case.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_delivery_case.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_delivery_receipt IS 'FACT-053. Grain: One signature or confirmation of one shipment at its stop; it ends the delivery';
COMMENT ON COLUMN olap.fact_delivery_receipt.delivery_receipt_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_delivery_receipt.date_key IS 'Date signed';
COMMENT ON COLUMN olap.fact_delivery_receipt.receipt_id IS 'Receipt identifier';
COMMENT ON COLUMN olap.fact_delivery_receipt.shipment_id IS 'Shipment received (FACT-012)';
COMMENT ON COLUMN olap.fact_delivery_receipt.trip_id IS 'Trip (FACT-058)';
COMMENT ON COLUMN olap.fact_delivery_receipt.location_key IS 'Hub that delivered';
COMMENT ON COLUMN olap.fact_delivery_receipt.signed_ts IS 'Time signed';
COMMENT ON COLUMN olap.fact_delivery_receipt.signer_party_key IS 'Party that signed';
COMMENT ON COLUMN olap.fact_delivery_receipt.signer_role IS 'Role of the signer; the name stays on the delivery server';
COMMENT ON COLUMN olap.fact_delivery_receipt.sign_method IS 'SIGNATURE (customer), CONFIRM (own store, kitchen or bakery) or UNATTENDED (photo until someone confirms)';
COMMENT ON COLUMN olap.fact_delivery_receipt.accepted_boxes IS 'Boxes signed for [unit: box]';
COMMENT ON COLUMN olap.fact_delivery_receipt.refused_boxes IS 'Boxes refused [unit: box]';
COMMENT ON COLUMN olap.fact_delivery_receipt.accepted_kg IS 'Weight signed for [unit: kg]';
COMMENT ON COLUMN olap.fact_delivery_receipt.signature_ref IS 'Number of the signature file on the delivery server';
COMMENT ON COLUMN olap.fact_delivery_receipt.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_delivery_receipt.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_delivery_receipt.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_delivery_receipt.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_delivery_receipt.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_delivery_receipt.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_delivery_receipt.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_return IS 'FACT-054. Grain: One box or product LOT that comes back from a stop';
COMMENT ON COLUMN olap.fact_return.return_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_return.date_key IS 'Date it came back';
COMMENT ON COLUMN olap.fact_return.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_return.return_id IS 'Return identifier';
COMMENT ON COLUMN olap.fact_return.location_key IS 'Hub that takes it back';
COMMENT ON COLUMN olap.fact_return.receipt_id IS 'Receipt it belongs to (FACT-053)';
COMMENT ON COLUMN olap.fact_return.trip_id IS 'Trip that brought it back (FACT-058)';
COMMENT ON COLUMN olap.fact_return.box_id IS 'Box number';
COMMENT ON COLUMN olap.fact_return.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_return.product_lot_key IS 'Product LOT; empty for loose leftovers of a store';
COMMENT ON COLUMN olap.fact_return.return_reason IS 'REFUSED, UNDELIVERED, CUSTOMER, RECALL or LEFTOVER';
COMMENT ON COLUMN olap.fact_return.return_result IS 'RESTOCK, FEED or WASTE. Produce that left the hands of a customer is never restocked';
COMMENT ON COLUMN olap.fact_return.quantity_boxes IS 'Boxes [unit: box]';
COMMENT ON COLUMN olap.fact_return.quantity_kg IS 'Weight [unit: kg]';
COMMENT ON COLUMN olap.fact_return.sales_doc_id IS 'Sale it corrects (FACT-014)';
COMMENT ON COLUMN olap.fact_return.settlement_id IS 'Settlement it corrects (FACT-020)';
COMMENT ON COLUMN olap.fact_return.claim_id IS 'Quality claim made from it (FACT-055)';
COMMENT ON COLUMN olap.fact_return.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_return.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_return.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_return.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_return.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_return.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_return.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_quality_claim IS 'FACT-055. Grain: One product LOT, day and reason that customers refused or returned, reported to the farming corporation without naming a customer';
COMMENT ON COLUMN olap.fact_quality_claim.quality_claim_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_quality_claim.date_key IS 'Date of the claim';
COMMENT ON COLUMN olap.fact_quality_claim.claim_id IS 'Claim identifier';
COMMENT ON COLUMN olap.fact_quality_claim.location_key IS 'Hub that grew it';
COMMENT ON COLUMN olap.fact_quality_claim.product_key IS 'Product';
COMMENT ON COLUMN olap.fact_quality_claim.product_lot_key IS 'Product LOT';
COMMENT ON COLUMN olap.fact_quality_claim.claim_reason IS 'REFUSED, CUSTOMER or RECALL';
COMMENT ON COLUMN olap.fact_quality_claim.defect_type_key IS 'Defect found';
COMMENT ON COLUMN olap.fact_quality_claim.quantity_boxes IS 'Boxes [unit: box]';
COMMENT ON COLUMN olap.fact_quality_claim.quantity_kg IS 'Weight [unit: kg]';
COMMENT ON COLUMN olap.fact_quality_claim.claim_status IS 'OPEN, ACCEPTED, DISPUTED or CLOSED';
COMMENT ON COLUMN olap.fact_quality_claim.answered_ts IS 'Time the farming corporation answered';
COMMENT ON COLUMN olap.fact_quality_claim.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_quality_claim.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_quality_claim.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_quality_claim.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_quality_claim.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_quality_claim.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_quality_claim.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_lot_step_count IS 'FACT-056. Grain: One production LOT at one of the 13 process steps';
COMMENT ON COLUMN olap.fact_lot_step_count.lot_step_count_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_lot_step_count.date_key IS 'Date of the step';
COMMENT ON COLUMN olap.fact_lot_step_count.event_ts IS 'Exact time of the record (UTC; shown in KST, Korea Standard Time)';
COMMENT ON COLUMN olap.fact_lot_step_count.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_lot_step_count.module_key IS 'Module';
COMMENT ON COLUMN olap.fact_lot_step_count.lot_key IS 'Production LOT';
COMMENT ON COLUMN olap.fact_lot_step_count.process_key IS 'Process step';
COMMENT ON COLUMN olap.fact_lot_step_count.crates_in IS 'Crates that entered the step [unit: crate]';
COMMENT ON COLUMN olap.fact_lot_step_count.crates_out IS 'Crates that left the step [unit: crate]';
COMMENT ON COLUMN olap.fact_lot_step_count.crates_rejected IS 'Crates taken out at the step [unit: crate]';
COMMENT ON COLUMN olap.fact_lot_step_count.defect_type_key IS 'Cause of the rejected crates';
COMMENT ON COLUMN olap.fact_lot_step_count.count_method IS 'SCAN, CAMERA or MANUAL';
COMMENT ON COLUMN olap.fact_lot_step_count.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_lot_step_count.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_lot_step_count.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_lot_step_count.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_lot_step_count.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_lot_step_count.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_energy_production IS 'FACT-057. Grain: One energy source of one site in one hour';
COMMENT ON COLUMN olap.fact_energy_production.energy_production_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_energy_production.date_key IS 'Date of the record';
COMMENT ON COLUMN olap.fact_energy_production.period_start_ts IS 'Start of the hour';
COMMENT ON COLUMN olap.fact_energy_production.location_key IS 'Hub';
COMMENT ON COLUMN olap.fact_energy_production.site_key IS 'Site of the source';
COMMENT ON COLUMN olap.fact_energy_production.energy_type_key IS 'Source, for example on-site solar or biomass';
COMMENT ON COLUMN olap.fact_energy_production.equipment_key IS 'Generator or panel field';
COMMENT ON COLUMN olap.fact_energy_production.produced_kwh IS 'Energy made [unit: kWh]';
COMMENT ON COLUMN olap.fact_energy_production.used_on_site_kwh IS 'Energy used by the farming corporation itself [unit: kWh]';
COMMENT ON COLUMN olap.fact_energy_production.sent_out_kwh IS 'Energy that left the site; zero while energy is for own use only [unit: kWh]';
COMMENT ON COLUMN olap.fact_energy_production.by_product_input_kg IS 'By-products used as fuel or feedstock (FACT-037, purpose ENERGY_INPUT) [unit: kg]';
COMMENT ON COLUMN olap.fact_energy_production.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_energy_production.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_energy_production.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_energy_production.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_energy_production.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_energy_production.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.fact_delivery_trip IS 'FACT-058. Grain: One trip: one vehicle, one driver and its stops, from departure to return';
COMMENT ON COLUMN olap.fact_delivery_trip.delivery_trip_sk IS 'Surrogate key of the fact row';
COMMENT ON COLUMN olap.fact_delivery_trip.date_key IS 'Dispatch date';
COMMENT ON COLUMN olap.fact_delivery_trip.trip_id IS 'Trip identifier';
COMMENT ON COLUMN olap.fact_delivery_trip.trip_type IS 'DELIVERY or TRANSFER';
COMMENT ON COLUMN olap.fact_delivery_trip.location_key IS 'Hub that sends the vehicle';
COMMENT ON COLUMN olap.fact_delivery_trip.warehouse_key IS 'Warehouse it leaves from';
COMMENT ON COLUMN olap.fact_delivery_trip.to_location_key IS 'Receiving hub of a transfer';
COMMENT ON COLUMN olap.fact_delivery_trip.wave_key IS 'Delivery wave';
COMMENT ON COLUMN olap.fact_delivery_trip.vehicle_key IS 'Vehicle';
COMMENT ON COLUMN olap.fact_delivery_trip.employee_key IS 'Driver (role-limited)';
COMMENT ON COLUMN olap.fact_delivery_trip.stop_count IS 'Stops [unit: stop]';
COMMENT ON COLUMN olap.fact_delivery_trip.load_kg IS 'Weight loaded [unit: kg]';
COMMENT ON COLUMN olap.fact_delivery_trip.depart_ts IS 'Departure';
COMMENT ON COLUMN olap.fact_delivery_trip.last_stop_ts IS 'Last stop signed';
COMMENT ON COLUMN olap.fact_delivery_trip.return_ts IS 'Vehicle back';
COMMENT ON COLUMN olap.fact_delivery_trip.distance_km IS 'Distance driven [unit: km]';
COMMENT ON COLUMN olap.fact_delivery_trip.carriers_out IS 'Cages and other reusable carriers sent out [unit: carrier]';
COMMENT ON COLUMN olap.fact_delivery_trip.carriers_back IS 'Reusable carriers that came back [unit: carrier]';
COMMENT ON COLUMN olap.fact_delivery_trip.owner_party_key IS 'Party whose record it is. For goods on consignment the farming corporation that made them, until they are sold. Never empty';
COMMENT ON COLUMN olap.fact_delivery_trip.counter_party_key IS 'Other side: customer, supplier, receiving site or other company';
COMMENT ON COLUMN olap.fact_delivery_trip.dq_flag_code IS 'Data quality flag (OK, MISSING, OUTLIER, SENSOR_DOUBT, ESTIMATED)';
COMMENT ON COLUMN olap.fact_delivery_trip.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.fact_delivery_trip.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.fact_delivery_trip.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.fact_delivery_trip.loaded_at IS 'Load time into the warehouse (UTC)';
