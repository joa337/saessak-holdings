"""Full profit by legal entity, annualised from a simulation run.

Entities
  Agricultural production company per hub (APC; Saessak Holdings Korea 90%, farmer 10%)
  Saessak Holdings Korea, sales division (no separate sales company; it buys all output and sells it)
  Consolidated (intercompany sales and purchases eliminated; farmer 10% shown as minority share)

Base values come from the project files (see SOURCES). Values marked PLACEHOLDER have no project basis.
"""
import sqlite3

import pandas as pd

from . import params as P

FX = P.FX_KRW_PER_USD
EOK = 1e8 / FX           # 1 eok KRW (100 million) in USD

SOURCES = {
    'GJ-PNL': 'Gongju Production Company estimated P&L (2026-11-17)',
    'KR-PNL': 'Saessak Holdings Korea sales P&L, Gongju area (2026-11-17)',
    'GJ-CAPEX': 'Gongju hub construction cost Rev0 (2026-11-10)',
    'SS-UC': 'SS unit cost analysis (2026-12-17): SS-only hub about 51.0 billion KRW, 20-year depreciation',
}

# ---- production company, per SS module set (GJ-PNL section 2, 400 shafts, 1,460 t/yr) ----
SS_FIXED_USD = {            # per SS module set per year
    'Labor (42 staff)': 1_692_176, 'Electricity': 740_741, 'Forklift': 37_037, 'Insurance, telecom, admin': 111_111,
    'Consumables and repairs': 92_593, 'Water and sewage': 46_296, 'Sanitation and test consumables': 46_296}
SS_SEED_USD_PER_KG = 1_544_973 / 1_460_000          # seed, per kg harvested (GJ-PNL)
SS_MEDIUM_USD_PER_CRATE = 487_964 / 1_168_000       # coco peat, per crate (GJ-PNL)
PACKAGING_USD_PER_BOX = 0.74                         # 5 kg carton (GJ-PNL)
# ---- CS module (GJ-PNL section 4) ----
CS_FIXED_USD = {'Labor (10 staff)': 372_219, 'Electricity': (370_370 + 555_556) / 2}   # electricity: midpoint of the file's range
CS_MATERIALS_USD_PER_CRATE = 1.00                    # PLACEHOLDER: seed, medium, packaging "not yet estimated" in GJ-PNL
# ---- capex (GJ-CAPEX, SS-UC) ----
CAPEX_FIRST_SS_SET = 510 * EOK                       # SS-only hub incl. shared facilities, office, site, design, contingency (SS-UC)
CAPEX_EXTRA_SS_SET = 239.6 * 20 / 16 * 1.09 * EOK    # SS module 16 cols 239.6 eok scaled to 20 cols, + design 4% + contingency 5% (derived)
CAPEX_CS_MODULE = 267.5 * 10 / 20 * 1.09 * EOK       # CS module 16x20 267.5 eok scaled to 16x10, + 9% (derived, PLACEHOLDER)
DEPRECIATION_YEARS = 20                              # SS-UC
# learning curve (PLACEHOLDER, adjustable): later standardised hubs cost less on design, process equipment and steel structure only
LEARNING_RATE_PER_DOUBLING = 0.075                   # 5-10% lower per doubling of hubs built
LEARNABLE_SHARE = 0.55                               # share of hub capex that is design, process equipment and steel (GJ-CAPEX: about 59% of the SS module)
LEARNING_FLOOR = 0.80                                # learnable part never falls below 80% of the first hub
INTEREST_RATE = 0.0                                  # PLACEHOLDER: no debt assumed (equity funded)
APC_FARMER_SHARE = 0.10
# ---- Korea sales division (KR-PNL) ----
KR_HQ_USD = 91_337 + 184_427                         # Head of Sales + office 4
KR_LOGISTICS_PER_AREA_USD = 372_219 + 148_148        # logistics and delivery team 10 + delivery vehicles
KR_MARKETING_SHARE = 0.01                            # 1% of revenue
# Stores, central kitchen, bakery: the KR-PNL store model is for bibimbap stores; the network's buffet and bread
# store formats have no P&L yet, so store operations are left out here.

# ---- staged opening (PLACEHOLDER schedule: year a hub starts operating) ----
OPENING_YEAR = {'GJ-01': 1, 'SJ-01': 2, 'GY-01': 2, 'NW-01': 2, 'MY-01': 3, 'PJ-01': 3, 'HS-01': 3, 'PC-01': 4, 'YJ-01': 4}


def learning_factor(n):
    """Capex multiplier for the n-th hub built (n = 1 is Gongju)."""
    import math
    f = max(LEARNING_FLOOR, n ** math.log2(1 - LEARNING_RATE_PER_DOUBLING))
    return 1 - LEARNABLE_SHARE + LEARNABLE_SHARE * f


def build_order():
    return sorted(OPENING_YEAR, key=lambda h: (OPENING_YEAR[h], h != 'GJ-01', h))


def _q(con, sql):
    return pd.read_sql_query(sql, con)


def entity_pnl(db_path, days):
    con = sqlite3.connect(db_path)
    ann = 365.0 / days
    hubs = _q(con, 'SELECT location_key, hub_id, hub_name FROM Dim_Location')
    mods = _q(con, """SELECT l.hub_id, m.module_type, COUNT(*) n FROM Dim_Module m JOIN Dim_Facility f ON f.facility_key = m.facility_key
                     JOIN Dim_Location l ON l.location_key = f.location_key GROUP BY 1, 2""").pivot(index='hub_id', columns='module_type', values='n').fillna(0)
    harv = _q(con, """SELECT l.hub_id, m.module_type, SUM(h.net_weight_kg) kg, SUM(h.crates_harvested) crates FROM Fact_Harvest h
                     JOIN Dim_Module m ON m.module_key = h.module_key JOIN Dim_Location l ON l.location_key = h.location_key GROUP BY 1, 2""")
    boxes = _q(con, 'SELECT l.hub_id, SUM(p.boxes_packed) boxes FROM Fact_Processing p JOIN Dim_Location l ON l.location_key = p.location_key GROUP BY 1')
    ic = _q(con, """SELECT substr(s.site_id, 6, 2) || '-01' hub_id, y.transaction_type_code typ, SUM(t.amount_usd) usd, SUM(t.quantity_kg) kg
                   FROM Fact_Intercompany_Transaction t JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key
                   JOIN Dim_Site s ON s.site_key = CASE WHEN y.transaction_type_code = 'PROD' THEN t.from_site_key ELSE t.to_site_key END GROUP BY 1, 2""")
    sales = _q(con, 'SELECT l.hub_id, SUM(s.sales_amount_usd) usd, SUM(s.quantity) * 5.0 kg FROM Fact_Sales s JOIN Dim_Location l ON l.location_key = s.location_key GROUP BY 1')
    trf = _q(con, 'SELECT l.hub_id, SUM(t.transfer_cost_usd) usd FROM Fact_Inter_Hub_Transfer t JOIN Dim_Location l ON l.location_key = t.from_location_key GROUP BY 1')
    con.close()

    rows = []
    for h in hubs.hub_id:
        ss = int(mods.loc[h].get('SS', 0)); cs = int(mods.loc[h].get('CS', 0))
        hv = harv[harv.hub_id == h]
        ss_kg = hv[hv.module_type == 'SS'].kg.sum() * ann; ss_cr = hv[hv.module_type == 'SS'].crates.sum() * ann
        cs_cr = hv[hv.module_type == 'CS'].crates.sum() * ann
        bx = boxes[boxes.hub_id == h].boxes.sum() * ann
        rev = ic[(ic.hub_id == h) & (ic.typ == 'PROD')].usd.sum() * ann
        feed_buy = ic[(ic.hub_id == h) & (ic.typ == 'FEED')].usd.sum() * ann
        order = build_order()
        lf = learning_factor(order.index(h) + 1 if h in order else 1)
        capex = ((CAPEX_FIRST_SS_SET + (ss - 1) * CAPEX_EXTRA_SS_SET if ss else 0) + cs * CAPEX_CS_MODULE) * lf
        lines = {
            'Revenue: sales to Saessak Holdings Korea': rev,
            'Seed (SS)': -SS_SEED_USD_PER_KG * ss_kg,
            'Growing medium (SS)': -SS_MEDIUM_USD_PER_CRATE * ss_cr,
            'Packaging': -PACKAGING_USD_PER_BOX * bx,
            'CS materials (PLACEHOLDER)': -CS_MATERIALS_USD_PER_CRATE * cs_cr,
            'Feed buy-back of expired product': -feed_buy,
        }
        for k, v in SS_FIXED_USD.items():
            lines[f'{k} (SS)'] = -v * ss
        for k, v in CS_FIXED_USD.items():
            lines[f'{k} (CS)'] = -v * cs
        ebitda = sum(lines.values())
        dep = capex / DEPRECIATION_YEARS
        interest = capex * INTEREST_RATE
        pbt = ebitda - dep - interest
        rows.append(dict(entity=f'APC {h}', hub_id=h, ss_sets=ss, cs_modules=cs, build_order=(order.index(h) + 1 if h in order else None),
                         capex_factor=lf, capex_usd=capex, revenue_usd=rev,
                         cash_cost_usd=rev - ebitda, ebitda_usd=ebitda, depreciation_usd=dep, interest_usd=interest,
                         profit_before_tax_usd=pbt, farmer_share_usd=pbt * APC_FARMER_SHARE, lines=lines,
                         sales_ext_usd=sales[sales.hub_id == h].usd.sum() * ann, transfer_cost_usd=trf[trf.hub_id == h].usd.sum() * ann,
                         feed_rev_usd=feed_buy))
    apc = pd.DataFrame(rows)

    # Korea sales division
    k_rev = apc.sales_ext_usd.sum() + apc.feed_rev_usd.sum()
    k_lines = {
        'Revenue: sprout and leafy-green sales (wholesale price)': apc.sales_ext_usd.sum(),
        'Revenue: expired product sold back as feed': apc.feed_rev_usd.sum(),
        'Purchases from production companies': -apc.revenue_usd.sum(),
        'Logistics and delivery teams and vehicles (9 service areas)': -KR_LOGISTICS_PER_AREA_USD * len(apc),
        'Head office (Head of Sales, office staff)': -KR_HQ_USD,
        'Marketing (1% of revenue)': -KR_MARKETING_SHARE * k_rev,
        'Inter-hub transfer freight': -apc.transfer_cost_usd.sum(),
    }
    k_ebitda = sum(k_lines.values())
    korea = dict(entity='Saessak Holdings Korea (sales)', revenue_usd=k_rev, ebitda_usd=k_ebitda, depreciation_usd=0.0,
                 interest_usd=0.0, profit_before_tax_usd=k_ebitda, capex_usd=0.0, lines=k_lines)

    cons_rev = k_rev
    cons_ebitda = apc.ebitda_usd.sum() + k_ebitda
    cons_dep = apc.depreciation_usd.sum()
    cons_pbt = cons_ebitda - cons_dep - apc.interest_usd.sum()
    minority = apc.farmer_share_usd.sum()
    cons = dict(entity='Consolidated (Saessak Holdings)', revenue_usd=cons_rev, ebitda_usd=cons_ebitda, depreciation_usd=cons_dep,
                interest_usd=apc.interest_usd.sum(), profit_before_tax_usd=cons_pbt, capex_usd=apc.capex_usd.sum(),
                minority_share_usd=minority, group_share_usd=cons_pbt - minority)

    # staged opening: steady-state hub results placed on the PLACEHOLDER opening schedule (10 years)
    stage = []
    cum = 0.0
    for y in range(1, 11):
        op = apc[[OPENING_YEAR.get(h, 1) <= y for h in apc.hub_id]]
        new = apc[[OPENING_YEAR.get(h, 1) == y for h in apc.hub_id]]
        share = len(op) / len(apc) if len(apc) else 0
        e = op.ebitda_usd.sum() + share * (k_ebitda + KR_HQ_USD) - (KR_HQ_USD if len(op) else 0)
        capex_y = new.capex_usd.sum()
        dep = op.depreciation_usd.sum()
        cum += e - capex_y
        stage.append(dict(year=y, hubs_operating=', '.join(op.hub_id), new_capex_usd=capex_y, ebitda_usd=e, depreciation_usd=dep,
                          profit_before_tax_usd=e - dep, cumulative_cash_usd=cum))
    return apc, korea, cons, pd.DataFrame(stage)


def pnl_tables(db_path, days):
    apc, korea, cons, stage = entity_pnl(db_path, days)
    summary = pd.DataFrame([
        dict(entity=r.entity, build_order=r.build_order, capex_factor_pct=round(100 * r.capex_factor, 1), capex_usd=r.capex_usd, revenue_usd=r.revenue_usd, ebitda_usd=r.ebitda_usd, depreciation_usd=r.depreciation_usd,
             interest_usd=r.interest_usd, profit_before_tax_usd=r.profit_before_tax_usd, margin_pct=100 * r.profit_before_tax_usd / r.revenue_usd if r.revenue_usd else None)
        for r in apc.itertuples()] + [
        dict(entity=korea['entity'], capex_usd=0.0, revenue_usd=korea['revenue_usd'], ebitda_usd=korea['ebitda_usd'], depreciation_usd=0.0, interest_usd=0.0,
             profit_before_tax_usd=korea['profit_before_tax_usd'], margin_pct=100 * korea['profit_before_tax_usd'] / korea['revenue_usd']),
        dict(entity=cons['entity'], capex_usd=cons['capex_usd'], revenue_usd=cons['revenue_usd'], ebitda_usd=cons['ebitda_usd'],
             depreciation_usd=cons['depreciation_usd'], interest_usd=cons['interest_usd'], profit_before_tax_usd=cons['profit_before_tax_usd'],
             margin_pct=100 * cons['profit_before_tax_usd'] / cons['revenue_usd'])])
    lines = []
    tot = {}
    for r in apc.itertuples():
        for k, v in r.lines.items():
            tot[k] = tot.get(k, 0) + v
    for k, v in tot.items():
        lines.append(dict(entity='All production companies', line=k, usd=v))
    lines.append(dict(entity='All production companies', line='EBITDA', usd=apc.ebitda_usd.sum()))
    lines.append(dict(entity='All production companies', line=f'Depreciation ({DEPRECIATION_YEARS} years)', usd=-apc.depreciation_usd.sum()))
    lines.append(dict(entity='All production companies', line='Profit before tax', usd=apc.profit_before_tax_usd.sum()))
    lines.append(dict(entity='All production companies', line='of which farmer 10% share', usd=apc.farmer_share_usd.sum()))
    for k, v in korea['lines'].items():
        lines.append(dict(entity=korea['entity'], line=k, usd=v))
    lines.append(dict(entity=korea['entity'], line='Profit before tax', usd=korea['profit_before_tax_usd']))
    lines += [dict(entity=cons['entity'], line='Revenue (external)', usd=cons['revenue_usd']),
              dict(entity=cons['entity'], line='EBITDA', usd=cons['ebitda_usd']),
              dict(entity=cons['entity'], line='Depreciation', usd=-cons['depreciation_usd']),
              dict(entity=cons['entity'], line='Profit before tax', usd=cons['profit_before_tax_usd']),
              dict(entity=cons['entity'], line='Minority share (farmers, 10% of production companies)', usd=-cons['minority_share_usd']),
              dict(entity=cons['entity'], line='Profit before tax attributable to the group', usd=cons['group_share_usd'])]
    basis = pd.DataFrame([(k, v) for k, v in SOURCES.items()] + [
        ('Annualised', f'Simulation totals x 365 / {days} days'),
        ('SS capex, first set at a hub', f'{CAPEX_FIRST_SS_SET:,.0f} USD (510 eok KRW, SS-UC)'),
        ('SS capex, each extra set', f'{CAPEX_EXTRA_SS_SET:,.0f} USD (derived from GJ-CAPEX)'),
        ('CS module capex', f'{CAPEX_CS_MODULE:,.0f} USD (derived from GJ-CAPEX, PLACEHOLDER)'),
        ('Depreciation', f'Straight line, {DEPRECIATION_YEARS} years, land excluded'),
        ('Learning curve (PLACEHOLDER)', f'{100 * LEARNING_RATE_PER_DOUBLING:.1f}% lower per doubling of hubs built on the {100 * LEARNABLE_SHARE:.0f}% of capex that is design, '
                                         f'process equipment and steel; floor {100 * LEARNING_FLOOR:.0f}% of the first hub; build order follows the opening schedule, Gongju first'),
        ('Interest', 'None: no debt assumed (PLACEHOLDER)'),
        ('Not included', 'Stores and central kitchen (no P&L for buffet and bread formats yet), fertilizer plant, poultry farm, '
                         'technical-support fee (eliminates on consolidation), store and logistics-center buildings, corporate tax'),
        ('Staged opening', 'Opening years are a PLACEHOLDER; each hub is placed at its steady-state result from this run')],
        columns=['item', 'value'])
    return summary, pd.DataFrame(lines), stage, basis
