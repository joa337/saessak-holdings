"""Decisions for the next day, built from the predictions (DIM-504, all 13 types).

Each function yields (hub, value, payload, prediction row or None, module or None).
Constants marked PLACEHOLDER repeat the simulator's params.py and must be replaced with measured values.
"""
import math

import numpy as np
import pandas as pd

from . import features as F
from .olap import series

SERVICE_Z = 1.0; SURPLUS_WEIGHT = 0.5                       # same as simulator params AI_SERVICE_Z, AI_SURPLUS_WEIGHT
AMR_CYCLE_MIN = 8.0; ROWS_PER_AMR_CYCLE = 5                  # PLACEHOLDER cycle; 5 rows of a column at once (CEO 2026-12-21)
PICK_MIN = {'AMR': 0.30, 'PERSON': 0.50}; VEHICLE_KG = 800   # PLACEHOLDER
REORDER_COVER_DAYS = 3; ORDER_UP_TO_DAYS = 7; MATERIAL_LIFE_DAYS = 7.0   # PLACEHOLDER
HOUSED_MONTHS = (11, 12, 1, 2)                               # PLACEHOLDER avian influenza special period
ENV_MIN_SHARE = 0.5; ENV_DAYS = 3                            # act only if the 3-day mean is off by more than half of the allowed margin
ENV_HISTORY = 31; ENV_MIN_LASTS = 0.2                        # days that show how long deviations last; below this share they count as noise (PLACEHOLDER)


class Planner:
    def __init__(self, db, models, t):
        self.db, self.m, self.t = db, models, t
        self.dk = int(db.date(t).strftime('%Y%m%d'))
        self.hub = db.dim('Dim_Location', 'location_key', 'hub_id', 'service_area_key').set_index('location_key')
        self.prod = db.dim('Dim_Product', 'product_key', 'product_id', 'variety_key', 'net_weight_kg', 'shelf_life_days').set_index('product_key')
        self.pred = {}

    # ---------------------------------------------------------------- predictions
    def predict(self):
        P = self.pred
        for c in ('DEMAND', 'POS_DEMAND', 'INGR_USE', 'EGG_LAY', 'FERT_OUT', 'LC_WORKLOAD', 'ON_TIME'):
            r = self.m.series(self.db, c, self.t)
            if r is not None:
                P[c] = r
        for c in ('YIELD', 'QUALITY', 'GROWTH'):
            P[c] = self.m.lots(self.db, c, self.t)
        P['CONTAM'] = self.m.zones(self.db, self.t)
        return P

    def _pairs(self):
        r = self.db.q("SELECT hub_a_key a, hub_b_key b FROM Dim_Hub_Relationship WHERE relationship_type = 'Volume complement' AND is_current = 1")
        h = self.hub.hub_id
        return {frozenset((h[a], h[b])) for a, b in zip(r.a, r.b)}

    def ctx(self):
        """Everything the safety gate compares with, read from the database and not from the proposals. Call after decide()."""
        db, t = self.db, self.t; h, pid = self.hub.hub_id, self.prod.product_id
        o = db.q("""SELECT f.location_key l, m.module_class c, SUM(m.shaft_count * o.shaft_capacity_crates_per_day) cap, MIN(o.crates_per_harvest_unit) u FROM Dim_Module m JOIN Dim_Facility f ON f.facility_key = m.facility_key
                    JOIN Dim_Operating_Rule o ON o.module_class = m.module_class WHERE o.is_allowed = 1 GROUP BY 1, 2""")
        var = db.q('SELECT v.variety_key v, c.module_class c FROM Dim_Variety v JOIN Dim_Crop c ON c.crop_key = v.crop_key')
        mod = db.dim('Dim_Module', 'module_key', 'module_id').set_index('module_key').module_id
        sp = db.q("""SELECT s.recipe_key r, s.growth_stage_key g, p.parameter_code c, s.lower_limit lo, s.upper_limit hi FROM Dim_Environmental_Setpoint s
                     JOIN Dim_Environmental_Parameter p ON p.environmental_parameter_key = s.parameter_key""")
        w = db.dim('Dim_Delivery_Wave', 'wave_id', 'segregation_group', 'vehicle_use')
        fresh = self.prod.index[self.prod.variety_key.notna()]
        come = lambda l, p: self.stock.get((l, p), 0.0) + self.harvest.get((l, p, t + 1), 0.0)
        mat = db.dim('Dim_Material', 'material_id').material_id
        return dict(complement_pairs=self._pairs(), approved_suppliers=set(db.q('SELECT supplier_key k FROM Dim_Supplier WHERE is_current = 1').k),
                    boms=set(db.dim('Dim_Recipe_BOM').bom_id), housed=db.date(t + 1).month in HOUSED_MONTHS,
                    capacity={(int(a), b): float(c) for a, b, c in zip(o.l, o.c, o.cap)}, unit={b: int(u) for b, u in zip(o.c, o.u)}, variety_class={int(a): b for a, b in zip(var.v, var.c)},
                    module_recipe={mod[k]: int(r) for k, r in self._recipes().items()}, setpoint_limits={(int(a), int(b), c): (x, y) for a, b, c, x, y in zip(sp.r, sp.g, sp.c, sp.lo, sp.hi)},
                    box_kg={pid[p]: float(self.prod.net_weight_kg[p]) for p in fresh}, spare_kg={(h[l], pid[p]): come(l, p) - self.dem.upper.get((l, p, 1), 0.0) for l in self.hub.index for p in fresh},
                    available_kg={(l, pid[p]): max(0.0, come(l, p) + self.moved.get((l, p), 0.0)) for l in self.hub.index for p in fresh},
                    waves={a: (b, c) for a, b, c in zip(w.wave_id, w.segregation_group, w.vehicle_use)}, amr_rows=ROWS_PER_AMR_CYCLE, amr_cycle_min=AMR_CYCLE_MIN,
                    store_use=self.store_use, shelf_life={**{m: MATERIAL_LIFE_DAYS for m in mat}, **{pid[p]: float(self.prod.shelf_life_days[p]) for p in self.prod.index if pd.notna(self.prod.shelf_life_days[p])}})

    # ---------------------------------------------------------------- shared state
    def state(self):
        """Stock tonight, expected harvest by day, tomorrow's demand: the numbers every distribution decision shares."""
        db, t = self.db, self.t
        w = db.q("SELECT w.warehouse_key, s.location_key FROM Dim_Warehouse w JOIN Dim_Site s ON s.site_key = w.site_key WHERE w.warehouse_type = 'Logistics center' AND w.segregation_group = 'FRESH'")
        s = db.q(f"SELECT warehouse_key, product_key, SUM(quantity_kg) kg FROM Fact_Inventory WHERE movement_type = 'SNAPSHOT' AND date_key = {self.dk} GROUP BY 1, 2").merge(w, on='warehouse_key')
        self.stock = s.groupby(['location_key', 'product_key']).kg.sum()
        L = F.lots(db); L = L[(L.e > t) & (L.s <= t)]
        y = self.pred['YIELD'].set_index('lot').value
        tab = self.m.meta['YIELD']['simple_rule_table']
        exp = L.lot.map(y).fillna(L.variety_key.map(lambda v: tab.get(str(v), np.nan)))      # LOTs still in the dark: variety mean
        v2p = {v: p for p, v in self.prod.variety_key.dropna().items()}
        self.v2p = v2p
        self.harvest = (exp * L.crate_count).groupby([L.location_key, L.variety_key.map(v2p), L.e]).sum()
        self.dem = self.pred['DEMAND'].set_index(['location_key', 'product_key', 'horizon'])[['value', 'upper']]

    # ---------------------------------------------------------------- production
    def alloc(self):
        """How many crates of each variety each hub sows tomorrow, for the harvest one cycle later."""
        db, t = self.db, self.t
        L = F.lots(db)
        rule = db.q("""SELECT m.module_key, f.location_key, m.module_class, m.shaft_count, o.crates_per_harvest_unit u, o.shaft_capacity_crates_per_day c FROM Dim_Module m
                       JOIN Dim_Facility f ON f.facility_key = m.facility_key JOIN Dim_Operating_Rule o ON o.module_class = m.module_class WHERE o.is_allowed = 1""")
        cap = rule.assign(x=rule.shaft_count * rule.c).groupby(['location_key', 'module_class']).x.sum()
        unit = rule.groupby('module_class').u.first()
        grown = L[L.s > t - 28].groupby(['variety_key', 'location_key', 'module_class']).agg(crates=('crate_count', 'sum'), cycle=('e', 'first'), s=('s', 'first')).reset_index()
        grown['cycle'] = grown.cycle - grown.s
        tab = self.m.meta['YIELD']['simple_rule_table']
        recent = self.pred['YIELD'].groupby(['location_key', 'variety_key']).value.mean()    # LOTs growing now carry the current seed and climate
        self.left = {}
        rows = []
        for v, g in grown.groupby('variety_key'):
            p = self.v2p[v]; h = int(g.cycle.iloc[0]) + 1
            share = (g.crates / g.crates.sum()).to_numpy()
            own = set(g.location_key)
            rest = sum(self.dem.value.get((l, p, h), 0.0) for l in self.hub.index if l not in own)      # hubs that do not grow it
            self.left[p] = self._surplus(p, h)
            for (_, r), w in zip(g.iterrows(), share):
                l = r.location_key
                f = self.dem.value.get((l, p, h), 0.0) * w / g.loc[g.location_key == l].pipe(lambda x: x.crates.sum() / g.crates.sum()) + rest * w
                hi = self.dem.upper.get((l, p, h), f)
                sd = max(0.0, hi - self.dem.value.get((l, p, h), f)) / 1.645
                left = self.stock.get((l, p), 0.0)
                life = int(self.prod.shelf_life_days[p]); inflow = [left]
                for d in range(1, h):                                                       # surplus expected to be left at the harvest day
                    fd = self._dem(l, p, d) + rest * w
                    inflow.append(self.harvest.get((l, p, t + d), 0.0))
                    left = min(max(0.0, left + inflow[-1] - fd), sum(inflow[-life:]))        # older stock has expired
                left = min(left, self._stays(l, p, h))
                yk = recent.get((l, v), np.nan)
                yk = tab.get(str(v), 1.0) if not np.isfinite(yk) else yk
                need = max(0.0, f + SERVICE_Z * sd - SURPLUS_WEIGHT * left)
                rows.append(dict(l=l, v=v, p=p, cls=r.module_class, h=h, f=f, buf=SERVICE_Z * sd, left=left, y=yk, crates=need / yk))
        R = pd.DataFrame(rows)
        for (l, cls), g in R.groupby(['l', 'cls']):
            c = float(cap[(l, cls)]); u = int(unit[cls])
            k = min(1.0, c / max(g.crates.sum(), 1e-9))                                      # over capacity: scale all varieties alike
            for r in g.itertuples():
                n = int(math.floor(r.crates * k / u) if k < 1 else math.ceil(r.crates / u)) * u
                yield l, n, dict(variety_key=int(r.v), module_class=cls, sow=str(db.date(t + 1).date()), harvest=str(db.date(t + r.h).date()), forecast_kg=round(r.f, 1), buffer_kg=round(r.buf, 1),
                                 expected_surplus_kg=round(r.left, 1), expected_kg_per_crate=round(r.y, 3), crates=n, crates_per_harvest_unit=u, capacity_crates=c,
                                 capacity_scaled=round(k, 3)), ('DEMAND', (l, r.p, r.h)), None

    def _stays(self, l, p, h):
        """Most of one product that can still be in hub l the evening before day t + h.

        With less than a day of orders left in the network, hubs share it in line with their orders.
        With more than that nobody is short, so goods stay where they are, up to what the network has.
        """
        day = sum(self.dem.value.get((x, p, h), 0.0) for x in self.hub.index)
        return self.left[p] * (self.dem.value.get((l, p, h), 0.0) / day if self.left[p] < day else 1.0)

    def _surplus(self, p, h):
        """Stock of one product expected to be left in all hubs together the evening before day t + h.

        Hubs share: what one hub grows too much covers another. Looking at one hub alone, a surplus that
        will be sent away seems to stay, and long crops (31 days) would not be sown at all.
        """
        life = int(self.prod.shelf_life_days[p]); left = sum(self.stock.get((l, p), 0.0) for l in self.hub.index); inflow = [left]
        for d in range(1, h):
            inflow.append(sum(self.harvest.get((l, p, self.t + d), 0.0) for l in self.hub.index))
            left = min(max(0.0, left + inflow[-1] - sum(self._dem(l, p, d) for l in self.hub.index)), sum(inflow[-life:]))      # older stock has expired
        return left

    def _dem(self, l, p, d):
        """Demand on day t + d; days between trained horizons use the same weekday pattern of the nearest one."""
        hs = self.m.meta['DEMAND']['horizons']
        h = d if d in hs else min((x for x in hs if (x - d) % 7 == 0), default=min(hs, key=lambda x: abs(x - d)), key=lambda x: abs(x - d))
        return self.dem.value.get((l, p, h), 0.0)

    def amr_input(self, alloc):
        """Order in which tomorrow's sown frames go up: longest dark-to-harvest path first, so the slowest crops are never the late ones."""
        mod = self.db.q("""SELECT m.module_key, m.module_id, m.module_class, f.location_key, m.column_count, m.shaft_count, o.shaft_capacity_crates_per_day c FROM Dim_Module m
                           JOIN Dim_Facility f ON f.facility_key = m.facility_key JOIN Dim_Operating_Rule o ON o.module_class = m.module_class""")
        A = pd.DataFrame([dict(l=l, cls=p['module_class'], v=p['variety_key'], n=p['crates']) for l, _, p, _, _ in alloc])
        for (l, cls), g in mod.groupby(['location_key', 'module_class']):
            a = A[(A.l == l) & (A.cls == cls) & (A.n > 0)]
            for r in g.itertuples():
                q = [(int(x.v), math.ceil(x.n * r.shaft_count / g.shaft_count.sum() / r.c)) for x in a.itertuples()]
                q.sort(key=lambda z: -z[1])
                cyc = sum(math.ceil(s / ROWS_PER_AMR_CYCLE) for _, s in q)
                yield l, cyc, dict(module=r.module_id, order=[dict(variety_key=v, shafts=s) for v, s in q], amr_cycles=cyc, hours=round(cyc * AMR_CYCLE_MIN / 60, 1)), None, r.module_key

    def _climate(self):
        """Daily temperature and humidity of the last 31 days per module, stage and shaft group, with the target and limits of the recipe growing there."""
        d = self.db.q(f"""SELECT f.date_key, f.module_key, s.growth_stage_key st, s.shaft_group_id g, f.parameter_key pk, p.parameter_code code, AVG(f.actual_value) v FROM Fact_Environment f
                          JOIN Dim_Control_Segment s ON s.control_segment_key = f.segment_key JOIN Dim_Environmental_Parameter p ON p.environmental_parameter_key = f.parameter_key
                          WHERE f.date_key > {int(self.db.date(self.t - ENV_HISTORY).strftime('%Y%m%d'))} AND f.date_key <= {self.dk} AND p.parameter_code IN ('TEMP', 'RH') GROUP BY 1, 2, 3, 4, 5, 6""")
        W = d.pivot_table(index=['code', 'module_key', 'st', 'g', 'pk'], columns='date_key', values='v').reset_index()
        days = [c for c in W.columns if isinstance(c, (int, np.integer))]
        W['recipe_key'] = W.module_key.map(self._recipes())
        sp = self.db.dim('Dim_Environmental_Setpoint', 'recipe_key', 'growth_stage_key', 'parameter_key', 'target_value', 'lower_limit', 'upper_limit')
        W = W.merge(sp, left_on=['recipe_key', 'st', 'pk'], right_on=['recipe_key', 'growth_stage_key', 'parameter_key'])
        return W, W[days].to_numpy(float)

    def _recipes(self):
        """The recipe most lots in a module follow today."""
        L = F.lots(self.db); L = L[(L.s <= self.t) & (L.e > self.t)]
        return L.groupby('module_key').recipe_key.agg(lambda x: x.mode().iloc[0])

    def env(self):
        """Setpoint advice where the last 3 days sat off target. Only the share of a deviation that has lasted in the past 31 days is corrected:
        humidity that jumps from day to day is left alone, because moving the setpoint after a random day adds a second error to the first."""
        W, A = self._climate(); D = ENV_DAYS
        loc = self.db.q('SELECT m.module_key, m.module_id, f.location_key FROM Dim_Module m JOIN Dim_Facility f ON f.facility_key = m.facility_key').set_index('module_key')
        for code, idx in W.groupby('code').groups.items():
            w = W.loc[idx]; half = ((w.upper_limit - w.lower_limit) / 2).to_numpy(); dev = (A[idx] - w.target_value.to_numpy()[:, None]) / half[:, None]     # in units of the allowed margin
            m3 = np.stack([dev[:, i:i + D].mean(1) for i in range(dev.shape[1] - D + 1)], 1)
            x, y = m3[:, :-D].ravel(), m3[:, D:].ravel(); ok = np.isfinite(x) & np.isfinite(y)
            lasts = float(np.clip((x[ok] * y[ok]).sum() / max((x[ok] ** 2).sum(), 1e-9), 0, 1))     # share of a 3-day deviation still there in the next 3 days
            if lasts < ENV_MIN_LASTS:
                continue
            for r, o, hb in zip(w.itertuples(), m3[:, -1], half):
                if not np.isfinite(o) or abs(o) <= ENV_MIN_SHARE:
                    continue
                new = float(np.clip(r.target_value - lasts * o * hb, r.lower_limit, r.upper_limit)); v = r.target_value + o * hb
                yield loc.location_key[r.module_key], round(new, 2), dict(module=loc.module_id[r.module_key], recipe_key=int(r.recipe_key), shaft_group=r.g, stage_key=int(r.st), parameter=code,
                    measured=round(v, 2), target=r.target_value, share_that_lasts=round(lasts, 2), setpoint=round(new, 2), lower_limit=r.lower_limit, upper_limit=r.upper_limit,
                    outside_limits=bool(v < r.lower_limit or v > r.upper_limit)), None, r.module_key

    # ---------------------------------------------------------------- distribution
    def transfer(self):
        t, h = self.t, self.hub.hub_id
        pairs = [tuple(p) for p in self._pairs()]
        back = {v: k for k, v in h.items()}
        self.moved = {}
        for a, b in pairs:
            for p in self.prod.index[self.prod.variety_key.notna()]:
                bal = {x: self.stock.get((back[x], p), 0.0) + self.harvest.get((back[x], p, t + 1), 0.0) - self.dem.upper.get((back[x], p, 1), 0.0) for x in (a, b)}
                src, dst = (a, b) if bal[a] > bal[b] else (b, a)
                box = self.prod.net_weight_kg[p]
                n = int(min(bal[src], -bal[dst]) // box) if bal[src] > 0 > bal[dst] else 0
                if n > 0:
                    self.moved[(back[src], p)] = -n * box; self.moved[(back[dst], p)] = n * box
                    yield back[src], n, {'from': src, 'to': dst, 'product': self.prod.product_id[p], 'boxes': n, 'surplus_boxes': int(bal[src] // box), 'short_kg': round(-bal[dst], 1)}, ('DEMAND', (back[dst], p, 1)), None

    def ship(self):
        self.ship_kg = {}
        for l in self.hub.index:
            lines, tot, short = [], 0.0, 0.0
            for p in self.prod.index[self.prod.variety_key.notna()]:
                box = self.prod.net_weight_kg[p]
                have = max(0.0, self.stock.get((l, p), 0.0) + self.harvest.get((l, p, self.t + 1), 0.0) + self.moved.get((l, p), 0.0))
                want = self.dem.value.get((l, p, 1), 0.0)
                n = min(round(want / box), int(have // box))
                short += max(0.0, want - n * box)
                if n:
                    lines.append(dict(product=self.prod.product_id[p], boxes=int(n), kg_per_box=box, available_kg=round(have, 1))); tot += n * box
            self.ship_kg[l] = tot
            yield l, sum(x['boxes'] for x in lines), dict(lines=lines, kg=round(tot, 1), forecast_not_covered_kg=round(short, 1)), None, None

    def lc(self):
        """Wave plan, AMR pick order and vehicles for each logistics center wave."""
        w = self.db.dim('Dim_Delivery_Wave').set_index('delivery_wave_key')
        r = self.db.q(f'SELECT wave_key, AVG(planned_stops) stops, AVG(weight_kg) kg FROM Fact_Delivery_Wave_Run WHERE date_key > {int(self.db.date(self.t - 7).strftime("%Y%m%d"))} AND date_key <= {self.dk} GROUP BY 1').set_index('wave_key')
        out = {'LC_WAVE': [], 'LC_AMR_TASK': [], 'ROUTE': []}
        for x in self.pred['LC_WORKLOAD'].itertuples():
            k = int(x.wave_key); g = w.segregation_group[k]; amr = g == 'FRESH' and 'FRESH-1' in w.wave_id[k]
            base = dict(wave=w.wave_id[k], segregation_group=g, vehicle_use=w.vehicle_use[k])
            ref = ('LC_WORKLOAD', (x.location_key, x.wave_key, 1))
            out['LC_WAVE'].append((x.location_key, round(x.value), {**base, 'lines': round(x.value), 'lines_high': math.ceil(x.upper), 'dispatch': w.dispatch_time[k], 'pick_by': 'AMR' if amr else 'PERSON'}, ref, None))
            kg = self.ship_kg.get(x.location_key, 0.0) if amr else float(r.kg.get(k, 0.0))
            out['ROUTE'].append((x.location_key, max(1, math.ceil(kg / VEHICLE_KG)), {**base, 'kg': round(kg, 1), 'stops': round(float(r.stops.get(k, 0))), 'dispatch': w.dispatch_time[k], 'arrive_by': w.latest_arrival_time[k]}, None, None))
            if amr:
                out['LC_AMR_TASK'].append((x.location_key, round(x.value), {**base, 'rule': 'oldest sellable LOT first', 'pick_order': self._fifo(x.location_key), 'pick_minutes': round(x.value * PICK_MIN['AMR'], 1)}, ref, None))
        return out

    def _fifo(self, l):
        s = self.db.q(f"""SELECT p.product_id, i.lot_key, i.storage_days d, SUM(i.quantity_boxes) n FROM Fact_Inventory i JOIN Dim_Product p ON p.product_key = i.product_key
                          JOIN Dim_Warehouse w ON w.warehouse_key = i.warehouse_key JOIN Dim_Site s ON s.site_key = w.site_key
                          WHERE i.movement_type = 'SNAPSHOT' AND i.date_key = {self.dk} AND s.location_key = {l} AND i.quantity_boxes > 0 GROUP BY 1, 2, 3 ORDER BY d DESC, n DESC LIMIT 12""")
        return [dict(product=a, storage_days=None if pd.isna(b) else int(b)) for a, b in zip(s.product_id, s.d)]

    # ---------------------------------------------------------------- stores, kitchen, purchasing
    def _use(self, horizon):
        """Menu forecast x recipe = ingredient and product use per store (cascade C-15)."""
        P = self.pred['POS_DEMAND']; P = P[P.horizon == horizon]
        menu = self.db.dim('Dim_Menu_Item', 'menu_item_key', 'recipe_bom_key'); bom = self.db.dim('Dim_Recipe_BOM', 'recipe_bom_key', 'output_qty')
        c = self.db.dim('Dim_BOM_Component', 'bom_key', 'product_key', 'material_key', 'qty_per_output')
        x = P.merge(menu, on='menu_item_key').merge(bom, on='recipe_bom_key').merge(c, left_on='recipe_bom_key', right_on='bom_key')
        x['qty'] = x.value / x.output_qty * x.qty_per_output
        return x.fillna({'product_key': -1, 'material_key': -1}).groupby(['location_key', 'store_key', 'product_key', 'material_key']).qty.sum().reset_index()

    def store_repl(self):
        use = self._use(1)
        s = self.db.q(f'SELECT store_key, COALESCE(product_key, -1) product_key, COALESCE(material_key, -1) material_key, SUM(closing_qty) have FROM Fact_Store_Stock WHERE date_key = {self.dk} GROUP BY 1, 2, 3')
        x = use.merge(s, how='left', on=['store_key', 'product_key', 'material_key']).fillna({'have': 0.0})
        mat = self.db.dim('Dim_Material', 'material_key', 'material_id').set_index('material_key').material_id
        self.store_use = {}                                                                 # expected use tomorrow and stock tonight, for the safety gate
        for (l, st), g in x.groupby(['location_key', 'store_key']):
            lines = []
            for r in g.itertuples():
                self.store_use[(int(st), self.prod.product_id[r.product_key] if r.product_key > 0 else mat[r.material_key])] = (r.qty, r.have)
                n = max(0.0, r.qty - r.have)
                if n > 1e-3:
                    life = float(self.prod.shelf_life_days.get(r.product_key, MATERIAL_LIFE_DAYS)) if r.product_key > 0 else MATERIAL_LIFE_DAYS
                    lines.append(dict(item=self.prod.product_id[r.product_key] if r.product_key > 0 else mat[r.material_key], qty=round(n, 2), cover_days=round((n + r.have) / max(r.qty, 1e-9), 2), shelf_life_days=life))
            yield l, len(lines), dict(store_key=int(st), lines=lines), None, None

    def kitchen(self):
        use = self._use(2); use = use[use.product_key > 0]
        b = self.db.dim('Dim_Recipe_BOM', 'recipe_bom_key', 'bom_id', 'output_product_key').dropna().set_index('output_product_key').bom_id
        for (l, p), g in use[use.product_key.isin(b.index)].groupby(['location_key', 'product_key']):
            yield l, round(g.qty.sum(), 2), dict(product=self.prod.product_id[p], bom_id=b[p], qty=round(g.qty.sum(), 2), for_date=str(self.db.date(self.t + 2).date())), None, None

    def reorder(self):
        P = self.pred['INGR_USE']; hs = sorted(P.horizon.unique())
        s = self.db.q(f'SELECT warehouse_key, material_key, closing_qty FROM Fact_Ingredient_Stock WHERE date_key = {self.dk}').set_index(['warehouse_key', 'material_key']).closing_qty
        sup = self.db.dim('Dim_Material', 'material_key', 'material_id', 'supplier_key').set_index('material_key')
        last = self.db.q('SELECT material_key, MAX(supplier_key) s FROM Fact_Purchase_Receipt GROUP BY 1').dropna().set_index('material_key').s
        for (l, w, m), g in P.groupby(['location_key', 'warehouse_key', 'material_key']):
            daily = float(np.average(g.value)); have = float(s.get((w, m), 0.0))
            if daily > 1e-6 and have < REORDER_COVER_DAYS * daily:
                k = last.get(m, sup.supplier_key.get(m)); q = ORDER_UP_TO_DAYS * daily - have
                yield l, round(q, 2), dict(material=sup.material_id[m], warehouse_key=int(w), stock=round(have, 2), daily_use=round(daily, 2), cover_days=round(have / daily, 1), qty=round(q, 2),
                                           supplier_key=None if pd.isna(k) else int(k)), ('INGR_USE', (l, w, m, hs[0])), None

    # ---------------------------------------------------------------- resource loop
    def flock(self):
        d = self.db.date(self.t + 1); housed = d.month in HOUSED_MONTHS
        f = self.db.q(f"""SELECT f.location_key, h.house_id, k.flock_id, k.planned_depletion_date pd, f.eggs_collected * 1.0 / f.birds_end rate, h.has_range FROM Fact_Flock_Daily f
                          JOIN Dim_Flock k ON k.flock_key = f.flock_key JOIN Dim_Poultry_House h ON h.poultry_house_key = f.house_key WHERE f.date_key = {self.dk} AND f.birds_end > 0""")
        f['left'] = (pd.to_datetime(f.pd) - d).dt.days
        eggs = self.pred['EGG_LAY']; eggs = eggs[eggs.horizon == 7].groupby('location_key').value.sum()
        for l, g in f.groupby('location_key'):
            due = g[g.left <= 14].sort_values('left')
            yield l, len(due), dict(range='HOUSED' if housed else 'OPEN', turnover_due=[dict(house=a, flock=b, days_left=int(c)) for a, b, c in zip(due.house_id, due.flock_id, due.left)],
                                    laying_rate=round(g.rate.mean(), 3), eggs_forecast_7d_ahead=round(float(eggs.get(l, 0)))), None, None

    def fert(self):
        P = self.pred['FERT_OUT']; P = P[P.horizon == 1]
        r = self.db.q(f"""SELECT location_key l, SUM(manure_bedding_kg) a, SUM(spent_coco_kg) b, SUM(spent_peat_perlite_kg) c FROM Fact_Fertilizer_Batch
                          WHERE date_key > {int(self.db.date(self.t - 28).strftime("%Y%m%d"))} AND date_key <= {self.dk} GROUP BY 1""").set_index('l')
        for x in P.itertuples():
            v = r.loc[x.location_key]; s = max(1e-9, v.sum())
            yield x.location_key, round(x.value, 1), dict(output_kg=round(x.value, 1), mix_share=dict(manure_bedding=round(v.a / s, 3), spent_coco=round(v.b / s, 3), spent_peat_perlite=round(v.c / s, 3)),
                                                          hold_until_quality_pass=True), ('FERT_OUT', (x.location_key, 1)), None

    def decide(self):
        self.state()
        D = {'ALLOC': list(self.alloc())}
        D['AMR_INPUT'] = list(self.amr_input(D['ALLOC']))
        D['ENV'] = list(self.env())
        D['TRANSFER'] = list(self.transfer()); D['SHIP'] = list(self.ship())
        D |= self.lc()
        D['STORE_REPL'] = list(self.store_repl()); D['KITCH_PLAN'] = list(self.kitchen()); D['PO_REORDER'] = list(self.reorder())
        D['FLOCK_RANGE'] = list(self.flock()); D['FERT_BATCH'] = list(self.fert())
        return D
