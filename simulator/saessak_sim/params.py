"""Simulation parameters.

Every number here is listed in the Parameters sheet of
Saessak_Synthetic_Generation_Rules_20261220.xlsx. Values marked PLACEHOLDER have
no project basis yet and must be replaced with pilot measurements.
"""

# ---- project values ----
FX_KRW_PER_USD = 1350            # P-25 project SS unit cost analysis
SS_CASH_COST_USD_PER_CRATE = 4.35  # P-24 project SS unit cost analysis

# ---- yield (P-05, P-06, P-07) ----
BASE_YIELD_KG_PER_CRATE = {        # MICRO from project (1.3 kg, to verify in pilot)
    'MICRO': 1.3, 'SMALL_SALAD': 0.6, 'LEAFY': 0.8, 'LARGE': 1.0}   # others PLACEHOLDER
YIELD_CV_PER_CRATE = 0.08          # PLACEHOLDER
GERMINATION_REF_PCT = 93.5         # mean of tested range, used to scale yield

# ---- seed lots (P-08) ----
SEED_TESTED_GERM_RANGE = (90.0, 97.0)   # PLACEHOLDER
GERM_LOSS_PER_DEGC_DARK = 2.0           # P-09 PLACEHOLDER, %-points per degC mean deviation

# ---- environment response (P-10, P-11, P-12, P-14) ----
YIELD_LOSS_PER_DEGC = 0.015        # P-10 PLACEHOLDER, per degC mean deviation from optimum in light stages
PPFD_YIELD_EXPONENT = 0.2          # P-11 PLACEHOLDER (about 2% per 10% light), capped
PPFD_RATIO_CAP = 1.25
SENSOR_NOISE = {'TEMP': 0.2, 'RH': 2.0, 'CO2': 50.0, 'PPFD': 5.0}   # P-12 PLACEHOLDER
DAILY_DEV_SD = {'TEMP': 0.3, 'RH': 3.0, 'CO2': 40.0, 'PPFD': 0.02}  # day-to-day control variation, PLACEHOLDER (PPFD as fraction)
WEATHER_COEF = 0.02                # P-14 PLACEHOLDER, indoor degC per outside degC away from 18 degC
HVAC_FAULT_TEMP_RISE = 4.0         # PLACEHOLDER degC while HVAC is down
RH_TOLERANCE = 5.0

# ---- equipment (P-15) ----
DAILY_FAILURE_PROB = 0.001         # PLACEHOLDER per shaft group HVAC and lighting
FAILURE_DAYS = (1, 3)              # PLACEHOLDER

# ---- quality (P-16, P-17) ----
BASE_DEFECT_PROB = 0.01            # PLACEHOLDER per crate
DEFECT_ODDS_PER_10H_RH = 1.5       # PLACEHOLDER
INSPECT_SAMPLE_CRATES = 10        # crates weighed per LOT inspection, PLACEHOLDER
INSPECT_SAMPLE_PLANT_UNITS = 200   # plant clusters checked for defects per LOT, PLACEHOLDER
GRADE_A_MIN_YIELD_RATIO = 0.90     # yield / base yield needed for grade A, PLACEHOLDER
GRADE_B_MIN_YIELD_RATIO = 0.80     # PLACEHOLDER
GRADE_B_DEFECT_FACTOR = 3          # grade B allows 3 x the standard's max defect rate, PLACEHOLDER
GRADE_C_MAX_DEFECT_PCT = 30.0      # above this the LOT is feed use only (grade X), PLACEHOLDER

# ---- demand (P-18 to P-21) ----
DEMAND_SHARE_OF_CAPACITY = 0.85    # P-18 rule
WEEKDAY_FACTOR = [1.15, 1.15, 1.15, 1.15, 1.15, 0.6, 0.4]   # Mon..Sun, P-19 PLACEHOLDER
DEMAND_CV = 0.15                   # P-20 PLACEHOLDER
SAFETY_STOCK_FRAC = 0.10           # P-21 PLACEHOLDER (fraction of daily demand)
SHELF_LIFE_DAYS = 7                # P-22
PRODUCTS_PER_CUSTOMER = 5          # PLACEHOLDER

# ---- money ----
INTERCOMPANY_KRW_PER_KG = {'MICRO': 7500, 'SMALL_SALAD': 10000, 'LEAFY': 8000, 'LARGE': 6500}  # MICRO project, others PLACEHOLDER
FEED_KRW_PER_KG = 300                     # P-26 PLACEHOLDER
CUSTOMER_PRICE_MARKUP = 1 / 0.85              # wholesale price; Korea buys at about 85% of wholesale (Gongju P&L 2026-11-17)
CS_CASH_COST_USD_PER_CRATE = 3.0          # PLACEHOLDER
DELIVERY_COST_USD_PER_BOX = 0.30          # PLACEHOLDER
TRANSFER_COST_USD_PER_BOX = 0.80          # PLACEHOLDER
ELEC_KWH_PER_ACTIVE_SHAFT_DAY = 6.0       # PLACEHOLDER
WATER_L_PER_CRATE = 2.0                   # PLACEHOLDER
ELEC_USD_PER_KWH = 0.10                   # PLACEHOLDER
REGIONAL_MATERIAL_KG_PER_WEEK = 500       # PLACEHOLDER

# ---- structure ----
SHAFT_GROUP_ROWS = 2
STAGES = ['SOW', 'DARK', 'GREEN', 'GROW', 'DRY']
STAGE_FLOOR = {'SOW': 5, 'DARK': 4, 'GREEN': 3, 'GROW': 2, 'DRY': 1}   # shaft design: each growth stage sits on one floor

# ---- step 6 AI (all PLACEHOLDER: tuned on synthetic data only) ----
AI_DEMAND_ALPHA = 0.15          # level smoothing
AI_DEMAND_GAMMA = 0.10          # weekday factor smoothing
AI_ERROR_BETA = 0.05            # smoothing of the forecast error variance
AI_SERVICE_Z = 1.0              # buffer = z x forecast standard deviation (about 84% one-day service level)
AI_TRAIN_WINDOW_DAYS = 120      # LOT model trains on LOTs harvested in this many past days
AI_MIN_TRAIN_LOTS = 300
AI_RIDGE_LAMBDA = 1.0
AI_RETRAIN_EVERY_DAYS = 7
AI_TRANSFER_MIN_LIFE_DAYS = 2   # boxes sent must have at least this many sellable days left on arrival

# ---- random events (switched on with --events; PLACEHOLDER probabilities per network day) ----
EV_MODULE_OUTAGE_PER_DAY = 1 / 45      # P-29 whole-module HVAC outage, 2 to 4 days
EV_DEMAND_SPIKE_PER_DAY = 1 / 20       # P-30 service area demand x 1.4 to 1.8, 2 to 5 days
EV_LOGISTICS_PER_DAY = 1 / 30          # P-31 logistics disruption at one hub, 1 to 2 days
EV_LOGISTICS_DELIVERED_SHARE = 0.5     # share of orders still delivered during a logistics disruption
EV_SEED_PROBLEM_PER_DAY = 1 / 40       # P-32 weak seed lot (65-80% germination) for one hub and variety, 7 to 14 days of sowing
AI_SURPLUS_WEIGHT = 0.5        # share of the projected surplus netted off the sowing plan (tuned on synthetic runs)

# ---- staged opening (decided 2026-12-20: Gongju 2028; Namwon, Miryang 2029; Sangju, Gyeongju, North Yeoju 2030).
#      The Gyeonggi and Gangwon hubs in 2031 are a PLACEHOLDER following the same pattern. Hubs open on 1 January.
OPENING_YEAR = {'GJ-01': 2028, 'NW-01': 2029, 'MY-01': 2029, 'SJ-01': 2030, 'GY-01': 2030, 'YJ-01': 2030,
                'PJ-01': 2031, 'HS-01': 2031, 'PC-01': 2031}
RAMP_UP = [0.50, 0.75, 0.90, 1.00]   # PLACEHOLDER: demand as a share of steady state in calendar years 1, 2, 3, 4+ after opening

# ---- floor-5 input: inter-floor lift, bundle stacking, AMR placement (FACT-023) ----
INPUT_START_HOUR = 6           # frames start going up after sowing (PLACEHOLDER)
INPUT_WINDOW_H = 8.0           # project note 2026-11-16: what is harvested must go up within 8 hours
FLIFTS_ACTIVE = 2              # project note 2026-11-16: 3 inter-floor lifts per module including one spare
FLIFT_CYCLE_SEC = 20.0         # PLACEHOLDER: seconds per frame per lift (continuous, one frame at a time)
AMR_FLEET = 5                  # project note 2026-11-06: 5 AMRs place rows 1-5 (6-10, ...) of one column together
AMR_CYCLE_MIN = 8.0            # PLACEHOLDER: travel, placement and return per group


# ---- seed, substrate and hygiene (FACT-024 to FACT-028; all PLACEHOLDER unless noted) ----
SEED_LOT_RATE_BIAS_SD = 0.03        # lot-to-lot difference of the true seed use per crate against standard
SEED_TSW_LOT_SD = 0.05              # lot thousand-seed weight against variety standard
SEED_RECEIPT_DAYS = 30              # a seed lot is received for about one month of sowing
SEED_PACK_KG = 1.0
SUBSTRATE_RECEIPT_DAYS = 30
SUBSTRATE_PACK_L = 1000.0
STOCK_COUNT_ERROR = 0.002           # stock count error as a share of the stock
SEED_APC_LOG_MEAN = 3.5             # aerobic count on seed before treatment, log CFU/g
SEED_DIRTY_LOT_P = 0.03             # share of seed lots with a high load
SEED_DIRTY_EXTRA_LOG = 1.5
LOG_REDUCTION = {'SD-CAOCL': 2.5, 'SD-CAOCL-SK': 2.5, 'SD-HOTW': 1.5, 'SD-H2O2': 2.0, 'SD-NONE': 0.0,
                 'SB-STEAM': 3.0, 'SB-NONE': 0.0, 'PP-FLUSH': 1.5, 'SF-DAILY': 2.0}
LOW_DOSE_P = 0.01                   # treatment below 85% of the standard dose -> RETREAT
PRODUCT_APC_BASE = 5.0              # log CFU/g on harvested product
ACTION_LIMIT = {'APC': 7.0, 'YM': 5.0, 'ECOLI': 2.0, 'SPORE': 500.0, 'GNAT': 20.0, 'PEST': 10.0}
PATHOGEN_P = 0.0005                 # detection probability per product sample (x5 for a high-load seed lot)
BIOFILM_LOG_PER_DAY = 0.15          # pipe and nozzle load growth between flushes
WATER_FCL_MG_L = 0.5                # residual chlorine target after chlorination
INCIDENT_P_PER_FACILITY_DAY = 1 / 120   # a contamination incident starts in a growing zone
INCIDENT_DAYS = (7, 14)
INCIDENT_SPREAD_DAYS = 3            # the next floor down is affected after this many days (crates descend)
SPORE_BASE_CFU_M3 = 150.0
GNAT_BASE_PER_TRAP = 3.0
HYGIENE_STEP_P = 0.995              # hand wash and gowning done at a clean-zone door
CRATE_SPARE_SHARE = 0.05            # spare crates and frames beyond those in the shafts
