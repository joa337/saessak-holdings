-- Saessak Holdings (UK) global layer: group reference data, standards sent down to countries,
-- and cross-country views used for group decisions.
-- Target: Amazon Athena engine v3, Apache Iceberg tables, in the global data account (UK, eu-west-2).
-- Country replicas (010_global_lake_tables.sql) are read-only copies; the tables below are owned and
-- written by the holding company only.

-- 1. Countries and their platform accounts -----------------------------------------------------
CREATE TABLE IF NOT EXISTS saessak_global.dim_country (
    country_code        string,      -- ISO 3166-1 alpha-3, e.g. KOR
    country_name        string,
    operating_entity    string,      -- e.g. Saessak Holdings Korea
    aws_account_id      string,      -- country production account
    aws_region          string,      -- e.g. ap-northeast-2
    local_currency      string,      -- ISO 4217, e.g. KRW
    platform_status     string,      -- PLANNED, BUILDING, LIVE
    licence_id          string,      -- intercompany data licence in force
    live_from           date
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/reference/dim_country/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- 2. Global variety catalogue: one group code per variety, mapped to each country's local variety ID
CREATE TABLE IF NOT EXISTS saessak_global.dim_global_variety (
    global_variety_code string,      -- e.g. GV-MG-RAD-001
    crop_group          string,      -- Microgreens, Small Salad, Leafy Greens, Large Crop
    harvest_configuration int,       -- 8, 3, 2 or 1 tiers per harvest
    standard_name       string,
    status              string,      -- TRIAL, APPROVED, WITHDRAWN
    approved_by         string,
    approved_on         date
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/reference/dim_global_variety/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

CREATE TABLE IF NOT EXISTS saessak_global.map_country_variety (
    country_code        string,
    variety_id          string,      -- local DIM-007 variety_id, e.g. VAR-001
    global_variety_code string,
    valid_from          date,
    valid_to            date
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/reference/map_country_variety/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- 3. Daily FX rates to USD (group reporting currency) -------------------------------------------
CREATE TABLE IF NOT EXISTS saessak_global.fx_rate_daily (
    rate_date           date,
    currency_code       string,
    usd_per_unit        decimal(18,10),
    source              string
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/reference/fx_rate_daily/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- 4. Standards and guidelines sent down to countries -------------------------------------------
CREATE TABLE IF NOT EXISTS saessak_global.price_guideline (
    guideline_id        string,
    country_code        string,
    global_variety_code string,
    sales_channel_code  string,      -- matches DIM-406
    floor_price_usd_per_kg   decimal(12,4),
    target_price_usd_per_kg  decimal(12,4),
    transfer_price_usd_per_kg decimal(12,4), -- production corporation -> sales business (FACT-020)
    valid_from          date,
    valid_to            date,
    approved_by         string
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/standards/price_guideline/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

CREATE TABLE IF NOT EXISTS saessak_global.recipe_release (
    release_id          string,
    global_variety_code string,
    recipe_version      string,      -- becomes DIM-102 recipe version in each country
    setpoints           string,      -- JSON: stage -> temperature, humidity, CO2, PPFD, irrigation
    target_countries    string,      -- comma list, or ALL
    released_on         date,
    approved_by         string
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/standards/recipe_release/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

CREATE TABLE IF NOT EXISTS saessak_global.decision_register (
    decision_id         string,
    decision_ts         timestamp,
    decision_type       string,      -- PRICE, VARIETY, RECIPE, CAPACITY, NEW_HUB, NEW_COUNTRY
    country_code        string,
    summary             string,
    evidence_query      string,      -- saved query or dashboard used for the decision
    decided_by          string,
    status              string       -- PROPOSED, APPROVED, SENT, APPLIED
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/standards/decision_register/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- 5. Data licence register (evidence of the intercompany data licence) --------------------------
CREATE TABLE IF NOT EXISTS saessak_global.data_licence_register (
    licence_id          string,
    licensor            string,      -- Saessak Holdings Ltd (UK)
    licensee            string,      -- country operating entity
    country_code        string,
    signed_on           date,
    effective_from      date,
    term_end            date,
    document_s3_uri     string
)
LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/reference/data_licence_register/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

-- 6. Cross-country views ------------------------------------------------------------------------
-- Supply price by variety, channel and month in every country, in USD.
CREATE OR REPLACE VIEW saessak_global.v_supply_price_by_variety AS
SELECT s.country_code,
       gv.global_variety_code,
       gv.standard_name,
       sc.sales_channel_code,
       s.date_key / 100                         AS year_month,
       sum(s.sales_amount_usd)                  AS sales_usd,
       sum(s.quantity * p.net_weight_kg)        AS sales_kg,
       sum(s.sales_amount_usd) / nullif(sum(s.quantity * p.net_weight_kg), 0) AS avg_price_usd_per_kg
FROM saessak_global.fact_sales s
JOIN saessak_global.dim_product p
  ON p.product_key = s.product_key AND p.country_code = s.country_code
JOIN saessak_global.dim_variety v
  ON v.variety_key = p.variety_key AND v.country_code = s.country_code
JOIN saessak_global.map_country_variety m
  ON m.country_code = s.country_code AND m.variety_id = v.variety_id
JOIN saessak_global.dim_global_variety gv
  ON gv.global_variety_code = m.global_variety_code
JOIN saessak_global.dim_sales_channel sc
  ON sc.sales_channel_key = s.sales_channel_key AND sc.country_code = s.country_code
WHERE s.data_class = 'REAL'
GROUP BY 1, 2, 3, 4, 5;

-- Output and yield per hub per month, every country.
CREATE OR REPLACE VIEW saessak_global.v_hub_output_monthly AS
SELECT h.country_code,
       l.hub_id,
       h.date_key / 100                 AS year_month,
       sum(h.net_weight_kg)             AS net_weight_kg,
       sum(h.crates_harvested)          AS crates,
       sum(h.net_weight_kg) / nullif(sum(h.crates_harvested), 0) AS kg_per_crate
FROM saessak_global.fact_harvest h
JOIN saessak_global.dim_location l
  ON l.location_key = h.location_key AND l.country_code = h.country_code
WHERE h.data_class = 'REAL'
GROUP BY 1, 2, 3;
