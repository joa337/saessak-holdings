"""Which model serves which prediction type (DIM-502) and decision type (DIM-504).

Every predicted quantity is the target_field_id that DIM-502 names; nothing is
defined here that the field dictionary does not already define.
"""
VERSION = 'v0.2'

# prediction type -> model, source fact, target column, row grain, kind
PREDICTIONS = {
    'YIELD':       dict(model='MDL-YIELD', fact='FACT-009', target='net_weight_kg', grain='LOT, at the end of the dark stage', kind='lot', unit='kg per crate'),
    'QUALITY':     dict(model='MDL-QUAL', fact='FACT-008', target='grade_key', grain='LOT, at the end of the dark stage', kind='lot', unit='probability of a grade below A'),
    'GROWTH':      dict(model='MDL-GROWTH', fact='FACT-003', target='canopy_height_mm', grain='LOT, 3 days before harvest', kind='lot', unit='mm'),
    'CONTAM':      dict(model='MDL-CONTAM', fact='FACT-027', target='exceeds_limit', grain='hygiene zone, next 7 days', kind='zone', unit='risk index: latest reading as a share of the action limit (a probability once a model is released)'),
    'DEMAND':      dict(model='MDL-DEMAND', fact='FACT-016', target='actual_demand_qty', grain='market, product, day', kind='series', unit='kg'),
    'POS_DEMAND':  dict(model='MDL-POS', fact='FACT-033', target='items_sold', grain='store, menu item, day', kind='series', unit='items'),
    'INGR_USE':    dict(model='MDL-INGR', fact='FACT-030', target='issued_qty', grain='store room, material, day', kind='series', unit='kg'),
    'EGG_LAY':     dict(model='MDL-EGG', fact='FACT-035', target='eggs_collected', grain='flock, day', kind='series', unit='eggs'),
    'FERT_OUT':    dict(model='MDL-FERT', fact='FACT-038', target='output_kg', grain='hub, day', kind='series', unit='kg'),
    'LC_WORKLOAD': dict(model='MDL-LCWAVE', fact='FACT-040', target='order_lines', grain='delivery wave, day', kind='series', unit='order lines'),
    'ON_TIME':     dict(model='MDL-ROUTE', fact='FACT-040', target='on_time_pct', grain='delivery wave, day', kind='series', unit='%'),
}

HORIZONS = {
    'DEMAND': [1, 2, 3, 4, 5, 6, 7, 10, 14, 22, 32, 62],   # cycles of 9, 21, 31 and 61 days, sown tomorrow; 1-7 cover every weekday
    'POS_DEMAND': [1, 2], 'INGR_USE': [1, 2, 3, 5, 7], 'EGG_LAY': [1, 7], 'FERT_OUT': [1, 7, 14],
    'LC_WORKLOAD': [1], 'ON_TIME': [1],
}

# decision type -> planner model. Existing DIM-501 names are kept; two planners had no model yet.
DECISIONS = {
    'ALLOC': 'MDL-ALLOC', 'TRANSFER': 'MDL-TRANSFER', 'SHIP': 'MDL-ROUTE', 'ROUTE': 'MDL-ROUTE',
    'KITCH_PLAN': 'MDL-POS', 'STORE_REPL': 'MDL-POS', 'PO_REORDER': 'MDL-INGR', 'LC_WAVE': 'MDL-LCWAVE',
    'LC_AMR_TASK': 'MDL-LCWAVE', 'ENV': 'MDL-ENV', 'AMR_INPUT': 'MDL-AMR', 'FLOCK_RANGE': 'MDL-EGG', 'FERT_BATCH': 'MDL-FERT',
}
NAMES = {
    'MDL-YIELD': 'LOT yield predictor', 'MDL-QUAL': 'Quality grade classifier', 'MDL-GROWTH': 'Growth curve model',
    'MDL-CONTAM': 'Zone contamination risk model', 'MDL-DEMAND': 'Demand forecaster', 'MDL-POS': 'Store menu demand forecaster',
    'MDL-INGR': 'Ingredient use forecaster', 'MDL-EGG': 'Laying rate model', 'MDL-FERT': 'Fertilizer output model',
    'MDL-LCWAVE': 'Wave workload and pick planner', 'MDL-ROUTE': 'Delivery route planner', 'MDL-ALLOC': 'Production allocation optimizer',
    'MDL-TRANSFER': 'Inter-hub transfer planner', 'MDL-ENV': 'Environment setpoint adviser', 'MDL-AMR': 'Floor-5 dispatch planner',
}
OPT_TARGET = {'ALLOC': 'LOSTSALES', 'TRANSFER': 'LOSTSALES', 'SHIP': 'LOSTSALES', 'STORE_REPL': 'LOSTSALES', 'ENV': 'QUALITY',
              'AMR_INPUT': 'OUTPUT', 'FLOCK_RANGE': 'OUTPUT', 'FERT_BATCH': 'OUTPUT'}      # all others: COST
