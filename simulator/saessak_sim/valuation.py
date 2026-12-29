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
FERTILIZER_T_PER_UNIT = 2_000           # Gongju design per unit (SS 20x20 + CS 16x10)
SS_SUBSTRATE_T_PER_UNIT = 14_016_000 / 15_000            # Gongju P&L: 12 L per crate x 1,168,000 crates, 15,000 L per tonne = about 934 t
CS_SUBSTRATE_T_PER_UNIT = 320 * 365 * 0.6 * 1.0 * 90 / 15_000   # 320 trays a day (plan A4), 600 x 1,000 mm tray, 90 mm substrate (CS crate 2026-11-21) = about 420 t
FARM_LIFE_YEARS = 20                     # PLACEHOLDER: poultry and fertilizer facilities
# ---- separate sales company (alternative structure) ----
SALES_CO_EXTRA_OVERHEAD_USD = 500_000 * K  # PLACEHOLDER: board, CEO office, accounts and audit of one more company, per year

# ---- real-estate asset model (owned property valued and earning on its own, apart from sales) ----
RETAIL_YIELD = 0.0348        # Korea Real Estate Board, 2025 annual investment return, mid-to-large retail (proxy for store rental yield)
LOGISTICS_YIELD = 0.053      # CBRE Seoul Figures Q2 2026: Greater Seoul Grade A logistics yield (logistics center, kitchen, bakery, Korea plot)
LAND_LEASE_YIELD = 0.02      # PLACEHOLDER (no basis): rent on hub, poultry and fertilizer sites as a share of land value
STORE_SURPLUS_LEASE_SHARE = 0.25   # PLACEHOLDER (no basis): share of each store property leased to outside tenants (upper floors, spare units)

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
    return F.capex_split(d['ss'], d['cs'], lf)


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
        kplot_val = st_bld_book = fert_t = 0.0; hens_n = 0
        for h, d in hubs.items():
            o = P.OPENING_YEAR[h]
            # land: hub site bought the year before opening, Korea plot in the opening year
            for yb, py in ((o - 1, SITE_PYEONG_BY_GRADE[d['grade']]), (o, KOREA_SITE_PYEONG)):
                cost = py * LAND_KRW_PER_PYEONG * KRW
                if y >= yb:
                    land_val += cost * (1 + LAND_APPRECIATION) ** (y - yb)
                    if py == KOREA_SITE_PYEONG:
                        kplot_val += cost * (1 + LAND_APPRECIATION) ** (y - yb)
                if y == yb:
                    land_capex += cost
            # production buildings and equipment
            c, cb = hub_capex(h, d)
            if y == o - 1:
                prod_capex += c
            if y >= o - 1:
                book, dep_y = F.book_and_dep(c, cb, y - o + 1)
                prod_book += book
                prod_dep += dep_y
            # eggs and fertilizer: built with the hub, run from opening
            # scaled by the hub's units (1 unit = SS 20x20 + CS 16x10): spent substrate and litter grow with the units
            u = max(1, d['ss'])
            fc = (POULTRY_CAPEX_USD + FERTILIZER_CAPEX_USD) * u
            if y == o - 1:
                farm_capex += fc
                farm_land_capex += (POULTRY_SITE_PYEONG + FERTILIZER_SITE_PYEONG) * u * LAND_KRW_PER_PYEONG * KRW
            if y >= o - 1:
                farm_land_val += (POULTRY_SITE_PYEONG + FERTILIZER_SITE_PYEONG) * u * LAND_KRW_PER_PYEONG * KRW * (1 + LAND_APPRECIATION) ** (y - o + 1)
                used = max(0, min(y - o + 1, FARM_LIFE_YEARS))
                farm_book += fc * (1 - used / FARM_LIFE_YEARS)
            if y >= o:
                eggs_n += HENS_PER_HUB * u * EGGS_PER_HEN_YEAR
                farm_e += u * (FERTILIZER_REVENUE_USD - FERTILIZER_LABOR_USD - FERTILIZER_OTHER_OPEX_USD
                               - POULTRY_LABOR_USD - FEED_REARING_USD_PER_HEN * HENS_PER_HUB)
                fert_rev += FERTILIZER_REVENUE_USD * u
                fert_t += FERTILIZER_T_PER_UNIT * u; hens_n += HENS_PER_HUB * u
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
                st_bld_book += (spend - fac) * max(0.0, 1 - age / BUILDING_LIFE_YEARS)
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
        # real-estate asset model: property classes at market value (land appreciated, buildings at book)
        re_store = store_land_val + st_bld_book
        re_korea = kplot_val + (kr_book - st_bld_book)
        re_sites = hub_land + farm_land_val
        rent_store, rent_korea, rent_sites = re_store * RETAIL_YIELD, re_korea * LOGISTICS_YIELD, re_sites * LAND_LEASE_YIELD
        rent_own = rent_store + rent_korea + rent_sites
        rent_3p = re_store * STORE_SURPLUS_LEASE_SHARE * RETAIL_YIELD
        apc_e = (rp.get('production_ebitda_usd') or 0.0) + apc_farm_e
        sales_e = (rp.get('korea_profit_before_tax_usd') or 0.0) + st_e + kr_egg_e
        out.append(dict(year=y, stores_general=st_n['General'], stores_premium=st_n['Premium'], store_revenue_usd=st_rev,
                        store_ebitda_usd=st_e, operations_ebitda_usd=ebitda_sim[y], group_ebitda_usd=ebitda,
                        depreciation_usd=dep, group_profit_before_tax_usd=ebitda - dep,
                        capex_production_usd=prod_capex, capex_land_usd=land_capex, capex_korea_usd=kr_capex, capex_total_usd=capex,
                        store_land_value_usd=store_land_val, eggs=eggs_n, hens=hens_n, fertilizer_t=fert_t, egg_revenue_usd=egg_rev, fertilizer_revenue_usd=fert_rev,
                        eggs_fertilizer_ebitda_usd=apc_farm_e + kr_egg_e,
                        apc_ebitda_usd=apc_e, apc_profit_before_tax_usd=apc_e - prod_dep, apc_nav_usd=apc_nav,
                        sales_ebitda_usd=sales_e, sales_profit_before_tax_usd=sales_e - kr_dep, sales_nav_usd=sales_nav,
                        salesco_profit_before_tax_usd=sales_e - kr_dep - (SALES_CO_EXTRA_OVERHEAD_USD if sales_e else 0.0),
                        farmer_share_nav_usd=F.APC_FARMER_SHARE * apc_nav, farmer_share_pbt_usd=F.APC_FARMER_SHARE * (apc_e - prod_dep),
                        free_cash_flow_usd=ebitda - capex, land_value_usd=land_val, production_book_value_usd=prod_book,
                        korea_book_value_usd=kr_book,
                        re_store_value_usd=re_store, re_korea_value_usd=re_korea, re_sites_value_usd=re_sites,
                        re_value_usd=re_store + re_korea + re_sites,
                        rent_store_usd=rent_store, rent_korea_usd=rent_korea, rent_sites_usd=rent_sites, rent_imputed_usd=rent_own,
                        rent_third_party_usd=rent_3p, re_building_depreciation_usd=kr_dep,
                        opco_ebitda_after_rent_usd=ebitda - rent_own, store_ebitda_after_rent_usd=st_e - rent_store * (1 - STORE_SURPLUS_LEASE_SHARE),
                        production_ebitda_after_rent_usd=(rp.get('production_ebitda_usd') or 0.0) + apc_farm_e - rent_sites))
    cum = land_in = bld_in = prev_land = 0.0
    for r in out:
        cum += r['free_cash_flow_usd']
        r['cumulative_cash_usd'] = cum
        land_in += r['capex_land_usd']; bld_in += r['capex_production_usd'] + r['capex_korea_usd']
        r['capital_in_land_usd'] = land_in                  # appreciating real assets (hub sites, Korea plots, store sites)
        r['capital_in_buildings_equipment_usd'] = bld_in    # depreciating: production modules, warehouses, store buildings, kitchens
        r['nav_usd'] = r['land_value_usd'] + r['production_book_value_usd'] + r['korea_book_value_usd']
        r['ev_multiple_usd'] = EBITDA_MULTIPLE * r['group_ebitda_usd']
        r['nav_plus_cash_usd'] = r['nav_usd'] + r['cumulative_cash_usd']   # asset value net of the cash spent to buy and run it
        # real-estate return: rent the property earns (owner use at market rent + outside tenants) + land appreciation - building wear
        r['re_appreciation_usd'] = r['land_value_usd'] - prev_land - r['capex_land_usd']
        prev_land = r['land_value_usd']
        r['re_total_return_usd'] = r['rent_imputed_usd'] + r['rent_third_party_usd'] + r['re_appreciation_usd'] - r['re_building_depreciation_usd']
        r['re_value_income_usd'] = (r['rent_store_usd'] * (1 + STORE_SURPLUS_LEASE_SHARE) / RETAIL_YIELD + r['rent_korea_usd'] / LOGISTICS_YIELD
                                    + r['rent_sites_usd'] / LAND_LEASE_YIELD)
        # sum of the parts: operating businesses paying market rent, valued on EBITDA; property company valued on its rent
        r['sotp_opco_usd'] = EBITDA_MULTIPLE * r['opco_ebitda_after_rent_usd']
        r['sotp_usd'] = r['sotp_opco_usd'] + r['re_value_income_usd']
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
    ('Production buildings and equipment', 'Hub capex as in the profit model (Gongju 51.0 billion KRW SS-only basis, learning curve). Straight line: buildings 40 years (founder), equipment 20 years (PLACEHOLDER, depends on maintenance), split 57% building for the first SS set, 51% for each further SS set, 46% for a CS module (construction cost Rev0); shown at book value'),
    ('Logistics center', 'About 1.3 billion KRW per area (hub layout concept: half of the shared warehouse)'),
    ('Central kitchen and bakery factory', '5.0 billion KRW per area: no basis, quote needed (PLACEHOLDER)'),
    ('Store sites and buildings', 'Bought, not rented (project decision), so no rent in store costs. Per store: land general 0.5 / premium 1.0 billion KRW (appreciates, '
                                  'not depreciated) + building general 0.5 / premium 1.0 billion KRW (40-year life): no basis, quote needed (PLACEHOLDER)'),
    ('Capital in land vs buildings and equipment', 'Cumulative capex split into appreciating real assets (hub sites, Korea plots, store sites) and depreciating '
                                                   'buildings and equipment (production modules, warehouses, store buildings, kitchen, bakery, logistics center)'),
    ('Asset value net of cash spent', 'Net asset value + cumulative cash: whether the assets bought still cover the cash put in (no debt assumed)'),
    ('Stores per area', '20 general + 5 premium for the Gongju area (2.04 million people, Korea sales P&L 2026-11-17), scaled by area population; '
                        'Gyeonggi and Gangwon areas as in the Integrated Operating Plan (2026-11-17): Paju 5.12M, Hwaseong 6.54M, North Yeoju 3.84M, Pocheon 2.01M'),
    ('Store opening', 'Series B: one third of the area stores open the year after the hub, two thirds the next year, all from the third year (PLACEHOLDER)'),
    ('Store profit', 'Korea sales P&L 2026-11-17: general 85.2 million KRW, premium 862.1 million KRW per store per year before building cost; '
                     'sprouts used in stores are taken out of the simulated wholesale sales so they are not counted twice'),
    ('Store overhead per area', 'Store manager, hygiene 3, central kitchen 8 and running cost: 783.5 million KRW (same P&L); marketing 1% of store revenue'),
    ('Free-range eggs', 'Poultry per unit, run by the production company: 9 houses x 3,500 hens = 31,500 (Gongju concept 2026-11-22, shell code 1), '
                        'site 23,900 pyeong, staff 3 couples 293.5 million KRW (staffing 2026-11-17). PLACEHOLDER: 250 eggs per hen, 300 KRW per egg to Korea, '
                        'Korea margin 45 KRW per egg, feed and rearing 30,000 KRW per hen, capex 3.0 billion KRW per hub'),
    ('Fertilizer plant', 'Production company, per unit (SS 20x20 + CS 16x10): 2,000 t = 100,000 bags of 20 kg x 3,300 KRW, staff 3 (Gongju P&L 2026-11-17); '
                         'other running cost not estimated (PLACEHOLDER 0); capex about 2.0 billion KRW (same file, assumption); site 2,000 pyeong PLACEHOLDER. '
                         'Feedstock per unit: spent coco peat SS about 934 t (12 L x 1,168,000 crates) + CS about 420 t (320 trays a day x 54 L at 90 mm) + poultry litter'),
    ('Scaling by hub size', 'Poultry farm and fertilizer plant (hens, output, staff, capex, site) are multiplied by the hub units: grade A 1, B 2, C 3, D 4 '
                            '(19 units in all); Gongju stays at its design of 31,500 hens and 2,000 t'),
    ('Sales side as a division or a company', 'Division: Saessak Holdings Korea itself owns the store sites, stores, kitchen and logistics center. '
                                              'Separate sales company (Korea 100%): the same assets and results move into it; consolidated figures do not change '
                                              'except one more company running cost, 0.5 billion KRW a year (PLACEHOLDER)'),
    ('Not included', 'Buffet and bread stores (no P&L yet), kimchi sales outside own stores, orchard fruit, corporate tax, debt'),
    ('Net asset value', 'Land (hub sites, Korea plots, store sites) at appreciated value + book value of production and Korea buildings and equipment; no debt assumed'),
    ('Real-estate classes', 'Store property (store sites at appreciated value + store buildings at book); Korea property (sales plot + logistics center, '
                            'central kitchen and bakery at book); hub, poultry and fertilizer sites (land only). Production buildings are not split from '
                            'equipment in the capex basis, so they stay in the operating side'),
    ('Market rent on owned property', 'What the businesses would pay if they rented: store property x 3.48% (Korea Real Estate Board, 2025 investment return, '
                                      'mid-to-large retail, used as a proxy for rental yield); Korea property x 5.3% (CBRE Seoul Figures Q2 2026, Greater Seoul Grade A logistics); '
                                      'sites x 2% land rent (PLACEHOLDER, no basis)'),
    ('Outside tenants', '25% of each store property leased out at the retail yield (PLACEHOLDER, no basis); shown in this section only, not added to group EBITDA'),
    ('Real-estate return', 'Market rent (own use) + outside rent + land appreciation - depreciation of store, kitchen and logistics buildings'),
    ('Operating businesses after rent', 'Group EBITDA - market rent on owned property: what production, eggs and fertilizer, stores and food service earn '
                                        'as if they owned no property. Stores and food service after rent = processing and food-service value-add'),
    ('Sum of the parts', 'Operating businesses after rent x 10 (PLACEHOLDER) + property valued on its rent (rent / yield, outside rent included)'),
    ('EBITDA multiple', '10 x group EBITDA (PLACEHOLDER)'),
    ('Discounted cash flow', 'Pre-tax free cash flow (EBITDA - capex incl. land) after the valuation year, discount rate 10%, '
                             'terminal value on last-year EBITDA - depreciation, growing 2% a year (all PLACEHOLDER)'),
]
