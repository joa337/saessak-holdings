"""Korea downstream and resource loop (FACT-029 to FACT-040, DIM-123).

Store POS sales, store stock, central kitchen and bakery batches, ingredient
purchasing, the Saessak Holdings Korea logistics center (tasks and delivery
waves), poultry houses and eggs, spent substrate and manure, and the fertilizer
plant. With --ai on, the forecasts and decisions of the downstream models go to
FACT-017 and FACT-018.

Generated on its own random stream (seed + 7171), after the production day is
finished, so harvest, sprout sales and the profit and loss model stay the same.
Sprouts reach stores, the kitchen and the bakery through the orders the engine
already writes (own store, internal kitchen and bakery customers); this module
records what happens to them after delivery. Rates are PLACEHOLDER (params.py).
"""
import datetime as dt
import json
import math
from collections import defaultdict

import numpy as np
import pandas as pd

from . import params as P


class Downstream:
    def __init__(self, sim, seed):
        self.sim = sim
        self.rng = np.random.default_rng(seed + 7171)
        M = sim.M; k = sim.k
        self.k = k
        self.n = defaultdict(int)
        # menu and recipes
        self.menu = {r.menu_item_id: dict(key=int(r.iloc[0]), line=r.sales_line, price=float(r.list_price_local), bom=int(r.recipe_bom_key))
                     for _, r in M['DIM-410'].iterrows()}
        self.comp = defaultdict(list)
        for _, r in M['DIM-412'].iterrows():
            self.comp[int(r.bom_key)].append(dict(
                typ=r.component_type, prod=int(r.product_key) if pd.notna(r.product_key) else None,
                mat=int(r.material_key) if pd.notna(r.material_key) else None, qty=float(r.qty_per_output), unit=r.component_unit,
                sprout=bool(r.is_sprout)))
        self.kbom = {}      # kitchen product key -> recipe
        for _, r in M['DIM-411'].iterrows():
            if r.output_type == 'KITCHEN_PRODUCT':
                self.kbom[int(r.output_product_key)] = dict(key=int(r.iloc[0]), id=r.bom_id, site=r.producing_site_type, out=float(r.output_qty),
                                                            unit=r.output_unit, yld=float(r.standard_yield_pct))
        prod = M['DIM-010']
        self.prod_id = dict(zip(prod.iloc[:, 0], prod.product_id))
        self.egg = k['DIM-010']['PRD-EGG']; self.fert = k['DIM-010']['PRD-FERT-20KG']
        self.bread_prod = {p for p, b in self.kbom.items() if b['site'] == 'Bakery'}
        mat = M['DIM-305']
        self.mat_sup = {int(r.iloc[0]): int(r.supplier_key) for _, r in mat.iterrows() if pd.notna(r.supplier_key)}
        self.mat_reg = {int(r.iloc[0]): int(r.regional_material_key) for _, r in mat.iterrows() if pd.notna(r.regional_material_key)}
        self.mat_zone = {int(r.iloc[0]): r.storage_zone for _, r in mat.iterrows()}
        self.mat_id = dict(zip(mat.iloc[:, 0], mat.material_id))
        # stores of open hubs
        self.stores = defaultdict(list)    # hub -> list of store dicts
        cus_of_store = self.cus_of_store = {}
        for sa_id, cl in sim.customers.items():
            for c in cl:
                if c['store'] is not None:
                    cus_of_store[c['store']] = c['key']
        st = M['DIM-608']
        site_id = dict(zip(M['DIM-607'].iloc[:, 0], M['DIM-607'].site_id))
        for _, r in st.iterrows():
            h = f'{r.store_id[4:6]}-01'
            if h in sim.hub_sa:
                self.stores[h].append(dict(key=int(r.iloc[0]), id=r.store_id, typ=r.store_type, bread=bool(r.has_bread_counter),
                                           site=int(r.site_key), cus=cus_of_store.get(int(r.iloc[0]))))
        cus = M['DIM-013']
        self.internal = {}   # customer key -> (hub, 'CK' or 'BK')
        self.farm_cus = {}
        for _, r in cus.iterrows():
            if r.customer_type in ('Internal kitchen', 'Bakery'):
                self.internal[int(r.iloc[0])] = (f'{r.customer_name[-2:]}-01', 'CK' if r.customer_type == 'Internal kitchen' else 'BK')
            elif r.customer_type == 'Farm':
                self.farm_cus[r.customer_id[-2:]] = int(r.iloc[0])
        # poultry houses and flocks
        self.houses = defaultdict(list)    # (hub, ring) -> houses in ring order
        ring_order = [10, 9, 8, 7, 6, 1, 2, 3, 4, 5]
        hh = M['DIM-122']
        tmp = defaultdict(dict)
        for _, r in hh.iterrows():
            h = r.house_id[:5]
            if h in sim.hub_sa:
                ring = int(r.house_id.split('-R')[1].split('-')[0])
                tmp[(h, ring)][int(r.house_no)] = dict(key=int(r.iloc[0]), id=r.house_id, cap=int(r.capacity_birds), site=int(r.site_key))
        for hr, d in tmp.items():
            self.houses[hr] = [d[n] for n in ring_order if n in d]
        self.flocks = []        # DIM-123 rows
        self.flock_in = {}      # house key -> flock dict or None
        self.empty = {}         # (hub, ring) -> index of the empty house in ring order
        self.next_turn = {}     # (hub, ring) -> day offset of next turnover
        # state
        self.ships = defaultdict(list)      # hub -> today's shipments [(customer, product, plid, boxes, ordered)]
        self.ship_rows = defaultdict(list)  # hub -> today's shipment rows [(row number in FACT-012, wave code, stop)]
        self.rng_lc = np.random.default_rng(seed + 9191)   # added logistics center work keeps its own stream, so earlier results stay the same
        self.receipts = defaultdict(list)   # hub -> today's LC receipts [(product, plid, boxes)]
        self.feed_kg = defaultdict(float)   # hub -> expired sprouts sold back as feed today
        self.last_lot = {}                  # (hub, product) -> production LOT key of the latest receipt
        self.plid_lot = {}
        self.sstock = defaultdict(float)    # (store, 'P'/'M', key) -> qty
        self.slast = {}                     # (store, 'P'/'M', key) -> yesterday use
        self.istock = {}                    # (warehouse key, material) -> qty
        self.iavg = {}
        self.iorders = defaultdict(list)    # due day -> [(hub, warehouse code, material, qty)]
        self.lc_egg = defaultdict(float)
        self.pf_bedding = defaultdict(float)
        self.manure = defaultdict(float)    # house key -> kg of manure since placement
        self.fp_in = defaultdict(lambda: [0.0, 0.0, 0.0])   # hub -> [manure+bedding, coco, peat/perlite]
        self.fert_bags = defaultdict(int)
        self.fert_lots = defaultdict(list)    # hub -> [(product LOT, bags)] on hand
        self.shelf = {int(a): int(b) for a, b in zip(M['DIM-010'].product_key, M['DIM-010'].shelf_life_days) if pd.notna(b)}
        self.pos_hist = defaultdict(list)
        self.lines_hist = defaultdict(list)
        self.trip_of = {}                     # (wave code, stop) -> trip of today
        self.retail_packs = defaultdict(int)  # store key -> 10-packs to sell today
        self.waves = M['DIM-415'].set_index('wave_id')
        for (h, ring), hs in sorted(self.houses.items()):
            n = len(hs)
            self.empty[(h, ring)] = n - 1
            off = int(self.rng.integers(0, P.TURNOVER_INTERVAL_DAYS))
            for i in range(n - 1):     # position 0 oldest
                age_days = P.FLOCK_PLACE_AGE_W * 7 + (n - 2 - i) * P.TURNOVER_INTERVAL_DAYS + (P.TURNOVER_INTERVAL_DAYS - off)
                self._place(hs[i], h, -age_days + P.FLOCK_PLACE_AGE_W * 7, 'Laying')
            self.next_turn[(h, ring)] = off

    # ------------------------------------------------------------------ hooks from the engine
    def on_receipt(self, h, prod, plid, boxes, lot_key):
        self.receipts[h].append((prod, plid, boxes))
        if lot_key:
            self.last_lot[(h, prod)] = lot_key
            self.plid_lot[plid] = lot_key

    def on_ship(self, h, cus, prod, plid, boxes, ordered):
        self.ships[h].append((cus, prod, plid, boxes, ordered))

    def on_feed(self, h, kg):
        self.feed_kg[h] += kg

    # ------------------------------------------------------------------ helpers
    def _place(self, house, h, place_t, status):
        self.n['flock'] += 1
        f = dict(flock_key=self.n['flock'], flock_id=f"FL-{house['id']}-{self.n['flock']:05d}", site_key=house['site'], breed='Brown layer (PLACEHOLDER)',
                 hatch_date=self.sim.date(place_t - P.FLOCK_PLACE_AGE_W * 7).isoformat(), placement_date=self.sim.date(place_t).isoformat(),
                 placed_birds=house['cap'], planned_depletion_date=self.sim.date(place_t + 9 * P.TURNOVER_INTERVAL_DAYS).isoformat(),
                 flock_status=status, _birds=house['cap'], _hatch_t=place_t - P.FLOCK_PLACE_AGE_W * 7, _house=house['key'])
        self.flocks.append(f)
        self.flock_in[house['key']] = f
        self.manure[house['key']] = 0.0
        return f

    def _lay_rate(self, age_w):
        if age_w < 20:
            return 0.0
        if age_w < 26:
            return P.LAY_PEAK * (age_w - 19) / 7
        return max(0.6, P.LAY_PEAK - 0.004 * (age_w - 26))

    def _id(self, tag, h, dk):
        self.n[tag] += 1
        return f'{tag}-{h[:2]}-{dk}-{self.n[tag]:06d}'

    def _ai(self, model_id, to):
        mk = self.k['DIM-501'][model_id]
        return mk, self.sim.exec_key(mk, to)

    def _decision(self, T, to, h, code, model_id, value, payload, ref, approval='Auto-approved (simulation)', target='COST'):
        mk, ek = self._ai(model_id, to)
        did = self._id('DEC', h, self.sim.dkey(to)).replace('DEC-', f'DEC-{code}-')
        T['FACT-018'].add(date_key=self.sim.dkey(to), decision_ts=self.sim.ts(to, 1, 0), decision_id=did, run_key=ek, model_key=mk,
                          decision_type_key=self.k['DIM-504'][code], optimization_target_key=self.k['DIM-503'][target],
                          location_key=self.k['DIM-002'][h], decision_value=round(float(value), 2), decision_payload=json.dumps(payload),
                          approval_status=approval, execution_ref=ref)
        return did

    def _predict(self, T, to, h, code, model_id, value, hist, sa=None, horizon=1):
        mk, ek = self._ai(model_id, to)
        sd = float(np.std(hist[-14:]) / max(1e-6, np.mean(hist[-14:]))) if len(hist) >= 5 else 0.3
        band = 'HIGH' if sd < 0.1 else 'MED' if sd < 0.2 else 'LOW'
        T['FACT-017'].add(date_key=self.sim.dkey(to + horizon), run_key=ek, model_key=mk, prediction_type_key=self.k['DIM-502'][code],
                          confidence_band_key=self.k['DIM-505'][band], location_key=self.k['DIM-002'][h],
                          market_key=self.k['DIM-408'].get(f'MKT-{sa}') if sa else None, predicted_value=round(value, 2),
                          lower_bound=round(value * (1 - 1.64 * sd), 2), upper_bound=round(value * (1 + 1.64 * sd), 2), horizon_days=horizon,
                          feature_snapshot_id=f'FS-{code}-{h[:2]}-{self.sim.dkey(to)}')

    # ------------------------------------------------------------------ day
    def end_of_day(self, t, to, write, harvested):
        sim = self.sim
        if not write:
            self.ships.clear(); self.ship_rows.clear(); self.receipts.clear(); self.feed_kg.clear()
            return
        T = sim.T; k = self.k; rng = self.rng
        dk = sim.dkey(to); d = sim.date(to); wd = d.weekday()
        ramp = getattr(sim, 'area_ramp', None)
        for h in sim.hubs:
            hc = h[:2]; sa = sim.hub_sa[h]; hk = k['DIM-002'][h]
            f_area = (ramp.get(sa, 0.0) if ramp is not None else 1.0) * sim.demand_factor(sa, to)
            # ---------- store POS (FACT-033) ----------
            need = defaultdict(float)            # (store, 'P'/'M', key) -> qty used today
            covers_hub = 0.0
            for s in self.stores[h]:
                sold = {}
                noise = math.exp(rng.normal(-P.POS_CV ** 2 / 2, P.POS_CV))
                meals = P.POS_MEAL_RECEIPTS[s['typ']] * P.POS_WEEKDAY[wd] * f_area * noise
                covers_hub += meals
                for mid, u in P.POS_MENU_MIX[s['typ']].items():
                    sold[mid] = ('MEAL', meals, meals * u)
                if s['bread']:
                    br = P.POS_BREAD_RECEIPTS * P.POS_WEEKDAY[wd] * f_area * noise
                    for mid, u in P.POS_MENU_MIX['Bread'].items():
                        if mid in sold:
                            sold[mid] = ('MEAL', sold[mid][1], sold[mid][2] + br * u)
                        else:
                            sold[mid] = ('BREAD', br, br * u)
                if s['typ'] == 'Premium' and wd >= 4:
                    for mid in ('MN-BF-HANWOO', 'MN-BF-SASHIMI', 'MN-BF-VEGAN'):
                        sold[mid] = ('BUFFET', P.POS_BUFFET_COVERS * f_area, P.POS_BUFFET_COVERS * f_area)
                if self.retail_packs.get(s['key']):
                    sold['MN-EGG-RETAIL'] = ('RETAIL', self.retail_packs[s['key']], self.retail_packs[s['key']])
                for mid, (kind, rec, units) in sold.items():
                    mi = self.menu[mid]
                    n_units = int(rng.poisson(units)) if kind not in ('RETAIL',) else int(units)
                    if n_units <= 0:
                        continue
                    for c in self.comp[mi['bom']]:
                        need[(s['key'], 'P' if c['typ'] == 'PRODUCT' else 'M', c['prod'] or c['mat'])] += c['qty'] * n_units
                    parts = (P.POS_DAY_PARTS['BREAD'] if kind in ('BREAD', 'RETAIL') else {'DINNER': 1.0} if kind == 'BUFFET' else P.POS_DAY_PARTS['MEAL'])
                    pays = {'PREPAID': 1.0} if kind == 'BUFFET' else P.POS_PAYMENT
                    chan = 'RESERVATION' if kind == 'BUFFET' else 'TAKEOUT' if kind in ('BREAD', 'RETAIL') else 'DINE_IN'
                    split = rng.multinomial(n_units, [a * b for a in parts.values() for b in pays.values()])
                    i = 0
                    for dp in parts:
                        for pt in pays:
                            q = int(split[i]); i += 1
                            if q == 0:
                                continue
                            gross = q * mi['price']
                            T['FACT-033'].add(date_key=dk, store_key=s['key'], menu_item_key=mi['key'], legal_entity_key=k['DIM-606']['ENT-KR'],
                                              day_part=dp, order_channel=chan, payment_type=pt, receipts=q, items_sold=q,
                                              sale_basis='CONSIGNMENT' if mid == 'MN-EGG-RETAIL' else 'OWN', gross_amount_local=gross, discount_local=0, net_amount_local=gross,
                                              net_amount_usd=round(gross / P.FX_KRW_PER_USD, 2))
                            if mid == 'MN-EGG-RETAIL':   # sold unprocessed, for the poultry farm
                                sim.settle[(hc, 'CONS', self.egg)] += np.array([0, q * 10 * P.EGG_KG, gross])
                self.retail_packs[s['key']] = 0
            self.pos_hist[(h, 'covers')].append(covers_hub)
            if sim.ai and len(self.pos_hist[(h, 'covers')]) >= 7:
                hist = self.pos_hist[(h, 'covers')]
                same = hist[-7::-7][:4]
                self._predict(T, to, h, 'POS_DEMAND', 'MDL-POS-v0.1', float(np.mean(same)), hist, sa=sa, horizon=7)

            # ---------- store stock (FACT-034) and deliveries from the logistics center (FACT-012) ----------
            delivered_sprout = defaultdict(float)
            for cus, prod, plid, b, o in self.ships[h]:
                for s in self.stores[h]:
                    if s['cus'] == cus:
                        delivered_sprout[(s['key'], prod)] += b * 5.0
            fresh_lines = []; bread_lines = []; returned = 0.0
            keys = set(need) | {(s, 'P', p) for (s, p) in delivered_sprout} | {x for x in self.sstock if x[0] in {s['key'] for s in self.stores[h]}}
            for key in sorted(keys, key=lambda x: (x[0], x[1], x[2] or 0)):
                s_key, typ, item = key
                op = self.sstock[key]
                is_sprout = typ == 'P' and item not in self.kbom and item != self.egg
                if is_sprout:
                    dl = delivered_sprout.get((s_key, item), 0.0)
                else:
                    dl = self.slast.get(key, need.get(key, 0.0))
                    if dl > 0 and typ == 'P':
                        (bread_lines if item in self.bread_prod else fresh_lines).append((s_key, item, dl))
                avail = op + dl
                used = min(need.get(key, 0.0), avail)
                waste = min(avail - used, used * P.STORE_WASTE_FRAC)
                ret = max(0.0, avail - used - waste - need.get(key, 0.0)) if is_sprout else 0.0
                book = avail - used - waste - ret
                var = float(rng.normal(0, 0.005 * max(book, 1.0))) if book > 0 else 0.0
                close = max(0.0, book + var)
                returned += ret
                if ret > 0.0005:
                    lcs = k['DIM-607'][f"SITE-{h.replace('-', '')}-LC"]
                    T['FACT-054'].add(date_key=dk, event_ts=sim.ts(to, 15), return_id=self._id('RTN', h, dk), location_key=hk, product_key=item, return_reason='LEFTOVER',
                                      return_result='FEED', quantity_kg=round(ret, 3), counter_party_key=sim.parties.store[s_key])
                unit = 'kg'
                if typ == 'P' and item in self.kbom:
                    unit = self.kbom[item]['unit']
                elif typ == 'P' and item == self.egg:
                    unit = 'each'
                if op or dl or used:
                    T['FACT-034'].add(date_key=dk, store_key=s_key, product_key=item if typ == 'P' else None, material_key=item if typ == 'M' else None,
                                      opening_qty=round(op, 3), delivered_qty=round(dl, 3), used_qty=round(used, 3), waste_qty=round(waste, 3),
                                      returned_feed_qty=round(ret, 3), closing_qty=round(close, 3), unit=unit, count_variance=round(close - book, 3))
                self.sstock[key] = close
                self.slast[key] = need.get(key, 0.0)
            # ---------- kitchen and bakery batches (FACT-031, FACT-032) ----------
            kneed = defaultdict(float)
            mat_use = defaultdict(float)        # (warehouse code, material) -> qty
            egg_use = 0.0
            for (s_key, typ, item), q in need.items():
                if typ == 'P' and item in self.kbom:
                    kneed[item] += q
                elif typ == 'P' and item == self.egg:
                    egg_use += q
                elif typ == 'M':
                    mat_use[('LC-ING', item)] += q
            int_lot = {}
            for cus, prod, plid, b, o in self.ships[h]:
                if cus in self.internal:
                    int_lot[prod] = self.plid_lot.get(plid, int_lot.get(prod))
            flocks_h = [f for f in self.flocks if f['flock_status'] == 'Laying' and f['flock_id'][3:8] == h]
            kplan_total = 0.0
            for prod, q in sorted(kneed.items()):
                b = self.kbom[prod]
                code = 'CK' if b['site'] == 'Central kitchen' else 'BK'
                site = k['DIM-607'][f"SITE-{h.replace('-', '')}-{code}"]
                plan = q
                made = max(0.0, plan * (1 + rng.normal(0, P.KITCHEN_YIELD_SD)))
                kplan_total += plan
                bid = self._id('KB', h, dk)
                opk = 'BAKE' if code == 'BK' else 'KIMCHI' if self.prod_id[prod].startswith('PRD-KIM') else 'SAUCE'
                T['FACT-031'].add(date_key=dk, start_ts=sim.ts(to, 13), end_ts=sim.ts(to, 17), batch_id=bid, site_key=site, bom_key=b['key'],
                                  product_key=prod, processing_operation_key=k['DIM-401'][opk], planned_qty=round(plan, 3), produced_qty=round(made, 3),
                                  unit=b['unit'], yield_pct=round(100 * made / plan, 1) if plan else None, waste_qty=round(max(0.0, plan - made) * 0.5, 3),
                                  staff_count=4 if code == 'CK' else 3)
                runs = made / b['out']
                for c in self.comp[b['key']]:
                    std = c['qty'] * runs
                    act = std * (1 + rng.normal(0, 0.03))
                    lot = int_lot.get(c['prod'], self.last_lot.get((h, c['prod']))) if c['sprout'] else None
                    fl = flocks_h[int(rng.integers(len(flocks_h)))]['flock_key'] if (c['prod'] == self.egg and flocks_h) else None
                    T['FACT-032'].add(date_key=dk, batch_id=bid, bom_key=b['key'], site_key=site, product_key=c['prod'], material_key=c['mat'],
                                      lot_key=lot, flock_key=fl, standard_qty=round(std, 4), actual_qty=round(act, 4), unit=c['unit'],
                                      variance_pct=round(100 * (act - std) / std, 1) if std else None)
                    if c['mat']:
                        mat_use[(code, c['mat'])] += act
                    elif c['prod'] == self.egg:
                        egg_use += act
            if sim.ai and kplan_total:
                self._decision(T, to, h, 'KITCH_PLAN', 'MDL-POS-v0.1', kplan_total, dict(products=len(kneed), basis='POS use x recipe'), f'KB-{hc}-{dk}',
                               approval='Approved', target='LOSTSALES')

            # ---------- ingredient stock and purchasing (FACT-030, FACT-029) ----------
            due = [x for x in self.iorders.get(t, []) if x[0] == h]
            self.iorders[t] = [x for x in self.iorders.get(t, []) if x[0] != h]
            got = defaultdict(float)
            for (hh, code, m_, q) in due:
                wk = k['DIM-403'][f'WH-{hc}-{code}']
                site = k['DIM-607'][f"SITE-{h.replace('-', '')}-{'LC' if code.startswith('LC') else code[:2]}"]
                rid = self._id('PR', h, dk)
                chilled = self.mat_zone.get(m_) in ('MEAT', 'SEAFOOD', 'CHILLED', 'FROZEN')
                T['FACT-029'].add(date_key=dk, receipt_ts=sim.ts(to, 10), receipt_id=rid, line_no=1, legal_entity_key=k['DIM-606']['ENT-KR'],
                                  site_key=site, warehouse_key=wk, supplier_key=self.mat_sup.get(m_), material_key=m_, regional_material_key=self.mat_reg.get(m_),
                                  supplier_lot_no=f'S{int(rng.integers(100000, 999999))}', received_qty=round(q, 3), unit='kg',
                                  currency_code='KRW', receipt_temp_c=round(float(rng.normal(3, 0.7)), 1) if chilled else None,
                                  inspection_result='PASS' if rng.random() > 0.005 else 'REJECTED')
                got[(code, m_)] += q
            for (code, m_), q in sorted(set(mat_use.items()) | {((c, m), 0.0) for (c, m) in got if (c, m) not in mat_use}):
                wk = k['DIM-403'][f'WH-{hc}-{code}']
                site = k['DIM-607'][f"SITE-{h.replace('-', '')}-{'LC' if code.startswith('LC') else code[:2]}"]
                key = (wk, m_)
                if key not in self.istock:
                    self.istock[key] = q * P.ING_ORDER_UP_TO_DAYS; self.iavg[key] = q
                op = self.istock[key]; rc = got.get((code, m_), 0.0)
                iss = min(q, op + rc); wst = (op + rc - iss) * P.ING_WASTE_FRAC
                cl = op + rc - iss - wst
                self.iavg[key] = 0.8 * self.iavg[key] + 0.2 * q
                T['FACT-030'].add(date_key=dk, site_key=site, warehouse_key=wk, material_key=m_, opening_qty=round(op, 3), received_qty=round(rc, 3),
                                  issued_qty=round(iss, 3), waste_qty=round(wst, 3), closing_qty=round(cl, 3), unit='kg',
                                  days_of_cover=round(cl / self.iavg[key], 1) if self.iavg[key] else None)
                self.istock[key] = cl
                pending = sum(x[3] for tt, lst in self.iorders.items() for x in lst if x[0] == h and x[1] == code and x[2] == m_)
                if cl + pending < P.ING_REORDER_COVER_DAYS * self.iavg[key]:
                    qty = P.ING_ORDER_UP_TO_DAYS * self.iavg[key] - cl - pending
                    self.iorders[t + 1].append((h, code, m_, qty))
                    if sim.ai:
                        self._decision(T, to, h, 'PO_REORDER', 'MDL-INGR-v0.1', qty, dict(material=self.mat_id[m_], warehouse=f'WH-{hc}-{code}',
                                       cover_days=round(cl / self.iavg[key], 1) if self.iavg[key] else None), f'PO-{hc}-{dk}', approval='Approved')
            ing_lines = [(code, m_, q) for (code, m_), q in mat_use.items() if code == 'LC-ING']

            # ---------- poultry houses, eggs (FACT-035, FACT-036, FACT-020) ----------
            housed = d.month in P.HOUSED_MONTHS
            eggs = 0; floor = 0
            sprout_feed = self.feed_kg.get(h, 0.0) + returned
            nb = max(1, sum(f['_birds'] for f in self.flocks if f['flock_status'] == 'Laying' and f['flock_id'][3:8] == h))
            for (hub, ring), hs in sorted(self.houses.items()):
                if hub != h:
                    continue
                if to >= self.next_turn[(h, ring)]:
                    self._turnover(T, to, h, ring, hs)
                for x in hs:
                    f = self.flock_in.get(x['key'])
                    if not f:
                        continue
                    age_w = (to - f['_hatch_t']) / 7
                    b0 = f['_birds']
                    mort = int(rng.poisson(b0 * P.MORTALITY_PER_DAY))
                    b1 = b0 - mort
                    e = int(rng.poisson(b1 * self._lay_rate(age_w)))
                    fe = int(rng.binomial(e, 0.015))
                    eggs += e; floor += fe
                    sf = sprout_feed * b1 / nb
                    t_out = sim.t_out[h][t] if hasattr(sim, 't_out') else 15.0
                    T['FACT-035'].add(date_key=dk, house_key=x['key'], flock_key=f['flock_key'], location_key=hk, birds_start=b0, mortality=mort, culled=0,
                                      birds_end=b1, eggs_collected=e - fe, floor_eggs=fe, feed_kg=round(max(0.0, b1 * P.FEED_KG_PER_BIRD - sf * 0.15), 1),
                                      sprout_feed_kg=round(sf, 1), water_l=round(b1 * P.WATER_L_PER_BIRD, 1),
                                      range_hours=0.0 if housed else P.RANGE_HOURS, house_temp_avg_c=round(0.5 * float(t_out) + 9 + rng.normal(0, 0.5), 1),
                                      range_status='HOUSED' if housed else 'FREE_RANGE')
                    f['_birds'] = b1
                    self.manure[x['key']] += b1 * P.MANURE_KG_PER_BIRD_DAY
            if sprout_feed:
                self.n['RT'] += 1
                T['FACT-037'].add(date_key=dk, transfer_ts=sim.ts(to, 15), transfer_id=f"RT-{hc}-{dk}-{self.n['RT']:05d}",
                                  from_site_key=k['DIM-607'][f"SITE-{h.replace('-', '')}-LC"], to_site_key=k['DIM-607'][f"SITE-{h.replace('-', '')}-PF"],
                                  location_key=hk, residue_type='LEFTOVER_SPROUT', purpose='FEED', weight_kg=round(sprout_feed, 1))
            if eggs:
                rej = floor + int(rng.binomial(eggs - floor, 0.02))
                to_kr = eggs - rej
                pf = k['DIM-607'][f"SITE-{h.replace('-', '')}-PF"]; lc = k['DIM-607'][f"SITE-{h.replace('-', '')}-LC"]
                T['FACT-036'].add(date_key=dk, egg_lot_id=f'EG-{hc}-{dk}', site_key=pf, location_key=hk, product_key=self.egg, eggs_graded=eggs,
                                  eggs_grade_a=to_kr, eggs_rejected=rej, eggs_to_korea=to_kr, shell_code='1',
                                  range_label='Housed (avian influenza special period)' if housed else None)
                pr_local, _ = sim.price[(self.egg, 'Intercompany')]
                eid = f'EG-{hc}-{dk}'
                elk = sim.add_product_lot(eid, 'EGG', h, self.egg, to, to_kr, to_kr * P.EGG_KG, life=self.shelf.get(self.egg), released=(13, 0))
                wl = k['DIM-403'][f'WH-{hc}-LC']
                T['FACT-011'].add(date_key=dk, event_ts=sim.ts(to, 14), warehouse_key=wl, legal_entity_key=k['DIM-606'][f'ENT-APC-{hc}'], product_key=self.egg,
                                  product_lot_id=eid, product_lot_key=elk, movement_type='RECEIPT', quantity_kg=round(to_kr * P.EGG_KG, 1),
                                  storage_location_key=k['DIM-414'][f'WH-{hc}-LC-STORE-EGG'])
                self.lc_egg[h] += to_kr
                self.receipts[h].append((self.egg, f'EG-{hc}-{dk}', to_kr / 360))   # 360 eggs per case
                # eggs used tomorrow by stores and the bakery; what is left over becomes 10-packs at stores
                left = self.lc_egg[h] - egg_use
                issue = min(self.lc_egg[h], egg_use)
                if issue:   # eggs cooked by stores and bakery are bought when they leave the logistics center
                    sim.settle[(hc, 'EGG', self.egg)] += np.array([0, issue * P.EGG_KG, pr_local * issue])
                packs_total = 0
                for s in self.stores[h]:
                    p = int(min(P.EGG_RETAIL_MAX_PACKS_PER_STORE, max(0.0, left) // 10 // max(1, len(self.stores[h]))))
                    self.retail_packs[s['key']] = p; packs_total += p
                issue += packs_total * 10
                other = max(0.0, self.lc_egg[h] - issue)
                if other > 0:
                    sim.add_ic(T, to, 'RETURN', hc, self.egg, 0, other * P.EGG_KG, 0.0, 'ENT-KR', f'ENT-APC-{hc}', f'{hc}01-LC', f'{hc}01-PF')
                for mv, q in (('ISSUE', issue), ('ADJUST', other)):
                    if q > 0:
                        T['FACT-011'].add(date_key=dk, event_ts=sim.ts(to, 20), warehouse_key=wl, legal_entity_key=k['DIM-606'][f'ENT-APC-{hc}'], product_key=self.egg,
                                          product_lot_id=eid, product_lot_key=elk, movement_type=mv, quantity_kg=round(q * P.EGG_KG, 1), storage_location_key=k['DIM-414'][f'WH-{hc}-LC-STORE-EGG'])
                T['FACT-011'].add(date_key=dk, event_ts=sim.ts(to, 23), warehouse_key=wl, legal_entity_key=k['DIM-606'][f'ENT-APC-{hc}'], product_key=self.egg,
                                  movement_type='SNAPSHOT', quantity_kg=0.0, storage_location_key=k['DIM-414'][f'WH-{hc}-LC-STORE-EGG'])
                self.lc_egg[h] = 0.0
                if sim.ai:
                    self.pos_hist[(h, 'eggs')].append(eggs)
                    self._predict(T, to, h, 'EGG_LAY', 'MDL-EGG-v0.1', float(np.mean(self.pos_hist[(h, 'eggs')][-7:])), self.pos_hist[(h, 'eggs')], horizon=7)

            # ---------- spent substrate and fertilizer (FACT-037, FACT-038) ----------
            ss_cr = sum(c for m, lot, c in harvested if m['hub'] == h and m['profile'] == 'MICRO')
            cs_cr = sum(c for m, lot, c in harvested if m['hub'] == h and m['profile'] != 'MICRO')
            big = max(((lot['key'], c) for m, lot, c in harvested if m['hub'] == h), key=lambda x: x[1], default=(None, 0))[0]
            coco = ss_cr * P.SPENT_COCO_KG_PER_SS_CRATE
            peat = cs_cr * P.SPENT_PEAT_KG_PER_CS_CRATE
            n_houses = sum(len(hs) for hr, hs in self.houses.items() if hr[0] == h)
            to_pf = min(coco, max(0.0, 2 * P.BEDDING_KG_PER_HOUSE - self.pf_bedding[h])) if n_houses else 0.0
            self.pf_bedding[h] += to_pf
            prod_site = k['DIM-607'][f"SITE-{h.replace('-', '')}-PROD"]
            fp = k['DIM-607'][f"SITE-{h.replace('-', '')}-FP"]; pf = k['DIM-607'][f"SITE-{h.replace('-', '')}-PF"]
            for typ, purpose, to_site, kg, cr in (('SPENT_COCO', 'BEDDING', pf, to_pf, ss_cr * to_pf / coco if coco else 0),
                                                  ('SPENT_COCO', 'FERTILIZER_INPUT', fp, coco - to_pf, ss_cr * (coco - to_pf) / coco if coco else 0),
                                                  ('SPENT_PEAT_PERLITE', 'FERTILIZER_INPUT', fp, peat, cs_cr)):
                if kg > 0:
                    self.n['RT'] += 1
                    T['FACT-037'].add(date_key=dk, transfer_ts=sim.ts(to, 16), transfer_id=f"RT-{hc}-{dk}-{self.n['RT']:05d}", from_site_key=prod_site,
                                      to_site_key=to_site, location_key=hk, residue_type=typ, purpose=purpose, lot_key=big, weight_kg=round(kg, 1),
                                      crate_count=int(round(cr)))
            self.fp_in[h][1] += coco - to_pf; self.fp_in[h][2] += peat
            tot = sum(self.fp_in[h])
            units = max(1, n_houses // 10)
            cap = P.FERT_CAP_T_PER_UNIT_YEAR * 1000 * units / 365
            if tot >= P.FERT_MIN_BATCH_KG:
                out = min(tot * P.FERT_YIELD, cap)
                use = out / P.FERT_YIELD / tot
                mb, sc, pp = (x * use for x in self.fp_in[h])
                self.fp_in[h] = [x * (1 - use) for x in self.fp_in[h]]
                bags = int(out // 20)
                fid = f'FB-{hc}-{dk}'
                T['FACT-038'].add(date_key=dk, start_ts=sim.ts(to, 8), fert_batch_id=fid, site_key=fp, location_key=hk, product_key=self.fert,
                                  manure_bedding_kg=round(mb, 1), spent_coco_kg=round(sc, 1), spent_peat_perlite_kg=round(pp, 1), output_kg=round(out, 1),
                                  bags_20kg=bags, moisture_pct=round(float(rng.normal(30, 2)), 1), nitrogen_pct=round(float(rng.normal(1.5, 0.15)), 2),
                                  quality_result='PASS' if rng.random() > 0.02 else 'HOLD')
                T['FACT-011'].add(date_key=dk, event_ts=sim.ts(to, 17), warehouse_key=k['DIM-403'][f'WH-{hc}-FERT'], legal_entity_key=k['DIM-606'][f'ENT-APC-{hc}'],
                                  product_key=self.fert, product_lot_id=fid, product_lot_key=sim.add_product_lot(fid, 'FERTILIZER', h, self.fert, to, bags, bags * 20.0, released=(17, 0)), movement_type='RECEIPT', quantity_boxes=bags, quantity_kg=bags * 20.0)
                self.fert_bags[h] += bags; self.fert_lots[h].append((fid, bags))
                if sim.ai:
                    self._decision(T, to, h, 'FERT_BATCH', 'MDL-FERT-v0.1', out, dict(inputs_kg=round(tot, 1), cap_kg=round(cap, 1)), fid, approval='Approved',
                                   target='OUTPUT')
            if wd == 0 and self.fert_bags[h] and h[:2] in self.farm_cus:
                pr_local, pr_key = sim.price[(self.fert, 'Customer')]
                cus = self.farm_cus[h[:2]]
                lots_ = self.fert_lots.pop(h); self.fert_bags[h] = 0
                self.n['FINV'] += 1
                for ln, (fid, bags) in enumerate(lots_, 1):       # one line per batch, so each batch can be traced and settled
                    plk = sim.pl_key[fid]; amt = pr_local * bags; sid = f"FSHP-{hc}-{dk}-{self.n['FINV']:03d}-{ln:02d}"
                    T['FACT-014'].add(date_key=dk, event_ts=sim.ts(to, 11), sales_doc_id=f"FINV-{hc}-{dk}-{self.n['FINV']:03d}", line_no=ln,
                                      legal_entity_key=k['DIM-606']['ENT-KR'], sale_basis='CONSIGNMENT', consignor_entity_key=k['DIM-606'][f'ENT-APC-{hc}'], customer_key=cus,
                                      product_key=self.fert, product_lot_key=plk, shipment_id=sid, sales_channel_key=k['DIM-406']['FARM'],
                                      location_key=hk, price_key=pr_key, quantity=bags, unit_price_local=pr_local, currency_code='KRW', sales_amount_local=amt,
                                      fx_rate_to_usd=1 / P.FX_KRW_PER_USD, sales_amount_usd=round(amt / P.FX_KRW_PER_USD, 2), returned_qty=0)
                    sim.settle[(hc, 'CONS', self.fert)] += np.array([bags, bags * 20.0, amt])
                    T['FACT-012'].add(date_key=dk, shipment_id=sid, line_no=1, from_warehouse_key=k['DIM-403'][f'WH-{hc}-FERT'],
                                      customer_key=cus, distribution_channel_key=k['DIM-405']['DIRECT'], product_key=self.fert, product_lot_key=plk, dispatch_ts=sim.ts(to, 9),
                                      arrival_ts=sim.ts(to, 11), boxes=bags, weight_kg=bags * 20.0, transit_min=120)
                    T['FACT-011'].add(date_key=dk, event_ts=sim.ts(to, 9), warehouse_key=k['DIM-403'][f'WH-{hc}-FERT'], legal_entity_key=k['DIM-606'][f'ENT-APC-{hc}'],
                                      product_key=self.fert, product_lot_id=fid, product_lot_key=plk, movement_type='ISSUE', quantity_boxes=bags, quantity_kg=bags * 20.0)

            for fid, bags in self.fert_lots.get(h) or [(None, 0)]:
                T['FACT-011'].add(date_key=dk, event_ts=sim.ts(to, 23), warehouse_key=k['DIM-403'][f'WH-{hc}-FERT'], legal_entity_key=k['DIM-606'][f'ENT-APC-{hc}'],
                                  product_key=self.fert, product_lot_id=fid, product_lot_key=sim.pl_key.get(fid), movement_type='SNAPSHOT', quantity_boxes=bags, quantity_kg=bags * 20.0)
            # ---------- logistics center: tasks and waves (FACT-039, FACT-040, FACT-012) ----------
            self._logistics(T, t, to, h, fresh_lines, bread_lines, ing_lines)
        self.ships.clear(); self.ship_rows.clear(); self.receipts.clear(); self.feed_kg.clear()

    # ------------------------------------------------------------------ poultry turnover
    def _turnover(self, T, to, h, ring, hs):
        sim = self.sim; k = self.k; dk = sim.dkey(to)
        e = self.empty[(h, ring)]
        old_i = (e + 1) % len(hs)          # the oldest flock sits next to the empty house in ring order
        old = hs[old_i]; f = self.flock_in.get(old['key'])
        new = hs[e]
        self._place(new, h, to, 'Laying')
        self.pf_bedding[h] = max(0.0, self.pf_bedding[h] - P.BEDDING_KG_PER_HOUSE)
        if f:
            f['flock_status'] = 'Depleted'
            T['FACT-035'].add(date_key=dk, house_key=old['key'], flock_key=f['flock_key'], location_key=k['DIM-002'][h], birds_start=f['_birds'],
                              mortality=0, culled=f['_birds'], birds_end=0, eggs_collected=0, floor_eggs=0, feed_kg=0.0, sprout_feed_kg=0.0, water_l=0.0,
                              range_hours=0.0, range_status='HOUSED')
            f['_birds'] = 0
            self.flock_in[old['key']] = None
            kg = self.manure[old['key']] + P.BEDDING_KG_PER_HOUSE
            self.fp_in[h][0] += kg
            self.n['RT'] += 1
            T['FACT-037'].add(date_key=dk, transfer_ts=sim.ts(to, 9), transfer_id=f"RT-{h[:2]}-{dk}-{self.n['RT']:05d}",
                              from_site_key=old['site'], to_site_key=k['DIM-607'][f"SITE-{h.replace('-', '')}-FP"], location_key=k['DIM-002'][h],
                              residue_type='MANURE_BEDDING', purpose='FERTILIZER_INPUT', house_key=old['key'], weight_kg=round(kg, 1))
            self.n['SAN'] += 1
            T['FACT-026'].add(date_key=dk, sanitation_event_id=f"SAN-PH-{h[:2]}-{dk}-{self.n['SAN']:04d}", start_ts=sim.ts(to, 8), end_ts=sim.ts(to + 2, 8),
                              target_type='HOUSE', method_key=k['DIM-117']['HS-HOUSE'], location_key=k['DIM-002'][h], item_id=old['id'], item_count=1,
                              result_code='DONE')
            if sim.ai:
                self._decision(T, to, h, 'FLOCK_RANGE', 'MDL-EGG-v0.1', 1, dict(house_out=old['id'], house_in=new['id']), f['flock_id'], approval='Approved',
                               target='OUTPUT')
        self.empty[(h, ring)] = old_i
        self.next_turn[(h, ring)] = to + P.TURNOVER_INTERVAL_DAYS

    # ------------------------------------------------------------------ logistics center
    def _logistics(self, T, t, to, h, fresh_lines, bread_lines, ing_lines):
        sim = self.sim; k = self.k; rng = self.rng; dk = sim.dkey(to); hc = h[:2]
        loc = lambda wh, code: k['DIM-414'][f'WH-{hc}-{wh}-{code}']
        amrs = [v for kk, v in k['DIM-015'].items() if kk.startswith(f'EQ-{hc}-LC-AMR-')]
        org = k['DIM-011'].get(f'ORG-{hc}-LCOP')
        emp = sim.M['DIM-014']
        people = [int(x) for x in emp.loc[emp.org_unit_key == org].iloc[:, 0]] if org else []
        person = lambda g: people[int(g.integers(len(people)))] if people else None
        store_site = {s['key']: s['site'] for s in self.stores[h]}

        def handling_units(prod, mat, qty, unit):
            # boxes stay boxes; other goods are handled in cases (PLACEHOLDER case sizes)
            if unit == 'box':
                return qty
            if prod == self.egg:
                return qty / 30           # 30-egg trays
            if prod in self.bread_prod:
                return qty / 20           # bread trays of 20 loaves
            return qty / 5                # 5 kg tubs and ingredient cases

        def task(wh, typ, frm, to_loc, qty, unit, exe, start_min, prod=None, mat=None, lot=None, site=None, cus=None, wave=None, dec=None, temp=3.0, base_day=to, rng=rng):
            rate = P.LC_PICK_MIN_PER_UNIT['AMR' if exe == 'AMR' else 'PERSON']
            hu = handling_units(prod, mat, qty, unit)
            dur = max(0.5, hu * rate * (1 + rng.normal(0, 0.1))) if typ in ('PICK', 'PUTAWAY', 'RECEIVE') else max(1.0, (P.LC_STAGE_MIN_PER_STOP if typ == 'STAGE' else 15) + 0.01 * qty)
            s0 = dt.datetime.combine(sim.date(base_day), dt.time()) + dt.timedelta(minutes=start_min)
            e0 = s0 + dt.timedelta(minutes=dur)
            blocked = exe == 'AMR' and rng.random() < 0.002
            T['FACT-039'].add(date_key=int(s0.strftime('%Y%m%d')), task_id=self._id('LCT', h, dk), warehouse_key=k['DIM-403'][f'WH-{hc}-{wh}'],
                              from_location_key=frm, to_location_key=to_loc, wave_key=wave, task_type=typ, product_key=prod, material_key=mat, lot_key=lot,
                              to_site_key=site, customer_key=cus, executor_type=exe, equipment_key=amrs[int(rng.integers(len(amrs)))] if exe == 'AMR' and amrs else None,
                              employee_key=person(rng), decision_id=dec, start_ts=s0.strftime('%Y-%m-%dT%H:%M:%SZ'), end_ts=e0.strftime('%Y-%m-%dT%H:%M:%SZ'),
                              quantity=round(qty, 3), unit=unit, duration_min=round(dur, 2), zone_temp_c=round(float(rng.normal(temp, 0.4)), 2),
                              result_code='BLOCKED' if blocked else 'OK')
            return dur

        # receipts from production (sprouts), the kitchen and the poultry farm, put away by AMR
        tmin = 5 * 60 + 40          # as the stock receipts of FACT-011
        for prod, plid, boxes in self.receipts[h]:
            lot = self.plid_lot.get(plid)
            zone = 'STORE-EGG' if prod == self.egg else 'STORE-SPROUT'
            d1 = task('LC', 'RECEIVE', loc('LC', 'RECEIVE-01'), loc('LC', 'RECEIVE-01'), boxes, 'box', 'PERSON', tmin, prod=prod, lot=lot)
            task('LC', 'PUTAWAY', loc('LC', 'RECEIVE-01'), loc('LC', zone), boxes, 'box', 'AMR', tmin + d1, prod=prod, lot=lot)
            tmin += 3
        # waves of the next morning are planned tonight from today's orders; written on today's date
        wv = lambda code: k['DIM-415'][f'WV-{hc}-{code}']
        hist = self.lines_hist[h]
        lines = [x for x in self.ships[h] if x[0] not in self.internal]
        own_use = [x for x in self.ships[h] if x[0] in self.internal and x[3] > 0]      # boxes for our kitchen and bakery, on the same morning wave
        one_stop = lambda sk: self.cus_of_store.get(sk[1], sk) if isinstance(sk, tuple) else sk    # a store's boxes and its kitchen goods are one stop
        other = self.rng_lc
        for code, wh, items, start in (('FRESH-1', 'LC', 'fresh', 120), ('BREAD-1', 'LC-BREAD', 'bread', 300), ('FRESH-K', 'LC-ING', 'ing', 20 * 60)):
            wave = wv(code)
            dec_w = dec_a = None
            if code == 'FRESH-1':
                n_lines = len(lines) + len(fresh_lines)
                if sim.ai:
                    if len(hist) >= 3:
                        self._predict(T, to, h, 'LC_WORKLOAD', 'MDL-LCWAVE-v0.1', float(np.mean(hist[-7:])), hist, sa=sim.hub_sa[h], horizon=1)
                    dec_w = self._decision(T, to, h, 'LC_WAVE', 'MDL-LCWAVE-v0.1', n_lines, dict(wave=f'WV-{hc}-{code}', lines=n_lines), f'WV-{hc}-{code}-{dk}')
                    dec_a = self._decision(T, to, h, 'LC_AMR_TASK', 'MDL-LCWAVE-v0.1', len({x[1] for x in lines}), dict(amr=len(amrs)), f'WV-{hc}-{code}-{dk}')
                hist.append(n_lines)
                by_prod = defaultdict(float); stops = defaultdict(float); ordered = 0; shipped = 0; short = 0
                for cus, prod, plid, b, o in lines:
                    if b > 0:
                        by_prod[(prod, self.plid_lot.get(plid))] += b; stops[cus] += b * 5.0; shipped += b
                planned = len({x[0] for x in self.ships[h]} | {one_stop(('S', x[0])) for x in fresh_lines})
                cust_orders = defaultdict(lambda: [0, 0])
                for cus, prod, plid, b, o in lines:
                    cust_orders[(cus, prod)][0] = o; cust_orders[(cus, prod)][1] += b
                ordered = sum(v[0] for v in cust_orders.values()); short = sum(1 for v in cust_orders.values() if v[1] < v[0])
                for s_key, prod, q in fresh_lines:
                    by_prod[(prod, None)] += q; stops[('S', s_key)] += q
                pick_amr = pick_p = 0; t_amr = t_p = 0.0
                for (prod, lot), q in sorted(by_prod.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
                    sprout = prod not in self.kbom and prod != self.egg
                    exe = 'AMR' if sprout else 'PERSON'
                    dur = task('LC', 'PICK', loc('LC', 'STORE-SPROUT' if sprout else 'STORE-KITCHEN' if prod != self.egg else 'STORE-EGG'),
                               loc('LC', 'PICK-01' if sprout else 'PICK-02'), q, 'box' if sprout else 'unit', exe, start + (t_amr if sprout else t_p) / max(1, len(amrs) if sprout else len(people) // 2 or 1),
                               prod=prod, lot=lot, wave=wave, dec=dec_a if sprout else dec_w)
                    if sprout:
                        pick_amr += 1; t_amr += dur
                    else:
                        pick_p += 1; t_p += dur
                more = defaultdict(float)
                for cus, prod, plid, b, o in own_use:
                    more[(prod, self.plid_lot.get(plid))] += b
                for (prod, lot), q in sorted(more.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
                    t_amr += task('LC', 'PICK', loc('LC', 'STORE-SPROUT'), loc('LC', 'PICK-01'), q, 'box', 'AMR', start + t_amr / max(1, len(amrs)), prod=prod, lot=lot, wave=wave,
                                  dec=dec_a, rng=other)
                    pick_amr += 1
            elif code == 'BREAD-1':
                by_prod = defaultdict(float); stops = defaultdict(float)
                for s_key, prod, q in bread_lines:
                    by_prod[(prod, None)] += q; stops[('S', s_key)] += q * 0.4
                ordered = shipped = short = 0
                pick_amr = 0; pick_p = 0; t_amr = 0.0; t_p = 0.0
                for (prod, _), q in sorted(by_prod.items()):
                    t_p += task('LC-BREAD', 'PICK', loc('LC-BREAD', 'STORE-01'), loc('LC-BREAD', 'PICK-01'), q, 'unit', 'PERSON', start + t_p / 2, prod=prod, wave=wave, temp=18.0)
                    pick_p += 1
            else:
                by_prod = defaultdict(float); stops = defaultdict(float)
                for c_, m_, q in ing_lines:
                    by_prod[m_] += q
                for s in self.stores[h]:
                    if any(x[0] == s['key'] and x[1] == 'M' for x in self.slast):
                        stops[('S', s['key'])] += 1
                ordered = shipped = short = 0
                pick_amr = 0; pick_p = 0; t_amr = 0.0; t_p = 0.0
                for m_, q in sorted(by_prod.items()):
                    t_p += task('LC-ING', 'PICK', loc('LC-ING', 'STORE-01'), loc('LC-ING', 'PICK-01'), q, 'kg', 'PERSON', start + t_p / 2, mat=m_, wave=wave)
                    pick_p += 1
            if not by_prod:
                continue
            wave_row = self.waves.loc[f'WV-{hc}-{code}']
            disp_plan = int(wave_row.dispatch_time[:2]) * 60 + int(wave_row.dispatch_time[3:])
            arr_plan = int(wave_row.latest_arrival_time[:2]) * 60 + int(wave_row.latest_arrival_time[3:])
            if arr_plan < disp_plan:
                arr_plan += 24 * 60
            pick_end = start + max(t_amr / max(1, len(amrs)), t_p / max(1, len(people) // 2 or 1))
            stage_t = 0.0
            crew = max(1, len(people) // 2)
            whs = 'LC' if code == 'FRESH-1' else wh
            for sk in sorted(stops, key=str):
                cus = sk if not isinstance(sk, tuple) else None
                site = store_site.get(sk[1]) if isinstance(sk, tuple) else None
                stage_t += task(whs, 'STAGE', loc(whs, 'PICK-01'), loc(whs, 'STAGE-01') if whs != 'LC-ING' else loc(whs, 'DISPATCH-01'), stops[sk], 'kg',
                                'PERSON', pick_end + stage_t / crew, site=site, cus=cus, wave=wave, temp=18.0 if code == 'BREAD-1' else 3.0)
            extra = defaultdict(float)
            for cus, prod, plid, b, o in (own_use if code == 'FRESH-1' else []):
                extra[cus] += b * 5.0
            for cus in sorted(extra):
                stage_t += task(whs, 'STAGE', loc(whs, 'PICK-01'), loc(whs, 'STAGE-01'), extra[cus], 'kg', 'PERSON', pick_end + stage_t / crew, cus=cus, wave=wave, rng=other)
            ready = pick_end + stage_t / crew
            base_veh = max(1, math.ceil(sum(stops.values()) / P.LC_VEHICLE_KG))
            weight = sum(stops.values()) + sum(extra.values())
            veh = max(1, math.ceil(weight / P.LC_VEHICLE_KG))
            for i in range(veh):
                task(whs, 'LOAD', loc(whs, 'STAGE-01') if whs != 'LC-ING' else loc(whs, 'DISPATCH-01'), loc(whs, 'DISPATCH-01'), weight / veh, 'kg', 'PERSON',
                     ready, wave=wave, temp=18.0 if code == 'BREAD-1' else 3.0, rng=rng if i < base_veh else other)
            disp = max(disp_plan, ready + 15)
            late = disp - disp_plan
            arr = disp_plan + rng.uniform(30, arr_plan - disp_plan, size=len(stops)) + late
            arr = np.concatenate([arr, disp_plan + other.uniform(30, arr_plan - disp_plan, size=len(extra)) + late])
            arrive = defaultdict(float); load = defaultdict(float)
            for sk, at, kg_ in zip(sorted(stops, key=str) + sorted(extra), arr, [stops[x] for x in sorted(stops, key=str)] + [extra[x] for x in sorted(extra)]):
                arrive[one_stop(sk)] = max(arrive[one_stop(sk)], float(at)); load[one_stop(sk)] += kg_
            on_time = 100.0 * float(np.mean(arr <= arr_plan)) if len(stops) else None
            base = dt.datetime.combine(sim.date(to), dt.time())
            fmt = lambda mnt: (base + dt.timedelta(minutes=float(mnt))).strftime('%Y-%m-%dT%H:%M:%SZ')
            T['FACT-040'].add(date_key=dk, wave_key=wave, warehouse_key=k['DIM-403'][f'WH-{hc}-{wh}'], service_area_key=k['DIM-602'][sim.hub_sa[h]],
                              planned_stops=planned if code == 'FRESH-1' else len(load), actual_stops=len(load), order_lines=sum(1 for _ in by_prod) if code != 'FRESH-1' else len(lines) + len(fresh_lines) + len(own_use),
                              short_lines=short, fill_rate_pct=round(100.0 * shipped / ordered, 1) if ordered else 100.0, vehicles_used=veh,
                              pick_tasks_amr=pick_amr, pick_tasks_person=pick_p, pick_end_ts=fmt(pick_end), dispatch_ts=fmt(disp),
                              last_arrival_ts=fmt(float(arr.max())) if len(stops) else None, on_time_pct=round(on_time, 1) if on_time is not None else None,
                              weight_kg=round(weight, 1))
            # trips (FACT-058): stops in order, filled into the vehicles of the wave. Vehicles beyond the planned fleet (DIM-404) have no vehicle key.
            full = weight / veh; done = 0.0; trips = {}
            w12 = T['FACT-012'].data
            for sk in sorted(load, key=str):
                rows_ = [(r_, float(w12['weight_kg'][r_])) for r_, c_, k_ in self.ship_rows[h] if c_ == code and k_ == sk]
                rest = max(0.0, load[sk] - sum(w_ for _, w_ in rows_))
                used = set()
                for r_, w_ in rows_ + ([(None, rest)] if rest > 0.05 or not rows_ else []):     # a stop too heavy for one vehicle is split by shipment
                    no = min(veh - 1, int((done + w_ / 2) // full)) if full else 0; done += w_
                    x = trips.setdefault(no, dict(stops=0, kg=0.0, last=0.0)); x['kg'] += w_; x['last'] = max(x['last'], arrive[sk])
                    tid_ = f'TRP-{hc}-{dk}-{code}-{no + 1:02d}'
                    if r_ is not None:
                        w12['trip_id'][r_] = tid_
                    self.trip_of[(code, sk)] = tid_
                    if no not in used:
                        used.add(no); x['stops'] += 1
            for no, x in sorted(trips.items()):
                T['FACT-058'].add(date_key=dk, trip_id=f'TRP-{hc}-{dk}-{code}-{no + 1:02d}', trip_type='DELIVERY', location_key=k['DIM-002'][h], warehouse_key=k['DIM-403'][f'WH-{hc}-{wh}'],
                                  wave_key=wave, vehicle_key=k['DIM-404'].get(f'VH-{hc}-B{no + 1}' if code == 'BREAD-1' else f'VH-{hc}-{no + 1:02d}'), stop_count=x['stops'],
                                  load_kg=round(x['kg'], 1), depart_ts=fmt(disp), last_stop_ts=fmt(x['last']))
            if sim.ai and code == 'FRESH-1':
                self._decision(T, to, h, 'ROUTE', 'MDL-ROUTE-v0.1', veh, dict(stops=len(stops), weight_kg=round(weight, 1)), f'WV-{hc}-{code}-{dk}',
                               approval='Approved', target='LOSTSALES')
        # kitchen, bread and egg deliveries to stores (FACT-012); bread on its own route
        for lines_, wh, code, chan in ((fresh_lines, 'LC', 'FRESH-1', 'VIA-LC'), (bread_lines, 'LC-BREAD', 'BREAD-1', 'BREAD-DED')):
            for s_key, prod, q in lines_:
                self.n['KSHP'] += 1
                self.ship_rows[h].append((T['FACT-012'].n, code, one_stop(('S', s_key))))
                unit_kg = 0.4 if prod in self.bread_prod else P.EGG_KG if prod == self.egg else 1.0
                T['FACT-012'].add(date_key=dk, shipment_id=f"KSHP-{hc}-{dk}-{self.n['KSHP']:05d}", line_no=1, from_warehouse_key=k['DIM-403'][f'WH-{hc}-{wh}'],
                                  to_site_key=store_site.get(s_key), distribution_channel_key=k['DIM-405'][chan], product_key=prod,
                                  dispatch_ts=sim.ts(to, 6, 30 if code == 'BREAD-1' else 0), arrival_ts=sim.ts(to, 8 if code == 'BREAD-1' else 9, 30 if code == 'BREAD-1' else 0),
                                  weight_kg=round(q * unit_kg, 3), transit_min=120 if code == 'BREAD-1' else 180,
                                  cargo_temp_avg_c=None if code == 'BREAD-1' else round(float(rng.normal(3.5, 0.5)), 2), wave_key=wv(code))
        for row, code, stop in self.ship_rows[h]:
            if T['FACT-012'].data['trip_id'][row] is None:
                T['FACT-012'].data['trip_id'][row] = self.trip_of.get((code, stop))
        self.trip_of.clear()

    # ------------------------------------------------------------------ writer support
    def flock_rows(self):
        cols = ['flock_key', 'flock_id', 'site_key', 'breed', 'hatch_date', 'placement_date', 'placed_birds', 'planned_depletion_date', 'flock_status']
        return pd.DataFrame([{c: f[c] for c in cols} for f in self.flocks], columns=cols)
