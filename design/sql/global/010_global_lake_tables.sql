-- GENERATED FILE. Do not edit by hand.
-- Source: Saessak_OLAP_Field_Dictionary_20261220.xlsx
-- Generator: design/sql/tools/generate_ddl.py
-- Target: Amazon Athena engine v3, Apache Iceberg tables in the global data lake (UK account)

CREATE DATABASE IF NOT EXISTS saessak_global;

-- DIM-001 Dim_Time
CREATE TABLE IF NOT EXISTS saessak_global.dim_time (
    time_key bigint,
    date_key int,
    calendar_date date,
    day_of_week string,
    iso_week int,
    month int,
    quarter int,
    year int,
    fiscal_year int,
    season string,
    is_public_holiday boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_time/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-002 Dim_Location
CREATE TABLE IF NOT EXISTS saessak_global.dim_location (
    location_key bigint,
    hub_id string,
    hub_name string,
    country_code string,
    province string,
    city string,
    axis_key bigint,
    service_area_key bigint,
    hub_grade_key bigint,
    latitude decimal(9,6),
    longitude decimal(9,6),
    hub_status string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_location/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-003 Dim_Facility
CREATE TABLE IF NOT EXISTS saessak_global.dim_facility (
    facility_key bigint,
    facility_id string,
    location_key bigint,
    legal_entity_key bigint,
    building_name string,
    building_use string,
    floor_count int,
    gross_floor_area_m2 decimal(10,1),
    commissioning_date date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_facility/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-004 Dim_Module
CREATE TABLE IF NOT EXISTS saessak_global.dim_module (
    module_key bigint,
    module_id string,
    facility_key bigint,
    module_type string,
    module_class string,
    module_serial string,
    column_count int,
    row_count int,
    shaft_count int,
    tiers_per_shaft int,
    module_status string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_module/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-005 Dim_Physical_Position
CREATE TABLE IF NOT EXISTS saessak_global.dim_physical_position (
    physical_position_key bigint,
    position_id string,
    module_key bigint,
    column_no int,
    row_no int,
    shaft_id string,
    shaft_group_id string,
    lid_barcode string,
    tier_definition string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_physical_position/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-016 Dim_Control_Segment
CREATE TABLE IF NOT EXISTS saessak_global.dim_control_segment (
    control_segment_key bigint,
    segment_id string,
    module_key bigint,
    floor_level int,
    tier_block_no int,
    tier_from int,
    tier_to int,
    shaft_group_id string,
    growth_stage_key bigint,
    hvac_served boolean,
    lighting_served boolean,
    irrigation_served boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_control_segment/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-006 Dim_Crop
CREATE TABLE IF NOT EXISTS saessak_global.dim_crop (
    crop_key bigint,
    crop_id string,
    crop_name string,
    crop_category string,
    module_class string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_crop/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-007 Dim_Variety
CREATE TABLE IF NOT EXISTS saessak_global.dim_variety (
    variety_key bigint,
    variety_id string,
    crop_key bigint,
    variety_name string,
    variety_code string,
    standard_cycle_days int,
    standard_dark_days int,
    seed_rate_g_per_crate decimal(8,2),
    standard_tsw_g decimal(8,2),
    default_seed_method_key bigint,
    default_substrate_mix_key bigint,
    operating_profile_key bigint,
    growth_cycle_key bigint,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_variety/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-008 Dim_Production_LOT
CREATE TABLE IF NOT EXISTS saessak_global.dim_production_lot (
    production_lot_key bigint,
    lot_id string,
    module_key bigint,
    crop_key bigint,
    variety_key bigint,
    recipe_key bigint,
    seed_lot_key bigint,
    seed_treatment_batch_key bigint,
    substrate_key bigint,
    substrate_mix_key bigint,
    substrate_treatment_batch_key bigint,
    operating_profile_key bigint,
    shaft_configuration_key bigint,
    harvest_spec_key bigint,
    operating_rule_key bigint,
    sowing_date date,
    planned_harvest_date date,
    crate_count int,
    production_status_key bigint,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_production_lot/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-009 Dim_Growth_Stage
CREATE TABLE IF NOT EXISTS saessak_global.dim_growth_stage (
    growth_stage_key bigint,
    stage_code string,
    stage_name string,
    sequence_no int,
    light_condition string,
    floor_level int,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_growth_stage/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-010 Dim_Product
CREATE TABLE IF NOT EXISTS saessak_global.dim_product (
    product_key bigint,
    product_id string,
    product_name string,
    crop_key bigint,
    variety_key bigint,
    product_type string,
    packaging_key bigint,
    net_weight_kg decimal(8,3),
    producing_site_type string,
    shelf_life_days int,
    temperature_zone string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_product/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-011 Dim_Organization
CREATE TABLE IF NOT EXISTS saessak_global.dim_organization (
    organization_key bigint,
    org_unit_id string,
    legal_entity_key bigint,
    unit_name string,
    unit_type string,
    parent_org_unit_id string,
    location_key bigint,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_organization/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-012 Dim_Supplier
CREATE TABLE IF NOT EXISTS saessak_global.dim_supplier (
    supplier_key bigint,
    supplier_id string,
    supplier_name string,
    supplier_category string,
    country_code string,
    certification string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_supplier/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-013 Dim_Customer
CREATE TABLE IF NOT EXISTS saessak_global.dim_customer (
    customer_key bigint,
    customer_id string,
    customer_name string,
    customer_type string,
    is_internal boolean,
    service_area_key bigint,
    delivery_line_key bigint,
    contract_start_date date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_customer/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-014 Dim_Employee
CREATE TABLE IF NOT EXISTS saessak_global.dim_employee (
    employee_key bigint,
    employee_id string,
    org_unit_key bigint,
    job_role string,
    home_zone_key bigint,
    skill_level string,
    employment_type string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_employee/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-015 Dim_Equipment
CREATE TABLE IF NOT EXISTS saessak_global.dim_equipment (
    equipment_key bigint,
    equipment_id string,
    equipment_type string,
    manufacturer string,
    model string,
    facility_key bigint,
    module_key bigint,
    install_date date,
    rated_power_kw decimal(8,2),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_equipment/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-101 Dim_Production_Process
CREATE TABLE IF NOT EXISTS saessak_global.dim_production_process (
    production_process_key bigint,
    process_code string,
    process_name string,
    sequence_no int,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_production_process/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-102 Dim_Production_Recipe
CREATE TABLE IF NOT EXISTS saessak_global.dim_production_recipe (
    production_recipe_key bigint,
    recipe_id string,
    recipe_version string,
    variety_key bigint,
    cycle_days int,
    dark_tiers int,
    irrigation_pattern string,
    approved_by_key bigint,
    effective_from date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_production_recipe/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-103 Dim_Seed_Lot
CREATE TABLE IF NOT EXISTS saessak_global.dim_seed_lot (
    seed_lot_key bigint,
    seed_lot_id string,
    supplier_key bigint,
    variety_key bigint,
    supplier_lot_no string,
    tested_germination_rate_pct decimal(5,2),
    thousand_seed_weight_g decimal(8,2),
    seed_size_grade string,
    supplier_pretreated boolean,
    received_date date,
    expiry_date date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_seed_lot/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-104 Dim_Substrate
CREATE TABLE IF NOT EXISTS saessak_global.dim_substrate (
    substrate_key bigint,
    substrate_batch_id string,
    material_key bigint,
    substrate_type string,
    supplier_batch_no string,
    supplier_key bigint,
    received_date date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_substrate/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-105 Dim_Work_Operation
CREATE TABLE IF NOT EXISTS saessak_global.dim_work_operation (
    work_operation_key bigint,
    operation_code string,
    operation_name string,
    operation_category string,
    standard_minutes decimal(6,2),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_work_operation/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-106 Dim_Production_Status
CREATE TABLE IF NOT EXISTS saessak_global.dim_production_status (
    production_status_key bigint,
    status_code string,
    status_name string,
    is_terminal boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_production_status/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-107 Dim_Harvest_Method
CREATE TABLE IF NOT EXISTS saessak_global.dim_harvest_method (
    harvest_method_key bigint,
    harvest_method_code string,
    method_name string,
    cut_height_mm decimal(5,1),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_harvest_method/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-110 Dim_Crop_Operating_Profile
CREATE TABLE IF NOT EXISTS saessak_global.dim_crop_operating_profile (
    crop_operating_profile_key bigint,
    operating_profile_code string,
    operating_profile_name string,
    harvest_configuration_key bigint,
    crop_size_class_key bigint,
    module_class string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_crop_operating_profile/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-111 Dim_Harvest_Configuration
CREATE TABLE IF NOT EXISTS saessak_global.dim_harvest_configuration (
    harvest_configuration_key bigint,
    harvest_configuration_code string,
    tiers_per_harvest int,
    configuration_name string,
    density_class string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_harvest_configuration/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-112 Dim_Crop_Size_Class
CREATE TABLE IF NOT EXISTS saessak_global.dim_crop_size_class (
    crop_size_class_key bigint,
    size_class_code string,
    size_class_name string,
    typical_max_height_mm decimal(6,1),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_crop_size_class/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-113 Dim_Shaft_Configuration
CREATE TABLE IF NOT EXISTS saessak_global.dim_shaft_configuration (
    shaft_configuration_key bigint,
    shaft_configuration_id string,
    harvest_configuration_key bigint,
    tiers_per_shaft int,
    tier_pitch_mm decimal(6,1),
    crate_type string,
    dark_tiers int,
    irrigated_blocks string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_shaft_configuration/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-114 Dim_Growth_Cycle
CREATE TABLE IF NOT EXISTS saessak_global.dim_growth_cycle (
    growth_cycle_key bigint,
    growth_cycle_id string,
    variety_key bigint,
    operating_profile_key bigint,
    cycle_days int,
    dark_days int,
    harvests_per_day int,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_growth_cycle/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-115 Dim_Harvest_Specification
CREATE TABLE IF NOT EXISTS saessak_global.dim_harvest_specification (
    harvest_specification_key bigint,
    harvest_spec_id string,
    operating_profile_key bigint,
    harvest_method_key bigint,
    product_form string,
    target_unit_weight_g decimal(8,1),
    product_key bigint,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_harvest_specification/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-116 Dim_Operating_Rule
CREATE TABLE IF NOT EXISTS saessak_global.dim_operating_rule (
    operating_rule_key bigint,
    operating_rule_id string,
    operating_profile_key bigint,
    harvest_configuration_key bigint,
    shaft_configuration_key bigint,
    module_class string,
    crates_per_harvest_unit int,
    harvest_steps_per_day int,
    shaft_capacity_crates_per_day int,
    min_tier_pitch_mm decimal(6,1),
    max_plant_height_mm decimal(6,1),
    changeover_days int,
    is_allowed boolean,
    rule_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_operating_rule/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-117 Dim_Sanitation_Method
CREATE TABLE IF NOT EXISTS saessak_global.dim_sanitation_method (
    sanitation_method_key bigint,
    method_code string,
    method_name string,
    target_type string,
    method_category string,
    agent_material_key bigint,
    standard_concentration_ppm decimal(10,1),
    standard_temp_c decimal(5,1),
    standard_duration_min decimal(6,1),
    rinse_required boolean,
    dry_required boolean,
    standard_soak_min decimal(6,1),
    method_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_sanitation_method/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-118 Dim_Treatment_Batch
CREATE TABLE IF NOT EXISTS saessak_global.dim_treatment_batch (
    treatment_batch_key bigint,
    treatment_batch_id string,
    target_type string,
    seed_lot_key bigint,
    substrate_key bigint,
    method_key bigint,
    location_key bigint,
    treatment_date date,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_treatment_batch/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-119 Dim_Substrate_Mix
CREATE TABLE IF NOT EXISTS saessak_global.dim_substrate_mix (
    substrate_mix_key bigint,
    mix_id string,
    mix_name string,
    module_type string,
    module_class string,
    depth_mm decimal(5,1),
    volume_l_per_crate decimal(6,2),
    nutrient_preloaded boolean,
    sterilization_method_key bigint,
    mix_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_substrate_mix/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-120 Dim_Substrate_Mix_Component
CREATE TABLE IF NOT EXISTS saessak_global.dim_substrate_mix_component (
    substrate_mix_component_key bigint,
    mix_component_id string,
    mix_key bigint,
    material_key bigint,
    share_pct decimal(5,1),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_substrate_mix_component/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-121 Dim_Hygiene_Zone
CREATE TABLE IF NOT EXISTS saessak_global.dim_hygiene_zone (
    hygiene_zone_key bigint,
    zone_id string,
    facility_key bigint,
    zone_name string,
    zone_function string,
    floor_level int,
    hygiene_class string,
    gowning_required boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_hygiene_zone/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-122 Dim_Poultry_House
CREATE TABLE IF NOT EXISTS saessak_global.dim_poultry_house (
    poultry_house_key bigint,
    house_id string,
    site_key bigint,
    location_key bigint,
    house_no int,
    ring_next_house_no int,
    house_role string,
    capacity_birds int,
    width_m decimal(5,1),
    has_range boolean,
    house_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_poultry_house/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-123 Dim_Flock
CREATE TABLE IF NOT EXISTS saessak_global.dim_flock (
    flock_key bigint,
    flock_id string,
    site_key bigint,
    breed string,
    hatch_date date,
    placement_date date,
    placed_birds int,
    planned_depletion_date date,
    flock_status string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_flock/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-124 Dim_Product_LOT
CREATE TABLE IF NOT EXISTS saessak_global.dim_product_lot (
    product_lot_key bigint,
    product_lot_id string,
    lot_type string,
    product_key bigint,
    variety_key bigint,
    location_key bigint,
    producer_party_key bigint,
    packed_date date,
    use_by_date date,
    quantity_packed int,
    net_weight_kg decimal(12,3),
    release_status string,
    release_ts timestamp,
    released_by_key bigint,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_product_lot/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-201 Dim_Environmental_Parameter
CREATE TABLE IF NOT EXISTS saessak_global.dim_environmental_parameter (
    environmental_parameter_key bigint,
    parameter_code string,
    parameter_name string,
    standard_unit string,
    physical_min decimal(10,3),
    physical_max decimal(10,3),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_environmental_parameter/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-202 Dim_Environmental_Setpoint
CREATE TABLE IF NOT EXISTS saessak_global.dim_environmental_setpoint (
    environmental_setpoint_key bigint,
    setpoint_id string,
    recipe_key bigint,
    growth_stage_key bigint,
    parameter_key bigint,
    target_value decimal(10,3),
    lower_limit decimal(10,3),
    upper_limit decimal(10,3),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_environmental_setpoint/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-203 Dim_Control_Mode
CREATE TABLE IF NOT EXISTS saessak_global.dim_control_mode (
    control_mode_key bigint,
    control_mode_code string,
    control_mode_name string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_control_mode/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-204 Dim_Sensor
CREATE TABLE IF NOT EXISTS saessak_global.dim_sensor (
    sensor_key bigint,
    sensor_id string,
    equipment_key bigint,
    parameter_key bigint,
    position_key bigint,
    segment_key bigint,
    accuracy decimal(8,3),
    sampling_interval_s int,
    last_calibration_date date,
    calibration_status string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_sensor/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-205 Dim_Control_Device
CREATE TABLE IF NOT EXISTS saessak_global.dim_control_device (
    control_device_key bigint,
    control_device_id string,
    equipment_key bigint,
    device_type string,
    segment_key bigint,
    controlled_zone string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_control_device/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-206 Dim_Alarm
CREATE TABLE IF NOT EXISTS saessak_global.dim_alarm (
    alarm_key bigint,
    alarm_code string,
    alarm_name string,
    severity string,
    parameter_key bigint,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_alarm/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-207 Dim_Maintenance
CREATE TABLE IF NOT EXISTS saessak_global.dim_maintenance (
    maintenance_key bigint,
    maintenance_code string,
    maintenance_name string,
    is_planned boolean,
    standard_interval_days int,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_maintenance/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-301 Dim_Quality_Standard
CREATE TABLE IF NOT EXISTS saessak_global.dim_quality_standard (
    quality_standard_key bigint,
    standard_id string,
    product_key bigint,
    min_weight_g_per_crate decimal(8,1),
    max_defect_rate_pct decimal(5,2),
    target_height_mm decimal(6,1),
    shelf_life_days int,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_quality_standard/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-302 Dim_Quality_Grade
CREATE TABLE IF NOT EXISTS saessak_global.dim_quality_grade (
    quality_grade_key bigint,
    grade_code string,
    grade_name string,
    grade_rank int,
    is_sellable boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_quality_grade/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-303 Dim_Defect_Type
CREATE TABLE IF NOT EXISTS saessak_global.dim_defect_type (
    defect_type_key bigint,
    defect_code string,
    defect_name string,
    defect_category string,
    severity string,
    hazard_group string,
    action_limit decimal(10,2),
    limit_unit string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_defect_type/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-304 Dim_Resource_Type
CREATE TABLE IF NOT EXISTS saessak_global.dim_resource_type (
    resource_type_key bigint,
    resource_code string,
    resource_name string,
    standard_unit string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_resource_type/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-305 Dim_Material
CREATE TABLE IF NOT EXISTS saessak_global.dim_material (
    material_key bigint,
    material_id string,
    material_name string,
    material_category string,
    specification string,
    supplier_key bigint,
    storage_zone string,
    regional_material_key bigint,
    purchase_unit string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_material/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-306 Dim_Energy_Type
CREATE TABLE IF NOT EXISTS saessak_global.dim_energy_type (
    energy_type_key bigint,
    energy_code string,
    energy_name string,
    standard_unit string,
    is_renewable boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_energy_type/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-307 Dim_Cost_Category
CREATE TABLE IF NOT EXISTS saessak_global.dim_cost_category (
    cost_category_key bigint,
    cost_category_code string,
    cost_category_name string,
    cost_group string,
    is_direct boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_cost_category/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-308 Dim_Labor_Cost_Group
CREATE TABLE IF NOT EXISTS saessak_global.dim_labor_cost_group (
    labor_cost_group_key bigint,
    labor_group_code string,
    labor_group_name string,
    employer_type string,
    org_level string,
    business_division string,
    cost_layer string,
    cost_object string,
    allocation_driver string,
    headcount_driver string,
    group_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_labor_cost_group/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-401 Dim_Processing_Operation
CREATE TABLE IF NOT EXISTS saessak_global.dim_processing_operation (
    processing_operation_key bigint,
    processing_op_code string,
    processing_op_name string,
    standard_minutes decimal(6,2),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_processing_operation/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-402 Dim_Packaging
CREATE TABLE IF NOT EXISTS saessak_global.dim_packaging (
    packaging_key bigint,
    packaging_id string,
    packaging_type string,
    net_weight_kg decimal(8,3),
    material_key bigint,
    is_returnable boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_packaging/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-403 Dim_Warehouse
CREATE TABLE IF NOT EXISTS saessak_global.dim_warehouse (
    warehouse_key bigint,
    warehouse_id string,
    site_key bigint,
    legal_entity_key bigint,
    warehouse_type string,
    temperature_zone string,
    capacity_pallets int,
    segregation_group string,
    handling_mode string,
    dock_count int,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_warehouse/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-404 Dim_Transportation
CREATE TABLE IF NOT EXISTS saessak_global.dim_transportation (
    transportation_key bigint,
    vehicle_id string,
    vehicle_type string,
    is_refrigerated boolean,
    dedicated_use string,
    capacity_kg decimal(8,1),
    legal_entity_key bigint,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_transportation/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-405 Dim_Distribution_Channel
CREATE TABLE IF NOT EXISTS saessak_global.dim_distribution_channel (
    distribution_channel_key bigint,
    distribution_channel_code string,
    distribution_channel_name string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_distribution_channel/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-406 Dim_Sales_Channel
CREATE TABLE IF NOT EXISTS saessak_global.dim_sales_channel (
    sales_channel_key bigint,
    sales_channel_code string,
    sales_channel_name string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_sales_channel/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-407 Dim_Order_Type
CREATE TABLE IF NOT EXISTS saessak_global.dim_order_type (
    order_type_key bigint,
    order_type_code string,
    order_type_name string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_order_type/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-408 Dim_Market
CREATE TABLE IF NOT EXISTS saessak_global.dim_market (
    market_key bigint,
    market_id string,
    service_area_key bigint,
    market_type string,
    population int,
    population_ref_date date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_market/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-409 Dim_Price
CREATE TABLE IF NOT EXISTS saessak_global.dim_price (
    price_key bigint,
    price_id string,
    product_key bigint,
    price_type string,
    unit_price_local decimal(14,2),
    currency_code string,
    unit_price_usd decimal(14,4),
    effective_from date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_price/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-410 Dim_Menu_Item
CREATE TABLE IF NOT EXISTS saessak_global.dim_menu_item (
    menu_item_key bigint,
    menu_item_id string,
    menu_item_name string,
    sales_line string,
    menu_category string,
    list_price_local decimal(10,0),
    recipe_bom_key bigint,
    is_event_item boolean,
    price_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_menu_item/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-411 Dim_Recipe_BOM
CREATE TABLE IF NOT EXISTS saessak_global.dim_recipe_bom (
    recipe_bom_key bigint,
    bom_id string,
    output_type string,
    output_product_key bigint,
    producing_site_type string,
    output_qty decimal(10,3),
    output_unit string,
    standard_yield_pct decimal(5,1),
    bom_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_recipe_bom/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-412 Dim_BOM_Component
CREATE TABLE IF NOT EXISTS saessak_global.dim_bom_component (
    bom_component_key bigint,
    bom_component_id string,
    bom_key bigint,
    component_type string,
    product_key bigint,
    material_key bigint,
    qty_per_output decimal(10,4),
    component_unit string,
    is_sprout boolean,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_bom_component/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-413 Dim_Supply_Agreement
CREATE TABLE IF NOT EXISTS saessak_global.dim_supply_agreement (
    supply_agreement_key bigint,
    agreement_id string,
    customer_key bigint,
    agreement_stage string,
    recipe_bom_key bigint,
    weekly_volume_kg decimal(10,1),
    start_date date,
    price_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_supply_agreement/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-414 Dim_Storage_Location
CREATE TABLE IF NOT EXISTS saessak_global.dim_storage_location (
    storage_location_key bigint,
    storage_location_id string,
    warehouse_key bigint,
    zone_code string,
    location_type string,
    temperature_zone string,
    handling_mode string,
    capacity_pallets int,
    location_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_storage_location/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-415 Dim_Delivery_Wave
CREATE TABLE IF NOT EXISTS saessak_global.dim_delivery_wave (
    delivery_wave_key bigint,
    wave_id string,
    warehouse_key bigint,
    service_area_key bigint,
    segregation_group string,
    customer_scope string,
    order_cutoff_time string,
    pick_start_time string,
    dispatch_time string,
    latest_arrival_time string,
    days_of_week string,
    vehicle_use string,
    plan_basis string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_delivery_wave/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-501 Dim_AI_Model
CREATE TABLE IF NOT EXISTS saessak_global.dim_ai_model (
    ai_model_key bigint,
    model_id string,
    model_name string,
    prediction_type_key bigint,
    algorithm string,
    training_data_from date,
    training_data_to date,
    training_dataset_id string,
    model_status string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_ai_model/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-502 Dim_Prediction_Type
CREATE TABLE IF NOT EXISTS saessak_global.dim_prediction_type (
    prediction_type_key bigint,
    prediction_type_code string,
    prediction_type_name string,
    target_field_id string,
    standard_horizon_days int,
    domain_area string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_prediction_type/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-503 Dim_Optimization_Target
CREATE TABLE IF NOT EXISTS saessak_global.dim_optimization_target (
    optimization_target_key bigint,
    optimization_code string,
    optimization_name string,
    direction string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_optimization_target/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-504 Dim_Decision_Type
CREATE TABLE IF NOT EXISTS saessak_global.dim_decision_type (
    decision_type_key bigint,
    decision_type_code string,
    decision_type_name string,
    requires_human_approval boolean,
    domain_area string,
    executor_layer string,
    safety_boundary string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_decision_type/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-505 Dim_Confidence_Level
CREATE TABLE IF NOT EXISTS saessak_global.dim_confidence_level (
    confidence_level_key bigint,
    confidence_band_code string,
    lower_bound_pct decimal(5,2),
    upper_bound_pct decimal(5,2),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_confidence_level/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-506 Dim_Model_Execution
CREATE TABLE IF NOT EXISTS saessak_global.dim_model_execution (
    model_execution_key bigint,
    run_id string,
    model_key bigint,
    run_ts timestamp,
    input_cutoff_ts timestamp,
    code_version string,
    run_status string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_model_execution/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-601 Dim_Axis
CREATE TABLE IF NOT EXISTS saessak_global.dim_axis (
    axis_key bigint,
    axis_id string,
    axis_name string,
    hub_sequence string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_axis/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-602 Dim_Service_Area
CREATE TABLE IF NOT EXISTS saessak_global.dim_service_area (
    service_area_key bigint,
    service_area_id string,
    service_area_name string,
    supplying_hub_id string,
    axis_key bigint,
    cities string,
    population int,
    population_ref_date date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_service_area/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-603 Dim_Delivery_Line
CREATE TABLE IF NOT EXISTS saessak_global.dim_delivery_line (
    delivery_line_key bigint,
    delivery_line_id string,
    service_area_key bigint,
    line_no int,
    cities_served string,
    route_km decimal(7,1),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_delivery_line/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-604 Dim_Hub_Grade
CREATE TABLE IF NOT EXISTS saessak_global.dim_hub_grade (
    hub_grade_key bigint,
    hub_grade_code string,
    population_min int,
    population_max int,
    module_sets int,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_hub_grade/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-605 Dim_Hub_Relationship
CREATE TABLE IF NOT EXISTS saessak_global.dim_hub_relationship (
    hub_relationship_key bigint,
    relationship_id string,
    hub_a_key bigint,
    hub_b_key bigint,
    relationship_type string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_hub_relationship/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-606 Dim_Legal_Entity
CREATE TABLE IF NOT EXISTS saessak_global.dim_legal_entity (
    legal_entity_key bigint,
    entity_id string,
    entity_name string,
    entity_type string,
    country_code string,
    parent_entity_id string,
    parent_ownership_pct decimal(5,2),
    functional_currency string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_legal_entity/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-607 Dim_Site
CREATE TABLE IF NOT EXISTS saessak_global.dim_site (
    site_key bigint,
    site_id string,
    site_type string,
    legal_entity_key bigint,
    location_key bigint,
    business_division string,
    parcel_id string,
    site_area_m2 decimal(10,1),
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_site/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-608 Dim_Store
CREATE TABLE IF NOT EXISTS saessak_global.dim_store (
    store_key bigint,
    store_id string,
    site_key bigint,
    service_area_key bigint,
    store_type string,
    has_bread_counter boolean,
    seats int,
    opening_date date,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_store/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-609 Dim_Regional_Material
CREATE TABLE IF NOT EXISTS saessak_global.dim_regional_material (
    regional_material_key bigint,
    regional_material_code string,
    material_name string,
    origin_location_key bigint,
    standard_unit string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_regional_material/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-610 Dim_Transaction_Type
CREATE TABLE IF NOT EXISTS saessak_global.dim_transaction_type (
    transaction_type_key bigint,
    transaction_type_code string,
    transaction_type_name string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_transaction_type/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-611 Dim_Funding_Stage
CREATE TABLE IF NOT EXISTS saessak_global.dim_funding_stage (
    funding_stage_key bigint,
    funding_stage_code string,
    funding_stage_name string,
    sequence_no int,
    stage_status string,
    purpose string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_funding_stage/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-612 Dim_Asset
CREATE TABLE IF NOT EXISTS saessak_global.dim_asset (
    asset_key bigint,
    asset_id string,
    asset_name string,
    asset_class string,
    legal_entity_key bigint,
    location_key bigint,
    site_key bigint,
    facility_key bigint,
    equipment_key bigint,
    in_service_date date,
    useful_life_years int,
    depreciation_method string,
    life_basis string,
    asset_status string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_asset/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-613 Dim_Account
CREATE TABLE IF NOT EXISTS saessak_global.dim_account (
    account_key bigint,
    account_code string,
    account_name string,
    statement string,
    account_group string,
    sign int,
    source_tables string,
    eliminated_in_group boolean,
    external_account_code string,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_account/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- DIM-614 Dim_Party
CREATE TABLE IF NOT EXISTS saessak_global.dim_party (
    party_key bigint,
    party_id string,
    party_type string,
    parent_party_key bigint,
    legal_entity_key bigint,
    site_key bigint,
    store_key bigint,
    customer_key bigint,
    supplier_key bigint,
    valid_from date,
    valid_to date,
    is_current boolean,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/dim_party/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-001 Fact_Production_Plan
CREATE TABLE IF NOT EXISTS saessak_global.fact_production_plan (
    production_plan_sk bigint,
    date_key int,
    plan_version string,
    location_key bigint,
    module_key bigint,
    crop_key bigint,
    variety_key bigint,
    product_key bigint,
    operating_profile_key bigint,
    shaft_configuration_key bigint,
    planned_rows int,
    planned_crates int,
    planned_output_kg decimal(12,3),
    source_decision_id string,
    request_id string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_production_plan/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-002 Fact_Production_Event
CREATE TABLE IF NOT EXISTS saessak_global.fact_production_event (
    production_event_sk bigint,
    date_key int,
    event_ts timestamp,
    lot_key bigint,
    module_key bigint,
    position_key bigint,
    crop_key bigint,
    variety_key bigint,
    process_key bigint,
    operation_key bigint,
    employee_key bigint,
    equipment_key bigint,
    harvest_unit_id string,
    crate_barcode string,
    tier_no int,
    crate_count int,
    seed_input_g decimal(10,2),
    production_status_key bigint,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_production_event/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-003 Fact_Growth_Observation
CREATE TABLE IF NOT EXISTS saessak_global.fact_growth_observation (
    growth_observation_sk bigint,
    date_key int,
    event_ts timestamp,
    lot_key bigint,
    module_key bigint,
    position_key bigint,
    growth_stage_key bigint,
    recipe_key bigint,
    variety_key bigint,
    days_after_sowing int,
    canopy_height_mm decimal(6,1),
    germination_rate_pct decimal(5,2),
    sample_fresh_weight_g decimal(8,2),
    color_index decimal(6,3),
    observation_method string,
    image_ref string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_growth_observation/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-004 Fact_Environment
CREATE TABLE IF NOT EXISTS saessak_global.fact_environment (
    environment_sk bigint,
    date_key int,
    reading_ts timestamp,
    location_key bigint,
    module_key bigint,
    position_key bigint,
    segment_key bigint,
    sensor_key bigint,
    parameter_key bigint,
    actual_value decimal(10,3),
    unit string,
    aggregation_level string,
    sample_count int,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_environment/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-005 Fact_Control_Event
CREATE TABLE IF NOT EXISTS saessak_global.fact_control_event (
    control_event_sk bigint,
    date_key int,
    command_ts timestamp,
    module_key bigint,
    position_key bigint,
    segment_key bigint,
    parameter_key bigint,
    setpoint_key bigint,
    control_device_key bigint,
    control_mode_key bigint,
    alarm_key bigint,
    decision_id string,
    command_value decimal(10,3),
    execution_status string,
    executed_value decimal(10,3),
    response_time_s decimal(8,2),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_control_event/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-006 Fact_Resource_Consumption
CREATE TABLE IF NOT EXISTS saessak_global.fact_resource_consumption (
    resource_consumption_sk bigint,
    date_key int,
    period_start_ts timestamp,
    period_end_ts timestamp,
    location_key bigint,
    module_key bigint,
    lot_key bigint,
    resource_type_key bigint,
    energy_type_key bigint,
    material_key bigint,
    supplier_key bigint,
    cost_category_key bigint,
    quantity decimal(14,3),
    unit string,
    metering_method string,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_resource_consumption/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-007 Fact_Equipment_Status
CREATE TABLE IF NOT EXISTS saessak_global.fact_equipment_status (
    equipment_status_sk bigint,
    date_key int,
    status_start_ts timestamp,
    status_end_ts timestamp,
    equipment_key bigint,
    facility_key bigint,
    module_key bigint,
    maintenance_key bigint,
    alarm_key bigint,
    status_code string,
    run_hours decimal(10,2),
    downtime_min decimal(10,1),
    failure_code string,
    maintenance_cost_usd decimal(14,2),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_equipment_status/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-008 Fact_Quality_Inspection
CREATE TABLE IF NOT EXISTS saessak_global.fact_quality_inspection (
    quality_inspection_sk bigint,
    date_key int,
    event_ts timestamp,
    lot_key bigint,
    module_key bigint,
    crop_key bigint,
    variety_key bigint,
    quality_standard_key bigint,
    grade_key bigint,
    defect_type_key bigint,
    inspector_key bigint,
    sample_count int,
    sample_weight_g decimal(10,2),
    defect_count int,
    defect_rate_pct decimal(5,2),
    is_marketable boolean,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_quality_inspection/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-009 Fact_Harvest
CREATE TABLE IF NOT EXISTS saessak_global.fact_harvest (
    harvest_sk bigint,
    date_key int,
    harvest_start_ts timestamp,
    harvest_end_ts timestamp,
    location_key bigint,
    lot_key bigint,
    module_key bigint,
    position_key bigint,
    harvest_unit_id string,
    operating_rule_key bigint,
    crop_key bigint,
    variety_key bigint,
    harvest_method_key bigint,
    product_key bigint,
    harvest_configuration_key bigint,
    harvest_spec_key bigint,
    tiers_harvested int,
    crates_harvested int,
    net_weight_kg decimal(12,3),
    yield_per_crate_kg decimal(8,3),
    labour_min decimal(8,1),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_harvest/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-010 Fact_Processing
CREATE TABLE IF NOT EXISTS saessak_global.fact_processing (
    processing_sk bigint,
    date_key int,
    event_ts timestamp,
    processing_run_id string,
    location_key bigint,
    processing_op_key bigint,
    packaging_key bigint,
    product_key bigint,
    input_lot_key bigint,
    output_product_lot_id string,
    input_weight_kg decimal(12,3),
    output_weight_kg decimal(12,3),
    waste_kg decimal(12,3),
    boxes_packed int,
    processing_yield_pct decimal(5,2),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_processing/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-011 Fact_Inventory
CREATE TABLE IF NOT EXISTS saessak_global.fact_inventory (
    inventory_sk bigint,
    date_key int,
    event_ts timestamp,
    warehouse_key bigint,
    legal_entity_key bigint,
    product_key bigint,
    lot_key bigint,
    product_lot_id string,
    product_lot_key bigint,
    movement_type string,
    quantity_boxes int,
    quantity_kg decimal(12,3),
    storage_days int,
    storage_temp_c decimal(5,2),
    storage_location_key bigint,
    owner_party_key bigint,
    holder_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_inventory/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-012 Fact_Logistics
CREATE TABLE IF NOT EXISTS saessak_global.fact_logistics (
    logistics_sk bigint,
    date_key int,
    shipment_id string,
    line_no int,
    from_warehouse_key bigint,
    to_site_key bigint,
    customer_key bigint,
    vehicle_key bigint,
    delivery_line_key bigint,
    distribution_channel_key bigint,
    product_key bigint,
    lot_key bigint,
    product_lot_key bigint,
    dispatch_ts timestamp,
    arrival_ts timestamp,
    boxes int,
    weight_kg decimal(12,3),
    transit_min decimal(8,1),
    cargo_temp_avg_c decimal(5,2),
    cargo_temp_max_c decimal(5,2),
    freight_cost_usd decimal(14,2),
    wave_key bigint,
    order_id string,
    order_line_no int,
    trip_id string,
    receipt_id string,
    accepted_boxes int,
    owner_party_key bigint,
    holder_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_logistics/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-013 Fact_Order
CREATE TABLE IF NOT EXISTS saessak_global.fact_order (
    order_sk bigint,
    date_key int,
    order_ts timestamp,
    order_id string,
    line_no int,
    customer_key bigint,
    product_key bigint,
    sales_channel_key bigint,
    market_key bigint,
    order_type_key bigint,
    supply_agreement_key bigint,
    requested_delivery_date date,
    ordered_qty decimal(12,3),
    unit string,
    order_status string,
    location_key bigint,
    payment_method string,
    payment_provider string,
    payment_key string,
    payment_status string,
    wave_key bigint,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_order/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-014 Fact_Sales
CREATE TABLE IF NOT EXISTS saessak_global.fact_sales (
    sales_sk bigint,
    date_key int,
    event_ts timestamp,
    sales_doc_id string,
    line_no int,
    legal_entity_key bigint,
    sale_basis string,
    consignor_entity_key bigint,
    customer_key bigint,
    store_key bigint,
    product_key bigint,
    sales_channel_key bigint,
    location_key bigint,
    lot_key bigint,
    product_lot_key bigint,
    price_key bigint,
    quantity decimal(12,3),
    unit_price_local decimal(14,2),
    currency_code string,
    sales_amount_local decimal(16,2),
    fx_rate_to_usd decimal(14,6),
    sales_amount_usd decimal(16,2),
    vat_treatment string,
    vat_amount_local decimal(16,2),
    returned_qty decimal(12,3),
    order_id string,
    order_line_no int,
    shipment_id string,
    owner_party_key bigint,
    holder_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_sales/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-015 Fact_Cost
CREATE TABLE IF NOT EXISTS saessak_global.fact_cost (
    cost_sk bigint,
    date_key int,
    cost_entry_id string,
    legal_entity_key bigint,
    location_key bigint,
    module_key bigint,
    lot_key bigint,
    cost_category_key bigint,
    labor_cost_group_key bigint,
    account_key bigint,
    amount_local decimal(16,2),
    currency_code string,
    amount_usd decimal(16,2),
    vat_treatment string,
    vat_amount_local decimal(16,2),
    allocation_basis string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_cost/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-016 Fact_Market_Demand
CREATE TABLE IF NOT EXISTS saessak_global.fact_market_demand (
    market_demand_sk bigint,
    date_key int,
    market_key bigint,
    customer_key bigint,
    product_key bigint,
    sales_channel_key bigint,
    actual_demand_qty decimal(14,3),
    lost_sales_qty decimal(14,3),
    unit string,
    data_source string,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_market_demand/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-017 Fact_AI_Prediction
CREATE TABLE IF NOT EXISTS saessak_global.fact_ai_prediction (
    ai_prediction_sk bigint,
    date_key int,
    run_key bigint,
    model_key bigint,
    prediction_type_key bigint,
    confidence_band_key bigint,
    location_key bigint,
    module_key bigint,
    lot_key bigint,
    variety_key bigint,
    product_key bigint,
    market_key bigint,
    predicted_value decimal(14,4),
    lower_bound decimal(14,4),
    upper_bound decimal(14,4),
    horizon_days int,
    feature_snapshot_id string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_ai_prediction/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-018 Fact_AI_Decision
CREATE TABLE IF NOT EXISTS saessak_global.fact_ai_decision (
    ai_decision_sk bigint,
    date_key int,
    decision_ts timestamp,
    decision_id string,
    run_key bigint,
    model_key bigint,
    decision_type_key bigint,
    optimization_target_key bigint,
    location_key bigint,
    module_key bigint,
    position_key bigint,
    based_on_prediction_id bigint,
    decision_value decimal(14,4),
    decision_payload string,
    approval_status string,
    approved_by_key bigint,
    execution_ref string,
    expected_benefit_usd decimal(14,2),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_ai_decision/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-019 Fact_Inter_Hub_Transfer
CREATE TABLE IF NOT EXISTS saessak_global.fact_inter_hub_transfer (
    inter_hub_transfer_sk bigint,
    date_key int,
    transfer_id string,
    from_location_key bigint,
    to_location_key bigint,
    hub_relationship_key bigint,
    axis_key bigint,
    variety_key bigint,
    product_key bigint,
    lot_key bigint,
    product_lot_key bigint,
    vehicle_key bigint,
    trip_id string,
    line_no int,
    transfer_reason string,
    decision_id string,
    planned_boxes int,
    shipped_boxes int,
    received_boxes int,
    shipped_kg decimal(12,3),
    dispatch_ts timestamp,
    receipt_ts timestamp,
    transfer_cost_usd decimal(14,2),
    owner_party_key bigint,
    holder_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_inter_hub_transfer/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-020 Fact_Intercompany_Transaction
CREATE TABLE IF NOT EXISTS saessak_global.fact_intercompany_transaction (
    intercompany_transaction_sk bigint,
    date_key int,
    invoice_id string,
    line_no int,
    transaction_type_key bigint,
    seller_entity_key bigint,
    buyer_entity_key bigint,
    from_site_key bigint,
    to_site_key bigint,
    product_key bigint,
    lot_key bigint,
    price_key bigint,
    quantity_boxes int,
    quantity_kg decimal(12,3),
    unit_price_local decimal(14,2),
    currency_code string,
    amount_local decimal(16,2),
    amount_usd decimal(16,2),
    vat_treatment string,
    vat_amount_local decimal(16,2),
    settlement_id string,
    contract_id string,
    commission_rate_pct decimal(6,3),
    tax_document_type string,
    settlement_due_date date,
    paid_date date,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_intercompany_transaction/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-021 Fact_Cross_Axis_Material_Transfer
CREATE TABLE IF NOT EXISTS saessak_global.fact_cross_axis_material_transfer (
    cross_axis_material_transfer_sk bigint,
    date_key int,
    transfer_id string,
    from_axis_key bigint,
    to_axis_key bigint,
    origin_location_key bigint,
    receiving_location_key bigint,
    regional_material_key bigint,
    supplier_key bigint,
    vehicle_key bigint,
    quantity decimal(14,3),
    unit string,
    onward_split_count int,
    transfer_cost_usd decimal(14,2),
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_cross_axis_material_transfer/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-022 Fact_Hub_Capacity
CREATE TABLE IF NOT EXISTS saessak_global.fact_hub_capacity (
    hub_capacity_sk bigint,
    date_key int,
    location_key bigint,
    hub_grade_key bigint,
    module_key bigint,
    service_area_key bigint,
    operating_profile_key bigint,
    installed_rows int,
    active_rows int,
    active_shafts int,
    planned_output_kg decimal(12,3),
    actual_output_kg decimal(12,3),
    row_utilization_pct decimal(5,2),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_hub_capacity/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-023 Fact_Bundle_Transfer
CREATE TABLE IF NOT EXISTS saessak_global.fact_bundle_transfer (
    bundle_transfer_sk bigint,
    date_key int,
    transfer_id string,
    location_key bigint,
    facility_key bigint,
    module_key bigint,
    lot_key bigint,
    variety_key bigint,
    lift_equipment_key bigint,
    column_no int,
    row_from int,
    row_to int,
    bundle_count int,
    tiers_per_bundle int,
    frame_count int,
    lift_start_ts timestamp,
    group_ready_ts timestamp,
    placed_ts timestamp,
    wait_min decimal(8,2),
    amr_cycle_min decimal(8,2),
    result_code string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_bundle_transfer/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-024 Fact_Material_Receipt
CREATE TABLE IF NOT EXISTS saessak_global.fact_material_receipt (
    material_receipt_sk bigint,
    date_key int,
    receipt_id string,
    seed_order_id string,
    item_type string,
    location_key bigint,
    seed_lot_key bigint,
    substrate_key bigint,
    material_key bigint,
    variety_key bigint,
    supplier_key bigint,
    inspector_key bigint,
    received_qty decimal(12,3),
    unit string,
    germination_test_pct decimal(5,2),
    thousand_seed_weight_g decimal(8,2),
    purity_pct decimal(5,2),
    ph decimal(4,2),
    ec_ds_m decimal(5,2),
    moisture_pct decimal(5,2),
    amount_usd decimal(12,2),
    result_code string,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_material_receipt/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-025 Fact_Material_Stock
CREATE TABLE IF NOT EXISTS saessak_global.fact_material_stock (
    material_stock_sk bigint,
    date_key int,
    item_type string,
    location_key bigint,
    seed_lot_key bigint,
    substrate_key bigint,
    material_key bigint,
    variety_key bigint,
    unit string,
    opening_qty decimal(14,3),
    received_qty decimal(14,3),
    closing_qty decimal(14,3),
    adjustment_qty decimal(14,3),
    consumed_qty decimal(14,3),
    crates_sown int,
    use_per_crate decimal(10,3),
    seed_count_per_crate int,
    standard_use_per_crate decimal(10,3),
    variance_pct decimal(6,2),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_material_stock/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-026 Fact_Sanitation_Event
CREATE TABLE IF NOT EXISTS saessak_global.fact_sanitation_event (
    sanitation_event_sk bigint,
    date_key int,
    sanitation_event_id string,
    start_ts timestamp,
    end_ts timestamp,
    target_type string,
    method_key bigint,
    location_key bigint,
    facility_key bigint,
    zone_key bigint,
    module_key bigint,
    treatment_batch_key bigint,
    seed_lot_key bigint,
    substrate_key bigint,
    equipment_key bigint,
    employee_key bigint,
    item_id string,
    item_count int,
    avg_reuse_count decimal(8,1),
    quantity decimal(12,3),
    unit string,
    actual_concentration_ppm decimal(10,1),
    actual_temp_c decimal(5,1),
    contact_min decimal(6,1),
    soak_min decimal(6,1),
    dry_min decimal(6,1),
    agent_used_l decimal(10,2),
    result_code string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_sanitation_event/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-027 Fact_Hygiene_Test
CREATE TABLE IF NOT EXISTS saessak_global.fact_hygiene_test (
    hygiene_test_sk bigint,
    date_key int,
    sample_id string,
    sample_ts timestamp,
    sample_type string,
    sample_stage string,
    sanitation_event_id string,
    location_key bigint,
    zone_key bigint,
    module_key bigint,
    position_key bigint,
    equipment_key bigint,
    hazard_key bigint,
    lot_key bigint,
    seed_lot_key bigint,
    substrate_key bigint,
    result_value decimal(10,3),
    is_detected boolean,
    exceeds_limit boolean,
    log_reduction decimal(6,2),
    result_code string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_hygiene_test/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-028 Fact_Zone_Movement
CREATE TABLE IF NOT EXISTS saessak_global.fact_zone_movement (
    zone_movement_sk bigint,
    date_key int,
    move_ts timestamp,
    employee_key bigint,
    location_key bigint,
    from_zone_key bigint,
    to_zone_key bigint,
    hand_wash_done boolean,
    gowning_done boolean,
    is_allowed_route boolean,
    result_code string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_zone_movement/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-029 Fact_Purchase_Receipt
CREATE TABLE IF NOT EXISTS saessak_global.fact_purchase_receipt (
    purchase_receipt_sk bigint,
    date_key int,
    receipt_ts timestamp,
    receipt_id string,
    line_no int,
    legal_entity_key bigint,
    site_key bigint,
    warehouse_key bigint,
    supplier_key bigint,
    material_key bigint,
    regional_material_key bigint,
    supplier_lot_no string,
    received_qty decimal(12,3),
    unit string,
    unit_price_local decimal(12,2),
    currency_code string,
    amount_local decimal(14,2),
    amount_usd decimal(14,2),
    vat_treatment string,
    vat_amount_local decimal(16,2),
    receipt_temp_c decimal(5,1),
    inspection_result string,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_purchase_receipt/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-030 Fact_Ingredient_Stock
CREATE TABLE IF NOT EXISTS saessak_global.fact_ingredient_stock (
    ingredient_stock_sk bigint,
    date_key int,
    site_key bigint,
    warehouse_key bigint,
    material_key bigint,
    opening_qty decimal(12,3),
    received_qty decimal(12,3),
    issued_qty decimal(12,3),
    waste_qty decimal(12,3),
    closing_qty decimal(12,3),
    unit string,
    days_of_cover decimal(6,1),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_ingredient_stock/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-031 Fact_Kitchen_Batch
CREATE TABLE IF NOT EXISTS saessak_global.fact_kitchen_batch (
    kitchen_batch_sk bigint,
    date_key int,
    start_ts timestamp,
    end_ts timestamp,
    batch_id string,
    site_key bigint,
    bom_key bigint,
    product_key bigint,
    processing_operation_key bigint,
    planned_qty decimal(12,3),
    produced_qty decimal(12,3),
    unit string,
    yield_pct decimal(5,1),
    waste_qty decimal(12,3),
    staff_count int,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_kitchen_batch/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-032 Fact_Batch_Component_Use
CREATE TABLE IF NOT EXISTS saessak_global.fact_batch_component_use (
    batch_component_use_sk bigint,
    date_key int,
    batch_id string,
    bom_key bigint,
    site_key bigint,
    product_key bigint,
    material_key bigint,
    lot_key bigint,
    flock_key bigint,
    standard_qty decimal(12,4),
    actual_qty decimal(12,4),
    unit string,
    variance_pct decimal(6,1),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_batch_component_use/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-033 Fact_POS_Sales
CREATE TABLE IF NOT EXISTS saessak_global.fact_pos_sales (
    pos_sales_sk bigint,
    date_key int,
    store_key bigint,
    menu_item_key bigint,
    legal_entity_key bigint,
    sale_basis string,
    day_part string,
    order_channel string,
    payment_type string,
    receipts int,
    items_sold int,
    gross_amount_local decimal(14,0),
    discount_local decimal(14,0),
    net_amount_local decimal(14,0),
    net_amount_usd decimal(14,2),
    vat_treatment string,
    vat_amount_local decimal(16,2),
    owner_party_key bigint,
    holder_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_pos_sales/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-034 Fact_Store_Stock
CREATE TABLE IF NOT EXISTS saessak_global.fact_store_stock (
    store_stock_sk bigint,
    date_key int,
    store_key bigint,
    product_key bigint,
    material_key bigint,
    opening_qty decimal(12,3),
    delivered_qty decimal(12,3),
    used_qty decimal(12,3),
    waste_qty decimal(12,3),
    returned_feed_qty decimal(12,3),
    closing_qty decimal(12,3),
    unit string,
    count_variance decimal(12,3),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_store_stock/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-035 Fact_Flock_Daily
CREATE TABLE IF NOT EXISTS saessak_global.fact_flock_daily (
    flock_daily_sk bigint,
    date_key int,
    house_key bigint,
    flock_key bigint,
    location_key bigint,
    birds_start int,
    mortality int,
    culled int,
    birds_end int,
    eggs_collected int,
    floor_eggs int,
    feed_kg decimal(10,1),
    sprout_feed_kg decimal(10,1),
    water_l decimal(10,1),
    range_hours decimal(4,1),
    house_temp_avg_c decimal(5,1),
    range_status string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_flock_daily/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-036 Fact_Egg_Lot
CREATE TABLE IF NOT EXISTS saessak_global.fact_egg_lot (
    egg_lot_sk bigint,
    date_key int,
    egg_lot_id string,
    site_key bigint,
    location_key bigint,
    product_key bigint,
    eggs_graded int,
    eggs_grade_a int,
    eggs_rejected int,
    eggs_to_korea int,
    shell_code string,
    range_label string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_egg_lot/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-037 Fact_Residue_Transfer
CREATE TABLE IF NOT EXISTS saessak_global.fact_residue_transfer (
    residue_transfer_sk bigint,
    date_key int,
    transfer_ts timestamp,
    transfer_id string,
    from_site_key bigint,
    to_site_key bigint,
    location_key bigint,
    residue_type string,
    purpose string,
    lot_key bigint,
    house_key bigint,
    weight_kg decimal(12,1),
    crate_count int,
    owner_party_key bigint,
    holder_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_residue_transfer/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-038 Fact_Fertilizer_Batch
CREATE TABLE IF NOT EXISTS saessak_global.fact_fertilizer_batch (
    fertilizer_batch_sk bigint,
    date_key int,
    start_ts timestamp,
    fert_batch_id string,
    site_key bigint,
    location_key bigint,
    product_key bigint,
    manure_bedding_kg decimal(12,1),
    spent_coco_kg decimal(12,1),
    spent_peat_perlite_kg decimal(12,1),
    output_kg decimal(12,1),
    bags_20kg int,
    moisture_pct decimal(5,1),
    nitrogen_pct decimal(5,2),
    quality_result string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_fertilizer_batch/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-039 Fact_LC_Task
CREATE TABLE IF NOT EXISTS saessak_global.fact_lc_task (
    lc_task_sk bigint,
    date_key int,
    task_id string,
    warehouse_key bigint,
    from_location_key bigint,
    to_location_key bigint,
    wave_key bigint,
    task_type string,
    product_key bigint,
    material_key bigint,
    lot_key bigint,
    to_site_key bigint,
    customer_key bigint,
    executor_type string,
    equipment_key bigint,
    employee_key bigint,
    decision_id string,
    start_ts timestamp,
    end_ts timestamp,
    quantity decimal(12,3),
    unit string,
    duration_min decimal(8,2),
    zone_temp_c decimal(5,2),
    result_code string,
    order_id string,
    order_line_no int,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_lc_task/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-040 Fact_Delivery_Wave_Run
CREATE TABLE IF NOT EXISTS saessak_global.fact_delivery_wave_run (
    delivery_wave_run_sk bigint,
    date_key int,
    wave_key bigint,
    warehouse_key bigint,
    service_area_key bigint,
    planned_stops int,
    actual_stops int,
    order_lines int,
    short_lines int,
    fill_rate_pct decimal(5,1),
    vehicles_used int,
    pick_tasks_amr int,
    pick_tasks_person int,
    pick_end_ts timestamp,
    dispatch_ts timestamp,
    last_arrival_ts timestamp,
    on_time_pct decimal(5,1),
    weight_kg decimal(12,1),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_delivery_wave_run/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-041 Fact_Reservation
CREATE TABLE IF NOT EXISTS saessak_global.fact_reservation (
    reservation_sk bigint,
    date_key int,
    reservation_id string,
    line_no int,
    store_key bigint,
    menu_item_key bigint,
    legal_entity_key bigint,
    reservation_type string,
    booking_channel string,
    seat_type string,
    visit_ts timestamp,
    booked_ts timestamp,
    cancelled_ts timestamp,
    arrived_ts timestamp,
    reservation_status string,
    covers_booked int,
    covers_arrived int,
    prepaid_amount_local decimal(14,0),
    refund_amount_local decimal(14,0),
    payment_provider string,
    payment_key string,
    payment_status string,
    till_order_no string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_reservation/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-042 Fact_Seed_Purchase_Order
CREATE TABLE IF NOT EXISTS saessak_global.fact_seed_purchase_order (
    seed_purchase_order_sk bigint,
    date_key int,
    seed_order_id string,
    location_key bigint,
    variety_key bigint,
    supplier_key bigint,
    seed_lot_key bigint,
    requester_key bigint,
    approver_key bigint,
    decision_id string,
    order_type string,
    order_status string,
    requested_ts timestamp,
    approved_ts timestamp,
    ordered_ts timestamp,
    needed_date date,
    due_date date,
    received_ts timestamp,
    forecast_use_kg decimal(12,3),
    cover_days int,
    on_hand_kg decimal(12,3),
    on_order_kg decimal(12,3),
    reorder_point_kg decimal(12,3),
    proposed_qty_kg decimal(12,3),
    ordered_qty_kg decimal(12,3),
    received_qty_kg decimal(12,3),
    lead_time_days int,
    unit_price_local decimal(14,2),
    currency_code string,
    amount_usd decimal(12,2),
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_seed_purchase_order/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-043 Fact_Labor_Cost
CREATE TABLE IF NOT EXISTS saessak_global.fact_labor_cost (
    labor_cost_sk bigint,
    date_key int,
    labor_cost_id string,
    legal_entity_key bigint,
    charged_entity_key bigint,
    location_key bigint,
    org_unit_key bigint,
    labor_cost_group_key bigint,
    cost_category_key bigint,
    amount_basis string,
    headcount_fte decimal(8,2),
    paid_hours decimal(10,1),
    base_pay_local decimal(16,2),
    bonus_local decimal(16,2),
    holiday_work_local decimal(16,2),
    social_insurance_local decimal(16,2),
    severance_local decimal(16,2),
    amount_local decimal(16,2),
    currency_code string,
    amount_usd decimal(16,2),
    is_small_group boolean,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_labor_cost/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-044 Fact_Funding
CREATE TABLE IF NOT EXISTS saessak_global.fact_funding (
    funding_sk bigint,
    date_key int,
    funding_id string,
    funding_stage_key bigint,
    receiving_entity_key bigint,
    paying_entity_key bigint,
    funding_type string,
    entry_type string,
    amount_local decimal(18,2),
    currency_code string,
    fx_rate_to_usd decimal(14,6),
    amount_usd decimal(18,2),
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_funding/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-045 Fact_Fund_Use
CREATE TABLE IF NOT EXISTS saessak_global.fact_fund_use (
    fund_use_sk bigint,
    date_key int,
    fund_use_id string,
    funding_stage_key bigint,
    legal_entity_key bigint,
    location_key bigint,
    site_key bigint,
    asset_key bigint,
    supplier_key bigint,
    account_key bigint,
    entry_type string,
    use_type string,
    budget_version string,
    amount_local decimal(18,2),
    currency_code string,
    fx_rate_to_usd decimal(14,6),
    amount_usd decimal(18,2),
    vat_treatment string,
    vat_amount_local decimal(16,2),
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_fund_use/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-046 Fact_Asset_Balance
CREATE TABLE IF NOT EXISTS saessak_global.fact_asset_balance (
    asset_balance_sk bigint,
    date_key int,
    asset_key bigint,
    legal_entity_key bigint,
    location_key bigint,
    acquisition_cost_local decimal(18,2),
    additions_local decimal(18,2),
    depreciation_local decimal(18,2),
    accumulated_depreciation_local decimal(18,2),
    book_value_local decimal(18,2),
    currency_code string,
    depreciation_usd decimal(18,2),
    book_value_usd decimal(18,2),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_asset_balance/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-047 Fact_Management_Account
CREATE TABLE IF NOT EXISTS saessak_global.fact_management_account (
    management_account_sk bigint,
    date_key int,
    legal_entity_key bigint,
    location_key bigint,
    account_key bigint,
    business_division string,
    close_version int,
    close_status string,
    closed_ts timestamp,
    amount_local decimal(18,2),
    balance_local decimal(18,2),
    budget_local decimal(18,2),
    currency_code string,
    amount_usd decimal(18,2),
    external_amount_local decimal(18,2),
    external_difference_local decimal(18,2),
    reconciliation_status string,
    difference_reason string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_management_account/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-048 Fact_Production_Request
CREATE TABLE IF NOT EXISTS saessak_global.fact_production_request (
    production_request_sk bigint,
    date_key int,
    event_ts timestamp,
    request_id string,
    request_version int,
    location_key bigint,
    variety_key bigint,
    product_key bigint,
    needed_date date,
    requested_kg decimal(12,3),
    accepted_kg decimal(12,3),
    request_status string,
    answered_ts timestamp,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_production_request/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-049 Fact_Production_Supply
CREATE TABLE IF NOT EXISTS saessak_global.fact_production_supply (
    production_supply_sk bigint,
    date_key int,
    supply_id string,
    request_id string,
    location_key bigint,
    variety_key bigint,
    product_key bigint,
    product_lot_key bigint,
    grade_key bigint,
    planned_kg decimal(12,3),
    harvested_kg decimal(12,3),
    packed_kg decimal(12,3),
    rejected_kg decimal(12,3),
    boxes_handed_over int,
    handover_ts timestamp,
    boxes_accepted int,
    accepted_ts timestamp,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_production_supply/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-050 Fact_Box_Content
CREATE TABLE IF NOT EXISTS saessak_global.fact_box_content (
    box_content_sk bigint,
    date_key int,
    packed_ts timestamp,
    location_key bigint,
    box_id string,
    harvest_unit_id string,
    position_key bigint,
    lot_key bigint,
    product_lot_key bigint,
    product_key bigint,
    weight_kg decimal(8,3),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_box_content/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-051 Fact_Box_Scan
CREATE TABLE IF NOT EXISTS saessak_global.fact_box_scan (
    box_scan_sk bigint,
    date_key int,
    scan_id string,
    box_id string,
    scan_step string,
    scan_ts timestamp,
    received_ts timestamp,
    location_key bigint,
    product_lot_key bigint,
    product_key bigint,
    lot_key bigint,
    trip_id string,
    shipment_id string,
    order_id string,
    order_line_no int,
    transfer_id string,
    warehouse_key bigint,
    site_key bigint,
    store_key bigint,
    vehicle_key bigint,
    wave_key bigint,
    employee_key bigint,
    device_id string,
    input_method string,
    condition_code string,
    owner_party_key bigint,
    holder_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_box_scan/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-052 Fact_Delivery_Case
CREATE TABLE IF NOT EXISTS saessak_global.fact_delivery_case (
    delivery_case_sk bigint,
    date_key int,
    case_id string,
    from_location_key bigint,
    to_location_key bigint,
    shipment_id string,
    order_id string,
    order_line_no int,
    box_id string,
    product_lot_key bigint,
    gap_step string,
    quantity_boxes int,
    opened_ts timestamp,
    due_ts timestamp,
    closed_ts timestamp,
    case_status string,
    cause_code string,
    linked_case_id string,
    closed_by_key bigint,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_delivery_case/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-053 Fact_Delivery_Receipt
CREATE TABLE IF NOT EXISTS saessak_global.fact_delivery_receipt (
    delivery_receipt_sk bigint,
    date_key int,
    receipt_id string,
    shipment_id string,
    trip_id string,
    location_key bigint,
    signed_ts timestamp,
    signer_party_key bigint,
    signer_role string,
    sign_method string,
    accepted_boxes int,
    refused_boxes int,
    accepted_kg decimal(12,3),
    signature_ref string,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_delivery_receipt/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-054 Fact_Return
CREATE TABLE IF NOT EXISTS saessak_global.fact_return (
    return_sk bigint,
    date_key int,
    event_ts timestamp,
    return_id string,
    location_key bigint,
    receipt_id string,
    trip_id string,
    box_id string,
    product_key bigint,
    product_lot_key bigint,
    return_reason string,
    return_result string,
    quantity_boxes int,
    quantity_kg decimal(12,3),
    sales_doc_id string,
    settlement_id string,
    claim_id string,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_return/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-055 Fact_Quality_Claim
CREATE TABLE IF NOT EXISTS saessak_global.fact_quality_claim (
    quality_claim_sk bigint,
    date_key int,
    claim_id string,
    location_key bigint,
    product_key bigint,
    product_lot_key bigint,
    claim_reason string,
    defect_type_key bigint,
    quantity_boxes int,
    quantity_kg decimal(12,3),
    claim_status string,
    answered_ts timestamp,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_quality_claim/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-056 Fact_LOT_Step_Count
CREATE TABLE IF NOT EXISTS saessak_global.fact_lot_step_count (
    lot_step_count_sk bigint,
    date_key int,
    event_ts timestamp,
    location_key bigint,
    module_key bigint,
    lot_key bigint,
    process_key bigint,
    crates_in int,
    crates_out int,
    crates_rejected int,
    defect_type_key bigint,
    count_method string,
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_lot_step_count/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-057 Fact_Energy_Production
CREATE TABLE IF NOT EXISTS saessak_global.fact_energy_production (
    energy_production_sk bigint,
    date_key int,
    period_start_ts timestamp,
    location_key bigint,
    site_key bigint,
    energy_type_key bigint,
    equipment_key bigint,
    produced_kwh decimal(14,3),
    used_on_site_kwh decimal(14,3),
    sent_out_kwh decimal(14,3),
    by_product_input_kg decimal(12,3),
    owner_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_energy_production/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- FACT-058 Fact_Delivery_Trip
CREATE TABLE IF NOT EXISTS saessak_global.fact_delivery_trip (
    delivery_trip_sk bigint,
    date_key int,
    trip_id string,
    trip_type string,
    location_key bigint,
    warehouse_key bigint,
    to_location_key bigint,
    wave_key bigint,
    vehicle_key bigint,
    employee_key bigint,
    stop_count int,
    load_kg decimal(12,3),
    depart_ts timestamp,
    last_stop_ts timestamp,
    return_ts timestamp,
    distance_km decimal(10,1),
    carriers_out int,
    carriers_back int,
    owner_party_key bigint,
    counter_party_key bigint,
    dq_flag_code string,
    data_class string,
    simulation_run_id string,
    source_system string,
    loaded_at timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code, truncate(100, date_key))
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/fact_delivery_trip/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- SUP-001 LOT_Lineage
CREATE TABLE IF NOT EXISTS saessak_global.lot_lineage (
    lineage_id bigint,
    parent_lot_id string,
    parent_lot_type string,
    child_lot_id string,
    child_lot_type string,
    quantity_kg decimal(12,3),
    link_event_ref string,
    link_ts timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/lot_lineage/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- SUP-002 Audit_Log
CREATE TABLE IF NOT EXISTS saessak_global.audit_log (
    audit_id bigint,
    table_name string,
    record_key bigint,
    field_name string,
    old_value string,
    new_value string,
    changed_by string,
    changed_ts timestamp,
    reason string,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/audit_log/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- SUP-003 Data_Quality_Flag
CREATE TABLE IF NOT EXISTS saessak_global.data_quality_flag (
    dq_flag_code string,
    description string,
    exclude_from_training boolean,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/data_quality_flag/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- SUP-004 Event_Log
CREATE TABLE IF NOT EXISTS saessak_global.event_log (
    event_log_id bigint,
    entity_type string,
    entity_id string,
    event_name string,
    event_ts timestamp,
    actor string,
    payload string,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/event_log/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- SUP-005 Scenario
CREATE TABLE IF NOT EXISTS saessak_global.scenario (
    scenario_id string,
    scenario_name string,
    scenario_type string,
    affected_hubs string,
    start_offset_days int,
    duration_days int,
    parameters string,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/scenario/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- SUP-006 Simulation_Run
CREATE TABLE IF NOT EXISTS saessak_global.simulation_run (
    simulation_run_id string,
    scenario_id string,
    random_seed bigint,
    sim_start_date date,
    sim_end_date date,
    generator_version string,
    calibration_set string,
    created_ts timestamp,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/simulation_run/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- SUP-007 Party_Tree
CREATE TABLE IF NOT EXISTS saessak_global.party_tree (
    ancestor_key bigint,
    descendant_key bigint,
    same_company boolean,
    country_code string,
    source_account_id string,
    replicated_at timestamp
)
PARTITIONED BY (country_code)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/party_tree/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');
