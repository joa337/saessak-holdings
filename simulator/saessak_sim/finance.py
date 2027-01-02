"""Full profit by legal entity, annualised from a simulation run.

Entities
  Agricultural production company per hub (APC; Saessak Holdings Korea 90%, farmer 10%)
  Saessak Holdings Korea, sales division (no separate sales company; it sells for the producers on commission and buys
  only what its own stores and kitchens use)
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
    'SS-UC': 'SS unit cost analysis (2026-12-17): SS-only hub about 51.0 billion KRW',
    'DEP-LIFE': 'Founder decision 2026-12-29: buildings 40 years (H-beam steel, may be used longer); equipment life unknown, depends on plant maintenance',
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
# depreciation: buildings and equipment separately (DEP-LIFE). Split of GJ-CAPEX direct costs:
#   building = foundations, steel, fire protection, decks, envelope, interiors, plumbing/fire and power/lighting priced per m2,
#              warehouse, plant room, electrical building, office shell, external works
#   equipment = growing-zone HVAC, water and nutrient, lifts, OT/SCADA, process equipment, LED, racks, chillers, boilers,
#               substation, generator, cold rooms, docks, office HVAC and lifts
#   SS module A: building 107.9 / equipment 102.3 eok (51.3%); CS module B: 107.9 / 126.7 (46.0%);
#   SS-only hub (A + C without the CS share of chillers and power 25.6 + D + E): 205.2 / 150.4 (57.7%);
#   first SS set 510 eok = 450 SS-only hub (57.7%) + 60 for 4 more columns (51.3%) -> 57.0% building
BUILDING_LIFE_YEARS = 40                             # DEP-LIFE (founder)
EQUIPMENT_LIFE_YEARS = 20                            # PLACEHOLDER: founder does not know; depends on maintenance. No replacement capex modelled
BUILDING_SHARE_FIRST_SS = 0.570
BUILDING_SHARE_EXTRA_SS = 0.513
BUILDING_SHARE_CS = 0.460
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
# ---- labour by cost group (DIM-308, FACT-043) ----
# Headcounts: Gongju staffing plans 2026-11-17 (production company 61, Korea sales 197 with 25 stores).
# Cost per head is the average of a published team total above, never the pay of a grade or a person: the repository is public.
_FIELD = CS_FIXED_USD['Labor (10 staff)'] / 10                # a team of 10 on three shifts
_SS42 = SS_FIXED_USD['Labor (42 staff)'] / 42
LABOR_GROUPS = {            # code: (people per driver unit, driver, USD a year per head, cost category, team suffix in DIM-011)
    'SSCREW': (20, 'SS', _SS42, 'LAB-DIR', 'PROD'), 'CSCREW': (10, 'CS', _FIELD, 'LAB-DIR', 'CS'),
    'QUALITY': (7, 'SS', _SS42, 'LAB-IND', 'QUAL'), 'FACILITY': (10, 'SS', _SS42, 'LAB-IND', 'MAINT'),
    'HUBOFFICE': (4, 'SS', _SS42, 'LAB-IND', 'OFF'), 'PRODMGMT': (1, 'SS', _SS42, 'LAB-IND', 'OFF'),   # the plan has one production CEO for the whole company
    'LOGISTICS': (10, 'HUB', _FIELD, 'LAB-SGA', 'LOG'), 'SALESHQ': (5, 'COUNTRY', KR_HQ_USD / 5, 'LAB-SGA', 'SALES'),
    'STOREOPS': (4, 'HUB', _FIELD, 'LAB-SGA', 'STORE'), 'KITCHEN': (8, 'HUB', 140_049 * 1000 / FX / 3, 'LAB-SGA', 'CK'),
    'STOREEVDAY': (6, 'Everyday', 293_502 * 1000 / FX / 6, 'LAB-SGA', 'STORE'), 'STOREPREM': (10, 'Premium', _FIELD, 'LAB-SGA', 'STORE'),
    'POULTRY': (6, 'SS', 293_502 * 1000 / FX / 6, 'LAB-DIR', 'FARM'), 'FERTILIZER': (3, 'SS', 140_049 * 1000 / FX / 3, 'LAB-DIR', 'FERT'),
}   # not set yet, so not generated: PRODHEAD (department heads at Saessak Holdings Korea), BAKERY, HOLDING
SMALL_GROUP = 5                                      # PLACEHOLDER: a group below this size is never shown on its own
# yearly cost lines other than labour -> cost category (DIM-307)
SS_LINE_CATEGORY = {'Electricity': 'ENE-ELEC', 'Forklift': 'OVH-EQUIP', 'Insurance, telecom, admin': 'OVH-ADM', 'Consumables and repairs': 'OVH-MAINT',
                    'Water and sewage': 'ENE-WATER', 'Sanitation and test consumables': 'MAT-SAN'}
# management account of each cost entry (DIM-613)
ACCOUNT_OF_LAYER = {'HUB_CREW': 'CREW', 'HUB_SHARED': 'SHARE', 'PRODUCTION_MGMT': 'MGMT', 'SALES_DELIVERY': 'SALES', 'KITCHEN_STORE': 'STORE', 'FARM_BYPRODUCT': 'FARM'}
ACCOUNT_OF_CATEGORY = {'MAT-SEED': 'PL-MAT', 'MAT-SUB': 'PL-MAT', 'MAT-PACK': 'PL-MAT', 'MAT-MIX': 'PL-MAT', 'MAT-SAN': 'PL-MAT', 'ENE-ELEC': 'PL-ENE', 'ENE-WATER': 'PL-ENE',
                       'LOG-FRT': 'PL-FRT', 'OVH-MAINT': 'PL-OVH', 'OVH-EQUIP': 'PL-OVH', 'OVH-ADM': 'PL-OVH', 'OVH-DEP': 'PL-DEP'}
# Stores, central kitchen, bakery: the KR-PNL store model is for bibimbap stores; the network's buffet and bread
# store formats have no P&L yet, so store operations are left out here.

# ---- staged opening (2026-12-20 decision: Gongju 2028, Namwon and Miryang 2029, Sangju, Gyeongju and North Yeoju 2030;
#      the Gyeonggi and Gangwon hubs 2031 are a PLACEHOLDER following the same pattern) ----
OPENING_YEAR = P.OPENING_YEAR
CONSTRUCTION_LEAD_YEARS = 1          # PLACEHOLDER: capex paid in the year before opening
RAMP_UP = P.RAMP_UP
PROJECTION_YEARS = range(2027, 2038)
VARIABLE_LINES = ('Revenue', 'Seed', 'Growing medium', 'Packaging', 'CS materials', 'Commission', 'Feed-use')


def capex_split(ss, cs, lf=1.0):
    """Production capex of a hub and its building part (USD)."""
    total = bld = 0.0
    if ss:
        total += CAPEX_FIRST_SS_SET + (ss - 1) * CAPEX_EXTRA_SS_SET
        bld += CAPEX_FIRST_SS_SET * BUILDING_SHARE_FIRST_SS + (ss - 1) * CAPEX_EXTRA_SS_SET * BUILDING_SHARE_EXTRA_SS
    total += cs * CAPEX_CS_MODULE
    bld += cs * CAPEX_CS_MODULE * BUILDING_SHARE_CS
    return total * lf, bld * lf


def book_and_dep(total, bld, years_used):
    """Book value at the end of a year and that year's depreciation, years_used counted from opening (0 = before)."""
    eq = total - bld
    ub = max(0, min(years_used, BUILDING_LIFE_YEARS)); ue = max(0, min(years_used, EQUIPMENT_LIFE_YEARS))
    book = bld * (1 - ub / BUILDING_LIFE_YEARS) + eq * (1 - ue / EQUIPMENT_LIFE_YEARS)
    dep = (bld / BUILDING_LIFE_YEARS if 1 <= years_used <= BUILDING_LIFE_YEARS else 0.0) + \
          (eq / EQUIPMENT_LIFE_YEARS if 1 <= years_used <= EQUIPMENT_LIFE_YEARS else 0.0)
    return book, dep


def learning_factor(n):
    """Capex multiplier for the n-th hub built (n = 1 is Gongju)."""
    import math
    f = max(LEARNING_FLOOR, n ** math.log2(1 - LEARNING_RATE_PER_DOUBLING))
    return 1 - LEARNABLE_SHARE + LEARNABLE_SHARE * f


def build_order():
    return sorted(OPENING_YEAR, key=lambda h: (OPENING_YEAR[h], ['GJ-01', 'NW-01', 'MY-01', 'SJ-01', 'GY-01', 'YJ-01'].index(h) if h in ['GJ-01', 'NW-01', 'MY-01', 'SJ-01', 'GY-01', 'YJ-01'] else 9, h))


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
    # settlement lines of each producer, sprouts and leafy greens only: + credited to it, - charged to it
    box = "t.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG')"
    ic = _q(con, f"""SELECT hub_id, typ, SUM(usd) usd FROM (
                      SELECT substr(e.entity_id, 9, 2) || '-01' hub_id, y.transaction_type_code typ, t.amount_usd usd FROM Fact_Intercompany_Transaction t
                      JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key
                      JOIN Dim_Legal_Entity e ON e.legal_entity_key = t.seller_entity_key WHERE e.entity_id LIKE 'ENT-APC-%' AND {box}
                      UNION ALL SELECT substr(e.entity_id, 9, 2) || '-01', y.transaction_type_code, -t.amount_usd FROM Fact_Intercompany_Transaction t
                      JOIN Dim_Transaction_Type y ON y.transaction_type_key = t.transaction_type_key
                      JOIN Dim_Legal_Entity e ON e.legal_entity_key = t.buyer_entity_key WHERE e.entity_id LIKE 'ENT-APC-%' AND {box}) GROUP BY 1, 2""")
    sales = _q(con, """SELECT l.hub_id, SUM(s.sales_amount_usd) usd, SUM(s.quantity) * 5.0 kg FROM Fact_Sales s JOIN Dim_Location l ON l.location_key = s.location_key
                      WHERE s.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') GROUP BY 1""")   # sprout boxes only (fertilizer sales are in downstream.py)
    own = _q(con, """SELECT l.hub_id, SUM(s.sales_amount_usd) usd FROM Fact_Sales s JOIN Dim_Location l ON l.location_key = s.location_key
                    WHERE s.sale_basis = 'OWN' AND s.product_key IN (SELECT product_key FROM Dim_Product WHERE product_id LIKE '%-5KG') GROUP BY 1""")
    trf = _q(con, 'SELECT l.hub_id, SUM(t.transfer_cost_usd) usd FROM Fact_Inter_Hub_Transfer t JOIN Dim_Location l ON l.location_key = t.from_location_key GROUP BY 1')
    rid = con.execute('SELECT simulation_run_id FROM Fact_Harvest LIMIT 1').fetchone()
    con.close()
    staged_year = int(rid[0][4:8]) if rid and '-ST-' in rid[0] else None
    all_hubs = list(hubs.hub_id)
    if staged_year:
        hubs = hubs[hubs.hub_id.map(lambda h: OPENING_YEAR.get(h, 0) <= staged_year)]

    rows = []
    for h in hubs.hub_id:
        ss = int(mods.loc[h].get('SS', 0)); cs = int(mods.loc[h].get('CS', 0))
        hv = harv[harv.hub_id == h]
        ss_kg = hv[hv.module_type == 'SS'].kg.sum() * ann; ss_cr = hv[hv.module_type == 'SS'].crates.sum() * ann
        cs_cr = hv[hv.module_type == 'CS'].crates.sum() * ann
        bx = boxes[boxes.hub_id == h].boxes.sum() * ann
        part = {y: ic[(ic.hub_id == h) & (ic.typ == y)].usd.sum() * ann for y in ('CONS', 'PROD', 'COMM', 'FEED')}
        rev = part['CONS'] + part['PROD']
        order = build_order()
        lf = learning_factor(order.index(h) + 1 if h in order else 1)
        capex, capex_bld = capex_split(ss, cs, lf)
        lines = {
            'Revenue: sales to customers through Saessak Holdings Korea (consignment)': part['CONS'],
            'Revenue: produce bought by Saessak Holdings Korea for its stores and kitchens': part['PROD'],
            'Commission to Saessak Holdings Korea': part['COMM'],
            'Seed (SS)': -SS_SEED_USD_PER_KG * ss_kg,
            'Growing medium (SS)': -SS_MEDIUM_USD_PER_CRATE * ss_cr,
            'Packaging': -PACKAGING_USD_PER_BOX * bx,
            'CS materials (PLACEHOLDER)': -CS_MATERIALS_USD_PER_CRATE * cs_cr,
            'Feed-use produce between production companies': part['FEED'],
        }
        for k, v in SS_FIXED_USD.items():
            lines[f'{k} (SS)'] = -v * ss
        for k, v in CS_FIXED_USD.items():
            lines[f'{k} (CS)'] = -v * cs
        ebitda = sum(lines.values())
        dep = capex_bld / BUILDING_LIFE_YEARS + (capex - capex_bld) / EQUIPMENT_LIFE_YEARS
        interest = capex * INTEREST_RATE
        pbt = ebitda - dep - interest
        rows.append(dict(entity=f'APC {h}', hub_id=h, opening_year=OPENING_YEAR.get(h), ss_sets=ss, cs_modules=cs, build_order=(order.index(h) + 1 if h in order else None),
                         capex_factor=lf, capex_usd=capex, revenue_usd=rev,
                         cash_cost_usd=rev - ebitda, ebitda_usd=ebitda, depreciation_usd=dep, interest_usd=interest,
                         profit_before_tax_usd=pbt, farmer_share_usd=pbt * APC_FARMER_SHARE, lines=lines,
                         sales_ext_usd=sales[sales.hub_id == h].usd.sum() * ann, transfer_cost_usd=trf[trf.hub_id == h].usd.sum() * ann,
                         commission_usd=-part['COMM'], own_use_buy_usd=part['PROD'], own_use_value_usd=own[own.hub_id == h].usd.sum() * ann))
    apc = pd.DataFrame(rows)

    # Korea sales division
    k_rev = apc.commission_usd.sum() + apc.own_use_value_usd.sum()
    k_lines = {
        'Revenue: commission on consigned sprout and leafy-green sales': apc.commission_usd.sum(),
        'Revenue: produce supplied to own stores and kitchens (wholesale price)': apc.own_use_value_usd.sum(),
        'Purchases from production companies for own use': -apc.own_use_buy_usd.sum(),
        'Logistics and delivery teams and vehicles (9 service areas)': -KR_LOGISTICS_PER_AREA_USD * len(apc),
        'Head office (Head of Sales, office staff)': -KR_HQ_USD,
        'Marketing (1% of goods sold)': -KR_MARKETING_SHARE * apc.sales_ext_usd.sum(),
        'Inter-hub transfer freight': -apc.transfer_cost_usd.sum(),
    }
    k_ebitda = sum(k_lines.values())
    korea = dict(entity='Saessak Holdings Korea (sales)', revenue_usd=k_rev, ebitda_usd=k_ebitda, depreciation_usd=0.0,
                 interest_usd=0.0, profit_before_tax_usd=k_ebitda, capex_usd=0.0, lines=k_lines)

    cons_rev = apc.sales_ext_usd.sum()
    cons_ebitda = apc.ebitda_usd.sum() + k_ebitda
    cons_dep = apc.depreciation_usd.sum()
    cons_pbt = cons_ebitda - cons_dep - apc.interest_usd.sum()
    minority = apc.farmer_share_usd.sum()
    cons = dict(entity='Consolidated (Saessak Holdings)', revenue_usd=cons_rev, ebitda_usd=cons_ebitda, depreciation_usd=cons_dep,
                interest_usd=apc.interest_usd.sum(), profit_before_tax_usd=cons_pbt, capex_usd=apc.capex_usd.sum(),
                minority_share_usd=minority, group_share_usd=cons_pbt - minority)

    if staged_year:
        def hub_capex(h):
            ss = int(mods.loc[h].get('SS', 0)); cs = int(mods.loc[h].get('CS', 0))
            order = build_order()
            return capex_split(ss, cs, learning_factor(order.index(h) + 1))[0]
        nxt = [h for h in all_hubs if OPENING_YEAR.get(h) == staged_year + 1]
        new = [h for h in all_hubs if OPENING_YEAR.get(h) == staged_year]
        stage = pd.DataFrame([dict(
            year=staged_year, hubs_operating=', '.join(sorted(apc.hub_id, key=build_order().index)),
            hubs_opened=', '.join(sorted(new, key=build_order().index)) or '–',
            hubs_under_construction=', '.join(sorted(nxt, key=build_order().index)) or '–',
            capex_usd=sum(hub_capex(h) for h in nxt), opening_hubs_capex_usd=sum(hub_capex(h) for h in new),
            production_revenue_usd=apc.revenue_usd.sum(), production_ebitda_usd=apc.ebitda_usd.sum(),
            production_profit_before_tax_usd=apc.profit_before_tax_usd.sum(),
            korea_revenue_usd=korea['revenue_usd'], korea_profit_before_tax_usd=korea['profit_before_tax_usd'],
            consolidated_revenue_usd=cons['revenue_usd'], consolidated_ebitda_usd=cons['ebitda_usd'],
            consolidated_depreciation_usd=cons['depreciation_usd'], consolidated_profit_before_tax_usd=cons['profit_before_tax_usd'],
            cash_flow_usd=cons['ebitda_usd'] - sum(hub_capex(h) for h in nxt))])
    else:
        stage = projection(apc, korea)
    return apc, korea, cons, stage


def ramp(y, h):
    o = OPENING_YEAR.get(h, PROJECTION_YEARS[0])
    return 0.0 if y < o else RAMP_UP[min(y - o, len(RAMP_UP) - 1)]


def projection(apc, korea):
    """Multi-year P&L by entity: each hub opens on the schedule, ramps up, and reaches this run's steady state."""
    out = []
    cum = 0.0
    for y in PROJECTION_YEARS:
        p_rev = p_e = p_dep = p_capex = 0.0
        g_sales = k_comm = k_own = k_purch = k_trf = 0.0
        open_hubs = []
        for r in apc.itertuples():
            f = ramp(y, r.hub_id)
            o = OPENING_YEAR.get(r.hub_id, PROJECTION_YEARS[0])
            if y == o - CONSTRUCTION_LEAD_YEARS:
                p_capex += r.capex_usd
            if f == 0:
                continue
            open_hubs.append(r.hub_id)
            var = sum(v for k, v in r.lines.items() if k.startswith(VARIABLE_LINES))
            fixed = sum(v for k, v in r.lines.items() if not k.startswith(VARIABLE_LINES))
            p_rev += r.revenue_usd * f
            p_e += var * f + fixed
            p_dep += r.depreciation_usd
            g_sales += r.sales_ext_usd * f; k_comm += r.commission_usd * f; k_own += r.own_use_value_usd * f; k_purch += r.own_use_buy_usd * f; k_trf += r.transfer_cost_usd * f
        k_rev = k_comm + k_own
        k_e = (k_rev - k_purch - KR_LOGISTICS_PER_AREA_USD * len(open_hubs) - (KR_HQ_USD if open_hubs else 0)
               - KR_MARKETING_SHARE * g_sales - k_trf)
        c_e = p_e + k_e
        cum += c_e - p_capex
        open_hubs.sort(key=lambda h: (OPENING_YEAR.get(h, 0), build_order().index(h) if h in build_order() else 99))
        out.append(dict(year=y, hubs_operating=', '.join(open_hubs) or '–', production_revenue_usd=p_rev, production_ebitda_usd=p_e,
                        production_depreciation_usd=p_dep, production_profit_before_tax_usd=p_e - p_dep,
                        korea_revenue_usd=k_rev, korea_profit_before_tax_usd=k_e,
                        consolidated_revenue_usd=g_sales, consolidated_ebitda_usd=c_e, consolidated_depreciation_usd=p_dep,
                        consolidated_profit_before_tax_usd=c_e - p_dep, capex_usd=p_capex, cumulative_cash_usd=cum))
    return pd.DataFrame(out)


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
    lines.append(dict(entity='All production companies', line=f'Depreciation (buildings {BUILDING_LIFE_YEARS} years, equipment {EQUIPMENT_LIFE_YEARS} years)', usd=-apc.depreciation_usd.sum()))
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
        ('Who sells', f'The production company owns its goods until they are sold. Saessak Holdings Korea sells them on commission ({100 * P.COMMISSION_RATE:.0f}% of the wholesale price, PLACEHOLDER) and buys what its own stores and kitchens use at the same net price. Value added tax on the commission is not included'),
        ('Annualised', f'Simulation totals x 365 / {days} days'),
        ('SS capex, first set at a hub', f'{CAPEX_FIRST_SS_SET:,.0f} USD (510 eok KRW, SS-UC)'),
        ('SS capex, each extra set', f'{CAPEX_EXTRA_SS_SET:,.0f} USD (derived from GJ-CAPEX)'),
        ('CS module capex', f'{CAPEX_CS_MODULE:,.0f} USD (derived from GJ-CAPEX, PLACEHOLDER)'),
        ('Depreciation', f'Straight line, land excluded: buildings {BUILDING_LIFE_YEARS} years (founder, H-beam steel structure, may be used longer); equipment {EQUIPMENT_LIFE_YEARS} years (PLACEHOLDER: depends on plant maintenance). Building share of capex 57% first SS set, 51% further SS sets, 46% CS module (construction cost Rev0)'),
        ('Repairs and equipment replacement', 'The consumables and repairs line is 125 million KRW a year per SS set (GJ-PNL), about 0.5% of equipment cost; mid-life replacement of LED, pumps, sensors and dampers is not included. Open item: needs a maintenance quote'),
        ('Learning curve (PLACEHOLDER)', f'{100 * LEARNING_RATE_PER_DOUBLING:.1f}% lower per doubling of hubs built on the {100 * LEARNABLE_SHARE:.0f}% of capex that is design, '
                                         f'process equipment and steel; floor {100 * LEARNING_FLOOR:.0f}% of the first hub; build order follows the opening schedule, Gongju first'),
        ('Interest', 'None: no debt assumed (PLACEHOLDER)'),
        ('Not included', 'Stores and central kitchen (no P&L for buffet and bread formats yet), fertilizer plant, poultry farm, '
                         'technical-support fee (eliminates on consolidation), store and logistics-center buildings, corporate tax'),
        ('Opening schedule', 'Gongju 2028; Namwon, Miryang 2029; Sangju, Gyeongju, North Yeoju 2030 (decided 2026-12-20); Paju, Hwaseong, Pocheon 2031 (PLACEHOLDER)'),
        ('Ramp-up (PLACEHOLDER)', 'Demand, and so output, is 50%, 75%, 90%, then 100% of steady state in the calendar years after opening; '
                                  'a new hub sells from its first harvest; fixed costs and depreciation in full from opening; capex paid in the year before opening'),
        ('Staged multi-year runs (run id with -ST)', 'Each calendar year is simulated with only the hubs open that year, at that year ramp-up; no price change, no inflation'),
        ('Projection (full-network runs only)', 'Each hub reaches the run steady state; no price change, no inflation, no demand growth beyond ramp-up')],
        columns=['item', 'value'])
    return summary, pd.DataFrame(lines), stage, basis
