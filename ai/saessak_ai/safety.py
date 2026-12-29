"""Safety gate: every decision passes here before it is written.

These are the safety_boundary texts of DIM-504 as code. The gate can only stop a decision;
it has no way to widen a limit. Limits, capacity and stock always come from the database
(ctx, see Planner.ctx), never from the proposal: a proposal that states a wider limit changes
nothing. Amounts that share one limit are added up, so a plan changed by a person is held to
the total as well.

The gate does not replace the interlocks, overload protection, collision protection and
emergency stop, which stay in the PLCs (programmable logic controllers) and act without the
AI. A limit that is missing stops the proposal. Nothing in this package sends a command to a machine.
"""
import math
from collections import defaultdict

EPS = 1e-6
UNKNOWN = 'not found in the master data'


def _amounts(code, p):
    """The quantities a proposal asks for."""
    if code in ('SHIP', 'STORE_REPL'):
        return [x.get('boxes', x.get('qty')) for x in p['lines']]
    return [p[k] for k in {'ALLOC': ('crates',), 'TRANSFER': ('boxes',), 'PO_REORDER': ('qty',), 'KITCH_PLAN': ('qty',), 'LC_WAVE': ('lines',), 'ROUTE': ('kg',), 'FERT_BATCH': ('output_kg',), 'ENV': ('setpoint',)}.get(code, ())] \
        + ([x['shafts'] for x in p['order']] if code == 'AMR_INPUT' else [])


def _bad(x):
    return not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0


def check(code, p, ctx, hub):
    """One proposal on its own. p = decision payload, ctx = limits read from the database, hub = location key. Returns '' when allowed, else the reason."""
    if any(_bad(x) for x in _amounts(code, p)):
        return 'an amount is negative or not a number'
    if code == 'ALLOC':
        unit = ctx['unit'].get(p['module_class']); cap = ctx['capacity'].get((hub, p['module_class']))
        if unit is None or cap is None or ctx['variety_class'].get(p['variety_key']) != p['module_class']:
            return f'module or variety {UNKNOWN}'
        if not p['crates'] <= cap + EPS:
            return 'above the module capacity of DIM-116'
        if p['crates'] % unit:
            return 'not a whole number of harvest units (DIM-116)'
    elif code == 'ENV':
        lim = ctx['setpoint_limits'].get((ctx['module_recipe'].get(p['module']), p['stage_key'], p['parameter']))
        if lim is None:
            return f'recipe limits {UNKNOWN}'
        if not lim[0] <= p['setpoint'] <= lim[1]:
            return 'setpoint outside the DIM-202 limits'
    elif code == 'TRANSFER':
        if frozenset((p['from'], p['to'])) not in ctx['complement_pairs']:
            return 'not a complement pair of DIM-605'
        if not p['boxes'] * ctx['box_kg'].get(p['product'], math.inf) <= ctx['spare_kg'].get((p['from'], p['product']), 0.0) + EPS:
            return 'more than the sending hub has spare'
    elif code == 'SHIP':
        need = defaultdict(float)
        for x in p['lines']:
            need[x['product']] += x['boxes'] * ctx['box_kg'].get(x['product'], math.inf)
        if any(not v <= ctx['available_kg'].get((hub, k), 0.0) + EPS for k, v in need.items()):
            return 'more than the available stock'
    elif code in ('ROUTE', 'LC_WAVE', 'LC_AMR_TASK'):
        w = ctx['waves'].get(p['wave'])
        if w is None:
            return f'wave {UNKNOWN}'
        if (p['segregation_group'], p['vehicle_use']) != w or w[0] not in ('FRESH', 'BREAD') or w[1].upper() != w[0]:
            return 'fresh and bread must never share a wave or vehicle'
        if code == 'LC_AMR_TASK' and w[0] != 'FRESH':
            return 'AMR work only in the fresh zone'
    elif code == 'AMR_INPUT':
        if sum(math.ceil(x['shafts'] / ctx['amr_rows']) for x in p['order']) * ctx['amr_cycle_min'] > 24 * 60:
            return 'not placed before the next descent (24 h)'
    elif code == 'PO_REORDER':
        if p['supplier_key'] not in ctx['approved_suppliers']:
            return 'supplier is not approved (DIM-012)'
    elif code == 'STORE_REPL':
        for x in p['lines']:
            use, have = ctx['store_use'].get((p['store_key'], x['item']), (0.0, 0.0))
            if not x['qty'] + have <= use * ctx['shelf_life'].get(x['item'], 0.0) + 0.01:        # quantities are written with 2 decimals
                return 'more than can be used within the shelf life'
    elif code == 'KITCH_PLAN':
        if p['bom_id'] not in ctx['boms']:
            return 'no approved recipe (DIM-411)'
    elif code == 'FLOCK_RANGE':
        if ctx['housed'] and p['range'] != 'HOUSED':
            return 'avian influenza special period: birds stay housed'
    elif code == 'FERT_BATCH':
        if p['hold_until_quality_pass'] is not True:
            return 'batch must be held until the quality result is PASS'
    else:
        return 'unknown decision type'
    return ''


def _shared(code, p, ctx, hub):
    """(what is shared, amount used, amount there is, reason) for proposals that draw on one limit together."""
    if code == 'ALLOC':
        return ('module', hub, p['module_class']), p['crates'], ctx['capacity'][(hub, p['module_class'])], 'all crops together are above the module capacity of DIM-116'
    if code == 'TRANSFER':
        return ('spare', p['from'], p['product']), p['boxes'] * ctx['box_kg'][p['product']], ctx['spare_kg'][(p['from'], p['product'])], 'all transfers together are more than the sending hub has spare'


def check_plan(D, ctx):
    """A whole day, {type: [(hub, value, payload, ...), ...]}. Returns the reasons in the same order; over a shared limit every proposal in that group is stopped."""
    why = {c: [check(c, r[2], ctx, r[0]) for r in rows] for c, rows in D.items()}
    for c in ('ALLOC', 'TRANSFER'):
        used, groups = defaultdict(float), defaultdict(list)
        for i, r in enumerate(D.get(c, ())):
            if not why[c][i]:
                g, n, cap, text = _shared(c, r[2], ctx, r[0]); used[g] += n; groups[g].append((i, cap, text))
        for g, rows in groups.items():
            for i, cap, text in rows:
                if used[g] > cap + EPS:
                    why[c][i] = text
    return why
