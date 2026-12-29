"""Safety gate: every decision passes here before it is written.

These are the safety_boundary texts of DIM-504 as code. The gate can only stop a decision;
it has no way to widen a limit. It does not replace the interlocks, overload protection,
collision protection and emergency stop, which stay in the PLCs (programmable logic
controllers) and act without the AI. Nothing in this package sends a command to a machine.
"""


def check(code, p, ctx):
    """p = decision payload, ctx = limits read from the dimensions. Returns '' when allowed, else the reason."""
    if code == 'ALLOC':
        if p['crates'] > p['capacity_crates'] + 1e-6:
            return 'above the module capacity of DIM-116'
        if p['crates'] % p['crates_per_harvest_unit']:
            return 'not a whole number of harvest units (DIM-116)'
    elif code == 'ENV':
        if not p['lower_limit'] <= p['setpoint'] <= p['upper_limit']:
            return 'setpoint outside the DIM-202 limits'
    elif code == 'TRANSFER':
        if frozenset((p['from'], p['to'])) not in ctx['complement_pairs']:
            return 'not a complement pair of DIM-605'
        if p['boxes'] > p['surplus_boxes']:
            return 'more than the sending hub has spare'
    elif code == 'SHIP':
        if any(l['boxes'] * l['kg_per_box'] > l['available_kg'] + 1e-6 for l in p['lines']):
            return 'more than the available stock'
    elif code in ('ROUTE', 'LC_WAVE'):
        if p['segregation_group'] not in ('FRESH', 'BREAD') or p['vehicle_use'].upper() != p['segregation_group']:
            return 'fresh and bread must never share a wave or vehicle'
    elif code == 'LC_AMR_TASK':
        if p['segregation_group'] != 'FRESH':
            return 'AMR work only in the fresh zone'
    elif code == 'AMR_INPUT':
        if p['hours'] > 24:
            return 'not placed before the next descent (24 h)'
    elif code == 'PO_REORDER':
        if p['supplier_key'] not in ctx['approved_suppliers']:
            return 'supplier is not approved (DIM-012)'
    elif code == 'STORE_REPL':
        if any(l['cover_days'] > l['shelf_life_days'] for l in p['lines']):
            return 'more than can be used within the shelf life'
    elif code == 'KITCH_PLAN':
        if p['bom_id'] not in ctx['boms']:
            return 'no approved recipe (DIM-411)'
    elif code == 'FLOCK_RANGE':
        if ctx['housed'] and p['range'] != 'HOUSED':
            return 'avian influenza special period: birds stay housed'
    elif code == 'FERT_BATCH':
        if not p['hold_until_quality_pass']:
            return 'batch must be held until the quality result is PASS'
    else:
        return 'unknown decision type'
    return ''
