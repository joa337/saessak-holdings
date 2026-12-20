"""Enterprise value layer on top of the staged multi-year results.

Adds what the operating simulation does not hold: owned land, the book value of buildings and equipment,
the Saessak Holdings Korea sales chain (stores, central kitchen, logistics center) and three valuation views
per year: net asset value, EBITDA multiple and discounted cash flow.

Sources
  HUB-PLAN  Hub layout concept (2026-11-10): site area by grade, Gongju land price, logistics center share
  KR-PNL    Saessak Holdings Korea sales P&L, Gongju area (2026-11-17): 25 stores, store P&L, head office lines
Every value without a source is a PLACEHOLDER and is listed in BASIS.
"""
import os

import pandas as pd

from . import finance as F
from . import params as P

FX = P.FX_KRW_PER_USD
KRW = 1.0 / FX                 # 1 KRW in USD
K = 1000 * KRW                 # 1 thousand KRW in USD
EOK = 1e8 * KRW                # 100 million KRW in USD

# ---- land (HUB-PLAN) ----
SITE_PYEONG_BY_GRADE = {'A': 20_000, 'B': 25_000, 'C': 30_000, 'D': 35_000}
LAND_KRW_PER_PYEONG = 220_000           # Gongju average considered in HUB-PLAN; used for every hub (PLACEHOLDER outside Gongju)
LAND_APPRECIATION = 0.03                # PLACEHOLDER, per year
KOREA_SITE_PYEONG = 5_000               # PLACEHOLDER: sales and head-office plot per service area (about 10% of a hub site)
# ---- Korea sales chain buildings ----
LOGISTICS_CENTER_USD = 13 * EOK          # HUB-PLAN: logistics center share of the shared warehouse, about 1.3 billion KRW
CENTRAL_KITCHEN_BAKERY_USD = 50 * EOK    # PLACEHOLDER (no basis, quote needed): central kitchen and bakery factory per area
STORE_LAND_USD = {'General': 5 * EOK, 'Premium': 10 * EOK}       # PLACEHOLDER (no basis, quote needed): store site, bought; appreciates, not depreciated
STORE_BUILDING_USD = {'General': 5 * EOK, 'Premium': 10 * EOK}   # PLACEHOLDER (no basis, quote needed): store building, bought; depreciated (no rent)
BUILDING_LIFE_YEARS = 40                 # PLACEHOLDER: store, kitchen and logistics buildings
# ---- stores (KR-PNL, thousand KRW per store per year, before building cost) ----
STORES_PER_AREA_BASE = (20, 5)           # general, premium for the Gongju area
GONGJU_AREA_POP = 2_040_000
STORE_REVENUE = {'General': 708_464 * K, 'Premium': 1_924_364 * K}
STORE_PROFIT = {'General': 85_156 * K, 'Premium': 862_061 * K}
STORE_SPROUT_KG = {'General': 350 * (0.7 * 0.050 + 0.3 * 0.080) * 360, 'Premium': (350 * 0.050 + 70 * 0.040) * 360}
SPROUT_PURCHASE_USD_PER_KG = 7_500 * KRW   # already paid by Korea to the production companies in the simulation
SPROUT_WHOLESALE_USD_PER_KG = 8_820 * KRW  # the simulation already sold this volume at wholesale
AREA_STORE_OVERHEAD_USD = (70_025 + 140_049 + 373_464 + 200_000) * K   # store manager, hygiene 3, central kitchen 8 + running cost
STORE_MARKETING_SHARE = 0.01
STORE_RAMP = [0.0, 1 / 3, 2 / 3, 1.0]    # PLACEHOLDER: share of the area's stores open in the hub's opening year and the 3 years after (Series B)
# ---- free-range eggs and fertilizer, one of each per hub, run by the production company (APC) ----
HENS_PER_HUB = 9 * 3_500                 # Gongju poultry concept 2026-11-22: 10 houses in rotation, 9 in use; 3,500 per house if shell code 1 (free range)
EGGS_PER_HEN_YEAR = 250                  # PLACEHOLDER: native free-range layers
EGG_PRICE_TO_KOREA_USD = 300 * KRW       # PLACEHOLDER: per egg, production company to Korea (stores first, retail only from surplus)
EGG_KOREA_MARGIN_USD = 45 * KRW          # PLACEHOLDER: Korea margin per egg (15%, same split as sprouts)
FEED_REARING_USD_PER_HEN = 30_000 * KRW  # PLACEHOLDER: feed, chicks reared on site, vaccines, per hen per year
POULTRY_LABOR_USD = 293_502 * K          # Gongju production company staffing 2026-11-17: 3 couples
POULTRY_CAPEX_USD = 30 * EOK             # PLACEHOLDER (no basis, quote needed): houses, ranges, egg room per hub
POULTRY_SITE_PYEONG = 23_900             # Gongju poultry concept 2026-11-22 (about 79,000 m2)
FERTILIZER_REVENUE_USD = 330_000 * K     # Gongju production company P&L 2026-11-17: 2,000 t = 100,000 bags of 20 kg x 3,300 KRW
FERTILIZER_LABOR_USD = 140_049 * K       # same file: 3 staff
FERTILIZER_OTHER_OPEX_USD = 0.0          # same file: "not estimated, quote needed" (PLACEHOLDER 0)
FERTILIZER_CAPEX_USD = 20 * EOK          # same file: about 2.0 billion KRW, assumption, quote needed
FERTILIZER_SITE_PYEONG = 2_000           # PLACEHOLDER
FARM_LIFE_YEARS = 20                     # PLACEHOLDER: poultry and fertilizer facilities
# ---- separate sales company (alternative structure) ----
SALES_CO_EXTRA_OVERHEAD_USD = 500_000 * K  # PLACEHOLDER: board, CEO office, accounts and audit of one more company, per year

# ---- valuation (PLACEHOLDER) ----
EBITDA_MULTIPLE = 10.0
DISCOUNT_RATE = 0.10
TERMINAL_GROWTH = 0.02


def _master(master_dir):
    loc = pd.read_csv(os.path.join(master_dir, 'DIM-002_Dim_Location.csv'))
    grade = pd.read_csv(os.path.join(master_dir, 'DIM-604_Dim_Hub_Grade.csv'))
    sa = pd.read_csv(os.path.join(master_dir, 'DIM-602_Dim_Service_Area.csv'))
    mod = pd.read_csv(os.path.join(master_dir, 'DIM-004_Dim_Module.csv'))
    gcode = dict(zip(grade.hub_grade_key, grade.hub_grade_code))
    hubs = {}
    for r in loc.itertuples():
        a = sa[sa.supplying_hub_id == r.hub_id].iloc[0]
        ms = mod[mod.module_id.str.startswith(r.hub_id)]
        hubs[r.hub_id] = dict(name=r.hub_name, grade=gcode.get(r.hub_grade_key, 'A'), pop=int(a.population),
                              ss=int((ms.module_type == 'SS').sum()), cs=int((ms.module_type == 'CS').sum()))
    return hubs


def hub_capex(h, d):
    lf = F.learning_factor(F.build_order().index(h) + 1)
    return ((F.CAPEX_FIRST_SS_SET + (d['ss'] - 1) * F.CAPEX_EXTRA_SS_SET if d['ss'] else 0) + d['cs'] * F.CAPEX_CS_MODULE) * lf


def store_counts(d):
    f = d['pop'] / GONGJU_AREA_POP
    return {'General': round(STORES_PER_AREA_BASE[0] * f), 'Premium': round(STORES_PER_AREA_BASE[1] * f)}


def layer(rows, master_dir):
    """rows: the multi-year rows of one planning mode (year, consolidated_ebitda_usd, ...). Returns value rows."""
    hubs = _master(master_dir)
    years = [r['year'] for r in rows]
    ebitda_sim = {r['year']: r.get('consolidated_ebitda_usd') or 0.0 for r in rows}
    out = []
    for y in years:
        store_land_val = store_land_capex = 0.0
        farm_capex = farm_land_capex = farm_land_val = farm_book = farm_e = farm_dep = fert_rev = 0.0; eggs_n = 0
        land_val = land_capex = prod_capex = prod_book = kr_capex = kr_book = 0.0
        st_n = {'General': 0, 'Premium': 0}; st_rev = st_e = 0.0; kr_dep = prod_dep = 0.0
        for h, d in hubs.items():
            o = P.OPENING_YEAR[h]
            # land: hub site bought the year before opening, Korea plot in the opening year
            for yb, py in ((o - 1, SITE_PYEONG_BY_GRADE[d['grade']]), (o, KOREA_SITE_PYEONG)):
                cost = py * LAND_KRW_PER_PYEONG * KRW
                if y >= yb:
                    land_val += cost * (1 + LAND_APPRECIATION) ** (y - yb)
                if y == yb:
                    land_capex += cost
            # production buildings and equipment
            c = hub_capex(h, d)
            if y == o - 1:
                prod_capex += c
            if y >= o - 1:
                used = max(0, min(y - o + 1, F.DEPRECIATION_YEARS))
                prod_book += c * (1 - used / F.DEPRECIATION_YEARS)
                if o <= y < o + F.DEPRECIATION_YEARS:
                    prod_dep += c / F.DEPRECIATION_YEARS
            # eggs and fertilizer: built with the hub, run from opening
            fc = POULTRY_CAPEX_USD + FERTILIZER_CAPEX_USD
            if y == o - 1:
                farm_capex += fc
                farm_land_capex += (POULTRY_SITE_PYEONG + FERTILIZER_SITE_PYEONG) * LAND_KRW_PER_PYEONG * KRW
            if y >= o - 1:
                farm_land_val += (POULTRY_SITE_PYEONG + FERTILIZER_SITE_PYEONG) * LAND_KRW_PER_PYEONG * KRW * (1 + LAND_APPRECIATION) ** (y - o + 1)
                used = max(0, min(y - o + 1, FARM_LIFE_YEARS))
                farm_book += fc * (1 - used / FARM_LIFE_YEARS)
            if y >= o:
                eggs_n += HENS_PER_HUB * EGGS_PER_HEN_YEAR
                farm_e += (FERTILIZER_REVENUE_USD - FERTILIZER_LABOR_USD - FERTILIZER_OTHER_OPEX_USD
                           - POULTRY_LABOR_USD - FEED_REARING_USD_PER_HEN * HENS_PER_HUB)
                fert_rev += FERTILIZER_REVENUE_USD
                if y < o + FARM_LIFE_YEARS:
                    farm_dep += fc / FARM_LIFE_YEARS
            # Korea sales chain: stores open over STORE_RAMP from the opening year
            full = store_counts(d)
            for yy in range(o, y + 1):
                share_now = STORE_RAMP[min(yy - o, len(STORE_RAMP) - 1)]
                share_before = STORE_RAMP[min(yy - 1 - o, len(STORE_RAMP) - 1)] if yy > o else 0.0
                new = {k: round(v * share_now) - round(v * share_before) for k, v in full.items()}
                fac = (LOGISTICS_CENTER_USD + CENTRAL_KITCHEN_BAKERY_USD) if (share_now > 0 and share_before == 0) else 0.0
                spend = fac + sum(new[k] * STORE_BUILDING_USD[k] for k in new)
                sl = sum(new[k] * STORE_LAND_USD[k] for k in new)
                store_land_val += sl * (1 + LAND_APPRECIATION) ** (y - yy)
                if yy == y:
                    store_land_capex += sl
                age = y - yy
                kr_book += spend * max(0.0, 1 - age / BUILDING_LIFE_YEARS)
                if yy == y:
                    kr_capex += spend
                if age < BUILDING_LIFE_YEARS:
                    kr_dep += spend / BUILDING_LIFE_YEARS
            share = STORE_RAMP[min(y - o, len(STORE_RAMP) - 1)] if y >= o else 0.0
            n = {k: round(v * share) for k, v in full.items()}
            for k in n:
                st_n[k] += n[k]
                st_rev += n[k] * STORE_REVENUE[k]
                st_e += n[k] * (STORE_PROFIT[k] + STORE_SPROUT_KG[k] * (SPROUT_PURCHASE_USD_PER_KG - SPROUT_WHOLESALE_USD_PER_KG))
            if sum(n.values()):
                st_e -= AREA_STORE_OVERHEAD_USD
        st_e -= STORE_MARKETING_SHARE * st_rev
        egg_rev = eggs_n * EGG_PRICE_TO_KOREA_USD
        apc_farm_e = farm_e + egg_rev
        kr_egg_e = eggs_n * EGG_KOREA_MARGIN_USD
        ebitda = ebitda_sim[y] + st_e + apc_farm_e + kr_egg_e
        land_val += store_land_val + farm_land_val; land_capex += store_land_capex + farm_land_capex
        prod_capex += farm_capex; prod_book += farm_book; prod_dep += farm_dep
        capex = prod_capex + land_capex + kr_capex
        dep = prod_dep + kr_dep
        # entity split: production companies (APC) vs the sales side (Korea division, or a separate sales company)
        hub_land = sum(SITE_PYEONG_BY_GRADE[d['grade']] * LAND_KRW_PER_PYEONG * KRW * (1 + LAND_APPRECIATION) ** (y - P.OPENING_YEAR[h] + 1)
                       for h, d in hubs.items() if y >= P.OPENING_YEAR[h] - 1)
        apc_nav = hub_land + farm_land_val + prod_book
        sales_nav = land_val - hub_land - farm_land_val + kr_book
        rp = next(r for r in rows if r['year'] == y)
        apc_e = (rp.get('production_ebitda_usd') or 0.0) + apc_farm_e
        sales_e = (rp.get('korea_profit_before_tax_usd') or 0.0) + st_e + kr_egg_e
        out.append(dict(year=y, stores_general=st_n['General'], stores_premium=st_n['Premium'], store_revenue_usd=st_rev,
                        store_ebitda_usd=st_e, operations_ebitda_usd=ebitda_sim[y], group_ebitda_usd=ebitda,
                        depreciation_usd=dep, group_profit_before_tax_usd=ebitda - dep,
                        capex_production_usd=prod_capex, capex_land_usd=land_capex, capex_korea_usd=kr_capex, capex_total_usd=capex,
                        store_land_value_usd=store_land_val, eggs=eggs_n, egg_revenue_usd=egg_rev, fertilizer_revenue_usd=fert_rev,
                        eggs_fertilizer_ebitda_usd=apc_farm_e + kr_egg_e,
                        apc_ebitda_usd=apc_e, apc_profit_before_tax_usd=apc_e - prod_dep, apc_nav_usd=apc_nav,
                        sales_ebitda_usd=sales_e, sales_profit_before_tax_usd=sales_e - kr_dep, sales_nav_usd=sales_nav,
                        salesco_profit_before_tax_usd=sales_e - kr_dep - (SALES_CO_EXTRA_OVERHEAD_USD if sales_e else 0.0),
                        farmer_share_nav_usd=F.APC_FARMER_SHARE * apc_nav, farmer_share_pbt_usd=F.APC_FARMER_SHARE * (apc_e - prod_dep),
                        free_cash_flow_usd=ebitda - capex, land_value_usd=land_val, production_book_value_usd=prod_book,
                        korea_book_value_usd=kr_book))
    cum = land_in = bld_in = 0.0
    for r in out:
        cum += r['free_cash_flow_usd']
        r['cumulative_cash_usd'] = cum
        land_in += r['capex_land_usd']; bld_in += r['capex_production_usd'] + r['capex_korea_usd']
        r['capital_in_land_usd'] = land_in                  # appreciating real assets (hub sites, Korea plots, store sites)
        r['capital_in_buildings_equipment_usd'] = bld_in    # depreciating: production modules, warehouses, store buildings, kitchens
        r['nav_usd'] = r['land_value_usd'] + r['production_book_value_usd'] + r['korea_book_value_usd']
        r['ev_multiple_usd'] = EBITDA_MULTIPLE * r['group_ebitda_usd']
        r['nav_plus_cash_usd'] = r['nav_usd'] + r['cumulative_cash_usd']   # asset value net of the cash spent to buy and run it
    # DCF: free cash flow after the valuation year to the last year, then a terminal value on steady cash flow
    last = out[-1]
    steady = last['group_ebitda_usd'] - last['depreciation_usd']          # maintenance capex taken as depreciation
    tv = steady * (1 + TERMINAL_GROWTH) / (DISCOUNT_RATE - TERMINAL_GROWTH)
    for i, r in enumerate(out):
        v = sum(x['free_cash_flow_usd'] / (1 + DISCOUNT_RATE) ** (x['year'] - r['year']) for x in out[i + 1:])
        r['dcf_usd'] = v + tv / (1 + DISCOUNT_RATE) ** (last['year'] - r['year'])
    return out


BASIS = [
    ('Land, hub site', 'Site by grade A 20,000 / B 25,000 / C 30,000 / D 35,000 pyeong (hub layout concept 2026-11-10) x 220,000 KRW per pyeong '
                       '(Gongju average in the same file; used for every hub, PLACEHOLDER outside Gongju); bought the year before opening'),
    ('Land, Korea sales plot', '5,000 pyeong per service area, bought in the opening year (PLACEHOLDER)'),
    ('Land appreciation', '3% a year (PLACEHOLDER); land is shown at this value in the net asset value'),
    ('Production buildings and equipment', 'Hub capex as in the profit model (Gongju 51.0 billion KRW SS-only basis, learning curve), 20-year straight line, shown at book value'),
    ('Logistics center', 'About 1.3 billion KRW per area (hub layout concept: half of the shared warehouse)'),
    ('Central kitchen and bakery factory', '5.0 billion KRW per area: no basis, quote needed (PLACEHOLDER)'),
    ('Store sites and buildings', 'Bought, not rented (project decision), so no rent in store costs. Per store: land general 0.5 / premium 1.0 billion KRW (appreciates, '
                                  'not depreciated) + building general 0.5 / premium 1.0 billion KRW (40-year life): no basis, quote needed (PLACEHOLDER)'),
    ('Capital in land vs buildings and equipment', 'Cumulative capex split into appreciating real assets (hub sites, Korea plots, store sites) and depreciating '
                                                   'buildings and equipment (production modules, warehouses, store buildings, kitchen, bakery, logistics center)'),
    ('Asset value net of cash spent', 'Net asset value + cumulative cash: whether the assets bought still cover the cash put in (no debt assumed)'),
    ('Stores per area', '20 general + 5 premium for the Gongju area (2.04 million people, Korea sales P&L 2026-11-17), scaled by area population; '
                        'Gyeonggi and Gangwon area populations are still placeholders of 2.0 million each'),
    ('Store opening', 'Series B: one third of the area stores open the year after the hub, two thirds the next year, all from the third year (PLACEHOLDER)'),
    ('Store profit', 'Korea sales P&L 2026-11-17: general 85.2 million KRW, premium 862.1 million KRW per store per year before building cost; '
                     'sprouts used in stores are taken out of the simulated wholesale sales so they are not counted twice'),
    ('Store overhead per area', 'Store manager, hygiene 3, central kitchen 8 and running cost: 783.5 million KRW (same P&L); marketing 1% of store revenue'),
    ('Free-range eggs', 'One poultry farm per hub, run by the production company: 9 houses x 3,500 hens = 31,500 (Gongju concept 2026-11-22, shell code 1), '
                        'site 23,900 pyeong, staff 3 couples 293.5 million KRW (staffing 2026-11-17). PLACEHOLDER: 250 eggs per hen, 300 KRW per egg to Korea, '
                        'Korea margin 45 KRW per egg, feed and rearing 30,000 KRW per hen, capex 3.0 billion KRW per hub'),
    ('Fertilizer plant', 'One per hub, production company: 2,000 t = 100,000 bags x 3,300 KRW, staff 3 (Gongju P&L 2026-11-17); other running cost not estimated '
                         '(PLACEHOLDER 0); capex about 2.0 billion KRW (same file, assumption); site 2,000 pyeong PLACEHOLDER'),
    ('Sales side as a division or a company', 'Division: Saessak Holdings Korea itself owns the store sites, stores, kitchen and logistics center. '
                                              'Separate sales company (Korea 100%): the same assets and results move into it; consolidated figures do not change '
                                              'except one more company running cost, 0.5 billion KRW a year (PLACEHOLDER)'),
    ('Not included', 'Buffet and bread stores (no P&L yet), kimchi sales outside own stores, orchard fruit, corporate tax, debt'),
    ('Net asset value', 'Land (hub sites, Korea plots, store sites) at appreciated value + book value of production and Korea buildings and equipment; no debt assumed'),
    ('EBITDA multiple', '10 x group EBITDA (PLACEHOLDER)'),
    ('Discounted cash flow', 'Pre-tax free cash flow (EBITDA - capex incl. land) after the valuation year, discount rate 10%, '
                             'terminal value on last-year EBITDA - depreciation, growing 2% a year (all PLACEHOLDER)'),
]
