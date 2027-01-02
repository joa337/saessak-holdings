-- GENERATED FILE. Do not edit by hand.
-- Source: Saessak_OLAP_Field_Dictionary_20261220.xlsx
-- Generator: design/sql/tools/generate_ddl.py
-- Target: PostgreSQL 16 (Amazon Aurora PostgreSQL-Compatible, Serverless v2)

-- DIM-001 Dim_Time: One row per calendar date
CREATE TABLE IF NOT EXISTS olap.dim_time (
    time_key BIGINT NOT NULL,
    date_key INTEGER NOT NULL,
    calendar_date DATE,
    day_of_week VARCHAR(3),
    iso_week INTEGER,
    month INTEGER,
    quarter INTEGER,
    year INTEGER,
    fiscal_year INTEGER,
    season VARCHAR(10),
    is_public_holiday BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_time PRIMARY KEY (time_key)
);

-- DIM-002 Dim_Location: One row per production hub location version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_location (
    location_key BIGINT NOT NULL,
    hub_id VARCHAR(8) NOT NULL,
    hub_name VARCHAR(50),
    country_code CHAR(3),
    province VARCHAR(30),
    city VARCHAR(30),
    axis_key BIGINT,
    service_area_key BIGINT,
    hub_grade_key BIGINT,
    latitude NUMERIC(9,6),
    longitude NUMERIC(9,6),
    hub_status VARCHAR(12),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_location PRIMARY KEY (location_key)
);

-- DIM-003 Dim_Facility: One row per facility (building) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_facility (
    facility_key BIGINT NOT NULL,
    facility_id VARCHAR(12) NOT NULL,
    location_key BIGINT,
    legal_entity_key BIGINT,
    building_name VARCHAR(50),
    building_use VARCHAR(30),
    floor_count INTEGER,
    gross_floor_area_m2 NUMERIC(10,1),
    commissioning_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_facility PRIMARY KEY (facility_key)
);

-- DIM-004 Dim_Module: One row per production module version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_module (
    module_key BIGINT NOT NULL,
    module_id VARCHAR(20) NOT NULL,
    facility_key BIGINT,
    module_type CHAR(2),
    module_class VARCHAR(5),
    module_serial VARCHAR(5),
    column_count INTEGER,
    row_count INTEGER,
    shaft_count INTEGER,
    tiers_per_shaft INTEGER,
    module_status VARCHAR(12),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_module PRIMARY KEY (module_key)
);

-- DIM-005 Dim_Physical_Position: One row per fixed position inside a module version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_physical_position (
    physical_position_key BIGINT NOT NULL,
    position_id VARCHAR(30) NOT NULL,
    module_key BIGINT,
    column_no INTEGER,
    row_no INTEGER,
    shaft_id VARCHAR(12),
    shaft_group_id VARCHAR(8),
    lid_barcode VARCHAR(30),
    tier_definition VARCHAR(10),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_physical_position PRIMARY KEY (physical_position_key)
);

-- DIM-016 Dim_Control_Segment: One row per control segment = floor x shaft group (x 8-tier block on floor 3) inside a module version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_control_segment (
    control_segment_key BIGINT NOT NULL,
    segment_id VARCHAR(40) NOT NULL,
    module_key BIGINT,
    floor_level INTEGER,
    tier_block_no INTEGER,
    tier_from INTEGER,
    tier_to INTEGER,
    shaft_group_id VARCHAR(8),
    growth_stage_key BIGINT,
    hvac_served BOOLEAN,
    lighting_served BOOLEAN,
    irrigation_served BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_control_segment PRIMARY KEY (control_segment_key)
);

-- DIM-006 Dim_Crop: One row per crop version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_crop (
    crop_key BIGINT NOT NULL,
    crop_id VARCHAR(10) NOT NULL,
    crop_name VARCHAR(50),
    crop_category VARCHAR(20),
    module_class VARCHAR(5),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_crop PRIMARY KEY (crop_key)
);

-- DIM-007 Dim_Variety: One row per variety version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_variety (
    variety_key BIGINT NOT NULL,
    variety_id VARCHAR(10) NOT NULL,
    crop_key BIGINT,
    variety_name VARCHAR(50),
    variety_code VARCHAR(20),
    standard_cycle_days INTEGER,
    standard_dark_days INTEGER,
    seed_rate_g_per_crate NUMERIC(8,2),
    standard_tsw_g NUMERIC(8,2),
    default_seed_method_key BIGINT,
    default_substrate_mix_key BIGINT,
    operating_profile_key BIGINT,
    growth_cycle_key BIGINT,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_variety PRIMARY KEY (variety_key)
);

-- DIM-008 Dim_Production_LOT: One row per production LOT
CREATE TABLE IF NOT EXISTS olap.dim_production_lot (
    production_lot_key BIGINT NOT NULL,
    lot_id VARCHAR(20) NOT NULL,
    module_key BIGINT,
    crop_key BIGINT,
    variety_key BIGINT,
    recipe_key BIGINT,
    seed_lot_key BIGINT,
    seed_treatment_batch_key BIGINT,
    substrate_key BIGINT,
    substrate_mix_key BIGINT,
    substrate_treatment_batch_key BIGINT,
    operating_profile_key BIGINT,
    shaft_configuration_key BIGINT,
    harvest_spec_key BIGINT,
    operating_rule_key BIGINT,
    sowing_date DATE,
    planned_harvest_date DATE,
    crate_count INTEGER,
    production_status_key BIGINT,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_production_lot PRIMARY KEY (production_lot_key)
);

-- DIM-009 Dim_Growth_Stage: One row per growth stage version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_growth_stage (
    growth_stage_key BIGINT NOT NULL,
    stage_code VARCHAR(10) NOT NULL,
    stage_name VARCHAR(30),
    sequence_no INTEGER,
    light_condition VARCHAR(10),
    floor_level INTEGER,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_growth_stage PRIMARY KEY (growth_stage_key)
);

-- DIM-010 Dim_Product: One row per product (SKU, stock keeping unit) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_product (
    product_key BIGINT NOT NULL,
    product_id VARCHAR(15) NOT NULL,
    product_name VARCHAR(80),
    crop_key BIGINT,
    variety_key BIGINT,
    product_type VARCHAR(20),
    packaging_key BIGINT,
    net_weight_kg NUMERIC(8,3),
    producing_site_type VARCHAR(20),
    shelf_life_days INTEGER,
    temperature_zone VARCHAR(10),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_product PRIMARY KEY (product_key)
);

-- DIM-011 Dim_Organization: One row per organization unit version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_organization (
    organization_key BIGINT NOT NULL,
    org_unit_id VARCHAR(12) NOT NULL,
    legal_entity_key BIGINT,
    unit_name VARCHAR(50),
    unit_type VARCHAR(20),
    parent_org_unit_id VARCHAR(12),
    location_key BIGINT,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_organization PRIMARY KEY (organization_key)
);

-- DIM-012 Dim_Supplier: One row per supplier version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_supplier (
    supplier_key BIGINT NOT NULL,
    supplier_id VARCHAR(12) NOT NULL,
    supplier_name VARCHAR(80),
    supplier_category VARCHAR(30),
    country_code CHAR(3),
    certification VARCHAR(50),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_supplier PRIMARY KEY (supplier_key)
);

-- DIM-013 Dim_Customer: One row per customer version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_customer (
    customer_key BIGINT NOT NULL,
    customer_id VARCHAR(12) NOT NULL,
    customer_name VARCHAR(80),
    customer_type VARCHAR(20),
    is_internal BOOLEAN,
    service_area_key BIGINT,
    delivery_line_key BIGINT,
    contract_start_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_customer PRIMARY KEY (customer_key)
);

-- DIM-014 Dim_Employee: One row per employee (pseudonymised) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_employee (
    employee_key BIGINT NOT NULL,
    employee_id VARCHAR(12) NOT NULL,
    org_unit_key BIGINT,
    job_role VARCHAR(30),
    home_zone_key BIGINT,
    skill_level VARCHAR(10),
    employment_type VARCHAR(20),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_employee PRIMARY KEY (employee_key)
);

-- DIM-015 Dim_Equipment: One row per equipment, device or sensor asset version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_equipment (
    equipment_key BIGINT NOT NULL,
    equipment_id VARCHAR(50) NOT NULL,
    equipment_type VARCHAR(30),
    manufacturer VARCHAR(50),
    model VARCHAR(50),
    facility_key BIGINT,
    module_key BIGINT,
    install_date DATE,
    rated_power_kw NUMERIC(8,2),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_equipment PRIMARY KEY (equipment_key)
);

-- DIM-101 Dim_Production_Process: One row per production process step version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_production_process (
    production_process_key BIGINT NOT NULL,
    process_code VARCHAR(10) NOT NULL,
    process_name VARCHAR(60),
    sequence_no INTEGER,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_production_process PRIMARY KEY (production_process_key)
);

-- DIM-102 Dim_Production_Recipe: One row per growth recipe version version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_production_recipe (
    production_recipe_key BIGINT NOT NULL,
    recipe_id VARCHAR(25) NOT NULL,
    recipe_version VARCHAR(10),
    variety_key BIGINT,
    cycle_days INTEGER,
    dark_tiers INTEGER,
    irrigation_pattern VARCHAR(50),
    approved_by_key BIGINT,
    effective_from DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_production_recipe PRIMARY KEY (production_recipe_key)
);

-- DIM-103 Dim_Seed_Lot: One row per seed lot version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_seed_lot (
    seed_lot_key BIGINT NOT NULL,
    seed_lot_id VARCHAR(20) NOT NULL,
    supplier_key BIGINT,
    variety_key BIGINT,
    supplier_lot_no VARCHAR(30),
    tested_germination_rate_pct NUMERIC(5,2),
    thousand_seed_weight_g NUMERIC(8,2),
    seed_size_grade VARCHAR(10),
    supplier_pretreated BOOLEAN,
    received_date DATE,
    expiry_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_seed_lot PRIMARY KEY (seed_lot_key)
);

-- DIM-104 Dim_Substrate: One row per substrate batch version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_substrate (
    substrate_key BIGINT NOT NULL,
    substrate_batch_id VARCHAR(20) NOT NULL,
    material_key BIGINT,
    substrate_type VARCHAR(30),
    supplier_batch_no VARCHAR(30),
    supplier_key BIGINT,
    received_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_substrate PRIMARY KEY (substrate_key)
);

-- DIM-105 Dim_Work_Operation: One row per work operation version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_work_operation (
    work_operation_key BIGINT NOT NULL,
    operation_code VARCHAR(10) NOT NULL,
    operation_name VARCHAR(40),
    operation_category VARCHAR(20),
    standard_minutes NUMERIC(6,2),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_work_operation PRIMARY KEY (work_operation_key)
);

-- DIM-106 Dim_Production_Status: One row per production status version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_production_status (
    production_status_key BIGINT NOT NULL,
    status_code VARCHAR(10) NOT NULL,
    status_name VARCHAR(20),
    is_terminal BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_production_status PRIMARY KEY (production_status_key)
);

-- DIM-107 Dim_Harvest_Method: One row per harvest method version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_harvest_method (
    harvest_method_key BIGINT NOT NULL,
    harvest_method_code VARCHAR(10) NOT NULL,
    method_name VARCHAR(30),
    cut_height_mm NUMERIC(5,1),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_harvest_method PRIMARY KEY (harvest_method_key)
);

-- DIM-110 Dim_Crop_Operating_Profile: One row per crop operating profile version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_crop_operating_profile (
    crop_operating_profile_key BIGINT NOT NULL,
    operating_profile_code VARCHAR(12) NOT NULL,
    operating_profile_name VARCHAR(40),
    harvest_configuration_key BIGINT,
    crop_size_class_key BIGINT,
    module_class VARCHAR(5),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_crop_operating_profile PRIMARY KEY (crop_operating_profile_key)
);

-- DIM-111 Dim_Harvest_Configuration: One row per harvest configuration version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_harvest_configuration (
    harvest_configuration_key BIGINT NOT NULL,
    harvest_configuration_code CHAR(2) NOT NULL,
    tiers_per_harvest INTEGER,
    configuration_name VARCHAR(40),
    density_class VARCHAR(20),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_harvest_configuration PRIMARY KEY (harvest_configuration_key)
);

-- DIM-112 Dim_Crop_Size_Class: One row per crop size class version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_crop_size_class (
    crop_size_class_key BIGINT NOT NULL,
    size_class_code VARCHAR(8) NOT NULL,
    size_class_name VARCHAR(20),
    typical_max_height_mm NUMERIC(6,1),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_crop_size_class PRIMARY KEY (crop_size_class_key)
);

-- DIM-113 Dim_Shaft_Configuration: One row per shaft configuration version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_shaft_configuration (
    shaft_configuration_key BIGINT NOT NULL,
    shaft_configuration_id VARCHAR(16) NOT NULL,
    harvest_configuration_key BIGINT,
    tiers_per_shaft INTEGER,
    tier_pitch_mm NUMERIC(6,1),
    crate_type VARCHAR(10),
    dark_tiers INTEGER,
    irrigated_blocks VARCHAR(80),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_shaft_configuration PRIMARY KEY (shaft_configuration_key)
);

-- DIM-114 Dim_Growth_Cycle: One row per growth cycle version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_growth_cycle (
    growth_cycle_key BIGINT NOT NULL,
    growth_cycle_id VARCHAR(16) NOT NULL,
    variety_key BIGINT,
    operating_profile_key BIGINT,
    cycle_days INTEGER,
    dark_days INTEGER,
    harvests_per_day INTEGER,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_growth_cycle PRIMARY KEY (growth_cycle_key)
);

-- DIM-115 Dim_Harvest_Specification: One row per harvest specification version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_harvest_specification (
    harvest_specification_key BIGINT NOT NULL,
    harvest_spec_id VARCHAR(16) NOT NULL,
    operating_profile_key BIGINT,
    harvest_method_key BIGINT,
    product_form VARCHAR(30),
    target_unit_weight_g NUMERIC(8,1),
    product_key BIGINT,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_harvest_specification PRIMARY KEY (harvest_specification_key)
);

-- DIM-116 Dim_Operating_Rule: One row per operating rule (crop profile x harvest configuration x shaft configuration) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_operating_rule (
    operating_rule_key BIGINT NOT NULL,
    operating_rule_id VARCHAR(20) NOT NULL,
    operating_profile_key BIGINT,
    harvest_configuration_key BIGINT,
    shaft_configuration_key BIGINT,
    module_class VARCHAR(5),
    crates_per_harvest_unit INTEGER,
    harvest_steps_per_day INTEGER,
    shaft_capacity_crates_per_day INTEGER,
    min_tier_pitch_mm NUMERIC(6,1),
    max_plant_height_mm NUMERIC(6,1),
    changeover_days INTEGER,
    is_allowed BOOLEAN,
    rule_basis VARCHAR(120),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_operating_rule PRIMARY KEY (operating_rule_key)
);

-- DIM-117 Dim_Sanitation_Method: One row per sanitation method (selectable; seed, substrate, water, crate, frame, surface, pipe, air, waste) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_sanitation_method (
    sanitation_method_key BIGINT NOT NULL,
    method_code VARCHAR(12) NOT NULL,
    method_name VARCHAR(50),
    target_type VARCHAR(10),
    method_category VARCHAR(12),
    agent_material_key BIGINT,
    standard_concentration_ppm NUMERIC(10,1),
    standard_temp_c NUMERIC(5,1),
    standard_duration_min NUMERIC(6,1),
    rinse_required BOOLEAN,
    dry_required BOOLEAN,
    standard_soak_min NUMERIC(6,1),
    method_basis VARCHAR(200),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_sanitation_method PRIMARY KEY (sanitation_method_key)
);

-- DIM-118 Dim_Treatment_Batch: One row per treatment batch of seed or substrate
CREATE TABLE IF NOT EXISTS olap.dim_treatment_batch (
    treatment_batch_key BIGINT NOT NULL,
    treatment_batch_id VARCHAR(30) NOT NULL,
    target_type VARCHAR(10),
    seed_lot_key BIGINT,
    substrate_key BIGINT,
    method_key BIGINT,
    location_key BIGINT,
    treatment_date DATE,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_treatment_batch PRIMARY KEY (treatment_batch_key)
);

-- DIM-119 Dim_Substrate_Mix: One row per substrate mix (materials, depth and volume per crate) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_substrate_mix (
    substrate_mix_key BIGINT NOT NULL,
    mix_id VARCHAR(15) NOT NULL,
    mix_name VARCHAR(50),
    module_type CHAR(2),
    module_class VARCHAR(5),
    depth_mm NUMERIC(5,1),
    volume_l_per_crate NUMERIC(6,2),
    nutrient_preloaded BOOLEAN,
    sterilization_method_key BIGINT,
    mix_basis VARCHAR(200),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_substrate_mix PRIMARY KEY (substrate_mix_key)
);

-- DIM-120 Dim_Substrate_Mix_Component: One row per material share in a substrate mix (bridge) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_substrate_mix_component (
    substrate_mix_component_key BIGINT NOT NULL,
    mix_component_id VARCHAR(25) NOT NULL,
    mix_key BIGINT,
    material_key BIGINT,
    share_pct NUMERIC(5,1),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_substrate_mix_component PRIMARY KEY (substrate_mix_component_key)
);

-- DIM-121 Dim_Hygiene_Zone: One row per hygiene zone version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_hygiene_zone (
    hygiene_zone_key BIGINT NOT NULL,
    zone_id VARCHAR(20) NOT NULL,
    facility_key BIGINT,
    zone_name VARCHAR(40),
    zone_function VARCHAR(16),
    floor_level INTEGER,
    hygiene_class VARCHAR(12),
    gowning_required BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_hygiene_zone PRIMARY KEY (hygiene_zone_key)
);

-- DIM-122 Dim_Poultry_House: One row per poultry house of a free-range laying farm version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_poultry_house (
    poultry_house_key BIGINT NOT NULL,
    house_id VARCHAR(16) NOT NULL,
    site_key BIGINT,
    location_key BIGINT,
    house_no INTEGER,
    ring_next_house_no INTEGER,
    house_role VARCHAR(12),
    capacity_birds INTEGER,
    width_m NUMERIC(5,1),
    has_range BOOLEAN,
    house_basis VARCHAR(200),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_poultry_house PRIMARY KEY (poultry_house_key)
);

-- DIM-123 Dim_Flock: One row per flock of laying hens raised from chicks on the farm
CREATE TABLE IF NOT EXISTS olap.dim_flock (
    flock_key BIGINT NOT NULL,
    flock_id VARCHAR(30) NOT NULL,
    site_key BIGINT,
    breed VARCHAR(30),
    hatch_date DATE,
    placement_date DATE,
    placed_birds INTEGER,
    planned_depletion_date DATE,
    flock_status VARCHAR(10),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_flock PRIMARY KEY (flock_key)
);

-- DIM-124 Dim_Product_LOT: One row per product LOT: what one packing run, egg day or fertilizer batch made
CREATE TABLE IF NOT EXISTS olap.dim_product_lot (
    product_lot_key BIGINT NOT NULL,
    product_lot_id VARCHAR(25) NOT NULL,
    lot_type VARCHAR(12),
    product_key BIGINT,
    variety_key BIGINT,
    location_key BIGINT,
    producer_party_key BIGINT,
    packed_date DATE,
    use_by_date DATE,
    quantity_packed INTEGER,
    net_weight_kg NUMERIC(12,3),
    release_status VARCHAR(10),
    release_ts TIMESTAMPTZ,
    released_by_key BIGINT,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_product_lot PRIMARY KEY (product_lot_key)
);

-- DIM-201 Dim_Environmental_Parameter: One row per environmental parameter version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_environmental_parameter (
    environmental_parameter_key BIGINT NOT NULL,
    parameter_code VARCHAR(10) NOT NULL,
    parameter_name VARCHAR(40),
    standard_unit VARCHAR(12),
    physical_min NUMERIC(10,3),
    physical_max NUMERIC(10,3),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_environmental_parameter PRIMARY KEY (environmental_parameter_key)
);

-- DIM-202 Dim_Environmental_Setpoint: One row per setpoint version (the only home of target values) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_environmental_setpoint (
    environmental_setpoint_key BIGINT NOT NULL,
    setpoint_id VARCHAR(40) NOT NULL,
    recipe_key BIGINT,
    growth_stage_key BIGINT,
    parameter_key BIGINT,
    target_value NUMERIC(10,3),
    lower_limit NUMERIC(10,3),
    upper_limit NUMERIC(10,3),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_environmental_setpoint PRIMARY KEY (environmental_setpoint_key)
);

-- DIM-203 Dim_Control_Mode: One row per control mode version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_control_mode (
    control_mode_key BIGINT NOT NULL,
    control_mode_code VARCHAR(8) NOT NULL,
    control_mode_name VARCHAR(30),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_control_mode PRIMARY KEY (control_mode_key)
);

-- DIM-204 Dim_Sensor: One row per sensor version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_sensor (
    sensor_key BIGINT NOT NULL,
    sensor_id VARCHAR(50) NOT NULL,
    equipment_key BIGINT,
    parameter_key BIGINT,
    position_key BIGINT,
    segment_key BIGINT,
    accuracy NUMERIC(8,3),
    sampling_interval_s INTEGER,
    last_calibration_date DATE,
    calibration_status VARCHAR(12),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_sensor PRIMARY KEY (sensor_key)
);

-- DIM-205 Dim_Control_Device: One row per control device version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_control_device (
    control_device_key BIGINT NOT NULL,
    control_device_id VARCHAR(50) NOT NULL,
    equipment_key BIGINT,
    device_type VARCHAR(20),
    segment_key BIGINT,
    controlled_zone VARCHAR(20),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_control_device PRIMARY KEY (control_device_key)
);

-- DIM-206 Dim_Alarm: One row per alarm type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_alarm (
    alarm_key BIGINT NOT NULL,
    alarm_code VARCHAR(12) NOT NULL,
    alarm_name VARCHAR(40),
    severity VARCHAR(8),
    parameter_key BIGINT,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_alarm PRIMARY KEY (alarm_key)
);

-- DIM-207 Dim_Maintenance: One row per maintenance type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_maintenance (
    maintenance_key BIGINT NOT NULL,
    maintenance_code VARCHAR(10) NOT NULL,
    maintenance_name VARCHAR(40),
    is_planned BOOLEAN,
    standard_interval_days INTEGER,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_maintenance PRIMARY KEY (maintenance_key)
);

-- DIM-301 Dim_Quality_Standard: One row per quality standard version version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_quality_standard (
    quality_standard_key BIGINT NOT NULL,
    standard_id VARCHAR(15) NOT NULL,
    product_key BIGINT,
    min_weight_g_per_crate NUMERIC(8,1),
    max_defect_rate_pct NUMERIC(5,2),
    target_height_mm NUMERIC(6,1),
    shelf_life_days INTEGER,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_quality_standard PRIMARY KEY (quality_standard_key)
);

-- DIM-302 Dim_Quality_Grade: One row per quality grade version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_quality_grade (
    quality_grade_key BIGINT NOT NULL,
    grade_code VARCHAR(4) NOT NULL,
    grade_name VARCHAR(20),
    grade_rank INTEGER,
    is_sellable BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_quality_grade PRIMARY KEY (quality_grade_key)
);

-- DIM-303 Dim_Defect_Type: One row per defect type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_defect_type (
    defect_type_key BIGINT NOT NULL,
    defect_code VARCHAR(10) NOT NULL,
    defect_name VARCHAR(40),
    defect_category VARCHAR(20),
    severity VARCHAR(8),
    hazard_group VARCHAR(24),
    action_limit NUMERIC(10,2),
    limit_unit VARCHAR(16),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_defect_type PRIMARY KEY (defect_type_key)
);

-- DIM-304 Dim_Resource_Type: One row per resource type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_resource_type (
    resource_type_key BIGINT NOT NULL,
    resource_code VARCHAR(10) NOT NULL,
    resource_name VARCHAR(30),
    standard_unit VARCHAR(10),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_resource_type PRIMARY KEY (resource_type_key)
);

-- DIM-305 Dim_Material: One row per material version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_material (
    material_key BIGINT NOT NULL,
    material_id VARCHAR(15) NOT NULL,
    material_name VARCHAR(50),
    material_category VARCHAR(20),
    specification VARCHAR(80),
    supplier_key BIGINT,
    storage_zone VARCHAR(10),
    regional_material_key BIGINT,
    purchase_unit VARCHAR(8),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_material PRIMARY KEY (material_key)
);

-- DIM-306 Dim_Energy_Type: One row per energy type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_energy_type (
    energy_type_key BIGINT NOT NULL,
    energy_code VARCHAR(10) NOT NULL,
    energy_name VARCHAR(30),
    standard_unit VARCHAR(8),
    is_renewable BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_energy_type PRIMARY KEY (energy_type_key)
);

-- DIM-307 Dim_Cost_Category: One row per cost category version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_cost_category (
    cost_category_key BIGINT NOT NULL,
    cost_category_code VARCHAR(10) NOT NULL,
    cost_category_name VARCHAR(60),
    cost_group VARCHAR(20),
    is_direct BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_cost_category PRIMARY KEY (cost_category_key)
);

-- DIM-308 Dim_Labor_Cost_Group: One row per labour cost group (who works, for which entity, and which product cost carries it) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_labor_cost_group (
    labor_cost_group_key BIGINT NOT NULL,
    labor_group_code VARCHAR(10) NOT NULL,
    labor_group_name VARCHAR(100),
    employer_type VARCHAR(20),
    org_level VARCHAR(12),
    business_division VARCHAR(16),
    cost_layer VARCHAR(20),
    cost_object VARCHAR(20),
    allocation_driver VARCHAR(40),
    headcount_driver VARCHAR(40),
    group_basis VARCHAR(120),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_labor_cost_group PRIMARY KEY (labor_cost_group_key)
);

-- DIM-401 Dim_Processing_Operation: One row per processing operation version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_processing_operation (
    processing_operation_key BIGINT NOT NULL,
    processing_op_code VARCHAR(10) NOT NULL,
    processing_op_name VARCHAR(50),
    standard_minutes NUMERIC(6,2),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_processing_operation PRIMARY KEY (processing_operation_key)
);

-- DIM-402 Dim_Packaging: One row per packaging version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_packaging (
    packaging_key BIGINT NOT NULL,
    packaging_id VARCHAR(12) NOT NULL,
    packaging_type VARCHAR(30),
    net_weight_kg NUMERIC(8,3),
    material_key BIGINT,
    is_returnable BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_packaging PRIMARY KEY (packaging_key)
);

-- DIM-403 Dim_Warehouse: One row per warehouse version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_warehouse (
    warehouse_key BIGINT NOT NULL,
    warehouse_id VARCHAR(20) NOT NULL,
    site_key BIGINT,
    legal_entity_key BIGINT,
    warehouse_type VARCHAR(30),
    temperature_zone VARCHAR(12),
    capacity_pallets INTEGER,
    segregation_group VARCHAR(12),
    handling_mode VARCHAR(12),
    dock_count INTEGER,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_warehouse PRIMARY KEY (warehouse_key)
);

-- DIM-404 Dim_Transportation: One row per vehicle version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_transportation (
    transportation_key BIGINT NOT NULL,
    vehicle_id VARCHAR(12) NOT NULL,
    vehicle_type VARCHAR(40),
    is_refrigerated BOOLEAN,
    dedicated_use VARCHAR(12),
    capacity_kg NUMERIC(8,1),
    legal_entity_key BIGINT,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_transportation PRIMARY KEY (transportation_key)
);

-- DIM-405 Dim_Distribution_Channel: One row per distribution channel version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_distribution_channel (
    distribution_channel_key BIGINT NOT NULL,
    distribution_channel_code VARCHAR(10) NOT NULL,
    distribution_channel_name VARCHAR(80),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_distribution_channel PRIMARY KEY (distribution_channel_key)
);

-- DIM-406 Dim_Sales_Channel: One row per sales channel version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_sales_channel (
    sales_channel_key BIGINT NOT NULL,
    sales_channel_code VARCHAR(10) NOT NULL,
    sales_channel_name VARCHAR(30),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_sales_channel PRIMARY KEY (sales_channel_key)
);

-- DIM-407 Dim_Order_Type: One row per order type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_order_type (
    order_type_key BIGINT NOT NULL,
    order_type_code VARCHAR(10) NOT NULL,
    order_type_name VARCHAR(30),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_order_type PRIMARY KEY (order_type_key)
);

-- DIM-408 Dim_Market: One row per market version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_market (
    market_key BIGINT NOT NULL,
    market_id VARCHAR(12) NOT NULL,
    service_area_key BIGINT,
    market_type VARCHAR(20),
    population INTEGER,
    population_ref_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_market PRIMARY KEY (market_key)
);

-- DIM-409 Dim_Price: One row per price list entry version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_price (
    price_key BIGINT NOT NULL,
    price_id VARCHAR(40) NOT NULL,
    product_key BIGINT,
    price_type VARCHAR(20),
    unit_price_local NUMERIC(14,2),
    currency_code CHAR(3),
    unit_price_usd NUMERIC(14,4),
    effective_from DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_price PRIMARY KEY (price_key)
);

-- DIM-410 Dim_Menu_Item: One row per menu item sold at the store POS (point of sale) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_menu_item (
    menu_item_key BIGINT NOT NULL,
    menu_item_id VARCHAR(16) NOT NULL,
    menu_item_name VARCHAR(60),
    sales_line VARCHAR(12),
    menu_category VARCHAR(16),
    list_price_local NUMERIC(10,0),
    recipe_bom_key BIGINT,
    is_event_item BOOLEAN,
    price_basis VARCHAR(120),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_menu_item PRIMARY KEY (menu_item_key)
);

-- DIM-411 Dim_Recipe_BOM: One row per recipe or bill of materials (BOM) for one output version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_recipe_bom (
    recipe_bom_key BIGINT NOT NULL,
    bom_id VARCHAR(20) NOT NULL,
    output_type VARCHAR(20),
    output_product_key BIGINT,
    producing_site_type VARCHAR(20),
    output_qty NUMERIC(10,3),
    output_unit VARCHAR(8),
    standard_yield_pct NUMERIC(5,1),
    bom_basis VARCHAR(120),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_recipe_bom PRIMARY KEY (recipe_bom_key)
);

-- DIM-412 Dim_BOM_Component: One row per component line of a recipe (bridge) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_bom_component (
    bom_component_key BIGINT NOT NULL,
    bom_component_id VARCHAR(30) NOT NULL,
    bom_key BIGINT,
    component_type VARCHAR(10),
    product_key BIGINT,
    material_key BIGINT,
    qty_per_output NUMERIC(10,4),
    component_unit VARCHAR(8),
    is_sprout BOOLEAN,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_bom_component PRIMARY KEY (bom_component_key)
);

-- DIM-413 Dim_Supply_Agreement: One row per direct supply agreement with a canteen, caterer or restaurant version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_supply_agreement (
    supply_agreement_key BIGINT NOT NULL,
    agreement_id VARCHAR(16) NOT NULL,
    customer_key BIGINT,
    agreement_stage VARCHAR(12),
    recipe_bom_key BIGINT,
    weekly_volume_kg NUMERIC(10,1),
    start_date DATE,
    price_basis VARCHAR(20),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_supply_agreement PRIMARY KEY (supply_agreement_key)
);

-- DIM-414 Dim_Storage_Location: One row per zone or slot inside a warehouse or logistics center version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_storage_location (
    storage_location_key BIGINT NOT NULL,
    storage_location_id VARCHAR(40) NOT NULL,
    warehouse_key BIGINT,
    zone_code VARCHAR(12),
    location_type VARCHAR(20),
    temperature_zone VARCHAR(12),
    handling_mode VARCHAR(12),
    capacity_pallets INTEGER,
    location_basis VARCHAR(120),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_storage_location PRIMARY KEY (storage_location_key)
);

-- DIM-415 Dim_Delivery_Wave: One row per planned delivery wave of a logistics center (distribution operating plan) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_delivery_wave (
    delivery_wave_key BIGINT NOT NULL,
    wave_id VARCHAR(24) NOT NULL,
    warehouse_key BIGINT,
    service_area_key BIGINT,
    segregation_group VARCHAR(12),
    customer_scope VARCHAR(60),
    order_cutoff_time TIME,
    pick_start_time TIME,
    dispatch_time TIME,
    latest_arrival_time TIME,
    days_of_week VARCHAR(20),
    vehicle_use VARCHAR(12),
    plan_basis VARCHAR(120),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_delivery_wave PRIMARY KEY (delivery_wave_key)
);

-- DIM-501 Dim_AI_Model: One row per AI model version version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_ai_model (
    ai_model_key BIGINT NOT NULL,
    model_id VARCHAR(20) NOT NULL,
    model_name VARCHAR(50),
    prediction_type_key BIGINT,
    algorithm VARCHAR(40),
    training_data_from DATE,
    training_data_to DATE,
    training_dataset_id VARCHAR(30),
    model_status VARCHAR(12),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_ai_model PRIMARY KEY (ai_model_key)
);

-- DIM-502 Dim_Prediction_Type: One row per prediction type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_prediction_type (
    prediction_type_key BIGINT NOT NULL,
    prediction_type_code VARCHAR(12) NOT NULL,
    prediction_type_name VARCHAR(30),
    target_field_id VARCHAR(16),
    standard_horizon_days INTEGER,
    domain_area VARCHAR(20),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_prediction_type PRIMARY KEY (prediction_type_key)
);

-- DIM-503 Dim_Optimization_Target: One row per optimization target version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_optimization_target (
    optimization_target_key BIGINT NOT NULL,
    optimization_code VARCHAR(10) NOT NULL,
    optimization_name VARCHAR(30),
    direction VARCHAR(4),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_optimization_target PRIMARY KEY (optimization_target_key)
);

-- DIM-504 Dim_Decision_Type: One row per decision type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_decision_type (
    decision_type_key BIGINT NOT NULL,
    decision_type_code VARCHAR(12) NOT NULL,
    decision_type_name VARCHAR(40),
    requires_human_approval BOOLEAN,
    domain_area VARCHAR(20),
    executor_layer VARCHAR(30),
    safety_boundary VARCHAR(120),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_decision_type PRIMARY KEY (decision_type_key)
);

-- DIM-505 Dim_Confidence_Level: One row per confidence band version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_confidence_level (
    confidence_level_key BIGINT NOT NULL,
    confidence_band_code VARCHAR(4) NOT NULL,
    lower_bound_pct NUMERIC(5,2),
    upper_bound_pct NUMERIC(5,2),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_confidence_level PRIMARY KEY (confidence_level_key)
);

-- DIM-506 Dim_Model_Execution: One row per model run
CREATE TABLE IF NOT EXISTS olap.dim_model_execution (
    model_execution_key BIGINT NOT NULL,
    run_id VARCHAR(30) NOT NULL,
    model_key BIGINT,
    run_ts TIMESTAMPTZ,
    input_cutoff_ts TIMESTAMPTZ,
    code_version VARCHAR(40),
    run_status VARCHAR(12),
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_model_execution PRIMARY KEY (model_execution_key)
);

-- DIM-601 Dim_Axis: One row per hub axis version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_axis (
    axis_key BIGINT NOT NULL,
    axis_id VARCHAR(5) NOT NULL,
    axis_name VARCHAR(20),
    hub_sequence VARCHAR(80),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_axis PRIMARY KEY (axis_key)
);

-- DIM-602 Dim_Service_Area: One row per service area version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_service_area (
    service_area_key BIGINT NOT NULL,
    service_area_id VARCHAR(8) NOT NULL,
    service_area_name VARCHAR(40),
    supplying_hub_id VARCHAR(8),
    axis_key BIGINT,
    cities VARCHAR(200),
    population INTEGER,
    population_ref_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_service_area PRIMARY KEY (service_area_key)
);

-- DIM-603 Dim_Delivery_Line: One row per delivery line version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_delivery_line (
    delivery_line_key BIGINT NOT NULL,
    delivery_line_id VARCHAR(12) NOT NULL,
    service_area_key BIGINT,
    line_no INTEGER,
    cities_served VARCHAR(120),
    route_km NUMERIC(7,1),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_delivery_line PRIMARY KEY (delivery_line_key)
);

-- DIM-604 Dim_Hub_Grade: One row per hub grade version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_hub_grade (
    hub_grade_key BIGINT NOT NULL,
    hub_grade_code CHAR(1) NOT NULL,
    population_min INTEGER,
    population_max INTEGER,
    module_sets INTEGER,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_hub_grade PRIMARY KEY (hub_grade_key)
);

-- DIM-605 Dim_Hub_Relationship: One row per hub relationship version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_hub_relationship (
    hub_relationship_key BIGINT NOT NULL,
    relationship_id VARCHAR(16) NOT NULL,
    hub_a_key BIGINT,
    hub_b_key BIGINT,
    relationship_type VARCHAR(20),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_hub_relationship PRIMARY KEY (hub_relationship_key)
);

-- DIM-606 Dim_Legal_Entity: One row per legal entity version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_legal_entity (
    legal_entity_key BIGINT NOT NULL,
    entity_id VARCHAR(20) NOT NULL,
    entity_name VARCHAR(80),
    entity_type VARCHAR(60),
    country_code CHAR(3),
    parent_entity_id VARCHAR(20),
    parent_ownership_pct NUMERIC(5,2),
    functional_currency CHAR(3),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_legal_entity PRIMARY KEY (legal_entity_key)
);

-- DIM-607 Dim_Site: One row per site (parcel and use) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_site (
    site_key BIGINT NOT NULL,
    site_id VARCHAR(14) NOT NULL,
    site_type VARCHAR(30),
    legal_entity_key BIGINT,
    location_key BIGINT,
    business_division VARCHAR(16),
    parcel_id VARCHAR(30),
    site_area_m2 NUMERIC(10,1),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_site PRIMARY KEY (site_key)
);

-- DIM-608 Dim_Store: One row per store version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_store (
    store_key BIGINT NOT NULL,
    store_id VARCHAR(12) NOT NULL,
    site_key BIGINT,
    service_area_key BIGINT,
    store_type VARCHAR(20),
    has_bread_counter BOOLEAN,
    seats INTEGER,
    opening_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_store PRIMARY KEY (store_key)
);

-- DIM-609 Dim_Regional_Material: One row per regional raw material version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_regional_material (
    regional_material_key BIGINT NOT NULL,
    regional_material_code VARCHAR(12) NOT NULL,
    material_name VARCHAR(40),
    origin_location_key BIGINT,
    standard_unit VARCHAR(8),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_regional_material PRIMARY KEY (regional_material_key)
);

-- DIM-610 Dim_Transaction_Type: One row per intercompany transaction type version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_transaction_type (
    transaction_type_key BIGINT NOT NULL,
    transaction_type_code VARCHAR(10) NOT NULL,
    transaction_type_name VARCHAR(40),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_transaction_type PRIMARY KEY (transaction_type_key)
);

-- DIM-611 Dim_Funding_Stage: One row per funding stage version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_funding_stage (
    funding_stage_key BIGINT NOT NULL,
    funding_stage_code VARCHAR(12) NOT NULL,
    funding_stage_name VARCHAR(40),
    sequence_no INTEGER,
    stage_status VARCHAR(12),
    purpose VARCHAR(200),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_funding_stage PRIMARY KEY (funding_stage_key)
);

-- DIM-612 Dim_Asset: One row per asset in the asset register (land, building, equipment, vehicle, intangible) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_asset (
    asset_key BIGINT NOT NULL,
    asset_id VARCHAR(24) NOT NULL,
    asset_name VARCHAR(80),
    asset_class VARCHAR(20),
    legal_entity_key BIGINT,
    location_key BIGINT,
    site_key BIGINT,
    facility_key BIGINT,
    equipment_key BIGINT,
    in_service_date DATE,
    useful_life_years INTEGER,
    depreciation_method VARCHAR(20),
    life_basis VARCHAR(120),
    asset_status VARCHAR(12),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_asset PRIMARY KEY (asset_key)
);

-- DIM-613 Dim_Account: One row per management account (group chart of accounts) version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_account (
    account_key BIGINT NOT NULL,
    account_code VARCHAR(12) NOT NULL,
    account_name VARCHAR(60),
    statement VARCHAR(12),
    account_group VARCHAR(30),
    sign INTEGER,
    source_tables VARCHAR(80),
    eliminated_in_group BOOLEAN,
    external_account_code VARCHAR(20),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_account PRIMARY KEY (account_key)
);

-- DIM-614 Dim_Party: One row per party: whoever owns, holds or receives a record version (history kept)
CREATE TABLE IF NOT EXISTS olap.dim_party (
    party_key BIGINT NOT NULL,
    party_id VARCHAR(40) NOT NULL,
    party_type VARCHAR(12),
    parent_party_key BIGINT,
    legal_entity_key BIGINT,
    site_key BIGINT,
    store_key BIGINT,
    customer_key BIGINT,
    supplier_key BIGINT,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    data_class VARCHAR(10),
    simulation_run_id VARCHAR(30),
    source_system VARCHAR(20),
    loaded_at TIMESTAMPTZ,
    CONSTRAINT pk_dim_party PRIMARY KEY (party_key)
);

COMMENT ON TABLE olap.dim_time IS 'DIM-001. Grain: One row per calendar date';
COMMENT ON COLUMN olap.dim_time.time_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_time.date_key IS 'Date key in YYYYMMDD form';
COMMENT ON COLUMN olap.dim_time.calendar_date IS 'Calendar date';
COMMENT ON COLUMN olap.dim_time.day_of_week IS 'Day of week';
COMMENT ON COLUMN olap.dim_time.iso_week IS 'ISO (International Organization for Standardization) week number';
COMMENT ON COLUMN olap.dim_time.month IS 'Month number';
COMMENT ON COLUMN olap.dim_time.quarter IS 'Calendar quarter';
COMMENT ON COLUMN olap.dim_time.year IS 'Calendar year';
COMMENT ON COLUMN olap.dim_time.fiscal_year IS 'Fiscal year of the group';
COMMENT ON COLUMN olap.dim_time.season IS 'Season (spring, summer, autumn, winter)';
COMMENT ON COLUMN olap.dim_time.is_public_holiday IS 'Korean public holiday flag';
COMMENT ON COLUMN olap.dim_time.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_time.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_time.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_time.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_location IS 'DIM-002. Grain: One row per production hub location version (history kept)';
COMMENT ON COLUMN olap.dim_location.location_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_location.hub_id IS 'Hub identifier';
COMMENT ON COLUMN olap.dim_location.hub_name IS 'Hub name';
COMMENT ON COLUMN olap.dim_location.country_code IS 'ISO country code';
COMMENT ON COLUMN olap.dim_location.province IS 'Province';
COMMENT ON COLUMN olap.dim_location.city IS 'City or county';
COMMENT ON COLUMN olap.dim_location.axis_key IS 'Axis the hub belongs to';
COMMENT ON COLUMN olap.dim_location.service_area_key IS 'Service area the hub supplies';
COMMENT ON COLUMN olap.dim_location.hub_grade_key IS 'Current hub grade';
COMMENT ON COLUMN olap.dim_location.latitude IS 'Site latitude [unit: degree]';
COMMENT ON COLUMN olap.dim_location.longitude IS 'Site longitude [unit: degree]';
COMMENT ON COLUMN olap.dim_location.hub_status IS 'Planned, under construction, operating, closed';
COMMENT ON COLUMN olap.dim_location.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_location.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_location.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_location.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_location.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_location.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_location.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_facility IS 'DIM-003. Grain: One row per facility (building) version (history kept)';
COMMENT ON COLUMN olap.dim_facility.facility_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_facility.facility_id IS 'Facility identifier';
COMMENT ON COLUMN olap.dim_facility.location_key IS 'Hub the facility belongs to';
COMMENT ON COLUMN olap.dim_facility.legal_entity_key IS 'Owner of the building';
COMMENT ON COLUMN olap.dim_facility.building_name IS 'Building name';
COMMENT ON COLUMN olap.dim_facility.building_use IS 'Production, shipping warehouse, office';
COMMENT ON COLUMN olap.dim_facility.floor_count IS 'Number of floors';
COMMENT ON COLUMN olap.dim_facility.gross_floor_area_m2 IS 'Gross floor area [unit: m2]';
COMMENT ON COLUMN olap.dim_facility.commissioning_date IS 'Date the facility starts operation';
COMMENT ON COLUMN olap.dim_facility.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_facility.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_facility.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_facility.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_facility.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_facility.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_facility.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_module IS 'DIM-004. Grain: One row per production module version (history kept)';
COMMENT ON COLUMN olap.dim_module.module_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_module.module_id IS 'Module identifier (permanent, never reused)';
COMMENT ON COLUMN olap.dim_module.facility_key IS 'Facility the module sits in';
COMMENT ON COLUMN olap.dim_module.module_type IS 'Module family: SS (microgreens) or CS (salad and larger crops)';
COMMENT ON COLUMN olap.dim_module.module_class IS 'Module class = harvest operation: SS (8-tier), CS-03 (3-tier), CS-02 (2-tier), CS-01 (1-tier); the number is tiers per harvest';
COMMENT ON COLUMN olap.dim_module.module_serial IS 'Tiers-per-harvest code and serial within the facility';
COMMENT ON COLUMN olap.dim_module.column_count IS 'Number of columns (variety mix)';
COMMENT ON COLUMN olap.dim_module.row_count IS 'Number of rows (output allocation)';
COMMENT ON COLUMN olap.dim_module.shaft_count IS 'Number of shafts';
COMMENT ON COLUMN olap.dim_module.tiers_per_shaft IS 'Crate tiers per shaft';
COMMENT ON COLUMN olap.dim_module.module_status IS 'Planned, commissioning, operating, idle';
COMMENT ON COLUMN olap.dim_module.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_module.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_module.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_module.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_module.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_module.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_module.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_physical_position IS 'DIM-005. Grain: One row per fixed position inside a module version (history kept)';
COMMENT ON COLUMN olap.dim_physical_position.physical_position_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_physical_position.position_id IS 'Position identifier = module + column + row';
COMMENT ON COLUMN olap.dim_physical_position.module_key IS 'Module the position belongs to';
COMMENT ON COLUMN olap.dim_physical_position.column_no IS 'Column number (variety mix)';
COMMENT ON COLUMN olap.dim_physical_position.row_no IS 'Row number (output allocation)';
COMMENT ON COLUMN olap.dim_physical_position.shaft_id IS 'Shaft identifier read from the lid barcode';
COMMENT ON COLUMN olap.dim_physical_position.shaft_group_id IS 'Shaft group (environment control zone)';
COMMENT ON COLUMN olap.dim_physical_position.lid_barcode IS 'Barcode printed on the shaft lid';
COMMENT ON COLUMN olap.dim_physical_position.tier_definition IS 'Tier set defined by the barcode (64 or 72 tiers)';
COMMENT ON COLUMN olap.dim_physical_position.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_physical_position.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_physical_position.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_physical_position.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_physical_position.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_physical_position.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_physical_position.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_control_segment IS 'DIM-016. Grain: One row per control segment = floor x shaft group (x 8-tier block on floor 3) inside a module version (history kept)';
COMMENT ON COLUMN olap.dim_control_segment.control_segment_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_control_segment.segment_id IS 'Segment identifier = module + floor + block + shaft group';
COMMENT ON COLUMN olap.dim_control_segment.module_key IS 'Module';
COMMENT ON COLUMN olap.dim_control_segment.floor_level IS 'Building floor (5 sowing input and first dark day, 4 dark, 3 greening, 2 growing, 1 drying and harvest)';
COMMENT ON COLUMN olap.dim_control_segment.tier_block_no IS '8-tier block inside the floor where light timing is set per block (floor 3); 1 elsewhere';
COMMENT ON COLUMN olap.dim_control_segment.tier_from IS 'First tier of the segment (counted from the top)';
COMMENT ON COLUMN olap.dim_control_segment.tier_to IS 'Last tier of the segment';
COMMENT ON COLUMN olap.dim_control_segment.shaft_group_id IS 'Shaft group (rows controlled together)';
COMMENT ON COLUMN olap.dim_control_segment.growth_stage_key IS 'Growth stage the crates are in on this floor';
COMMENT ON COLUMN olap.dim_control_segment.hvac_served IS 'Air handling controlled in this segment';
COMMENT ON COLUMN olap.dim_control_segment.lighting_served IS 'Lighting controlled in this segment';
COMMENT ON COLUMN olap.dim_control_segment.irrigation_served IS 'Nozzles or mist controlled in this segment';
COMMENT ON COLUMN olap.dim_control_segment.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_control_segment.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_control_segment.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_control_segment.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_control_segment.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_control_segment.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_control_segment.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_crop IS 'DIM-006. Grain: One row per crop version (history kept)';
COMMENT ON COLUMN olap.dim_crop.crop_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_crop.crop_id IS 'Crop identifier';
COMMENT ON COLUMN olap.dim_crop.crop_name IS 'Crop name';
COMMENT ON COLUMN olap.dim_crop.crop_category IS 'Microgreens or leafy greens';
COMMENT ON COLUMN olap.dim_crop.module_class IS 'Module class the crop grows in (SS, CS-03, CS-02, CS-01)';
COMMENT ON COLUMN olap.dim_crop.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_crop.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_crop.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_crop.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_crop.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_crop.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_crop.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_variety IS 'DIM-007. Grain: One row per variety version (history kept)';
COMMENT ON COLUMN olap.dim_variety.variety_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_variety.variety_id IS 'Variety identifier';
COMMENT ON COLUMN olap.dim_variety.crop_key IS 'Crop of the variety';
COMMENT ON COLUMN olap.dim_variety.variety_name IS 'Variety name';
COMMENT ON COLUMN olap.dim_variety.variety_code IS 'Supplier or internal variety code';
COMMENT ON COLUMN olap.dim_variety.standard_cycle_days IS 'Standard days from sowing to harvest [unit: day]';
COMMENT ON COLUMN olap.dim_variety.standard_dark_days IS 'Standard days in darkness [unit: day]';
COMMENT ON COLUMN olap.dim_variety.seed_rate_g_per_crate IS 'Standard seed weight per crate (empty for transplanted crops) [unit: g]';
COMMENT ON COLUMN olap.dim_variety.standard_tsw_g IS 'Standard thousand-seed weight (seed size) [unit: g]';
COMMENT ON COLUMN olap.dim_variety.default_seed_method_key IS 'Seed disinfection method chosen for the variety (selectable; a batch may use another)';
COMMENT ON COLUMN olap.dim_variety.default_substrate_mix_key IS 'Substrate mix used for the variety';
COMMENT ON COLUMN olap.dim_variety.operating_profile_key IS 'Crop operating profile (8, 3, 2 or 1 harvest configuration)';
COMMENT ON COLUMN olap.dim_variety.growth_cycle_key IS 'Standard growth cycle';
COMMENT ON COLUMN olap.dim_variety.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_variety.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_variety.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_variety.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_variety.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_variety.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_variety.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_production_lot IS 'DIM-008. Grain: One row per production LOT';
COMMENT ON COLUMN olap.dim_production_lot.production_lot_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_production_lot.lot_id IS 'LOT identifier, new at every sowing';
COMMENT ON COLUMN olap.dim_production_lot.module_key IS 'Module the LOT is grown in (module ID is never the LOT ID)';
COMMENT ON COLUMN olap.dim_production_lot.crop_key IS 'Crop';
COMMENT ON COLUMN olap.dim_production_lot.variety_key IS 'Variety';
COMMENT ON COLUMN olap.dim_production_lot.recipe_key IS 'Recipe version the LOT is grown under';
COMMENT ON COLUMN olap.dim_production_lot.seed_lot_key IS 'Seed lot used';
COMMENT ON COLUMN olap.dim_production_lot.seed_treatment_batch_key IS 'Seed disinfection batch the sown seed came from';
COMMENT ON COLUMN olap.dim_production_lot.substrate_key IS 'Main substrate batch used (other component batches through the stock records of the day)';
COMMENT ON COLUMN olap.dim_production_lot.substrate_mix_key IS 'Substrate mix used';
COMMENT ON COLUMN olap.dim_production_lot.substrate_treatment_batch_key IS 'Substrate sterilization batch (CS mixes)';
COMMENT ON COLUMN olap.dim_production_lot.operating_profile_key IS 'Operating profile of the LOT';
COMMENT ON COLUMN olap.dim_production_lot.shaft_configuration_key IS 'Shaft set-up the LOT runs in';
COMMENT ON COLUMN olap.dim_production_lot.harvest_spec_key IS 'Harvest specification';
COMMENT ON COLUMN olap.dim_production_lot.operating_rule_key IS 'Operating rule the LOT runs under';
COMMENT ON COLUMN olap.dim_production_lot.sowing_date IS 'Sowing date';
COMMENT ON COLUMN olap.dim_production_lot.planned_harvest_date IS 'Planned harvest date';
COMMENT ON COLUMN olap.dim_production_lot.crate_count IS 'Crates sown in the LOT [unit: crate]';
COMMENT ON COLUMN olap.dim_production_lot.production_status_key IS 'Current LOT status';
COMMENT ON COLUMN olap.dim_production_lot.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_production_lot.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_production_lot.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_production_lot.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_growth_stage IS 'DIM-009. Grain: One row per growth stage version (history kept)';
COMMENT ON COLUMN olap.dim_growth_stage.growth_stage_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_growth_stage.stage_code IS 'Stage code';
COMMENT ON COLUMN olap.dim_growth_stage.stage_name IS 'Sowing, dark germination, greening, growing, pre-harvest drying';
COMMENT ON COLUMN olap.dim_growth_stage.sequence_no IS 'Order of the stage';
COMMENT ON COLUMN olap.dim_growth_stage.light_condition IS 'Dark or light';
COMMENT ON COLUMN olap.dim_growth_stage.floor_level IS 'Floor where the stage happens in the shaft';
COMMENT ON COLUMN olap.dim_growth_stage.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_growth_stage.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_growth_stage.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_growth_stage.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_growth_stage.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_growth_stage.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_growth_stage.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_product IS 'DIM-010. Grain: One row per product (SKU, stock keeping unit) version (history kept)';
COMMENT ON COLUMN olap.dim_product.product_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_product.product_id IS 'Product identifier';
COMMENT ON COLUMN olap.dim_product.product_name IS 'Product name';
COMMENT ON COLUMN olap.dim_product.crop_key IS 'Crop';
COMMENT ON COLUMN olap.dim_product.variety_key IS 'Variety';
COMMENT ON COLUMN olap.dim_product.product_type IS 'Raw produce, egg, fertilizer, kitchen product (kimchi, sauce), bakery product';
COMMENT ON COLUMN olap.dim_product.packaging_key IS 'Standard packaging';
COMMENT ON COLUMN olap.dim_product.net_weight_kg IS 'Net weight per sales unit [unit: kg]';
COMMENT ON COLUMN olap.dim_product.producing_site_type IS 'Where it is made: production hub, poultry farm, fertilizer plant, central kitchen, bakery';
COMMENT ON COLUMN olap.dim_product.shelf_life_days IS 'Shelf life from production (PLACEHOLDER where not measured) [unit: day]';
COMMENT ON COLUMN olap.dim_product.temperature_zone IS 'CHILLED, AMBIENT, FROZEN; bread travels on its own route';
COMMENT ON COLUMN olap.dim_product.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_product.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_product.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_product.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_product.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_product.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_product.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_organization IS 'DIM-011. Grain: One row per organization unit version (history kept)';
COMMENT ON COLUMN olap.dim_organization.organization_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_organization.org_unit_id IS 'Organization unit identifier';
COMMENT ON COLUMN olap.dim_organization.legal_entity_key IS 'Legal entity of the unit';
COMMENT ON COLUMN olap.dim_organization.unit_name IS 'Unit name';
COMMENT ON COLUMN olap.dim_organization.unit_type IS 'Department, team, operating unit';
COMMENT ON COLUMN olap.dim_organization.parent_org_unit_id IS 'Parent unit';
COMMENT ON COLUMN olap.dim_organization.location_key IS 'Hub where the unit works';
COMMENT ON COLUMN olap.dim_organization.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_organization.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_organization.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_organization.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_organization.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_organization.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_organization.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_supplier IS 'DIM-012. Grain: One row per supplier version (history kept)';
COMMENT ON COLUMN olap.dim_supplier.supplier_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_supplier.supplier_id IS 'Supplier identifier';
COMMENT ON COLUMN olap.dim_supplier.supplier_name IS 'Supplier name';
COMMENT ON COLUMN olap.dim_supplier.supplier_category IS 'Seed, substrate, packaging, energy, equipment';
COMMENT ON COLUMN olap.dim_supplier.country_code IS 'Supplier country';
COMMENT ON COLUMN olap.dim_supplier.certification IS 'Certifications held';
COMMENT ON COLUMN olap.dim_supplier.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_supplier.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_supplier.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_supplier.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_supplier.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_supplier.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_supplier.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_customer IS 'DIM-013. Grain: One row per customer version (history kept)';
COMMENT ON COLUMN olap.dim_customer.customer_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_customer.customer_id IS 'Customer identifier';
COMMENT ON COLUMN olap.dim_customer.customer_name IS 'Customer name';
COMMENT ON COLUMN olap.dim_customer.customer_type IS 'Own store, canteen, contract caterer, restaurant, distributor, farm (fertilizer buyer), internal kitchen, bakery';
COMMENT ON COLUMN olap.dim_customer.is_internal IS 'Customer is a group entity or site';
COMMENT ON COLUMN olap.dim_customer.service_area_key IS 'Service area of the customer';
COMMENT ON COLUMN olap.dim_customer.delivery_line_key IS 'Delivery line serving the customer';
COMMENT ON COLUMN olap.dim_customer.contract_start_date IS 'Supply contract start';
COMMENT ON COLUMN olap.dim_customer.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_customer.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_customer.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_customer.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_customer.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_customer.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_customer.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_employee IS 'DIM-014. Grain: One row per employee (pseudonymised) version (history kept)';
COMMENT ON COLUMN olap.dim_employee.employee_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_employee.employee_id IS 'Pseudonymised employee identifier; no names stored';
COMMENT ON COLUMN olap.dim_employee.org_unit_key IS 'Organization unit';
COMMENT ON COLUMN olap.dim_employee.job_role IS 'Operator, inspector, driver, manager';
COMMENT ON COLUMN olap.dim_employee.home_zone_key IS 'Hygiene zone the person normally works in';
COMMENT ON COLUMN olap.dim_employee.skill_level IS 'Skill level';
COMMENT ON COLUMN olap.dim_employee.employment_type IS 'Full-time, part-time, contract';
COMMENT ON COLUMN olap.dim_employee.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_employee.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_employee.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_employee.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_employee.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_employee.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_employee.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_equipment IS 'DIM-015. Grain: One row per equipment, device or sensor asset version (history kept)';
COMMENT ON COLUMN olap.dim_equipment.equipment_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_equipment.equipment_id IS 'Equipment identifier';
COMMENT ON COLUMN olap.dim_equipment.equipment_type IS 'HVAC, LED lighting, nozzle, lift, inter-floor lift, stacking station, AMR, sensor, washer';
COMMENT ON COLUMN olap.dim_equipment.manufacturer IS 'Manufacturer';
COMMENT ON COLUMN olap.dim_equipment.model IS 'Model';
COMMENT ON COLUMN olap.dim_equipment.facility_key IS 'Facility';
COMMENT ON COLUMN olap.dim_equipment.module_key IS 'Module served, if any';
COMMENT ON COLUMN olap.dim_equipment.install_date IS 'Installation date';
COMMENT ON COLUMN olap.dim_equipment.rated_power_kw IS 'Rated power [unit: kW]';
COMMENT ON COLUMN olap.dim_equipment.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_equipment.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_equipment.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_equipment.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_equipment.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_equipment.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_equipment.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_production_process IS 'DIM-101. Grain: One row per production process step version (history kept)';
COMMENT ON COLUMN olap.dim_production_process.production_process_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_production_process.process_code IS 'Process code';
COMMENT ON COLUMN olap.dim_production_process.process_name IS 'Seed receipt, seed disinfection, seed soaking, seed input, sowing, frame fixing, inter-floor lift, bundle stacking, AMR transfer, placement, germination, descent, harvest';
COMMENT ON COLUMN olap.dim_production_process.sequence_no IS 'Order in the cycle';
COMMENT ON COLUMN olap.dim_production_process.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_production_process.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_production_process.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_production_process.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_production_process.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_production_process.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_production_process.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_production_recipe IS 'DIM-102. Grain: One row per growth recipe version version (history kept)';
COMMENT ON COLUMN olap.dim_production_recipe.production_recipe_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_production_recipe.recipe_id IS 'Recipe identifier';
COMMENT ON COLUMN olap.dim_production_recipe.recipe_version IS 'Version; a change creates a new row';
COMMENT ON COLUMN olap.dim_production_recipe.variety_key IS 'Variety the recipe is for';
COMMENT ON COLUMN olap.dim_production_recipe.cycle_days IS 'Days from sowing to harvest [unit: day]';
COMMENT ON COLUMN olap.dim_production_recipe.dark_tiers IS 'Tiers kept dark [unit: tier]';
COMMENT ON COLUMN olap.dim_production_recipe.irrigation_pattern IS 'Irrigation pattern by 8-tier block';
COMMENT ON COLUMN olap.dim_production_recipe.approved_by_key IS 'Person who approved the version';
COMMENT ON COLUMN olap.dim_production_recipe.effective_from IS 'First sowing date allowed with this version';
COMMENT ON COLUMN olap.dim_production_recipe.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_production_recipe.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_production_recipe.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_production_recipe.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_production_recipe.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_production_recipe.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_production_recipe.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_seed_lot IS 'DIM-103. Grain: One row per seed lot version (history kept)';
COMMENT ON COLUMN olap.dim_seed_lot.seed_lot_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_seed_lot.seed_lot_id IS 'Seed lot identifier';
COMMENT ON COLUMN olap.dim_seed_lot.supplier_key IS 'Seed supplier';
COMMENT ON COLUMN olap.dim_seed_lot.variety_key IS 'Variety';
COMMENT ON COLUMN olap.dim_seed_lot.supplier_lot_no IS 'Lot number printed by the seed supplier';
COMMENT ON COLUMN olap.dim_seed_lot.tested_germination_rate_pct IS 'Germination rate tested on receipt [unit: %]';
COMMENT ON COLUMN olap.dim_seed_lot.thousand_seed_weight_g IS 'Thousand-seed weight of the lot (seed size) [unit: g]';
COMMENT ON COLUMN olap.dim_seed_lot.seed_size_grade IS 'Seed size grade from the supplier certificate (S, M, L)';
COMMENT ON COLUMN olap.dim_seed_lot.supplier_pretreated IS 'Seed already treated by the supplier';
COMMENT ON COLUMN olap.dim_seed_lot.received_date IS 'Date received';
COMMENT ON COLUMN olap.dim_seed_lot.expiry_date IS 'Expiry date';
COMMENT ON COLUMN olap.dim_seed_lot.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_seed_lot.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_seed_lot.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_seed_lot.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_seed_lot.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_seed_lot.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_seed_lot.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_substrate IS 'DIM-104. Grain: One row per substrate batch version (history kept)';
COMMENT ON COLUMN olap.dim_substrate.substrate_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_substrate.substrate_batch_id IS 'Substrate batch identifier (one received batch of one material)';
COMMENT ON COLUMN olap.dim_substrate.material_key IS 'Substrate material received (coco peat, perlite, peat moss)';
COMMENT ON COLUMN olap.dim_substrate.substrate_type IS 'Substrate type';
COMMENT ON COLUMN olap.dim_substrate.supplier_batch_no IS 'Batch number printed by the supplier';
COMMENT ON COLUMN olap.dim_substrate.supplier_key IS 'Supplier';
COMMENT ON COLUMN olap.dim_substrate.received_date IS 'Date received';
COMMENT ON COLUMN olap.dim_substrate.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_substrate.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_substrate.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_substrate.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_substrate.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_substrate.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_substrate.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_work_operation IS 'DIM-105. Grain: One row per work operation version (history kept)';
COMMENT ON COLUMN olap.dim_work_operation.work_operation_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_work_operation.operation_code IS 'Operation code';
COMMENT ON COLUMN olap.dim_work_operation.operation_name IS 'Operation name';
COMMENT ON COLUMN olap.dim_work_operation.operation_category IS 'Manual, automated, semi-automated';
COMMENT ON COLUMN olap.dim_work_operation.standard_minutes IS 'Standard time per unit [unit: min]';
COMMENT ON COLUMN olap.dim_work_operation.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_work_operation.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_work_operation.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_work_operation.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_work_operation.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_work_operation.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_work_operation.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_production_status IS 'DIM-106. Grain: One row per production status version (history kept)';
COMMENT ON COLUMN olap.dim_production_status.production_status_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_production_status.status_code IS 'Status code';
COMMENT ON COLUMN olap.dim_production_status.status_name IS 'Waiting, in progress, completed, stopped';
COMMENT ON COLUMN olap.dim_production_status.is_terminal IS 'Status ends the LOT';
COMMENT ON COLUMN olap.dim_production_status.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_production_status.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_production_status.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_production_status.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_production_status.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_production_status.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_production_status.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_harvest_method IS 'DIM-107. Grain: One row per harvest method version (history kept)';
COMMENT ON COLUMN olap.dim_harvest_method.harvest_method_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_harvest_method.harvest_method_code IS 'Harvest method code';
COMMENT ON COLUMN olap.dim_harvest_method.method_name IS 'Harvest method';
COMMENT ON COLUMN olap.dim_harvest_method.cut_height_mm IS 'Cut height above substrate [unit: mm]';
COMMENT ON COLUMN olap.dim_harvest_method.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_harvest_method.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_harvest_method.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_harvest_method.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_harvest_method.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_harvest_method.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_harvest_method.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_crop_operating_profile IS 'DIM-110. Grain: One row per crop operating profile version (history kept)';
COMMENT ON COLUMN olap.dim_crop_operating_profile.crop_operating_profile_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_crop_operating_profile.operating_profile_code IS 'Operating profile code, separate from module type';
COMMENT ON COLUMN olap.dim_crop_operating_profile.operating_profile_name IS 'Microgreens, small salad, leafy greens, large crop';
COMMENT ON COLUMN olap.dim_crop_operating_profile.harvest_configuration_key IS 'Harvest configuration (8, 3, 2 or 1)';
COMMENT ON COLUMN olap.dim_crop_operating_profile.crop_size_class_key IS 'Crop size class';
COMMENT ON COLUMN olap.dim_crop_operating_profile.module_class IS 'Module class that runs the profile (one class per profile)';
COMMENT ON COLUMN olap.dim_crop_operating_profile.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_crop_operating_profile.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_crop_operating_profile.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_crop_operating_profile.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_crop_operating_profile.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_crop_operating_profile.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_crop_operating_profile.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_harvest_configuration IS 'DIM-111. Grain: One row per harvest configuration version (history kept)';
COMMENT ON COLUMN olap.dim_harvest_configuration.harvest_configuration_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_harvest_configuration.harvest_configuration_code IS 'Tiers moved per harvest: 8, 3, 2 or 1';
COMMENT ON COLUMN olap.dim_harvest_configuration.tiers_per_harvest IS 'Tiers that descend and are harvested together [unit: tier]';
COMMENT ON COLUMN olap.dim_harvest_configuration.configuration_name IS 'SS microgreens, CS-03 small salad, CS-02 leafy greens, CS-01 large crop';
COMMENT ON COLUMN olap.dim_harvest_configuration.density_class IS 'High density to per-plant space';
COMMENT ON COLUMN olap.dim_harvest_configuration.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_harvest_configuration.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_harvest_configuration.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_harvest_configuration.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_harvest_configuration.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_harvest_configuration.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_harvest_configuration.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_crop_size_class IS 'DIM-112. Grain: One row per crop size class version (history kept)';
COMMENT ON COLUMN olap.dim_crop_size_class.crop_size_class_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_crop_size_class.size_class_code IS 'MICRO, SMALL, STANDARD, LARGE';
COMMENT ON COLUMN olap.dim_crop_size_class.size_class_name IS 'Size class name';
COMMENT ON COLUMN olap.dim_crop_size_class.typical_max_height_mm IS 'Typical final plant height (to set per crop) [unit: mm]';
COMMENT ON COLUMN olap.dim_crop_size_class.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_crop_size_class.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_crop_size_class.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_crop_size_class.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_crop_size_class.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_crop_size_class.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_crop_size_class.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_shaft_configuration IS 'DIM-113. Grain: One row per shaft configuration version (history kept)';
COMMENT ON COLUMN olap.dim_shaft_configuration.shaft_configuration_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_shaft_configuration.shaft_configuration_id IS 'Shaft set-up identifier';
COMMENT ON COLUMN olap.dim_shaft_configuration.harvest_configuration_key IS 'Harvest configuration the set-up serves';
COMMENT ON COLUMN olap.dim_shaft_configuration.tiers_per_shaft IS 'Active tiers in the shaft (barcode-defined) [unit: tier]';
COMMENT ON COLUMN olap.dim_shaft_configuration.tier_pitch_mm IS 'Vertical spacing between crates (to set per configuration) [unit: mm]';
COMMENT ON COLUMN olap.dim_shaft_configuration.crate_type IS 'Crate type and depth (A, B)';
COMMENT ON COLUMN olap.dim_shaft_configuration.dark_tiers IS 'Tiers kept dark [unit: tier]';
COMMENT ON COLUMN olap.dim_shaft_configuration.irrigated_blocks IS 'Irrigated tier blocks';
COMMENT ON COLUMN olap.dim_shaft_configuration.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_shaft_configuration.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_shaft_configuration.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_shaft_configuration.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_shaft_configuration.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_shaft_configuration.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_shaft_configuration.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_growth_cycle IS 'DIM-114. Grain: One row per growth cycle version (history kept)';
COMMENT ON COLUMN olap.dim_growth_cycle.growth_cycle_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_growth_cycle.growth_cycle_id IS 'Growth cycle identifier';
COMMENT ON COLUMN olap.dim_growth_cycle.variety_key IS 'Variety';
COMMENT ON COLUMN olap.dim_growth_cycle.operating_profile_key IS 'Operating profile';
COMMENT ON COLUMN olap.dim_growth_cycle.cycle_days IS 'Days from sowing to harvest [unit: day]';
COMMENT ON COLUMN olap.dim_growth_cycle.dark_days IS 'Days in darkness [unit: day]';
COMMENT ON COLUMN olap.dim_growth_cycle.harvests_per_day IS 'Harvest steps per day per shaft [unit: count]';
COMMENT ON COLUMN olap.dim_growth_cycle.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_growth_cycle.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_growth_cycle.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_growth_cycle.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_growth_cycle.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_growth_cycle.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_growth_cycle.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_harvest_specification IS 'DIM-115. Grain: One row per harvest specification version (history kept)';
COMMENT ON COLUMN olap.dim_harvest_specification.harvest_specification_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_harvest_specification.harvest_spec_id IS 'Harvest specification identifier';
COMMENT ON COLUMN olap.dim_harvest_specification.operating_profile_key IS 'Operating profile';
COMMENT ON COLUMN olap.dim_harvest_specification.harvest_method_key IS 'Harvest method';
COMMENT ON COLUMN olap.dim_harvest_specification.product_form IS 'Cut greens, whole head, root-on plant';
COMMENT ON COLUMN olap.dim_harvest_specification.target_unit_weight_g IS 'Target weight per crate or per plant (to set per crop) [unit: g]';
COMMENT ON COLUMN olap.dim_harvest_specification.product_key IS 'Product made';
COMMENT ON COLUMN olap.dim_harvest_specification.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_harvest_specification.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_harvest_specification.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_harvest_specification.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_harvest_specification.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_harvest_specification.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_harvest_specification.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_operating_rule IS 'DIM-116. Grain: One row per operating rule (crop profile x harvest configuration x shaft configuration) version (history kept)';
COMMENT ON COLUMN olap.dim_operating_rule.operating_rule_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_operating_rule.operating_rule_id IS 'Rule identifier';
COMMENT ON COLUMN olap.dim_operating_rule.operating_profile_key IS 'Crop operating profile the rule allows';
COMMENT ON COLUMN olap.dim_operating_rule.harvest_configuration_key IS 'Harvest configuration (8, 3, 2 or 1)';
COMMENT ON COLUMN olap.dim_operating_rule.shaft_configuration_key IS 'Shaft set-up required';
COMMENT ON COLUMN olap.dim_operating_rule.module_class IS 'Module class the rule applies to (SS, CS-03, CS-02, CS-01)';
COMMENT ON COLUMN olap.dim_operating_rule.crates_per_harvest_unit IS 'Crates in one harvest unit (= tiers per harvest) [unit: crate]';
COMMENT ON COLUMN olap.dim_operating_rule.harvest_steps_per_day IS 'Harvest steps per shaft per day [unit: count]';
COMMENT ON COLUMN olap.dim_operating_rule.shaft_capacity_crates_per_day IS 'Crates one shaft delivers per day (crates per unit x steps) [unit: crate]';
COMMENT ON COLUMN olap.dim_operating_rule.min_tier_pitch_mm IS 'Smallest tier pitch the crop needs [unit: mm]';
COMMENT ON COLUMN olap.dim_operating_rule.max_plant_height_mm IS 'Tallest plant the set-up accepts (to set per crop) [unit: mm]';
COMMENT ON COLUMN olap.dim_operating_rule.changeover_days IS 'Days a shaft is idle when switching to this set-up [unit: day]';
COMMENT ON COLUMN olap.dim_operating_rule.is_allowed IS 'Combination allowed in planning and simulation';
COMMENT ON COLUMN olap.dim_operating_rule.rule_basis IS 'Where the rule comes from (project decision, design, placeholder)';
COMMENT ON COLUMN olap.dim_operating_rule.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_operating_rule.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_operating_rule.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_operating_rule.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_operating_rule.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_operating_rule.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_operating_rule.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_sanitation_method IS 'DIM-117. Grain: One row per sanitation method (selectable; seed, substrate, water, crate, frame, surface, pipe, air, waste) version (history kept)';
COMMENT ON COLUMN olap.dim_sanitation_method.sanitation_method_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_sanitation_method.method_code IS 'Method code';
COMMENT ON COLUMN olap.dim_sanitation_method.method_name IS 'Method name';
COMMENT ON COLUMN olap.dim_sanitation_method.target_type IS 'What is treated: SEED, SUBSTRATE, WATER, CRATE, FRAME, SURFACE, PIPE, AIR, WASTE, HOUSE (poultry house turnover)';
COMMENT ON COLUMN olap.dim_sanitation_method.method_category IS 'Chemical, thermal, physical, filtration, disposal, none';
COMMENT ON COLUMN olap.dim_sanitation_method.agent_material_key IS 'Disinfectant or cleaning agent (empty for thermal, physical or none)';
COMMENT ON COLUMN olap.dim_sanitation_method.standard_concentration_ppm IS 'Standard concentration (SETPOINT) [unit: ppm]';
COMMENT ON COLUMN olap.dim_sanitation_method.standard_temp_c IS 'Standard solution, water or steam temperature (SETPOINT) [unit: degC]';
COMMENT ON COLUMN olap.dim_sanitation_method.standard_duration_min IS 'Standard contact time (SETPOINT) [unit: min]';
COMMENT ON COLUMN olap.dim_sanitation_method.rinse_required IS 'Rinse with clean water after treatment';
COMMENT ON COLUMN olap.dim_sanitation_method.dry_required IS 'Drying required before reuse';
COMMENT ON COLUMN olap.dim_sanitation_method.standard_soak_min IS 'Seed soaking time after treatment, 0 = sown dry (SETPOINT) [unit: min]';
COMMENT ON COLUMN olap.dim_sanitation_method.method_basis IS 'Source of the standard values or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_sanitation_method.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_sanitation_method.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_sanitation_method.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_sanitation_method.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_sanitation_method.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_sanitation_method.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_sanitation_method.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_treatment_batch IS 'DIM-118. Grain: One row per treatment batch of seed or substrate';
COMMENT ON COLUMN olap.dim_treatment_batch.treatment_batch_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_treatment_batch.treatment_batch_id IS 'Batch identifier (target + hub + item + date + serial)';
COMMENT ON COLUMN olap.dim_treatment_batch.target_type IS 'SEED or SUBSTRATE';
COMMENT ON COLUMN olap.dim_treatment_batch.seed_lot_key IS 'Seed lot treated (seed batches)';
COMMENT ON COLUMN olap.dim_treatment_batch.substrate_key IS 'Substrate batch treated (substrate batches)';
COMMENT ON COLUMN olap.dim_treatment_batch.method_key IS 'Method used for this batch (selected)';
COMMENT ON COLUMN olap.dim_treatment_batch.location_key IS 'Hub that treated the batch';
COMMENT ON COLUMN olap.dim_treatment_batch.treatment_date IS 'Treatment date';
COMMENT ON COLUMN olap.dim_treatment_batch.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_treatment_batch.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_treatment_batch.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_treatment_batch.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_substrate_mix IS 'DIM-119. Grain: One row per substrate mix (materials, depth and volume per crate) version (history kept)';
COMMENT ON COLUMN olap.dim_substrate_mix.substrate_mix_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_substrate_mix.mix_id IS 'Mix identifier';
COMMENT ON COLUMN olap.dim_substrate_mix.mix_name IS 'Mix name';
COMMENT ON COLUMN olap.dim_substrate_mix.module_type IS 'Module family the mix is for (SS or CS)';
COMMENT ON COLUMN olap.dim_substrate_mix.module_class IS 'Module class the mix is for (SS, CS-03, CS-02, CS-01)';
COMMENT ON COLUMN olap.dim_substrate_mix.depth_mm IS 'Substrate depth in the crate [unit: mm]';
COMMENT ON COLUMN olap.dim_substrate_mix.volume_l_per_crate IS 'Standard substrate volume per crate [unit: L]';
COMMENT ON COLUMN olap.dim_substrate_mix.nutrient_preloaded IS 'Nutrient for the cycle mixed into the substrate at sowing (CS)';
COMMENT ON COLUMN olap.dim_substrate_mix.sterilization_method_key IS 'Substrate sterilization method (selectable)';
COMMENT ON COLUMN olap.dim_substrate_mix.mix_basis IS 'Source of the values or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_substrate_mix.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_substrate_mix.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_substrate_mix.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_substrate_mix.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_substrate_mix.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_substrate_mix.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_substrate_mix.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_substrate_mix_component IS 'DIM-120. Grain: One row per material share in a substrate mix (bridge) version (history kept)';
COMMENT ON COLUMN olap.dim_substrate_mix_component.substrate_mix_component_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_substrate_mix_component.mix_component_id IS 'Component identifier = mix + material';
COMMENT ON COLUMN olap.dim_substrate_mix_component.mix_key IS 'Substrate mix';
COMMENT ON COLUMN olap.dim_substrate_mix_component.material_key IS 'Substrate material (coco peat, perlite, peat moss)';
COMMENT ON COLUMN olap.dim_substrate_mix_component.share_pct IS 'Share of the mix by volume (components add to 100) [unit: %]';
COMMENT ON COLUMN olap.dim_substrate_mix_component.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_substrate_mix_component.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_substrate_mix_component.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_substrate_mix_component.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_substrate_mix_component.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_substrate_mix_component.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_substrate_mix_component.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_hygiene_zone IS 'DIM-121. Grain: One row per hygiene zone version (history kept)';
COMMENT ON COLUMN olap.dim_hygiene_zone.hygiene_zone_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_hygiene_zone.zone_id IS 'Zone identifier (facility + zone code)';
COMMENT ON COLUMN olap.dim_hygiene_zone.facility_key IS 'Facility';
COMMENT ON COLUMN olap.dim_hygiene_zone.zone_name IS 'Zone name';
COMMENT ON COLUMN olap.dim_hygiene_zone.zone_function IS 'Receipt, pre-treatment, sowing, growing, harvest, washing, packing, waste';
COMMENT ON COLUMN olap.dim_hygiene_zone.floor_level IS 'Floor';
COMMENT ON COLUMN olap.dim_hygiene_zone.hygiene_class IS 'CLEAN, INTERMEDIATE or DIRTY; people and items move only from clean to dirty without a hygiene step';
COMMENT ON COLUMN olap.dim_hygiene_zone.gowning_required IS 'Gowning and hand wash required to enter';
COMMENT ON COLUMN olap.dim_hygiene_zone.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_hygiene_zone.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_hygiene_zone.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_hygiene_zone.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_hygiene_zone.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_hygiene_zone.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_hygiene_zone.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_poultry_house IS 'DIM-122. Grain: One row per poultry house of a free-range laying farm version (history kept)';
COMMENT ON COLUMN olap.dim_poultry_house.poultry_house_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_poultry_house.house_id IS 'House identifier (farm site + house number)';
COMMENT ON COLUMN olap.dim_poultry_house.site_key IS 'Poultry farm site';
COMMENT ON COLUMN olap.dim_poultry_house.location_key IS 'Hub the farm belongs to';
COMMENT ON COLUMN olap.dim_poultry_house.house_no IS 'House number 1 to 10 on the ring';
COMMENT ON COLUMN olap.dim_poultry_house.ring_next_house_no IS 'Next house in the counter-clockwise ring (1-6 and 5-10 joined)';
COMMENT ON COLUMN olap.dim_poultry_house.house_role IS 'LAYING; house 10 takes in pullets, house 1 sends spent hens out';
COMMENT ON COLUMN olap.dim_poultry_house.capacity_birds IS 'Birds the house holds (4,000 to 5,000 per house) [unit: bird]';
COMMENT ON COLUMN olap.dim_poultry_house.width_m IS 'House width [unit: m]';
COMMENT ON COLUMN olap.dim_poultry_house.has_range IS 'Own fenced free-range plot with trees';
COMMENT ON COLUMN olap.dim_poultry_house.house_basis IS 'Source of the values or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_poultry_house.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_poultry_house.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_poultry_house.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_poultry_house.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_poultry_house.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_poultry_house.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_poultry_house.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_flock IS 'DIM-123. Grain: One row per flock of laying hens raised from chicks on the farm';
COMMENT ON COLUMN olap.dim_flock.flock_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_flock.flock_id IS 'Flock identifier';
COMMENT ON COLUMN olap.dim_flock.site_key IS 'Poultry farm site';
COMMENT ON COLUMN olap.dim_flock.breed IS 'Native Korean laying breed, chosen for avian influenza resistance';
COMMENT ON COLUMN olap.dim_flock.hatch_date IS 'Hatch date of the chicks';
COMMENT ON COLUMN olap.dim_flock.placement_date IS 'Date placed into house 10 from the rearing line';
COMMENT ON COLUMN olap.dim_flock.placed_birds IS 'Birds placed [unit: bird]';
COMMENT ON COLUMN olap.dim_flock.planned_depletion_date IS 'Planned date the spent hens leave from house 1 (PLACEHOLDER)';
COMMENT ON COLUMN olap.dim_flock.flock_status IS 'REARING, LAYING, DEPLETED';
COMMENT ON COLUMN olap.dim_flock.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_flock.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_flock.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_flock.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_product_lot IS 'DIM-124. Grain: One row per product LOT: what one packing run, egg day or fertilizer batch made';
COMMENT ON COLUMN olap.dim_product_lot.product_lot_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_product_lot.product_lot_id IS 'Product LOT identifier; the box number is this identifier and a serial number';
COMMENT ON COLUMN olap.dim_product_lot.lot_type IS 'PRODUCE, EGG or FERTILIZER';
COMMENT ON COLUMN olap.dim_product_lot.product_key IS 'Product';
COMMENT ON COLUMN olap.dim_product_lot.variety_key IS 'Variety, for produce';
COMMENT ON COLUMN olap.dim_product_lot.location_key IS 'Hub that made it; it stays the same when boxes move to another hub';
COMMENT ON COLUMN olap.dim_product_lot.producer_party_key IS 'Farming corporation that made it and owns it until it is sold or bought by Saessak Holdings Korea';
COMMENT ON COLUMN olap.dim_product_lot.packed_date IS 'Date packed or graded';
COMMENT ON COLUMN olap.dim_product_lot.use_by_date IS 'Packed date plus the shelf life of the product; empty where the product has none';
COMMENT ON COLUMN olap.dim_product_lot.quantity_packed IS 'Units made: 5 kg boxes, eggs or 20 kg bags';
COMMENT ON COLUMN olap.dim_product_lot.net_weight_kg IS 'Net weight made [unit: kg]';
COMMENT ON COLUMN olap.dim_product_lot.release_status IS 'HELD until the inspection result is in, then RELEASED or REJECTED; only RELEASED may be loaded';
COMMENT ON COLUMN olap.dim_product_lot.release_ts IS 'Time the status was set (UTC)';
COMMENT ON COLUMN olap.dim_product_lot.released_by_key IS 'Who set the status';
COMMENT ON COLUMN olap.dim_product_lot.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_product_lot.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_product_lot.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_product_lot.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_environmental_parameter IS 'DIM-201. Grain: One row per environmental parameter version (history kept)';
COMMENT ON COLUMN olap.dim_environmental_parameter.environmental_parameter_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_environmental_parameter.parameter_code IS 'Parameter code';
COMMENT ON COLUMN olap.dim_environmental_parameter.parameter_name IS 'Temperature, relative humidity, CO2, PPFD, airflow, water temperature; water quality (pH, EC, free chlorine, turbidity); air quality (particulate matter, airborne spores)';
COMMENT ON COLUMN olap.dim_environmental_parameter.standard_unit IS 'Standard unit for all readings';
COMMENT ON COLUMN olap.dim_environmental_parameter.physical_min IS 'Lowest physically possible value (outlier check)';
COMMENT ON COLUMN olap.dim_environmental_parameter.physical_max IS 'Highest physically possible value (outlier check)';
COMMENT ON COLUMN olap.dim_environmental_parameter.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_environmental_parameter.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_environmental_parameter.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_environmental_parameter.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_environmental_parameter.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_environmental_parameter.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_environmental_parameter.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_environmental_setpoint IS 'DIM-202. Grain: One row per setpoint version (the only home of target values) version (history kept)';
COMMENT ON COLUMN olap.dim_environmental_setpoint.environmental_setpoint_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_environmental_setpoint.setpoint_id IS 'Setpoint identifier';
COMMENT ON COLUMN olap.dim_environmental_setpoint.recipe_key IS 'Recipe version';
COMMENT ON COLUMN olap.dim_environmental_setpoint.growth_stage_key IS 'Growth stage';
COMMENT ON COLUMN olap.dim_environmental_setpoint.parameter_key IS 'Parameter';
COMMENT ON COLUMN olap.dim_environmental_setpoint.target_value IS 'Target value; value class SETPOINT [unit: by parameter]';
COMMENT ON COLUMN olap.dim_environmental_setpoint.lower_limit IS 'Lowest allowed value; value class SETPOINT. With upper_limit it is the range AI control may adjust within; the controller rejects commands outside it [unit: by parameter]';
COMMENT ON COLUMN olap.dim_environmental_setpoint.upper_limit IS 'Highest allowed value; value class SETPOINT (upper end of the range AI control may adjust within) [unit: by parameter]';
COMMENT ON COLUMN olap.dim_environmental_setpoint.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_environmental_setpoint.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_environmental_setpoint.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_environmental_setpoint.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_environmental_setpoint.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_environmental_setpoint.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_environmental_setpoint.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_control_mode IS 'DIM-203. Grain: One row per control mode version (history kept)';
COMMENT ON COLUMN olap.dim_control_mode.control_mode_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_control_mode.control_mode_code IS 'AUTO, MANUAL, AI (AI acts only inside the setpoint limits; safety interlocks stay with PLCs and dedicated controllers)';
COMMENT ON COLUMN olap.dim_control_mode.control_mode_name IS 'Automatic, manual, AI control';
COMMENT ON COLUMN olap.dim_control_mode.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_control_mode.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_control_mode.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_control_mode.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_control_mode.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_control_mode.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_control_mode.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_sensor IS 'DIM-204. Grain: One row per sensor version (history kept)';
COMMENT ON COLUMN olap.dim_sensor.sensor_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_sensor.sensor_id IS 'Sensor identifier';
COMMENT ON COLUMN olap.dim_sensor.equipment_key IS 'Asset record of the sensor';
COMMENT ON COLUMN olap.dim_sensor.parameter_key IS 'Parameter measured';
COMMENT ON COLUMN olap.dim_sensor.position_key IS 'Position where it is mounted';
COMMENT ON COLUMN olap.dim_sensor.segment_key IS 'Control segment (floor x shaft group) the sensor reads';
COMMENT ON COLUMN olap.dim_sensor.accuracy IS 'Stated accuracy in the parameter unit';
COMMENT ON COLUMN olap.dim_sensor.sampling_interval_s IS 'Sampling interval [unit: s]';
COMMENT ON COLUMN olap.dim_sensor.last_calibration_date IS 'Last calibration';
COMMENT ON COLUMN olap.dim_sensor.calibration_status IS 'Valid, due, overdue';
COMMENT ON COLUMN olap.dim_sensor.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_sensor.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_sensor.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_sensor.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_sensor.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_sensor.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_sensor.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_control_device IS 'DIM-205. Grain: One row per control device version (history kept)';
COMMENT ON COLUMN olap.dim_control_device.control_device_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_control_device.control_device_id IS 'Control device identifier';
COMMENT ON COLUMN olap.dim_control_device.equipment_key IS 'Asset record';
COMMENT ON COLUMN olap.dim_control_device.device_type IS 'HVAC, lighting, nozzle, mist, curtain, lift';
COMMENT ON COLUMN olap.dim_control_device.segment_key IS 'Control segment (floor x shaft group) the device controls';
COMMENT ON COLUMN olap.dim_control_device.controlled_zone IS 'Floor, block and shaft group controlled';
COMMENT ON COLUMN olap.dim_control_device.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_control_device.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_control_device.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_control_device.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_control_device.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_control_device.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_control_device.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_alarm IS 'DIM-206. Grain: One row per alarm type version (history kept)';
COMMENT ON COLUMN olap.dim_alarm.alarm_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_alarm.alarm_code IS 'Alarm code';
COMMENT ON COLUMN olap.dim_alarm.alarm_name IS 'Alarm name';
COMMENT ON COLUMN olap.dim_alarm.severity IS 'Info, warning, critical';
COMMENT ON COLUMN olap.dim_alarm.parameter_key IS 'Parameter, if any';
COMMENT ON COLUMN olap.dim_alarm.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_alarm.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_alarm.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_alarm.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_alarm.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_alarm.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_alarm.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_maintenance IS 'DIM-207. Grain: One row per maintenance type version (history kept)';
COMMENT ON COLUMN olap.dim_maintenance.maintenance_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_maintenance.maintenance_code IS 'Maintenance code';
COMMENT ON COLUMN olap.dim_maintenance.maintenance_name IS 'Maintenance name, incl. air filter change and pipe flushing';
COMMENT ON COLUMN olap.dim_maintenance.is_planned IS 'Planned (preventive) or unplanned (repair)';
COMMENT ON COLUMN olap.dim_maintenance.standard_interval_days IS 'Standard interval [unit: day]';
COMMENT ON COLUMN olap.dim_maintenance.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_maintenance.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_maintenance.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_maintenance.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_maintenance.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_maintenance.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_maintenance.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_quality_standard IS 'DIM-301. Grain: One row per quality standard version version (history kept)';
COMMENT ON COLUMN olap.dim_quality_standard.quality_standard_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_quality_standard.standard_id IS 'Standard identifier with version';
COMMENT ON COLUMN olap.dim_quality_standard.product_key IS 'Product';
COMMENT ON COLUMN olap.dim_quality_standard.min_weight_g_per_crate IS 'Minimum harvest weight per crate [unit: g]';
COMMENT ON COLUMN olap.dim_quality_standard.max_defect_rate_pct IS 'Maximum defect rate [unit: %]';
COMMENT ON COLUMN olap.dim_quality_standard.target_height_mm IS 'Target plant height [unit: mm]';
COMMENT ON COLUMN olap.dim_quality_standard.shelf_life_days IS 'Required shelf life [unit: day]';
COMMENT ON COLUMN olap.dim_quality_standard.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_quality_standard.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_quality_standard.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_quality_standard.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_quality_standard.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_quality_standard.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_quality_standard.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_quality_grade IS 'DIM-302. Grain: One row per quality grade version (history kept)';
COMMENT ON COLUMN olap.dim_quality_grade.quality_grade_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_quality_grade.grade_code IS 'Grade code';
COMMENT ON COLUMN olap.dim_quality_grade.grade_name IS 'Grade name';
COMMENT ON COLUMN olap.dim_quality_grade.grade_rank IS '1 = best';
COMMENT ON COLUMN olap.dim_quality_grade.is_sellable IS 'Grade can be sold as product';
COMMENT ON COLUMN olap.dim_quality_grade.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_quality_grade.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_quality_grade.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_quality_grade.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_quality_grade.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_quality_grade.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_quality_grade.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_defect_type IS 'DIM-303. Grain: One row per defect type version (history kept)';
COMMENT ON COLUMN olap.dim_defect_type.defect_type_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_defect_type.defect_code IS 'Defect or hazard code';
COMMENT ON COLUMN olap.dim_defect_type.defect_name IS 'Defect or hazard name';
COMMENT ON COLUMN olap.dim_defect_type.defect_category IS 'Disease, discoloration, physical, foreign matter';
COMMENT ON COLUMN olap.dim_defect_type.severity IS 'Minor, major, critical';
COMMENT ON COLUMN olap.dim_defect_type.hazard_group IS 'Produce defect, indicator organism, pathogen, airborne, pest, physical';
COMMENT ON COLUMN olap.dim_defect_type.action_limit IS 'Result at or above which action is taken (PLACEHOLDER; quality director sets)';
COMMENT ON COLUMN olap.dim_defect_type.limit_unit IS 'Unit of the limit (log CFU/g, CFU/m3, count, detected)';
COMMENT ON COLUMN olap.dim_defect_type.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_defect_type.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_defect_type.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_defect_type.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_defect_type.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_defect_type.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_defect_type.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_resource_type IS 'DIM-304. Grain: One row per resource type version (history kept)';
COMMENT ON COLUMN olap.dim_resource_type.resource_type_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_resource_type.resource_code IS 'Resource code';
COMMENT ON COLUMN olap.dim_resource_type.resource_name IS 'Water, seed, energy, substrate, packaging';
COMMENT ON COLUMN olap.dim_resource_type.standard_unit IS 'Standard unit';
COMMENT ON COLUMN olap.dim_resource_type.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_resource_type.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_resource_type.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_resource_type.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_resource_type.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_resource_type.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_resource_type.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_material IS 'DIM-305. Grain: One row per material version (history kept)';
COMMENT ON COLUMN olap.dim_material.material_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_material.material_id IS 'Material identifier';
COMMENT ON COLUMN olap.dim_material.material_name IS 'Material name';
COMMENT ON COLUMN olap.dim_material.material_category IS 'Crate, box, label, cleaning, substrate, disinfectant, spare part, food ingredient, poultry feed, bedding, chick, fertilizer input, packaging';
COMMENT ON COLUMN olap.dim_material.specification IS 'Specification';
COMMENT ON COLUMN olap.dim_material.supplier_key IS 'Main supplier';
COMMENT ON COLUMN olap.dim_material.storage_zone IS 'MEAT, SEAFOOD, CHILLED, SPROUT, LEAFY, FRUIT, DRY, FROZEN, FARM; kept apart in every store room';
COMMENT ON COLUMN olap.dim_material.regional_material_key IS 'Regional raw material it is bought as, if any';
COMMENT ON COLUMN olap.dim_material.purchase_unit IS 'Unit it is bought and stocked in';
COMMENT ON COLUMN olap.dim_material.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_material.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_material.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_material.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_material.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_material.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_material.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_energy_type IS 'DIM-306. Grain: One row per energy type version (history kept)';
COMMENT ON COLUMN olap.dim_energy_type.energy_type_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_energy_type.energy_code IS 'Energy code';
COMMENT ON COLUMN olap.dim_energy_type.energy_name IS 'Grid electricity, on-site solar, heating, cooling';
COMMENT ON COLUMN olap.dim_energy_type.standard_unit IS 'Standard unit';
COMMENT ON COLUMN olap.dim_energy_type.is_renewable IS 'Renewable source';
COMMENT ON COLUMN olap.dim_energy_type.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_energy_type.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_energy_type.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_energy_type.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_energy_type.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_energy_type.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_energy_type.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_cost_category IS 'DIM-307. Grain: One row per cost category version (history kept)';
COMMENT ON COLUMN olap.dim_cost_category.cost_category_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_cost_category.cost_category_code IS 'Cost category code';
COMMENT ON COLUMN olap.dim_cost_category.cost_category_name IS 'Cost category name';
COMMENT ON COLUMN olap.dim_cost_category.cost_group IS 'Labour, materials, energy, logistics, overhead';
COMMENT ON COLUMN olap.dim_cost_category.is_direct IS 'Direct or allocated cost';
COMMENT ON COLUMN olap.dim_cost_category.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_cost_category.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_cost_category.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_cost_category.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_cost_category.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_cost_category.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_cost_category.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_labor_cost_group IS 'DIM-308. Grain: One row per labour cost group (who works, for which entity, and which product cost carries it) version (history kept)';
COMMENT ON COLUMN olap.dim_labor_cost_group.labor_cost_group_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_labor_cost_group.labor_group_code IS 'Labour cost group code';
COMMENT ON COLUMN olap.dim_labor_cost_group.labor_group_name IS 'Labour cost group name';
COMMENT ON COLUMN olap.dim_labor_cost_group.employer_type IS 'PRODUCTION_COMPANY, KOREA or HOLDING: the entity that pays these people';
COMMENT ON COLUMN olap.dim_labor_cost_group.org_level IS 'HUB (one hub), MULTI_HUB (several hubs), COUNTRY, GROUP';
COMMENT ON COLUMN olap.dim_labor_cost_group.business_division IS 'Division of the employer the people work for. Farming corporation: CROPS, LIVESTOCK, FERTILIZER, SHARED. Saessak Holdings Korea: DISTRIBUTION, STORES, FOOD_PROCESSING, SHARED';
COMMENT ON COLUMN olap.dim_labor_cost_group.cost_layer IS '1 HUB_CREW, 2 HUB_SHARED, 3 PRODUCTION_MGMT, 4 SALES_DELIVERY, 5 KITCHEN_STORE, 6 FARM_BYPRODUCT, 7 HOLDING';
COMMENT ON COLUMN olap.dim_labor_cost_group.cost_object IS 'What the cost is charged to: MICROGREENS, LEAFY, ALL_CROPS, EGGS, FERTILIZER, SALES, STORE, GROUP';
COMMENT ON COLUMN olap.dim_labor_cost_group.allocation_driver IS 'How a shared cost is split: direct, crates harvested, kg sold, hubs managed';
COMMENT ON COLUMN olap.dim_labor_cost_group.headcount_driver IS 'What the plan headcount is counted per: SS set, CS module, hub, store type, country';
COMMENT ON COLUMN olap.dim_labor_cost_group.group_basis IS 'Source of the grouping, or NOT SET when the headcount is not decided';
COMMENT ON COLUMN olap.dim_labor_cost_group.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_labor_cost_group.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_labor_cost_group.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_labor_cost_group.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_labor_cost_group.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_labor_cost_group.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_labor_cost_group.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_processing_operation IS 'DIM-401. Grain: One row per processing operation version (history kept)';
COMMENT ON COLUMN olap.dim_processing_operation.processing_operation_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_processing_operation.processing_op_code IS 'Processing operation code';
COMMENT ON COLUMN olap.dim_processing_operation.processing_op_name IS 'Sorting, washing, packing, processing';
COMMENT ON COLUMN olap.dim_processing_operation.standard_minutes IS 'Standard time per box [unit: min]';
COMMENT ON COLUMN olap.dim_processing_operation.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_processing_operation.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_processing_operation.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_processing_operation.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_processing_operation.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_processing_operation.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_processing_operation.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_packaging IS 'DIM-402. Grain: One row per packaging version (history kept)';
COMMENT ON COLUMN olap.dim_packaging.packaging_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_packaging.packaging_id IS 'Packaging identifier';
COMMENT ON COLUMN olap.dim_packaging.packaging_type IS '5 kg paper box by variety, retail pack';
COMMENT ON COLUMN olap.dim_packaging.net_weight_kg IS 'Net weight per pack [unit: kg]';
COMMENT ON COLUMN olap.dim_packaging.material_key IS 'Material used';
COMMENT ON COLUMN olap.dim_packaging.is_returnable IS 'Box is collected back (false for paper boxes)';
COMMENT ON COLUMN olap.dim_packaging.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_packaging.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_packaging.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_packaging.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_packaging.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_packaging.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_packaging.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_warehouse IS 'DIM-403. Grain: One row per warehouse version (history kept)';
COMMENT ON COLUMN olap.dim_warehouse.warehouse_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_warehouse.warehouse_id IS 'Warehouse identifier';
COMMENT ON COLUMN olap.dim_warehouse.site_key IS 'Site of the warehouse';
COMMENT ON COLUMN olap.dim_warehouse.legal_entity_key IS 'Owning entity';
COMMENT ON COLUMN olap.dim_warehouse.warehouse_type IS 'Shipping warehouse, logistics center, cold store';
COMMENT ON COLUMN olap.dim_warehouse.temperature_zone IS 'Chilled, ambient, bread';
COMMENT ON COLUMN olap.dim_warehouse.capacity_pallets IS 'Capacity [unit: pallet]';
COMMENT ON COLUMN olap.dim_warehouse.segregation_group IS 'FRESH (sprouts, kitchen products, eggs), BREAD, INGREDIENT, FARM_INPUT: groups never share a zone, dock or vehicle';
COMMENT ON COLUMN olap.dim_warehouse.handling_mode IS 'MANUAL, AMR (autonomous mobile robots) or MIXED';
COMMENT ON COLUMN olap.dim_warehouse.dock_count IS 'Loading docks (PLACEHOLDER) [unit: dock]';
COMMENT ON COLUMN olap.dim_warehouse.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_warehouse.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_warehouse.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_warehouse.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_warehouse.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_warehouse.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_warehouse.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_transportation IS 'DIM-404. Grain: One row per vehicle version (history kept)';
COMMENT ON COLUMN olap.dim_transportation.transportation_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_transportation.vehicle_id IS 'Vehicle identifier';
COMMENT ON COLUMN olap.dim_transportation.vehicle_type IS 'Truck size and type';
COMMENT ON COLUMN olap.dim_transportation.is_refrigerated IS 'Refrigerated vehicle';
COMMENT ON COLUMN olap.dim_transportation.dedicated_use IS 'Fresh produce or bread (never mixed in one vehicle)';
COMMENT ON COLUMN olap.dim_transportation.capacity_kg IS 'Load capacity [unit: kg]';
COMMENT ON COLUMN olap.dim_transportation.legal_entity_key IS 'Owning or contracting entity';
COMMENT ON COLUMN olap.dim_transportation.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_transportation.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_transportation.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_transportation.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_transportation.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_transportation.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_transportation.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_distribution_channel IS 'DIM-405. Grain: One row per distribution channel version (history kept)';
COMMENT ON COLUMN olap.dim_distribution_channel.distribution_channel_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_distribution_channel.distribution_channel_code IS 'Channel code';
COMMENT ON COLUMN olap.dim_distribution_channel.distribution_channel_name IS 'Direct delivery, via logistics center, other';
COMMENT ON COLUMN olap.dim_distribution_channel.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_distribution_channel.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_distribution_channel.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_distribution_channel.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_distribution_channel.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_distribution_channel.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_distribution_channel.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_sales_channel IS 'DIM-406. Grain: One row per sales channel version (history kept)';
COMMENT ON COLUMN olap.dim_sales_channel.sales_channel_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_sales_channel.sales_channel_code IS 'Channel code';
COMMENT ON COLUMN olap.dim_sales_channel.sales_channel_name IS 'Own store, canteen, restaurant, delivery-only market, online (homepage)';
COMMENT ON COLUMN olap.dim_sales_channel.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_sales_channel.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_sales_channel.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_sales_channel.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_sales_channel.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_sales_channel.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_sales_channel.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_order_type IS 'DIM-407. Grain: One row per order type version (history kept)';
COMMENT ON COLUMN olap.dim_order_type.order_type_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_order_type.order_type_code IS 'Order type code';
COMMENT ON COLUMN olap.dim_order_type.order_type_name IS 'Standard, standing order, urgent, intercompany';
COMMENT ON COLUMN olap.dim_order_type.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_order_type.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_order_type.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_order_type.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_order_type.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_order_type.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_order_type.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_market IS 'DIM-408. Grain: One row per market version (history kept)';
COMMENT ON COLUMN olap.dim_market.market_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_market.market_id IS 'Market identifier';
COMMENT ON COLUMN olap.dim_market.service_area_key IS 'Service area (empty for delivery-only markets)';
COMMENT ON COLUMN olap.dim_market.market_type IS 'Service area market or delivery-only market (for example Seoul)';
COMMENT ON COLUMN olap.dim_market.population IS 'Resident population [unit: person]';
COMMENT ON COLUMN olap.dim_market.population_ref_date IS 'Date of the population figure';
COMMENT ON COLUMN olap.dim_market.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_market.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_market.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_market.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_market.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_market.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_market.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_price IS 'DIM-409. Grain: One row per price list entry version (history kept)';
COMMENT ON COLUMN olap.dim_price.price_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_price.price_id IS 'Price identifier';
COMMENT ON COLUMN olap.dim_price.product_key IS 'Product';
COMMENT ON COLUMN olap.dim_price.price_type IS 'List, contract, intercompany, feed-use';
COMMENT ON COLUMN olap.dim_price.unit_price_local IS 'Price per unit in local currency [unit: local currency]';
COMMENT ON COLUMN olap.dim_price.currency_code IS 'ISO currency code';
COMMENT ON COLUMN olap.dim_price.unit_price_usd IS 'Price per unit in USD at the rate of the effective date [unit: USD]';
COMMENT ON COLUMN olap.dim_price.effective_from IS 'Price valid from';
COMMENT ON COLUMN olap.dim_price.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_price.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_price.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_price.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_price.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_price.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_price.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_menu_item IS 'DIM-410. Grain: One row per menu item sold at the store POS (point of sale) version (history kept)';
COMMENT ON COLUMN olap.dim_menu_item.menu_item_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_menu_item.menu_item_id IS 'Menu item identifier';
COMMENT ON COLUMN olap.dim_menu_item.menu_item_name IS 'Menu item name';
COMMENT ON COLUMN olap.dim_menu_item.sales_line IS 'Hansaedam line: EVERYDAY, PREMIUM, BREAD, BUFFET, CAFE, EGG';
COMMENT ON COLUMN olap.dim_menu_item.menu_category IS 'Bibimbap, salad, topping, bread, buffet cover, drink, retail egg';
COMMENT ON COLUMN olap.dim_menu_item.list_price_local IS 'List price (KRW) [unit: KRW]';
COMMENT ON COLUMN olap.dim_menu_item.recipe_bom_key IS 'Recipe that makes one unit';
COMMENT ON COLUMN olap.dim_menu_item.is_event_item IS 'Opening-event or rotation item';
COMMENT ON COLUMN olap.dim_menu_item.price_basis IS 'Source of the price or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_menu_item.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_menu_item.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_menu_item.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_menu_item.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_menu_item.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_menu_item.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_menu_item.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_recipe_bom IS 'DIM-411. Grain: One row per recipe or bill of materials (BOM) for one output version (history kept)';
COMMENT ON COLUMN olap.dim_recipe_bom.recipe_bom_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_recipe_bom.bom_id IS 'Recipe identifier';
COMMENT ON COLUMN olap.dim_recipe_bom.output_type IS 'MENU_ITEM (made in the store) or KITCHEN_PRODUCT (made in the central kitchen or bakery)';
COMMENT ON COLUMN olap.dim_recipe_bom.output_product_key IS 'Kitchen or bakery product made (KITCHEN_PRODUCT only)';
COMMENT ON COLUMN olap.dim_recipe_bom.producing_site_type IS 'Store, central kitchen, bakery';
COMMENT ON COLUMN olap.dim_recipe_bom.output_qty IS 'Output of one recipe run [unit: by unit]';
COMMENT ON COLUMN olap.dim_recipe_bom.output_unit IS 'Unit of the output';
COMMENT ON COLUMN olap.dim_recipe_bom.standard_yield_pct IS 'Expected yield of the inputs (SETPOINT) [unit: %]';
COMMENT ON COLUMN olap.dim_recipe_bom.bom_basis IS 'Source of the quantities or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_recipe_bom.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_recipe_bom.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_recipe_bom.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_recipe_bom.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_recipe_bom.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_recipe_bom.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_recipe_bom.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_bom_component IS 'DIM-412. Grain: One row per component line of a recipe (bridge) version (history kept)';
COMMENT ON COLUMN olap.dim_bom_component.bom_component_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_bom_component.bom_component_id IS 'Component identifier = recipe + line';
COMMENT ON COLUMN olap.dim_bom_component.bom_key IS 'Recipe';
COMMENT ON COLUMN olap.dim_bom_component.component_type IS 'PRODUCT (own sprouts, eggs, kitchen products) or MATERIAL (purchased ingredient)';
COMMENT ON COLUMN olap.dim_bom_component.product_key IS 'Own product used';
COMMENT ON COLUMN olap.dim_bom_component.material_key IS 'Purchased ingredient used';
COMMENT ON COLUMN olap.dim_bom_component.qty_per_output IS 'Quantity per one output unit (SETPOINT) [unit: by unit]';
COMMENT ON COLUMN olap.dim_bom_component.component_unit IS 'kg, each, L';
COMMENT ON COLUMN olap.dim_bom_component.is_sprout IS 'Own sprouts or leafy greens: used to turn POS sales back into demand by variety';
COMMENT ON COLUMN olap.dim_bom_component.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_bom_component.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_bom_component.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_bom_component.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_bom_component.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_bom_component.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_bom_component.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_supply_agreement IS 'DIM-413. Grain: One row per direct supply agreement with a canteen, caterer or restaurant version (history kept)';
COMMENT ON COLUMN olap.dim_supply_agreement.supply_agreement_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_supply_agreement.agreement_id IS 'Agreement identifier';
COMMENT ON COLUMN olap.dim_supply_agreement.customer_key IS 'Customer supplied directly';
COMMENT ON COLUMN olap.dim_supply_agreement.agreement_stage IS 'TASTING (free tasting), DIRECT (regular supply), ENDED';
COMMENT ON COLUMN olap.dim_supply_agreement.recipe_bom_key IS 'Recipe provided with the supply (sprout bibimbap, sauces, salad)';
COMMENT ON COLUMN olap.dim_supply_agreement.weekly_volume_kg IS 'Agreed weekly volume [unit: kg]';
COMMENT ON COLUMN olap.dim_supply_agreement.start_date IS 'Start of the stage';
COMMENT ON COLUMN olap.dim_supply_agreement.price_basis IS 'Price list used';
COMMENT ON COLUMN olap.dim_supply_agreement.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_supply_agreement.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_supply_agreement.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_supply_agreement.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_supply_agreement.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_supply_agreement.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_supply_agreement.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_storage_location IS 'DIM-414. Grain: One row per zone or slot inside a warehouse or logistics center version (history kept)';
COMMENT ON COLUMN olap.dim_storage_location.storage_location_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_storage_location.storage_location_id IS 'Storage location identifier = warehouse + zone + slot';
COMMENT ON COLUMN olap.dim_storage_location.warehouse_key IS 'Warehouse or logistics center';
COMMENT ON COLUMN olap.dim_storage_location.zone_code IS 'RECEIVE, STORE, PICK, STAGE, DISPATCH';
COMMENT ON COLUMN olap.dim_storage_location.location_type IS 'Receiving dock, storage rack, pick face, staging lane, dispatch dock';
COMMENT ON COLUMN olap.dim_storage_location.temperature_zone IS 'Chilled, ambient, bread, frozen';
COMMENT ON COLUMN olap.dim_storage_location.handling_mode IS 'MANUAL or AMR';
COMMENT ON COLUMN olap.dim_storage_location.capacity_pallets IS 'Capacity (PLACEHOLDER) [unit: pallet]';
COMMENT ON COLUMN olap.dim_storage_location.location_basis IS 'Source of the layout or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_storage_location.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_storage_location.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_storage_location.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_storage_location.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_storage_location.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_storage_location.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_storage_location.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_delivery_wave IS 'DIM-415. Grain: One row per planned delivery wave of a logistics center (distribution operating plan) version (history kept)';
COMMENT ON COLUMN olap.dim_delivery_wave.delivery_wave_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_delivery_wave.wave_id IS 'Wave identifier = logistics center + group + number';
COMMENT ON COLUMN olap.dim_delivery_wave.warehouse_key IS 'Logistics center the wave leaves from';
COMMENT ON COLUMN olap.dim_delivery_wave.service_area_key IS 'Service area served';
COMMENT ON COLUMN olap.dim_delivery_wave.segregation_group IS 'FRESH or BREAD (never in the same wave or vehicle)';
COMMENT ON COLUMN olap.dim_delivery_wave.customer_scope IS 'Own stores, direct supply (canteens, restaurants), kitchen and bakery, farms';
COMMENT ON COLUMN olap.dim_delivery_wave.order_cutoff_time IS 'Orders after this time go to the next wave';
COMMENT ON COLUMN olap.dim_delivery_wave.pick_start_time IS 'Picking starts';
COMMENT ON COLUMN olap.dim_delivery_wave.dispatch_time IS 'Vehicles leave';
COMMENT ON COLUMN olap.dim_delivery_wave.latest_arrival_time IS 'Promised latest arrival';
COMMENT ON COLUMN olap.dim_delivery_wave.days_of_week IS 'Days the wave runs';
COMMENT ON COLUMN olap.dim_delivery_wave.vehicle_use IS 'Fresh or Bread vehicles (DIM-404 dedicated_use)';
COMMENT ON COLUMN olap.dim_delivery_wave.plan_basis IS 'Source of the times or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_delivery_wave.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_delivery_wave.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_delivery_wave.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_delivery_wave.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_delivery_wave.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_delivery_wave.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_delivery_wave.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_ai_model IS 'DIM-501. Grain: One row per AI model version version (history kept)';
COMMENT ON COLUMN olap.dim_ai_model.ai_model_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_ai_model.model_id IS 'Model identifier with version';
COMMENT ON COLUMN olap.dim_ai_model.model_name IS 'Model name';
COMMENT ON COLUMN olap.dim_ai_model.prediction_type_key IS 'What the model predicts or decides';
COMMENT ON COLUMN olap.dim_ai_model.algorithm IS 'Algorithm family';
COMMENT ON COLUMN olap.dim_ai_model.training_data_from IS 'Start of training data';
COMMENT ON COLUMN olap.dim_ai_model.training_data_to IS 'End of training data';
COMMENT ON COLUMN olap.dim_ai_model.training_dataset_id IS 'Frozen training dataset reference';
COMMENT ON COLUMN olap.dim_ai_model.model_status IS 'Development, shadow, production, retired';
COMMENT ON COLUMN olap.dim_ai_model.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_ai_model.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_ai_model.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_ai_model.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_ai_model.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_ai_model.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_ai_model.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_prediction_type IS 'DIM-502. Grain: One row per prediction type version (history kept)';
COMMENT ON COLUMN olap.dim_prediction_type.prediction_type_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_prediction_type.prediction_type_code IS 'Prediction type code';
COMMENT ON COLUMN olap.dim_prediction_type.prediction_type_name IS 'Demand, growth, quality, yield, contamination risk';
COMMENT ON COLUMN olap.dim_prediction_type.target_field_id IS 'Field ID of the actual value the prediction is compared with';
COMMENT ON COLUMN olap.dim_prediction_type.standard_horizon_days IS 'Usual forecast horizon [unit: day]';
COMMENT ON COLUMN olap.dim_prediction_type.domain_area IS 'Production, logistics center, distribution, kitchen and bakery, store, purchasing, poultry, fertilizer';
COMMENT ON COLUMN olap.dim_prediction_type.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_prediction_type.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_prediction_type.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_prediction_type.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_prediction_type.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_prediction_type.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_prediction_type.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_optimization_target IS 'DIM-503. Grain: One row per optimization target version (history kept)';
COMMENT ON COLUMN olap.dim_optimization_target.optimization_target_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_optimization_target.optimization_code IS 'Target code';
COMMENT ON COLUMN olap.dim_optimization_target.optimization_name IS 'Quality, cost, output, energy';
COMMENT ON COLUMN olap.dim_optimization_target.direction IS 'MIN or MAX';
COMMENT ON COLUMN olap.dim_optimization_target.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_optimization_target.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_optimization_target.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_optimization_target.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_optimization_target.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_optimization_target.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_optimization_target.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_decision_type IS 'DIM-504. Grain: One row per decision type version (history kept)';
COMMENT ON COLUMN olap.dim_decision_type.decision_type_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_decision_type.decision_type_code IS 'Decision type code';
COMMENT ON COLUMN olap.dim_decision_type.decision_type_name IS 'Production allocation, environment adjustment, shipment, inter-hub transfer';
COMMENT ON COLUMN olap.dim_decision_type.requires_human_approval IS 'A person must approve before execution';
COMMENT ON COLUMN olap.dim_decision_type.domain_area IS 'Production, logistics center, distribution, kitchen and bakery, store, purchasing, poultry, fertilizer';
COMMENT ON COLUMN olap.dim_decision_type.executor_layer IS 'Layer that carries the decision out: HUMAN, TASK_PLANNING (orchestration), PHYSICAL_AI (robots, lifts, AMR), CONTROL (controllers within set ranges)';
COMMENT ON COLUMN olap.dim_decision_type.safety_boundary IS 'What the AI cannot override (safety stops, interlocks, food safety holds)';
COMMENT ON COLUMN olap.dim_decision_type.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_decision_type.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_decision_type.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_decision_type.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_decision_type.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_decision_type.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_decision_type.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_confidence_level IS 'DIM-505. Grain: One row per confidence band version (history kept)';
COMMENT ON COLUMN olap.dim_confidence_level.confidence_level_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_confidence_level.confidence_band_code IS 'Band code';
COMMENT ON COLUMN olap.dim_confidence_level.lower_bound_pct IS 'Lower bound of the band [unit: %]';
COMMENT ON COLUMN olap.dim_confidence_level.upper_bound_pct IS 'Upper bound of the band [unit: %]';
COMMENT ON COLUMN olap.dim_confidence_level.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_confidence_level.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_confidence_level.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_confidence_level.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_confidence_level.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_confidence_level.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_confidence_level.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_model_execution IS 'DIM-506. Grain: One row per model run';
COMMENT ON COLUMN olap.dim_model_execution.model_execution_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_model_execution.run_id IS 'Model run identifier';
COMMENT ON COLUMN olap.dim_model_execution.model_key IS 'Model version run';
COMMENT ON COLUMN olap.dim_model_execution.run_ts IS 'Run start time (UTC)';
COMMENT ON COLUMN olap.dim_model_execution.input_cutoff_ts IS 'Latest data time the run could see (prevents leakage)';
COMMENT ON COLUMN olap.dim_model_execution.code_version IS 'Code version used';
COMMENT ON COLUMN olap.dim_model_execution.run_status IS 'Succeeded, failed, partial';
COMMENT ON COLUMN olap.dim_model_execution.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_model_execution.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_model_execution.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_model_execution.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_axis IS 'DIM-601. Grain: One row per hub axis version (history kept)';
COMMENT ON COLUMN olap.dim_axis.axis_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_axis.axis_id IS 'Axis identifier';
COMMENT ON COLUMN olap.dim_axis.axis_name IS 'West axis or East axis';
COMMENT ON COLUMN olap.dim_axis.hub_sequence IS 'Hubs in order along the axis';
COMMENT ON COLUMN olap.dim_axis.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_axis.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_axis.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_axis.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_axis.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_axis.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_axis.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_service_area IS 'DIM-602. Grain: One row per service area version (history kept)';
COMMENT ON COLUMN olap.dim_service_area.service_area_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_service_area.service_area_id IS 'Service area identifier';
COMMENT ON COLUMN olap.dim_service_area.service_area_name IS 'Service area name';
COMMENT ON COLUMN olap.dim_service_area.supplying_hub_id IS 'Hub that supplies the area';
COMMENT ON COLUMN olap.dim_service_area.axis_key IS 'Axis';
COMMENT ON COLUMN olap.dim_service_area.cities IS 'Cities and counties included';
COMMENT ON COLUMN olap.dim_service_area.population IS 'Resident population [unit: person]';
COMMENT ON COLUMN olap.dim_service_area.population_ref_date IS 'Date of the population figure';
COMMENT ON COLUMN olap.dim_service_area.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_service_area.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_service_area.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_service_area.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_service_area.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_service_area.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_service_area.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_delivery_line IS 'DIM-603. Grain: One row per delivery line version (history kept)';
COMMENT ON COLUMN olap.dim_delivery_line.delivery_line_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_delivery_line.delivery_line_id IS 'Delivery line identifier';
COMMENT ON COLUMN olap.dim_delivery_line.service_area_key IS 'Service area';
COMMENT ON COLUMN olap.dim_delivery_line.line_no IS 'Line number, from 1 per hub';
COMMENT ON COLUMN olap.dim_delivery_line.cities_served IS 'Cities on the line';
COMMENT ON COLUMN olap.dim_delivery_line.route_km IS 'Route length [unit: km]';
COMMENT ON COLUMN olap.dim_delivery_line.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_delivery_line.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_delivery_line.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_delivery_line.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_delivery_line.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_delivery_line.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_delivery_line.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_hub_grade IS 'DIM-604. Grain: One row per hub grade version (history kept)';
COMMENT ON COLUMN olap.dim_hub_grade.hub_grade_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_hub_grade.hub_grade_code IS 'Grade A to D';
COMMENT ON COLUMN olap.dim_hub_grade.population_min IS 'Lower bound of service-area population (minus 15%) [unit: person]';
COMMENT ON COLUMN olap.dim_hub_grade.population_max IS 'Upper bound of service-area population (plus 15%) [unit: person]';
COMMENT ON COLUMN olap.dim_hub_grade.module_sets IS 'SS and CS module sets (SS 16 x 20 plus CS 16 x 10 per set) [unit: set]';
COMMENT ON COLUMN olap.dim_hub_grade.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_hub_grade.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_hub_grade.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_hub_grade.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_hub_grade.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_hub_grade.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_hub_grade.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_hub_relationship IS 'DIM-605. Grain: One row per hub relationship version (history kept)';
COMMENT ON COLUMN olap.dim_hub_relationship.hub_relationship_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_hub_relationship.relationship_id IS 'Relationship identifier';
COMMENT ON COLUMN olap.dim_hub_relationship.hub_a_key IS 'First hub';
COMMENT ON COLUMN olap.dim_hub_relationship.hub_b_key IS 'Second hub';
COMMENT ON COLUMN olap.dim_hub_relationship.relationship_type IS 'Volume complement';
COMMENT ON COLUMN olap.dim_hub_relationship.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_hub_relationship.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_hub_relationship.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_hub_relationship.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_hub_relationship.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_hub_relationship.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_hub_relationship.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_legal_entity IS 'DIM-606. Grain: One row per legal entity version (history kept)';
COMMENT ON COLUMN olap.dim_legal_entity.legal_entity_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_legal_entity.entity_id IS 'Entity identifier';
COMMENT ON COLUMN olap.dim_legal_entity.entity_name IS 'Entity name';
COMMENT ON COLUMN olap.dim_legal_entity.entity_type IS 'Holding company, operating company, agricultural production corporation';
COMMENT ON COLUMN olap.dim_legal_entity.country_code IS 'Country of registration';
COMMENT ON COLUMN olap.dim_legal_entity.parent_entity_id IS 'Parent entity';
COMMENT ON COLUMN olap.dim_legal_entity.parent_ownership_pct IS 'Share held by the parent [unit: %]';
COMMENT ON COLUMN olap.dim_legal_entity.functional_currency IS 'Currency of the books';
COMMENT ON COLUMN olap.dim_legal_entity.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_legal_entity.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_legal_entity.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_legal_entity.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_legal_entity.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_legal_entity.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_legal_entity.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_site IS 'DIM-607. Grain: One row per site (parcel and use) version (history kept)';
COMMENT ON COLUMN olap.dim_site.site_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_site.site_id IS 'Site identifier';
COMMENT ON COLUMN olap.dim_site.site_type IS 'Production hub, shipping warehouse, logistics center, central kitchen, bakery, store, office';
COMMENT ON COLUMN olap.dim_site.legal_entity_key IS 'Entity that owns the parcel';
COMMENT ON COLUMN olap.dim_site.location_key IS 'Hub location nearby';
COMMENT ON COLUMN olap.dim_site.business_division IS 'Division that runs the site, same names as DIM-308 and FACT-047. Farming corporation: CROPS, LIVESTOCK, FERTILIZER. Saessak Holdings Korea: DISTRIBUTION, STORES, FOOD_PROCESSING, SHARED';
COMMENT ON COLUMN olap.dim_site.parcel_id IS 'Land parcel reference';
COMMENT ON COLUMN olap.dim_site.site_area_m2 IS 'Site area [unit: m2]';
COMMENT ON COLUMN olap.dim_site.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_site.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_site.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_site.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_site.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_site.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_site.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_store IS 'DIM-608. Grain: One row per store version (history kept)';
COMMENT ON COLUMN olap.dim_store.store_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_store.store_id IS 'Store identifier';
COMMENT ON COLUMN olap.dim_store.site_key IS 'Site of the store';
COMMENT ON COLUMN olap.dim_store.service_area_key IS 'Service area';
COMMENT ON COLUMN olap.dim_store.store_type IS 'Everyday, Premium, Buffet (Hansaedam lines); proposal pending the food director';
COMMENT ON COLUMN olap.dim_store.has_bread_counter IS 'Hansaedam Bread counter in the same building (Everyday stores)';
COMMENT ON COLUMN olap.dim_store.seats IS 'Seats (PLACEHOLDER)';
COMMENT ON COLUMN olap.dim_store.opening_date IS 'Opening date';
COMMENT ON COLUMN olap.dim_store.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_store.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_store.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_store.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_store.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_store.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_store.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_regional_material IS 'DIM-609. Grain: One row per regional raw material version (history kept)';
COMMENT ON COLUMN olap.dim_regional_material.regional_material_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_regional_material.regional_material_code IS 'Material code';
COMMENT ON COLUMN olap.dim_regional_material.material_name IS 'Hanwoo beef, kimchi, chili powder, salmon';
COMMENT ON COLUMN olap.dim_regional_material.origin_location_key IS 'Hub where the material is sourced';
COMMENT ON COLUMN olap.dim_regional_material.standard_unit IS 'Standard unit';
COMMENT ON COLUMN olap.dim_regional_material.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_regional_material.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_regional_material.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_regional_material.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_regional_material.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_regional_material.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_regional_material.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_transaction_type IS 'DIM-610. Grain: One row per intercompany transaction type version (history kept)';
COMMENT ON COLUMN olap.dim_transaction_type.transaction_type_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_transaction_type.transaction_type_code IS 'Transaction type code';
COMMENT ON COLUMN olap.dim_transaction_type.transaction_type_name IS 'Consigned sale, commission, produce or eggs bought for own use, unsold goods returned, feed-use sale, material transfer, service charge (production management by Saessak Holdings Korea)';
COMMENT ON COLUMN olap.dim_transaction_type.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_transaction_type.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_transaction_type.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_transaction_type.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_transaction_type.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_transaction_type.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_transaction_type.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_funding_stage IS 'DIM-611. Grain: One row per funding stage version (history kept)';
COMMENT ON COLUMN olap.dim_funding_stage.funding_stage_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_funding_stage.funding_stage_code IS 'Funding stage code';
COMMENT ON COLUMN olap.dim_funding_stage.funding_stage_name IS 'Funding stage name';
COMMENT ON COLUMN olap.dim_funding_stage.sequence_no IS 'Order of the stages';
COMMENT ON COLUMN olap.dim_funding_stage.stage_status IS 'Planned, open, closed, spent';
COMMENT ON COLUMN olap.dim_funding_stage.purpose IS 'What the stage pays for; kept in the internal system, empty in public files';
COMMENT ON COLUMN olap.dim_funding_stage.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_funding_stage.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_funding_stage.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_funding_stage.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_funding_stage.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_funding_stage.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_funding_stage.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_asset IS 'DIM-612. Grain: One row per asset in the asset register (land, building, equipment, vehicle, intangible) version (history kept)';
COMMENT ON COLUMN olap.dim_asset.asset_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_asset.asset_id IS 'Asset identifier';
COMMENT ON COLUMN olap.dim_asset.asset_name IS 'Asset name';
COMMENT ON COLUMN olap.dim_asset.asset_class IS 'LAND, BUILDING, EQUIPMENT, VEHICLE, INTANGIBLE, CONSTRUCTION (not in service yet)';
COMMENT ON COLUMN olap.dim_asset.legal_entity_key IS 'Entity that owns the asset';
COMMENT ON COLUMN olap.dim_asset.location_key IS 'Hub the asset serves';
COMMENT ON COLUMN olap.dim_asset.site_key IS 'Site (parcel) the asset stands on';
COMMENT ON COLUMN olap.dim_asset.facility_key IS 'Facility, if it belongs to one';
COMMENT ON COLUMN olap.dim_asset.equipment_key IS 'Equipment record, when the asset is one machine';
COMMENT ON COLUMN olap.dim_asset.in_service_date IS 'Date depreciation starts; empty while under construction';
COMMENT ON COLUMN olap.dim_asset.useful_life_years IS 'Useful life; empty for land [unit: year]';
COMMENT ON COLUMN olap.dim_asset.depreciation_method IS 'Straight-line, or None for land';
COMMENT ON COLUMN olap.dim_asset.life_basis IS 'Source of the useful life, or PLACEHOLDER';
COMMENT ON COLUMN olap.dim_asset.asset_status IS 'Planned, construction, in service, disposed';
COMMENT ON COLUMN olap.dim_asset.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_asset.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_asset.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_asset.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_asset.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_asset.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_asset.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_account IS 'DIM-613. Grain: One row per management account (group chart of accounts) version (history kept)';
COMMENT ON COLUMN olap.dim_account.account_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_account.account_code IS 'Management account code, the same in every entity and country';
COMMENT ON COLUMN olap.dim_account.account_name IS 'Account name';
COMMENT ON COLUMN olap.dim_account.statement IS 'PROFIT_LOSS, BALANCE or CASH_FLOW';
COMMENT ON COLUMN olap.dim_account.account_group IS 'Line of the management report the account rolls up to';
COMMENT ON COLUMN olap.dim_account.sign IS '1 adds to profit or assets, -1 subtracts';
COMMENT ON COLUMN olap.dim_account.source_tables IS 'Facts the monthly close reads for this account';
COMMENT ON COLUMN olap.dim_account.eliminated_in_group IS 'Sales between group entities, removed in the consolidated report';
COMMENT ON COLUMN olap.dim_account.external_account_code IS 'Account number in the outside ledger of the tax accountant; empty until one is connected';
COMMENT ON COLUMN olap.dim_account.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_account.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_account.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_account.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_account.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_account.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_account.loaded_at IS 'Load time into the warehouse (UTC)';

COMMENT ON TABLE olap.dim_party IS 'DIM-614. Grain: One row per party: whoever owns, holds or receives a record version (history kept)';
COMMENT ON COLUMN olap.dim_party.party_key IS 'Surrogate key used by every fact';
COMMENT ON COLUMN olap.dim_party.party_id IS 'Party identifier: the entity, store, site, customer or supplier identifier';
COMMENT ON COLUMN olap.dim_party.party_type IS 'HOLDINGS, KOREA, APC (farming corporation), SITE, STORE, CUSTOMER, SUPPLIER';
COMMENT ON COLUMN olap.dim_party.parent_party_key IS 'Company that runs the site or store, or owns the company';
COMMENT ON COLUMN olap.dim_party.legal_entity_key IS 'Filled when the party is a company';
COMMENT ON COLUMN olap.dim_party.site_key IS 'Filled when the party is a site or a store';
COMMENT ON COLUMN olap.dim_party.store_key IS 'Filled when the party is a store';
COMMENT ON COLUMN olap.dim_party.customer_key IS 'Filled when the party is a customer, also for our own stores, kitchens and bakeries';
COMMENT ON COLUMN olap.dim_party.supplier_key IS 'Filled when the party is a supplier';
COMMENT ON COLUMN olap.dim_party.valid_from IS 'Version valid from';
COMMENT ON COLUMN olap.dim_party.valid_to IS 'Version valid to (9999-12-31 if current)';
COMMENT ON COLUMN olap.dim_party.is_current IS 'Current version flag';
COMMENT ON COLUMN olap.dim_party.data_class IS 'REAL (pilot or operation) or SYNTHETIC (simulation); never mixed in one load';
COMMENT ON COLUMN olap.dim_party.simulation_run_id IS 'Simulation run that generated the row; empty for real data';
COMMENT ON COLUMN olap.dim_party.source_system IS 'System the row came from';
COMMENT ON COLUMN olap.dim_party.loaded_at IS 'Load time into the warehouse (UTC)';
