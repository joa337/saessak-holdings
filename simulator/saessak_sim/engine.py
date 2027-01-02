"""Saessak 9-hub synthetic operation simulator.

Follows Saessak_Synthetic_Generation_Rules_20261220.xlsx: operating rules by
module class (SS 8-tier, CS-03, CS-02, CS-01), demand-led allocation
(columns = variety, rows = volume), causal environment -> germination -> yield
-> quality, stock with shelf life, complement-hub transfers, intercompany
transactions, sales and cost. All rows are SYNTHETIC.
"""
import datetime as dt
import json
import math
import os
from collections import defaultdict, deque

import numpy as np
import pandas as pd

from . import finance as F
from . import params as P
from .scenarios import SCENARIOS, active, resolve
from .ai import DemandForecaster, LotModel, confidence_band
from .downstream import Downstream
from .hygiene import Hygiene
from .boxes import BoxLog
from .parties import Parties

HERE = os.path.dirname(__file__)
SCHEMA = json.load(open(os.path.join(HERE, 'schema.json')))


class Table:
    """Column-wise row buffer that only accepts dictionary field names."""

    def __init__(self, tid):
        self.tid = tid
        self.cols = SCHEMA['fact_columns'][tid]
        self.data = defaultdict(list)
        self.n = 0

    def add(self, **kw):
        for k in kw:
            if k not in self.cols:
                raise KeyError(f'{self.tid} has no field {k}')
        for c in self.cols[1:]:
            self.data[c].append(kw.get(c))
        self.n += 1

    def add_many(self, n, **kw):
        """Add n rows; values are scalars or sequences of length n."""
        for k in kw:
            if k not in self.cols:
                raise KeyError(f'{self.tid} has no field {k}')
        for c in self.cols[1:]:
            v = kw.get(c)
            if isinstance(v, (list, np.ndarray, pd.Series)):
                self.data[c].extend(list(v))
            else:
                self.data[c].extend([v] * n)
        self.n += n

    def frame(self, run_id):
        df = pd.DataFrame({c: self.data[c] for c in self.cols[1:]}, columns=self.cols[1:])
        df.insert(0, self.cols[0], np.arange(1, len(df) + 1))
        df['data_class'] = 'SYNTHETIC'
        df['simulation_run_id'] = run_id
        df['source_system'] = 'SYNTH-SIM'
        df['loaded_at'] = dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
        if 'dq_flag_code' in df:
            df['dq_flag_code'] = df['dq_flag_code'].fillna('OK')
        return df


def load_master(folder):
    M = {}
    for f in sorted(os.listdir(folder)):
        if f.endswith('.csv'):
            tid = f[:7]
            df = pd.read_csv(os.path.join(folder, f))
            for c in df.columns:
                if c.endswith('_key') and df[c].dtype == float:
                    df[c] = df[c].astype('Int64')
            M[tid] = df
    # a variety without a product (the cereal sprouts, until they are tested) is master data only: not grown, not written to the run
    grown = set(M['DIM-010'].variety_key.dropna())
    M['DIM-007'] = M['DIM-007'][M['DIM-007'].iloc[:, 0].isin(grown)].reset_index(drop=True)
    M['DIM-114'] = M['DIM-114'][M['DIM-114'].variety_key.isin(grown)].reset_index(drop=True)
    M['DIM-006'] = M['DIM-006'][M['DIM-006'].iloc[:, 0].isin(M['DIM-007'].crop_key)].reset_index(drop=True)
    return M


class Sim:
    def __init__(self, master_dir, scenario='SCN-000', start='2027-01-01', days=90, seed=1, run_id=None, ai=False, events=False, staged=False, boxes=False):
        self.master_dir = master_dir
        self.M = load_master(master_dir)
        self.sc_id = scenario
        self.start = dt.date.fromisoformat(start)
        self.N = days
        self.sc = resolve(SCENARIOS[scenario], self.start, days)
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.rng_dem = np.random.default_rng(seed + 7919)   # demand has its own stream so rules and AI runs face the same orders
        self.rng_f5 = np.random.default_rng(seed + 31337)
        self.rng_env2 = np.random.default_rng(seed + 27449)  # second 8-tier block on floor 3 has its own stream   # floor-5 input timing has its own stream so it does not shift other results
        self.ai = ai
        self.random_events = events
        self.staged = staged
        self.run_id = run_id or f'SIM-{self.start:%Y%m%d}-{scenario}{"-AI" if ai else ""}{"-EV" if events else ""}{"-ST" if staged else ""}-S{seed}'
        self.model_runs = []
        self.T = {tid: Table(tid) for tid in SCHEMA['fact_columns']}
        self.lots = []          # DIM-008 rows
        self.seed_lots = {}     # (hub, var, yyyymm) -> row
        self.substrates = {}
        self.lineage = []
        self.settle = defaultdict(lambda: np.zeros(3))   # (producer hub code, type, product) -> boxes, kg, amount of the day
        self.ic_no = 0
        self._setup()
        self.parties = Parties(self)
        self.box = BoxLog(self, boxes)
        self.hy = Hygiene(self, seed)    # seed, substrate and hygiene records on their own random stream
        self.ds = Downstream(self, seed)  # stores, kitchen, purchasing, logistics center, poultry, fertilizer on their own stream
        self.events = self._draw_events() if events else []

    # ------------------------------------------------------------------ setup
    def key(self, tid, nk):
        df = self.M[tid]
        return int(df.loc[df.iloc[:, 1] == nk].iloc[0, 0])

    def _setup(self):
        M = self.M
        K = lambda tid: dict(zip(M[tid].iloc[:, 1], M[tid].iloc[:, 0]))
        self.k = {tid: K(tid) for tid in M}
        loc = M['DIM-002']
        self.hubs = list(loc['hub_id'])
        self.hub_lat = dict(zip(loc.hub_id, loc.latitude))
        self.hub_grade = {h: (int(g) if pd.notna(g) else None) for h, g in zip(loc.hub_id, loc.hub_grade_key)}
        sa = M['DIM-602']
        self.hub_sa = {h: f'SA-{h[:2]}' for h in self.hubs}
        self.sa_pop = dict(zip(sa.service_area_id, sa.population))
        ax = dict(zip(M['DIM-601'].iloc[:, 0], M['DIM-601'].axis_id))
        self.hub_axis = {h: ax[a] for h, a in zip(loc.hub_id, loc.axis_key)}
        rel = M['DIM-605']
        inv = {v: k for k, v in self.k['DIM-002'].items()}
        self.partner = {}
        self.rel_key = {}
        for _, r in rel.iterrows():
            a, b = inv[int(r.hub_a_key)], inv[int(r.hub_b_key)]
            self.partner[a] = b; self.partner[b] = a
            self.rel_key[(a, b)] = self.rel_key[(b, a)] = int(r.iloc[0])
        # profiles, rules
        prof = M['DIM-110']
        self.class_profile = dict(zip(prof.module_class, prof.operating_profile_code))
        pk = dict(zip(prof.iloc[:, 0], prof.operating_profile_code))
        self.profile_key = {v: k for k, v in pk.items()}
        rules = M['DIM-116']
        self.rule = {}
        for _, r in rules.iterrows():
            self.rule[r.module_class] = dict(key=int(r.iloc[0]), tph=int(r.crates_per_harvest_unit),
                                             hc_key=int(r.harvest_configuration_key), shc_key=int(r.shaft_configuration_key))
        hs = M['DIM-115']
        self.hspec = {pk[int(r.operating_profile_key)]: (int(r.iloc[0]), int(r.harvest_method_key)) for _, r in hs.iterrows()}
        # varieties and products
        var = M['DIM-007']
        self.var = {}
        prod = M['DIM-010']
        prod_by_var = dict(zip(prod.variety_key, prod.iloc[:, 0]))
        prod_id = dict(zip(prod.iloc[:, 0], prod.product_id))
        qs = M['DIM-301']; qs_by_prod = dict(zip(qs.product_key, qs.iloc[:, 0]))
        self.qs_max_defect = dict(zip(qs.iloc[:, 0], qs.max_defect_rate_pct.fillna(2.0)))
        for _, r in var.iterrows():
            p = pk[int(r.operating_profile_key)]
            vk = int(r.iloc[0]); prk = int(prod_by_var[vk])
            self.var[r.variety_id] = dict(key=vk, crop=int(r.crop_key), profile=p, cycle=int(r.standard_cycle_days),
                                          dark=int(r.standard_dark_days), seed_rate=r.seed_rate_g_per_crate,
                                          prod=prk, prod_id=prod_id[prk], qs=int(qs_by_prod[prk]))
        self.profile_vars = defaultdict(list)
        for v, d in self.var.items():
            self.profile_vars[d['profile']].append(v)
        # recipes and setpoints
        rc = M['DIM-102']
        self.recipes = defaultdict(dict)
        var_by_key = {d['key']: v for v, d in self.var.items()}
        for _, r in rc.iterrows():
            self.recipes[var_by_key[int(r.variety_key)]][r.recipe_version] = int(r.iloc[0])
        sp = M['DIM-202']
        stg = dict(zip(M['DIM-009'].iloc[:, 0], M['DIM-009'].stage_code))
        par = dict(zip(M['DIM-201'].iloc[:, 0], M['DIM-201'].parameter_code))
        self.phys = {r.parameter_code: (float(r.physical_min), float(r.physical_max)) for _, r in M['DIM-201'].iterrows()}
        self.setpoint = {}
        for _, r in sp.iterrows():
            self.setpoint[(int(r.recipe_key), stg[int(r.growth_stage_key)], par[int(r.parameter_key)])] = (float(r.target_value), int(r.iloc[0]))
        # modules and shafts
        mod = M['DIM-004']; fac = M['DIM-003']
        fac_hub = {int(f.iloc[0]): inv[int(f.location_key)] for _, f in fac.iterrows()}
        pos = M['DIM-005']
        self.modules = []
        for _, m in mod.iterrows():
            mk = int(m.iloc[0]); cls = m.module_class; p = self.class_profile[cls]
            ps = pos[pos.module_key == mk].sort_values(['row_no', 'column_no'])
            cols = ps.column_no.to_numpy(); rows = ps.row_no.to_numpy()
            groups = (rows - 1) // P.SHAFT_GROUP_ROWS
            vlist = self.profile_vars[p]
            ncol = int(m.column_count)
            col_var = np.array([j % len(vlist) for j in range(ncol)])  # AL-01: columns spread over varieties
            self.modules.append(dict(
                key=mk, id=m.module_id, hub=fac_hub[int(m.facility_key)], fac=int(m.facility_key), cls=cls, profile=p,
                ncol=ncol, nrow=int(m.row_count), cols=cols, rows=rows, groups=groups, G=int(groups.max()) + 1,
                pos_key=ps.iloc[:, 0].to_numpy(), shaft_id=ps.shaft_id.to_numpy(), vars=vlist, col_var=col_var,
                tph=self.rule[cls]['tph'], cycle=self.var[vlist[0]]['cycle'], dark=self.var[vlist[0]]['dark']))
        self.W = max(m['cycle'] for m in self.modules) + 2   # warm-up days
        self.D = self.W + self.N
        # people, customers
        org = M['DIM-011']; emp = M['DIM-014']
        org_hub = {int(r.iloc[0]): r.org_unit_id.split('-')[1] for _, r in org.iterrows()}
        self.inspectors = defaultdict(list)
        for _, e in emp.iterrows():
            if e.job_role == 'Inspector':
                self.inspectors[org_hub[int(e.org_unit_key)]].append(int(e.iloc[0]))
        cus = M['DIM-013']
        sa_inv = {int(r.iloc[0]): r.service_area_id for _, r in sa.iterrows()}
        store = M['DIM-608']
        store_key = {('Own store ' + s.store_id[4:]): int(s.iloc[0]) for _, s in store.iterrows()}
        ch = {'Own store': 'STORE', 'Canteen': 'CANTEEN', 'Restaurant': 'REST', 'Internal kitchen': 'INTERNAL', 'Bakery': 'INTERNAL'}
        self.customers = defaultdict(list)
        for _, c in cus.iterrows():
            if c.customer_type not in ch:
                continue   # farms buy fertilizer only (downstream.py)
            if pd.isna(c.service_area_key):
                continue   # Seoul delivery-only customers: not simulated in this version
            self.customers[sa_inv[int(c.service_area_key)]].append(dict(
                key=int(c.iloc[0]), id=c.customer_id, type=c.customer_type, line=int(c.delivery_line_key),
                store=store_key.get(c.customer_name), internal=str(c.is_internal) == 'True', channel=self.k['DIM-406'][ch[c.customer_type]]))
        self.agreement = {int(r.customer_key): int(r.iloc[0]) for _, r in M['DIM-413'].iterrows() if r.agreement_stage == 'DIRECT'}
        self.plid_lot = {}
        self.product_lots = []; self.pl_key = {}; self.pl_prod = {}; self.pl_producer = {}   # DIM-124 rows and look-ups
        # demand base (P-18): 85% of network capacity per profile, split by population, equal by variety
        cap = defaultdict(float)
        self.hub_cap = defaultdict(float)
        for m in self.modules:
            c = len(m['cols']) * m['tph'] * P.BASE_YIELD_KG_PER_CRATE[m['profile']]
            cap[m['profile']] += c; self.hub_cap[(m['hub'], m['profile'])] += c
        totpop = sum(self.sa_pop.values())
        wmean = sum(P.WEEKDAY_FACTOR) / 7
        self.base = {}
        for p, c in cap.items():
            vs = self.profile_vars[p]
            for sa_id, pop in self.sa_pop.items():
                for v in vs:
                    self.base[(sa_id, v)] = P.DEMAND_SHARE_OF_CAPACITY * c * pop / totpop / len(vs) / wmean
        self.producers = defaultdict(list)
        for (h, p), c in self.hub_cap.items():
            self.producers[p].append(h)
        # customer product choice (fixed for the run)
        self.cust_prod = {}
        allv = list(self.var)
        for sa_id, cl in self.customers.items():
            for c in cl:
                n = min(P.PRODUCTS_PER_CUSTOMER, len(allv))
                ch_ = self.rng.choice(allv, size=n, replace=False)
                self.cust_prod[c['key']] = {v: self.rng.uniform(0.5, 1.5) for v in ch_}
        # make sure every product has at least one buyer per area
        for sa_id, cl in self.customers.items():
            for v in allv:
                if not any(v in self.cust_prod[c['key']] for c in cl):
                    self.cust_prod[cl[self.rng.integers(len(cl))]['key']][v] = 1.0
        if self.staged:
            self._stage_hubs()
        # prices
        pr = M['DIM-409']
        self.price = {}
        for _, r in pr.iterrows():
            self.price[(int(r.product_key), r.price_type)] = (float(r.unit_price_local), int(r.iloc[0]))

    def _stage_hubs(self):
        """Staged opening: only hubs open in this calendar year run. Demand per area keeps its full-network base
        (population share of 85% of all-hub capacity) and is scaled by the ramp-up of the area's hub."""
        y = self.start.year
        op = [h for h in self.hubs if P.OPENING_YEAR.get(h, 0) <= y]
        self.new_hubs = {h for h in op if P.OPENING_YEAR.get(h) == y}
        self.sa_new = {self.hub_sa[h] for h in self.new_hubs}
        self.area_ramp = {self.hub_sa[h]: P.RAMP_UP[min(y - P.OPENING_YEAR[h], len(P.RAMP_UP) - 1)] for h in op}
        self.hubs = op
        self.hub_sa = {h: self.hub_sa[h] for h in op}
        self.modules = [m for m in self.modules if m['hub'] in op]
        self.partner = {a: b for a, b in self.partner.items() if a in op and b in op}
        self.hub_cap = defaultdict(float, {k_: v_ for k_, v_ in self.hub_cap.items() if k_[0] in op})
        self.producers = defaultdict(list, {p: [h for h in hs if h in op] for p, hs in self.producers.items()})

    # ------------------------------------------------------------- helpers
    def date(self, t):
        return self.start + dt.timedelta(days=int(t))

    def dkey(self, t):
        return int(self.date(t).strftime('%Y%m%d'))

    def ts(self, t, hh=0, mm=0):
        return f'{self.date(t).isoformat()}T{hh:02d}:{mm:02d}:00Z'

    # ------------------------------------------------------------------ consignment: who owns a box, and what is settled
    @staticmethod
    def owner(plid):
        """Hub code of the production company that packed the box (PL-date-hub-serial)."""
        return plid.split('-')[2]

    def owner_key(self, plid):
        return self.k['DIM-606'][f'ENT-APC-{self.owner(plid)}']

    def add_product_lot(self, plid, kind, h, prod, to, n, kg, variety=None, life=None, released=(5, 0)):
        """One DIM-124 row. The simulator holds nothing back, so every product LOT is released when it is made."""
        key = len(self.product_lots) + 1
        farm = self.parties.farm[self.k['DIM-002'][h]]
        self.pl_key[plid] = key; self.pl_prod[plid] = prod; self.pl_producer[key] = farm
        self.product_lots.append(dict(product_lot_key=key, product_lot_id=plid, lot_type=kind, product_key=prod, variety_key=variety, location_key=self.k['DIM-002'][h],
                                      producer_party_key=farm, packed_date=self.date(to).isoformat(), use_by_date=self.date(to + life).isoformat() if life else None,
                                      quantity_packed=int(n), net_weight_kg=round(float(kg), 3), release_status='RELEASED', release_ts=self.ts(to, *released), released_by_key=None))
        return key

    def request_id(self, to, h, v):
        return f'REQ-{self.dkey(to)}-{h[:2]}-{v[4:]}'

    def step_counts(self, to, m, lot, steps, rejected=0):
        """FACT-056. The simulator loses no crate between steps; crates with defects are taken out at harvest."""
        for code, hh in steps:
            rej = rejected if code == 'HARV' else 0
            self.T['FACT-056'].add(date_key=self.dkey(to), event_ts=self.ts(to, hh), location_key=self.k['DIM-002'][m['hub']], module_key=m['key'], lot_key=lot['key'],
                                   process_key=self.k['DIM-101'][code], crates_in=lot['crates'], crates_out=lot['crates'] - rej, crates_rejected=rej, count_method='SCAN')

    def lc_site(self, h):
        return self.k['DIM-607'][f'SITE-{h[:2]}01-LC']

    def box_in(self, to, h, plid, start, n, **kw):
        site = self.lc_site(h)
        self.box.scan('CENTER_IN', self.ts(to, 5, 40), h, plid, start, n, site, self.pl_producer[self.pl_key[plid]], self.parties.site[site],
                      warehouse_key=self.k['DIM-403'][f'WH-{h[:2]}-LC'], **kw)

    def by_owner(self, lots):
        out = defaultdict(int)
        for x in lots:
            if x[1]:
                out[self.owner(x[0])] += x[1]
        return dict(sorted(out.items()))

    def add_ic(self, T, to, typ, producer, prod, boxes, kg, amount, seller, buyer, from_site, to_site, price_key=None, rate=None):
        d = self.date(to)
        due = (d.replace(day=1) + dt.timedelta(days=32)).replace(day=P.SETTLEMENT_DAY)
        amount = round(amount, 0)
        self.ic_no += 1
        T['FACT-020'].add(date_key=self.dkey(to), invoice_id=f'ICI-{self.dkey(to)}-{self.ic_no:06d}', line_no=1, transaction_type_key=self.k['DIM-610'][typ],
                          seller_entity_key=self.k['DIM-606'][seller], buyer_entity_key=self.k['DIM-606'][buyer],
                          from_site_key=self.k['DIM-607'][f'SITE-{from_site}'], to_site_key=self.k['DIM-607'][f'SITE-{to_site}'],
                          product_key=prod, price_key=price_key, quantity_boxes=int(boxes) or None, quantity_kg=round(float(kg), 1),
                          unit_price_local=None, currency_code='KRW', amount_local=amount, amount_usd=round(amount / P.FX_KRW_PER_USD, 2),
                          settlement_id=f'STL-{d:%Y%m}-{producer}', commission_rate_pct=rate,
                          tax_document_type={'CONS': 'STATEMENT', 'COMM': 'TAX_INVOICE', 'RETURN': 'NONE'}.get(typ, 'INVOICE'),
                          settlement_due_date=None if typ == 'RETURN' else due.isoformat())

    def flush_settlement(self, T, to):
        """One line per producer, type and product and day; the commission on consigned sales is its own line."""
        for (own, typ, prod), (b, kg, amt) in sorted(self.settle.items()):
            farm = f'ENT-APC-{own}'; ship, lc = f'{own}01-SHIP', f'{own}01-LC'
            self.add_ic(T, to, typ, own, prod, b, kg, amt, farm, 'ENT-KR', ship, lc, rate=100 * P.COMMISSION_RATE if typ == 'CONS' else None)
            if typ == 'CONS':
                self.add_ic(T, to, 'COMM', own, prod, b, kg, round(amt, 0) * P.COMMISSION_RATE, 'ENT-KR', farm, lc, ship, rate=100 * P.COMMISSION_RATE)
        self.settle.clear()

    def sc_on(self, t):
        return active(self.sc, t)

    def demand_factor(self, sa_id, t):
        f = self.sc.get('demand_factor', {})
        x = f.get(sa_id, 1.0) if (f and self.sc_on(t)) else 1.0
        e = self.ev_on('Demand spike', t, target=sa_id) if self.events else None
        return x * (e['size'] if e else 1.0)

    def exp_demand(self, sa_id, v, t):
        b = self.base[(sa_id, v)] * P.WEEKDAY_FACTOR[self.date(t).weekday()]
        if self.staged:
            if not self.producers[self.var[v]['profile']]:
                return 0.0           # no open hub grows this profile yet
            if sa_id in self.sa_new and t < self.var[v]['cycle']:
                return 0.0           # a new hub sells from its first harvest
            b *= self.area_ramp.get(sa_id, 0.0)
        return b

    def hub_plan_kg(self, h, v, t):
        """Demand a hub plans for: own area (if it grows the profile) plus a capacity share of areas that cannot."""
        p = self.var[v]['profile']
        prods = self.producers[p]
        if h not in prods:
            return 0.0
        own = self.exp_demand(self.hub_sa[h], v, t)
        orphan = sum(self.exp_demand(self.hub_sa[o], v, t) for o in self.hubs if o not in prods)
        share = self.hub_cap[(h, p)] / sum(self.hub_cap[(x, p)] for x in prods)
        return own + orphan * share

    def planned_crates(self, h, v, to):
        """Crates of a variety a hub plans to sow on a day under the rule plan (seed orders look ahead with it)."""
        c = self.var[v]['cycle']; prof = self.var[v]['profile']
        same = [m for m in self.modules if m['hub'] == h and m['profile'] == prof]
        if not same:
            return 0
        kg = self.hub_plan_kg(h, v, to + c) * (1 + P.SAFETY_STOCK_FRAC); tot = sum(m['ncol'] for m in same)
        n = 0
        for m in same:
            cols = int((m['col_var'] == m['vars'].index(v)).sum()) if v in m['vars'] else 0
            if cols:
                rows = min(m['nrow'], math.ceil(kg * m['ncol'] / tot / P.BASE_YIELD_KG_PER_CRATE[prof] / (cols * m['tph'])))
                n += int(rows) * cols * m['tph']
        return n

    def seed_lot(self, h, v, t):
        d = self.date(t)
        sg = self.sc.get('seed_germ', {})
        bad = (h, v) in sg and self.sc_on(t)     # SCN-S3: a weak seed lot received when the window opens
        ev = self.ev_on('Weak seed lot', t, hub=h, target=v) if getattr(self, 'events', None) else None
        if ev and not bad:
            sg = {(h, v): ev['size']}; bad = True
        kk = (h, v, d.strftime('%Y%m') + ('W' if bad else ''))
        if kk not in self.seed_lots:
            rate = sg[(h, v)] if bad else float(self.rng.uniform(*P.SEED_TESTED_GERM_RANGE))
            self.seed_lots[kk] = dict(key=len(self.seed_lots) + 1, id=f'SEED-{h[:2]}-{v[4:]}-{kk[2]}', var=self.var[v]['key'],
                                      rate=round(rate, 2), received=((d - dt.timedelta(days=1)) if bad else (d.replace(day=1) - dt.timedelta(days=7))).isoformat())
        return self.seed_lots[kk]

    def substrate(self, h, t):
        d = self.date(t); kk = (h, d.strftime('%Y%m'))
        if kk not in self.substrates:
            self.substrates[kk] = dict(key=len(self.substrates) + 1, id=f'SUB-{h[:2]}-{kk[1]}', received=(d.replace(day=1) - dt.timedelta(days=7)).isoformat())
        return self.substrates[kk]

    # ----------------------------------------------------------- environment
    def _environment(self):
        rng = self.rng; D = self.D + self.W   # arrays run past the end so LOTs sown late still have an environment
        doy = np.array([self.date(t - self.W).timetuple().tm_yday for t in range(D)])
        self.t_out = {}
        for h in self.hubs:
            base = 12.5 - 14 * np.cos(2 * np.pi * (doy - 15) / 365) - (self.hub_lat[h] - 36.0)
            x = base + rng.normal(0, 2, D)
            heat = self.sc.get('heat', {})
            if h in heat:
                for t in range(D):
                    if self.sc_on(t - self.W):
                        x[t] += heat[h]
            self.t_out[h] = x
        self.faults = []   # (module, group, kind, start t, end t)
        for m in self.modules:
            G = m['G']
            ar = np.zeros((G, D))
            e = rng.normal(0, P.DAILY_DEV_SD['TEMP'], (G, D))
            for t in range(1, D):
                ar[:, t] = 0.6 * ar[:, t - 1] + e[:, t]
            devT = ar + P.WEATHER_COEF * (self.t_out[m['hub']] - 18.0)[None, :]
            devRH = rng.normal(0, P.DAILY_DEV_SD['RH'], (G, D))
            devCO2 = rng.normal(0, P.DAILY_DEV_SD['CO2'], (G, D))
            pr = 1 + rng.normal(0, P.DAILY_DEV_SD['PPFD'], (G, D))
            hv = np.zeros((G, D), bool); li = np.zeros((G, D), bool)
            for kind, arr in (('HVAC', hv), ('LIGHT', li)):
                fail = rng.random((G, D)) < P.DAILY_FAILURE_PROB
                for g, t in zip(*np.nonzero(fail)):
                    L = int(rng.integers(P.FAILURE_DAYS[0], P.FAILURE_DAYS[1] + 1))
                    arr[g, t:t + L] = True
                    self.faults.append((m, int(g), kind, int(t), int(min(D, t + L))))
            for e in getattr(self, 'events', []):
                if e['type'] == 'Module HVAC outage' and e['target'] == m['id']:
                    s0 = self.W + e['start']; s1 = s0 + e['days']
                    hv[:, s0:s1] = True
                    for g in range(G):
                        self.faults.append((m, g, 'HVAC', s0, s1))
            if m['id'] in self.sc.get('hvac_down', []):
                s0 = self.W + self.sc['start']; s1 = s0 + self.sc['days']
                hv[:, s0:s1] = True
                for g in range(G):
                    self.faults.append((m, g, 'HVAC', s0, s1))
            devT = devT + hv * P.HVAC_FAULT_TEMP_RISE
            devRH = devRH + hv * 8.0
            pr = np.where(li, 0.0, pr)
            m.update(devT=devT, devRH=devRH, devCO2=devCO2, pr=pr)

    def group_effects(self, m, g, s, version):
        """Causal model C-03 to C-06 for one shaft group and sowing day (array index s)."""
        c, d = m['cycle'], m['dark']
        dT = 2.0 if version == 'v1.1-T' else 0.0
        fl = 1.25 if version == 'v1.1-L' else 1.0
        dark = slice(s, s + d); light = slice(s + d, s + c)
        dark_dev = float(np.mean(np.abs(m['devT'][g, dark] + dT)))
        light_dev = float(np.mean(np.abs(m['devT'][g, light] + dT)))
        ratio = float(np.mean(m['pr'][g, light] * fl))
        fT = max(0.0, 1 - P.YIELD_LOSS_PER_DEGC * light_dev)
        fL = min(ratio, P.PPFD_RATIO_CAP) ** P.PPFD_YIELD_EXPONENT if ratio > 0 else 0.0
        rh_hours = float(np.sum(np.maximum(0, m['devRH'][g, s:s + c] - P.RH_TOLERANCE) * 4.8))
        logit = math.log(P.BASE_DEFECT_PROB / (1 - P.BASE_DEFECT_PROB)) + math.log(P.DEFECT_ODDS_PER_10H_RH) * rh_hours / 10
        pdef = 1 / (1 + math.exp(-logit))
        return dict(germ_loss=P.GERM_LOSS_PER_DEGC_DARK * max(0.0, dark_dev - 0.25), fT=fT, fL=fL, pdef=pdef,
                    light_dev=light_dev, ratio=ratio)

    # ------------------------------------------------------------- AI helpers
    def exec_key(self, model_key, to):
        """One Dim_Model_Execution row per model and day it runs."""
        kk = (model_key, to)
        if kk not in self._exec:
            self._exec[kk] = len(self.model_runs) + 1
            self.model_runs.append(dict(model_execution_key=self._exec[kk], run_id=f'EXE-{self.dkey(to)}-M{model_key}',
                                        model_key=model_key, run_ts=self.ts(to, 4), input_cutoff_ts=self.ts(to - 1, 23, 59),
                                        code_version='saessak_sim 0.2', run_status='Succeeded'))
        return self._exec[kk]

    def fc(self, sa_id, v, to):
        if (sa_id, v) not in self.fcst.level:     # no sales history yet (new hub): start from the sales plan
            return self.exp_demand(sa_id, v, to), P.DEMAND_CV
        return self.fcst.forecast((sa_id, v), self.date(to).weekday())

    def hub_fc(self, h, v, to):
        """Forecast kg and standard deviation of the demand a producing hub plans for (own area plus share of areas that cannot grow it)."""
        p = self.var[v]['profile']; prods = self.producers[p]
        if h not in prods:
            return 0.0, 0.0
        share = self.hub_cap[(h, p)] / sum(self.hub_cap[(x, p)] for x in prods)
        mean = 0.0; var = 0.0
        for a, w in [(self.hub_sa[h], 1.0)] + [(self.hub_sa[o], share) for o in self.hubs if o not in prods]:
            f, r = self.fc(a, v, to)
            mean += w * f; var += (w * f * r) ** 2
        return mean, math.sqrt(var)

    def lot_features(self, m, lot, s):
        g = np.unique(m['groups'][lot['mask']])
        dT = 2.0 if lot['ver'] == 'v1.1-T' else 0.0
        dark = slice(s, s + m['dark'])
        dark_dev = float(np.mean(np.abs(m['devT'][g, dark] + dT)))
        rh = float(np.mean(np.sum(np.maximum(0, m['devRH'][g, dark] - P.RH_TOLERANCE) * 4.8, axis=1)))
        return LotModel.features(lot['seed']['rate'], lot['ver'], dark_dev, rh, m['profile'])

    def _ai_allocate(self, h, v, t, to, c, exp_harvest, ai_plan, dem_pid, write):
        """MDL-ALLOC: forecast + z x sd - projected surplus at harvest day; returns (hub kg to plan, expected yield ratio)."""
        vd = self.var[v]; p = vd['profile']
        Fd, sd = self.hub_fc(h, v, to + c)
        b = 0.0
        for d in (range(max(t + 1, t + c - P.SHELF_LIFE_DAYS + 1), t + c) if P.AI_SURPLUS_WEIGHT > 0 else []):
            fdd, _ = self.hub_fc(h, v, d - self.W)
            b = max(0.0, b + exp_harvest.get((h, v, d), 0.0) - fdd)
        need = max(0.0, Fd + P.AI_SERVICE_Z * sd - P.AI_SURPLUS_WEIGHT * b)
        # expected yield ratio for a LOT sown today (no dark-stage data yet)
        seed = self.seed_lot(h, v, to)
        yr, _, _ = self.lotm.predict(LotModel.features(seed['rate'], 'v1.0', self.prior_dark_dev, 0.0, p))
        yr = min(1.3, max(0.5, yr))
        if write:
            rule = self.hub_plan_kg(h, v, to + c) * (1 + P.SAFETY_STOCK_FRAC)
            pid = dem_pid.get((self.hub_sa[h], v, to + c, c))
            self.T['FACT-018'].add(date_key=self.dkey(to), decision_ts=self.ts(to, 4, 30), decision_id=f'DEC-ALLOC-{self.dkey(to)}-{h[:2]}-{v[4:]}',
                                   run_key=self.exec_key(5, to), model_key=5, decision_type_key=self.k['DIM-504']['ALLOC'],
                                   optimization_target_key=self.k['DIM-503']['LOSTSALES'], location_key=self.k['DIM-002'][h],
                                   based_on_prediction_id=pid, decision_value=round(need, 1),
                                   decision_payload=json.dumps(dict(variety=v, harvest_date=self.date(to + c).isoformat(), forecast_kg=round(Fd, 1),
                                                                    buffer_kg=round(P.AI_SERVICE_Z * sd, 1), projected_surplus_kg=round(b, 1),
                                                                    expected_yield_ratio=round(yr, 3), rule_plan_kg=round(rule, 1))),
                                   approval_status='Auto-approved (simulation)', execution_ref=f'PLAN-{self.dkey(to)}-01')
        return need, yr

    def _draw_events(self):
        """Random events (P-29 to P-32): drawn once from their own random stream, unknown to planning."""
        r = np.random.default_rng(self.seed + 104729)
        ev = []
        for t in range(self.N):
            if r.random() < P.EV_MODULE_OUTAGE_PER_DAY:
                m = self.modules[int(r.integers(len(self.modules)))]
                ev.append(dict(type='Module HVAC outage', hub=m['hub'], target=m['id'], start=t, days=int(r.integers(2, 5)), size=P.HVAC_FAULT_TEMP_RISE))
            if r.random() < P.EV_DEMAND_SPIKE_PER_DAY:
                h = self.hubs[int(r.integers(len(self.hubs)))]
                ev.append(dict(type='Demand spike', hub=h, target=self.hub_sa[h], start=t, days=int(r.integers(2, 6)), size=round(float(r.uniform(1.4, 1.8)), 2)))
            if r.random() < P.EV_LOGISTICS_PER_DAY:
                h = self.hubs[int(r.integers(len(self.hubs)))]
                ev.append(dict(type='Logistics disruption', hub=h, target=f'WH-{h[:2]}-LC', start=t, days=int(r.integers(1, 3)), size=P.EV_LOGISTICS_DELIVERED_SHARE))
            if r.random() < P.EV_SEED_PROBLEM_PER_DAY:
                h = self.hubs[int(r.integers(len(self.hubs)))]
                vs = [v for v in self.var if h in self.producers[self.var[v]['profile']]]
                v = vs[int(r.integers(len(vs)))]
                ev.append(dict(type='Weak seed lot', hub=h, target=v, start=t, days=int(r.integers(7, 15)), size=round(float(r.uniform(65, 80)), 1)))
        return ev

    def ev_on(self, typ, to, **match):
        for e in self.events:
            if e['type'] == typ and e['start'] <= to < e['start'] + e['days'] and all(e.get(k_) == v_ for k_, v_ in match.items()):
                return e
        return None

    # ------------------------------------------------------------- main loop
    def run(self, log=print):
        self._environment()
        W, D = self.W, self.D
        rng = self.rng
        sown = {}                      # (module idx, s) -> list of lot dicts
        exp_harvest = defaultdict(float)   # (hub, var, t) -> expected kg
        stock = defaultdict(deque)     # (hub, var) -> deque of [harvest t, boxes, product lot id]
        lot_seq = defaultdict(int); bt_no = defaultdict(int)
        pl_seq = defaultdict(int)
        transfers_in = defaultdict(list)    # t -> list of (hub, var, boxes, plid, harvest t)
        T = self.T
        k = self.k
        kSTAGE = k['DIM-009']; kPAR = k['DIM-201']
        sales_doc = 0; order_no = 0; ship_no = 0; trf_no = 0
        demand_week = defaultdict(lambda: [0.0, 0.0])
        cost_month = defaultdict(float)
        self._exec = {}
        self.fcst = DemandForecaster(); self.lotm = LotModel()
        ai_plan = {}; dem_pid = {}; self.prior_dark_dev = 0.3
        kPT = k['DIM-502']; kCB = k['DIM-505']; kDT = k['DIM-504']; kOT = k['DIM-503']

        for t in range(D):
            to = t - W                 # day offset from start; >= 0 is written
            write = to >= 0
            if self.ai and t % P.AI_RETRAIN_EVERY_DAYS == 0 and self.lotm.train(t):
                self.prior_dark_dev = float(np.mean([x[4] for x in self.lotm.X[-2000:]]))
                self.exec_key(1, to); self.exec_key(2, to)
            if self.ai and write:
                # demand forecasts: one day ahead (transfers) and one cycle ahead (sowing)
                ek = self.exec_key(3, to)
                for sa_id in sorted(set(self.hub_sa.values())):
                    hub = [h for h in self.hubs if self.hub_sa[h] == sa_id][0]
                    for v, vd in self.var.items():
                        for hz in sorted({1, vd['cycle']}):
                            f, r = self.fc(sa_id, v, to + hz)
                            dem_pid[(sa_id, v, to + hz, hz)] = T['FACT-017'].n + 1
                            T['FACT-017'].add(date_key=self.dkey(to), run_key=ek, model_key=3, prediction_type_key=kPT['DEMAND'],
                                              confidence_band_key=kCB[confidence_band(r)], location_key=k['DIM-002'][hub], variety_key=vd['key'],
                                              product_key=vd['prod'], market_key=k['DIM-408'][f'MKT-{sa_id}'], predicted_value=round(f, 2),
                                              lower_bound=round(max(0.0, f * (1 - 1.645 * r)), 2), upper_bound=round(f * (1 + 1.645 * r), 2),
                                              horizon_days=hz, feature_snapshot_id=f'FS-{self.dkey(to)}-{sa_id}-{v}')
            dk = self.dkey(to)
            # ---------------- request, plan and sow (FACT-048, FACT-001, FACT-002 SOW, DIM-008) ----------------
            asked = {}                 # (hub, variety) -> [requested kg, kg the plan is expected to give, days to harvest]
            for mi, m in enumerate(self.modules):
                h = m['hub']; c = m['cycle']; tph = m['tph']
                if self.staged and to < 0 and h in self.new_hubs:
                    continue         # a hub opening this year starts empty on 1 January
                cap = 1.0
                rc = self.sc.get('row_cap', {})
                if h in rc and m['cls'] == 'SS' and self.sc_on(to):
                    cap = rc[h]
                lots = []
                same = [x for x in self.modules if x['hub'] == h and x['profile'] == m['profile']]
                tot_cols = sum(x['ncol'] for x in same)
                for vi, v in enumerate(m['vars']):
                    colmask = m['col_var'] == vi
                    ncols_v = int(colmask.sum())
                    if ncols_v == 0:
                        continue
                    base_y = P.BASE_YIELD_KG_PER_CRATE[m['profile']]
                    if self.ai:
                        if (h, v, t) not in ai_plan:
                            ai_plan[(h, v, t)] = self._ai_allocate(h, v, t, to, c, exp_harvest, ai_plan, dem_pid, write)
                        hub_kg, yr = ai_plan[(h, v, t)]; need_kg = hub_kg
                        plan_kg = hub_kg * m['ncol'] / tot_cols
                        crates = plan_kg / (base_y * yr)
                    else:
                        plan_kg = self.hub_plan_kg(h, v, to + c) * m['ncol'] / tot_cols * (1 + P.SAFETY_STOCK_FRAC)
                        crates = plan_kg / base_y
                        need_kg = self.hub_plan_kg(h, v, to + c) * (1 + P.SAFETY_STOCK_FRAC); yr = 1.0
                    rows = int(min(m['nrow'] * cap, math.ceil(crates / (ncols_v * tph))))
                    asked.setdefault((h, v), [need_kg, 0.0, c])[1] += rows * ncols_v * tph * base_y * yr
                    if write:
                        T['FACT-001'].add(date_key=dk, request_id=self.request_id(to, h, v), plan_version=f'PLAN-{dk}-01', location_key=k['DIM-002'][h], module_key=m['key'],
                                          crop_key=self.var[v]['crop'], variety_key=self.var[v]['key'], product_key=self.var[v]['prod'],
                                          operating_profile_key=self.profile_key[m['profile']], shaft_configuration_key=self.rule[m['cls']]['shc_key'],
                                          planned_rows=rows, planned_crates=rows * ncols_v * tph,
                                          source_decision_id=(f'DEC-ALLOC-{dk}-{h[:2]}-{v[4:]}' if self.ai and h in self.producers[m['profile']] else None),
                                          planned_output_kg=round(rows * ncols_v * tph * P.BASE_YIELD_KG_PER_CRATE[m['profile']], 2))
                    if rows == 0:
                        continue
                    shaft_mask = np.isin(m['cols'] - 1, np.nonzero(colmask)[0]) & (m['rows'] <= rows)
                    ratio0 = ai_plan[(h, v, t)][1] if self.ai else 1.0
                    exp_harvest[(h, v, t + c)] += shaft_mask.sum() * tph * base_y * ratio0
                    # recipe per shaft group (SCN-A1 splits groups across recipe versions)
                    versions = ['v1.0']
                    if v in self.sc.get('recipe_split', []):
                        versions = ['v1.0', 'v1.1-T', 'v1.1-L']
                    sl = self.seed_lot(h, v, to)
                    for ver in versions:
                        gm = shaft_mask & ((m['groups'] % len(versions)) == versions.index(ver))
                        if not gm.any():
                            continue
                        lot_seq[to] += 1
                        lot_id = f'LOT-{self.date(to):%Y%m%d}-{lot_seq[to]:04d}'
                        hx = self.hy.on_sow(h, v, m, sl, int(gm.sum()) * tph, to)
                        lot = dict(key=len(self.lots) + 1, id=lot_id, mi=mi, var=v, ver=ver, recipe=self.recipes[v][ver],
                                   mask=gm, s=t, seed=sl, crates=int(gm.sum()) * tph,
                                   exp_kg=int(gm.sum()) * tph * base_y * ratio0)
                        self.lots.append(dict(production_lot_key=lot['key'], lot_id=lot_id, module_key=m['key'], crop_key=self.var[v]['crop'],
                                              variety_key=self.var[v]['key'], recipe_key=lot['recipe'], seed_lot_key=sl['key'], seed_treatment_batch_key=hx['seed_treatment_batch_key'],
                                              substrate_key=hx['substrate_key'], substrate_mix_key=hx['substrate_mix_key'],
                                              substrate_treatment_batch_key=hx['substrate_treatment_batch_key'],
                                              operating_profile_key=self.profile_key[m['profile']], shaft_configuration_key=self.rule[m['cls']]['shc_key'],
                                              harvest_spec_key=self.hspec[m['profile']][0], operating_rule_key=self.rule[m['cls']]['key'],
                                              sowing_date=self.date(to).isoformat(), planned_harvest_date=self.date(to + c).isoformat(),
                                              crate_count=lot['crates'], production_status_key=k['DIM-106']['RUN']))
                        lots.append(lot)
                        if write:
                            self.step_counts(to, m, lot, (('SEED', 5), ('SOW', 6), ('FIX', 7), ('FLIFT', 8), ('STACK', 9), ('AMR', 10), ('LOAD', 11)))
                            n = int(gm.sum())
                            T['FACT-002'].add(date_key=dk, event_ts=self.ts(to, 5), lot_key=lot['key'], module_key=m['key'],
                                              crop_key=self.var[v]['crop'], variety_key=self.var[v]['key'], process_key=k['DIM-101']['SEED'],
                                              operation_key=k['DIM-105']['SEEDW'], crate_count=lot['crates'],
                                              seed_input_g=round(lot['crates'] * (self.var[v]['seed_rate'] if pd.notna(self.var[v]['seed_rate']) else 0) * (1 + rng.normal(0, 0.02)), 1),
                                              production_status_key=k['DIM-106']['RUN'])
                            T['FACT-002'].add_many(n, date_key=dk, event_ts=self.ts(to, 6), lot_key=lot['key'], module_key=m['key'],
                                                   position_key=m['pos_key'][gm], crop_key=self.var[v]['crop'], variety_key=self.var[v]['key'],
                                                   process_key=k['DIM-101']['SOW'], operation_key=k['DIM-105']['SOWM'],
                                                   harvest_unit_id=[f"{m['id']}-{s_}-{self.date(to):%Y%m%d}" for s_ in m['shaft_id'][gm]],
                                                   tier_no=1, crate_count=tph, production_status_key=k['DIM-106']['RUN'])
                sown[(mi, t)] = lots
                # floor-5 input (FACT-023): frames go up the inter-floor lifts in column and row order, are stacked into bundles
                # of the module's tiers per harvest, and 5 AMRs place the bundles of up to 5 rows of one column together
                if write and lots:
                    rate = P.FLIFT_CYCLE_SEC / P.FLIFTS_ACTIVE / 60.0       # minutes per frame for the module
                    t0 = P.INPUT_START_HOUR * 60.0; nfr = 0; fleet = t0
                    for lot in lots:
                        idx = np.nonzero(lot['mask'])[0]
                        cs_, rs_ = m['cols'][idx], m['rows'][idx]
                        for col in np.unique(cs_):
                            rr = np.sort(rs_[cs_ == col])
                            for gi in np.unique((rr - 1) // P.AMR_FLEET):
                                grp = rr[(rr - 1) // P.AMR_FLEET == gi]
                                nb = len(grp); start = t0 + nfr * rate; nfr += nb * tph
                                ready = t0 + nfr * rate
                                cyc = P.AMR_CYCLE_MIN * (1 + self.rng_f5.normal(0, 0.05))
                                disp = max(ready, fleet)
                                if int((disp - t0) // (P.AMR_SHIFT_H * 60)) > int((fleet - t0) // (P.AMR_SHIFT_H * 60)) and fleet > t0:
                                    disp += P.AMR_SWAP_MIN        # battery rotation: the charged set of 5 takes over
                                placed = disp + cyc; fleet = placed
                                tsm = lambda mins: (dt.datetime.combine(self.date(to), dt.time()) + dt.timedelta(minutes=float(mins))).strftime('%Y-%m-%dT%H:%M:%SZ')
                                bt_no[to] += 1
                                T['FACT-023'].add(date_key=dk, transfer_id=f"BTR-{dk}-{h[:2]}-{bt_no[to]:05d}", location_key=k['DIM-002'][h],
                                                  facility_key=m['fac'], module_key=m['key'], lot_key=lot['key'], variety_key=self.var[lot['var']]['key'],
                                                  lift_equipment_key=k['DIM-015'][f"EQ-{m['id']}-FLIFT-{(nfr - 1) % P.FLIFTS_ACTIVE + 1}"],
                                                  column_no=int(col), row_from=int(grp[0]), row_to=int(grp[-1]), bundle_count=nb, tiers_per_bundle=tph,
                                                  frame_count=nb * tph, lift_start_ts=tsm(start), group_ready_ts=tsm(ready), placed_ts=tsm(placed),
                                                  wait_min=round(disp - ready, 2), amr_cycle_min=round(cyc, 2),
                                                  result_code='OK' if placed <= t0 + P.INPUT_DEADLINE_H * 60 else 'LATE')
                # FACT-006 resources and FACT-022 capacity for the day
                if write:
                    act = int(sum(l['mask'].sum() for l in lots))
                    T['FACT-022'].add(date_key=dk, location_key=k['DIM-002'][h], hub_grade_key=self.hub_grade[h], module_key=m['key'],
                                      service_area_key=k['DIM-602'][self.hub_sa[h]], operating_profile_key=self.profile_key[m['profile']],
                                      installed_rows=m['nrow'], active_rows=int(len({r for l in lots for r in m['rows'][l['mask']]})),
                                      active_shafts=act, planned_output_kg=round(act * tph * P.BASE_YIELD_KG_PER_CRATE[m['profile']], 1))
                    kwh = act * P.ELEC_KWH_PER_ACTIVE_SHAFT_DAY * (1 + 0.01 * abs(self.t_out[h][t] - 18))
                    for res, en, q, u in (('ELEC', 'ELEC-GRID', kwh, 'kWh'), ('WATER', None, act * tph * P.WATER_L_PER_CRATE / 1000, 'm3')):
                        T['FACT-006'].add(date_key=dk, period_start_ts=self.ts(to), period_end_ts=self.ts(to, 23, 59), location_key=k['DIM-002'][h],
                                          module_key=m['key'], resource_type_key=k['DIM-304'][res], energy_type_key=k['DIM-306'][en] if en else None,
                                          cost_category_key=k['DIM-307']['ENE-ELEC' if res == 'ELEC' else 'ENE-WATER'], quantity=round(q, 3), unit=u,
                                          metering_method='METERED')

            if write:
                for (h, v), (need_kg, plan_out, c) in sorted(asked.items()):
                    acc = min(need_kg, plan_out)
                    T['FACT-048'].add(date_key=dk, event_ts=self.ts(to, 4, 30), request_id=self.request_id(to, h, v), request_version=1, location_key=k['DIM-002'][h],
                                      variety_key=self.var[v]['key'], product_key=self.var[v]['prod'], needed_date=self.date(to + c).isoformat(), requested_kg=round(need_kg, 3),
                                      accepted_kg=round(acc, 3), request_status='ACCEPTED' if acc >= need_kg - 0.01 else 'PARTLY', answered_ts=self.ts(to, 4, 45))

            # ---------------- harvest (FACT-009, FACT-008, FACT-003, FACT-002 HARV) ----------------
            harvest_kg = defaultdict(float); waste_kg = defaultdict(float); lot_out = defaultdict(list); harvested = []; lot_kout = defaultdict(list)
            pack = defaultdict(lambda: dict(units=[], planned=0.0, grade='A', sown=None))   # what the product LOT of (hub, variety) is made of
            for mi, m in enumerate(self.modules):
                s = t - m['cycle']
                if (mi, s) not in sown:
                    continue
                h = m['hub']; tph = m['tph']
                yf = self.sc.get('yield_factor', {}).get(h, 1.0) if self.sc_on(to) and m['cls'] == 'SS' else 1.0
                for lot in sown[(mi, s)]:
                    gm = lot['mask']; idx = np.nonzero(gm)[0]
                    effs = {g: self.group_effects(m, g, s, lot['ver']) for g in np.unique(m['groups'][idx])}
                    germ = np.array([max(0.0, lot['seed']['rate'] - effs[g]['germ_loss']) for g in m['groups'][idx]])
                    fT = np.array([effs[g]['fT'] for g in m['groups'][idx]]); fL = np.array([effs[g]['fL'] for g in m['groups'][idx]])
                    pdef = np.array([effs[g]['pdef'] for g in m['groups'][idx]])
                    noise = np.exp(rng.normal(0, P.YIELD_CV_PER_CRATE / math.sqrt(tph), len(idx)))
                    w = tph * P.BASE_YIELD_KG_PER_CRATE[m['profile']] * germ / P.GERMINATION_REF_PCT * fT * fL * noise * yf
                    bad = rng.binomial(tph, pdef)
                    waste = w * bad / tph
                    v = lot['var']
                    harvest_kg[(h, v)] += float(w.sum()); waste_kg[(h, v)] += float(waste.sum())
                    if self.ai:
                        x = lot.get('feat') or self.lot_features(m, lot, s)
                        self.lotm.add(t, x, float(w.sum()) / lot['crates'] / P.BASE_YIELD_KG_PER_CRATE[m['profile']], 100.0 * float(bad.sum()) / lot['crates'])
                    lot_out[(h, v)].append((lot['id'], float(w.sum()))); lot_kout[(h, v)].append((lot['key'], float(w.sum())))
                    harvested.append((m, lot, lot['crates']))
                    pk = pack[(h, v)]; pk['planned'] += lot['crates'] * P.BASE_YIELD_KG_PER_CRATE[m['profile']]; pk['sown'] = s - W
                    if write:
                        n = len(idx)
                        sd = self.date(to - m['cycle']).strftime('%Y%m%d')
                        hu = [f"{m['id']}-{s_}-{sd}" for s_ in m['shaft_id'][idx]]
                        pk['units'].append((hu, m['pos_key'][idx], lot['key'], w - waste))
                        self.step_counts(to, m, lot, (('DESC', 3), ('HARV', 4)), int(bad.sum()))
                        T['FACT-009'].add_many(n, date_key=dk, harvest_start_ts=self.ts(to, 4), harvest_end_ts=self.ts(to, 4, 20),
                                               location_key=k['DIM-002'][h], lot_key=lot['key'], module_key=m['key'], position_key=m['pos_key'][idx],
                                               harvest_unit_id=hu, operating_rule_key=self.rule[m['cls']]['key'], crop_key=self.var[v]['crop'],
                                               variety_key=self.var[v]['key'], harvest_method_key=self.hspec[m['profile']][1], product_key=self.var[v]['prod'],
                                               harvest_configuration_key=self.rule[m['cls']]['hc_key'], harvest_spec_key=self.hspec[m['profile']][0],
                                               tiers_harvested=tph, crates_harvested=tph, net_weight_kg=np.round(w, 3),
                                               yield_per_crate_kg=np.round(w / tph, 3), labour_min=round(0.5 * tph, 1))
                        T['FACT-002'].add_many(n, date_key=dk, event_ts=self.ts(to, 4), lot_key=lot['key'], module_key=m['key'],
                                               position_key=m['pos_key'][idx], crop_key=self.var[v]['crop'], variety_key=self.var[v]['key'],
                                               process_key=k['DIM-101']['HARV'], operation_key=k['DIM-105']['HARV'], harvest_unit_id=hu,
                                               tier_no=int(m['cycle']) * tph, crate_count=tph, production_status_key=k['DIM-106']['DONE'])
                        # quality inspection (C-06): sample crates, grade by rules
                        samp = P.INSPECT_SAMPLE_PLANT_UNITS
                        dcount = int(rng.binomial(samp, float(pdef.mean())))
                        drate = 100 * dcount / samp
                        ypc = float(w.sum()) / lot['crates'] / P.BASE_YIELD_KG_PER_CRATE[m['profile']]
                        mx = self.qs_max_defect[self.var[v]['qs']]
                        grade = ('A' if drate <= mx and ypc >= P.GRADE_A_MIN_YIELD_RATIO else
                                 'B' if drate <= P.GRADE_B_DEFECT_FACTOR * mx and ypc >= P.GRADE_B_MIN_YIELD_RATIO else
                                 'C' if drate <= P.GRADE_C_MAX_DEFECT_PCT else 'X')
                        pk['grade'] = max(pk['grade'], grade)     # A < B < C < X: the lowest grade in the product LOT
                        insp = self.inspectors.get(h[:2]) or [None]
                        T['FACT-008'].add(date_key=dk, event_ts=self.ts(to, 5), lot_key=lot['key'], module_key=m['key'], crop_key=self.var[v]['crop'],
                                          variety_key=self.var[v]['key'], quality_standard_key=self.var[v]['qs'], grade_key=k['DIM-302'][grade],
                                          defect_type_key=k['DIM-303']['MOLD'] if dcount else None, inspector_key=insp[int(rng.integers(len(insp)))],
                                          sample_count=samp, sample_weight_g=round(1000 * float(w.mean()) / tph * P.INSPECT_SAMPLE_CRATES, 1), defect_count=dcount,
                                          defect_rate_pct=round(drate, 2), is_marketable=grade != 'X')
                        # growth observation summary at harvest day (C-03, C-04)
                        T['FACT-003'].add(date_key=dk, event_ts=self.ts(to, 3), lot_key=lot['key'], module_key=m['key'],
                                          growth_stage_key=kSTAGE['DRY'], recipe_key=lot['recipe'], variety_key=self.var[v]['key'],
                                          days_after_sowing=m['cycle'], canopy_height_mm=round(float(80 * fT.mean() * fL.mean() * rng.normal(1, 0.05)), 1) if m['profile'] == 'MICRO' else None,
                                          germination_rate_pct=round(float(germ.mean()), 2), sample_fresh_weight_g=round(1000 * float(w.mean()) / tph, 1),
                                          color_index=round(float(fL.mean()), 3), observation_method='Camera')
            # AI: yield and quality prediction for LOTs leaving the dark stage today (MDL-YIELD, MDL-QUAL)
            if self.ai:
                for mi, m in enumerate(self.modules):
                    s_ = t - m['dark']
                    for lot in sown.get((mi, s_), []):
                        x = self.lot_features(m, lot, s_); lot['feat'] = x
                        yr, dp, sdy = self.lotm.predict(x)
                        base_y = P.BASE_YIELD_KG_PER_CRATE[m['profile']]
                        new_kg = lot['crates'] * base_y * yr
                        exp_harvest[(m['hub'], lot['var'], s_ + m['cycle'])] += new_kg - lot['exp_kg']
                        lot['exp_kg'] = new_kg
                        if write:
                            vd = self.var[lot['var']]; rel = sdy / max(yr, 0.1)
                            for mk, pt, val, lo, hi in ((1, 'YIELD', yr * base_y, (yr - 1.645 * sdy) * base_y, (yr + 1.645 * sdy) * base_y),
                                                        (2, 'QUALITY', dp, max(0.0, dp - 2), dp + 2)):
                                T['FACT-017'].add(date_key=dk, run_key=self.exec_key(mk, to), model_key=mk, prediction_type_key=kPT[pt],
                                                  confidence_band_key=kCB[confidence_band(rel)], location_key=k['DIM-002'][m['hub']], module_key=m['key'],
                                                  lot_key=lot['key'], variety_key=vd['key'], product_key=vd['prod'], predicted_value=round(val, 3),
                                                  lower_bound=round(max(0.0, lo), 3), upper_bound=round(hi, 3), horizon_days=m['cycle'] - m['dark'],
                                                  feature_snapshot_id=f"FS-{lot['id']}")
            # mid-cycle germination observations (day = dark days) for LOTs sown dark days ago
            if write:
                for mi, m in enumerate(self.modules):
                    s = t - m['dark']
                    for lot in sown.get((mi, s), []):
                        g0 = int(np.unique(m['groups'][lot['mask']])[0])
                        e = self.group_effects(m, g0, s, lot['ver'])
                        gr = lot['seed']['rate'] - (e['germ_loss'] if e else 0)
                        T['FACT-003'].add(date_key=dk, event_ts=self.ts(to, 3), lot_key=lot['key'], module_key=m['key'],
                                          growth_stage_key=kSTAGE['DARK'], recipe_key=lot['recipe'], variety_key=self.var[lot['var']]['key'],
                                          days_after_sowing=m['dark'], germination_rate_pct=round(gr + float(rng.normal(0, 0.5)), 2),
                                          observation_method='Camera')
                        self.step_counts(to, m, lot, (('GERM', 3),))

            # ---------------- environment and control (FACT-004, FACT-005, FACT-007) ----------------
            if write:
                for m in self.modules:
                    h = m['hub']; G = m['G']
                    base_recipe = self.recipes[m['vars'][0]]['v1.0']
                    for g in range(G):
                        pos0 = int(m['pos_key'][np.nonzero(m['groups'] == g)[0][0]])
                        for st in P.STAGES:
                            for par in ('TEMP', 'RH', 'CO2', 'PPFD'):
                                sp = self.setpoint.get((base_recipe, st, par))
                                if sp is None:
                                    continue
                                tgt = sp[0]
                                if par == 'TEMP':
                                    val = tgt + m['devT'][g, t]
                                elif par == 'RH':
                                    val = min(100.0, tgt + m['devRH'][g, t])
                                elif par == 'CO2':
                                    val = tgt + m['devCO2'][g, t]
                                else:
                                    val = tgt * m['pr'][g, t]
                                fl = P.STAGE_FLOOR[st]
                                blocks = [(1, rng.normal(0, P.SENSOR_NOISE[par]))]
                                if fl == 3 and m['cls'] == 'SS':
                                    blocks.append((2, self.rng_env2.normal(0, P.SENSOR_NOISE[par])))
                                for b, nz in blocks:
                                    sid = f"L{fl}B{b}-SG-{g + 1:02d}"
                                    T['FACT-004'].add(date_key=dk, reading_ts=self.ts(to), location_key=k['DIM-002'][h], module_key=m['key'],
                                                      position_key=pos0, segment_key=k['DIM-016'][f"{m['id']}-L{fl}B{b}-SG{g + 1:02d}"],
                                                      sensor_key=k['DIM-204'][f"SN-{m['id']}-{sid}-{par}"], parameter_key=kPAR[par],
                                                      actual_value=round(float(np.clip(val + nz, *self.phys[par])), 3),
                                                      unit={'TEMP': 'degC', 'RH': '%', 'CO2': 'ppm', 'PPFD': 'umol/m2/s'}[par],
                                                      aggregation_level='DAY', sample_count=24)
                for (m, g, kind, s0, s1) in self.faults:
                    if s0 == t:
                        dev = 'HVAC' if kind == 'HVAC' else 'LIGH'
                        seg = 'L2B1' if kind == 'HVAC' else 'L3B1'    # HVAC fault shows on floor 2, lighting fault on floor 3
                        eq = k['DIM-015'][f"EQ-{m['id']}-{seg}-SG-{g + 1:02d}-{dev}"]
                        T['FACT-007'].add(date_key=dk, status_start_ts=self.ts(to, 8), status_end_ts=self.ts(s1 - W, 8), equipment_key=eq,
                                          facility_key=m['fac'], module_key=m['key'], maintenance_key=k['DIM-207']['REPAIR'],
                                          alarm_key=k['DIM-206']['TEMP-HIGH' if kind == 'HVAC' else 'LIGHT-FAIL'], status_code='Fault',
                                          downtime_min=(s1 - s0) * 1440, failure_code=f'{kind}-FAIL', maintenance_cost_usd=round(float(rng.uniform(200, 800)), 2))
                        T['FACT-005'].add(date_key=dk, command_ts=self.ts(to, 8, 5), module_key=m['key'],
                                          segment_key=k['DIM-016'][f"{m['id']}-{seg}-SG{g + 1:02d}"],
                                          parameter_key=kPAR['TEMP' if kind == 'HVAC' else 'PPFD'],
                                          setpoint_key=self.setpoint[(self.recipes[m['vars'][0]]['v1.0'], 'GROW', 'TEMP' if kind == 'HVAC' else 'PPFD')][1],
                                          control_device_key=k['DIM-205'][f"CD-{m['id']}-{seg}-SG-{g + 1:02d}-{dev}"], control_mode_key=k['DIM-203']['AUTO'],
                                          alarm_key=k['DIM-206']['TEMP-HIGH' if kind == 'HVAC' else 'LIGHT-FAIL'], command_value=100.0,
                                          execution_status='Failed', executed_value=0.0, response_time_s=None)

            # ---------------- packing, handover (FACT-049), receipt at logistics center ----------------
            # packed 05:00, out of the shipping warehouse 05:20, in at the logistics center 05:40, before the 06:00 dispatch
            for (h, v), kg in harvest_kg.items():
                waste = waste_kg[(h, v)]
                packed = kg - waste
                boxes = int(packed // 5)
                rem = packed - boxes * 5
                pl_seq[to] += 1
                plid = f'PL-{self.date(to):%Y%m%d}-{h[:2]}-{pl_seq[to]:04d}'
                stock[(h, v)].append([t, boxes, plid, 1])        # harvest day, boxes left, product LOT, number of the first box left
                plk = self.add_product_lot(plid, 'PRODUCE', h, self.var[v]['prod'], to, boxes, boxes * 5.0, self.var[v]['key'], P.SHELF_LIFE_DAYS)
                self.plid_lot[plid] = max(lot_kout[(h, v)], key=lambda x: x[1])[0] if lot_kout[(h, v)] else None
                self.ds.on_receipt(h, self.var[v]['prod'], plid, boxes, self.plid_lot[plid])
                for lid, lkg in lot_out[(h, v)]:
                    self.lineage.append(dict(parent_lot_id=lid, parent_lot_type='PRODUCTION', child_lot_id=plid, child_lot_type='PRODUCT',
                                             quantity_kg=round(lkg, 3), link_ts=self.ts(to, 5), link_event_ref=f'PRC-{plid[3:]}'))
                if write:
                    vd = self.var[v]; hk = k['DIM-002'][h]
                    T['FACT-010'].add(date_key=dk, event_ts=self.ts(to, 5), processing_run_id=f'PRC-{plid[3:]}', location_key=hk,
                                      processing_op_key=k['DIM-401']['PACK'], packaging_key=k['DIM-402']['PKG-5KG'], product_key=vd['prod'],
                                      input_lot_key=None, output_product_lot_id=plid, input_weight_kg=round(kg, 3), output_weight_kg=round(boxes * 5.0, 3),
                                      waste_kg=round(waste + rem, 3), boxes_packed=boxes, processing_yield_pct=round(100 * boxes * 5 / kg, 2) if kg else None)
                    pk = pack[(h, v)]
                    T['FACT-049'].add(date_key=dk, supply_id=f'SUP-{plid}', request_id=self.request_id(pk['sown'], h, v) if pk['sown'] >= 0 else None, location_key=hk,
                                      variety_key=vd['key'], product_key=vd['prod'], product_lot_key=plk, grade_key=k['DIM-302'][pk['grade']], planned_kg=round(pk['planned'], 3),
                                      harvested_kg=round(kg, 3), packed_kg=boxes * 5.0, rejected_kg=round(kg - boxes * 5.0, 3), boxes_handed_over=boxes, handover_ts=self.ts(to, 5, 20),
                                      boxes_accepted=boxes, accepted_ts=self.ts(to, 5, 40))
                    for mv, mm_ in (('RECEIPT', 0), ('ISSUE', 20)):      # the farming corporation's own count, in its shipping warehouse
                        T['FACT-011'].add(date_key=dk, event_ts=self.ts(to, 5, mm_), warehouse_key=k['DIM-403'][f'WH-{h[:2]}-SHIP'], legal_entity_key=k['DIM-606'][f'ENT-APC-{h[:2]}'],
                                          product_key=vd['prod'], product_lot_id=plid, product_lot_key=plk, movement_type=mv, quantity_boxes=boxes, quantity_kg=boxes * 5.0,
                                          storage_days=0, lot_key=self.plid_lot[plid])
                    self.box.content(to, h, plid, boxes, pk['units'], vd['prod'])
                    self.box.scan('PACK', self.ts(to, 5), h, plid, 1, boxes, k['DIM-607'][f'SITE-{h[:2]}01-SHIP'], self.parties.site[k['DIM-607'][f'SITE-{h[:2]}01-SHIP']],
                                  warehouse_key=k['DIM-403'][f'WH-{h[:2]}-SHIP'])
                    self.box_in(to, h, plid, 1, boxes)
                    T['FACT-011'].add(date_key=dk, event_ts=self.ts(to, 5, 40), warehouse_key=k['DIM-403'][f'WH-{h[:2]}-LC'], legal_entity_key=k['DIM-606'][f'ENT-APC-{h[:2]}'],
                                      product_key=vd['prod'], product_lot_id=plid, product_lot_key=plk, movement_type='RECEIPT', quantity_boxes=boxes, quantity_kg=boxes * 5.0,
                                      storage_days=0, storage_temp_c=round(float(rng.normal(3, 0.5)), 2), lot_key=self.plid_lot[plid],
                                      storage_location_key=k['DIM-414'][f'WH-{h[:2]}-LC-STORE-SPROUT'])
                    crates = sum(l['crates'] for mi_, mm in enumerate(self.modules) if mm['hub'] == h for l in sown.get((mi_, t - mm['cycle']), []) if l['var'] == v)
                    ym = self.date(to).strftime('%Y%m')
                    cost_month[(h, 'MAT-PACK', ym)] += boxes * F.PACKAGING_USD_PER_BOX
                    if vd['profile'] == 'MICRO':
                        cost_month[(h, 'MAT-SEED', ym)] += kg * F.SS_SEED_USD_PER_KG
                        cost_month[(h, 'MAT-SUB', ym)] += crates * F.SS_MEDIUM_USD_PER_CRATE
                    else:
                        cost_month[(h, 'MAT-MIX', ym)] += crates * F.CS_MATERIALS_USD_PER_CRATE
            # transfers arriving this morning
            for (h, v, b, plid, ht, src, bx, trid) in transfers_in.pop(t, []):
                stock[(h, v)].append([ht, b, plid, bx])
                self.ds.on_receipt(h, self.var[v]['prod'], plid, b, self.plid_lot.get(plid))
                if write:
                    self.box_in(to, h, plid, bx, b, transfer_id=trid)
                    T['FACT-011'].add(date_key=dk, event_ts=self.ts(to, 5, 40), warehouse_key=k['DIM-403'][f'WH-{h[:2]}-LC'], legal_entity_key=self.owner_key(plid),
                                      product_key=self.var[v]['prod'], product_lot_id=plid, product_lot_key=self.pl_key[plid], movement_type='RECEIPT', quantity_boxes=b, quantity_kg=b * 5.0,
                                      storage_days=t - ht, lot_key=self.plid_lot.get(plid), storage_location_key=k['DIM-414'][f'WH-{h[:2]}-LC-STORE-SPROUT'])

            # ---------------- demand, orders, deliveries, sales ----------------
            for h in self.hubs:
                sa_id = self.hub_sa[h]; hk = k['DIM-002'][h]
                cl = self.customers[sa_id]
                for v, vd in self.var.items():
                    mean = self.exp_demand(sa_id, v, to) * self.demand_factor(sa_id, to)
                    dem_kg = mean * math.exp(self.rng_dem.normal(-P.DEMAND_CV ** 2 / 2, P.DEMAND_CV))
                    if self.ai and mean > 0:   # no learning from days before an area starts selling
                        self.fcst.update((sa_id, v), self.date(to).weekday(), dem_kg)
                    buyers = [c for c in cl if v in self.cust_prod[c['key']]]
                    wts = np.array([self.cust_prod[c['key']][v] for c in buyers]); wts = wts / wts.sum()
                    orders = np.round(dem_kg * wts / 5).astype(int)
                    q = stock[(h, v)]
                    for c, o in zip(buyers, orders):
                        if o <= 0:
                            continue
                        got = 0; lots_used = []
                        ev_l = self.ev_on('Logistics disruption', to, hub=h) if self.events else None
                        cap_o = int(o * ev_l['size']) if ev_l else o
                        while got < cap_o and q:
                            take = min(cap_o - got, q[0][1])
                            q[0][1] -= take; got += take; lots_used.append((q[0][2], take, q[0][0], q[0][3])); q[0][3] += take
                            if q[0][1] == 0:
                                q.popleft()
                        wk = self.date(to).isocalendar()[:2]
                        demand_week[(wk, sa_id, v)][0] += o * 5; demand_week[(wk, sa_id, v)][1] += (o - got) * 5
                        if not write:
                            continue
                        order_no += 1
                        oid = f'ORD-{dk}-{order_no:06d}'
                        T['FACT-013'].add(date_key=dk, order_ts=self.ts(to - 1, 15), order_id=oid, line_no=1, customer_key=c['key'],
                                          product_key=vd['prod'], sales_channel_key=c['channel'], market_key=k['DIM-408'][f'MKT-{sa_id}'],
                                          order_type_key=k['DIM-407']['STAND'], supply_agreement_key=self.agreement.get(c['key']), requested_delivery_date=self.date(to).isoformat(), ordered_qty=int(o), unit='box',
                                          order_status='Delivered' if got == o else ('Partly delivered' if got else 'Not delivered'),
                                          location_key=k['DIM-002'][h], payment_method='Invoice', payment_status='Not required',
                                          wave_key=k['DIM-415'][f'WV-{h[:2]}-FRESH-1'])
                        if not lots_used:
                            self.ds.on_ship(h, c['key'], vd['prod'], None, 0, int(o))
                        for plid, b, ht, bx in lots_used:
                            self.ds.on_ship(h, c['key'], vd['prod'], plid, int(b), int(o))
                            ship_no += 1; plk = self.pl_key[plid]
                            self.ds.ship_rows[h].append((T['FACT-012'].n, 'FRESH-1', c['key']))
                            lcs = self.lc_site(h); lcp = self.parties.site[lcs]
                            own_ = (lcp, None) if c['internal'] else (self.pl_producer[plk], lcp)
                            for st_, hh_ in (('LOAD', 6), ('HANDOVER', 9)):
                                self.box.scan(st_, self.ts(to, hh_), h, plid, bx, int(b), lcs, *own_, self.parties.cus[c['key']], warehouse_key=k['DIM-403'][f'WH-{h[:2]}-LC'],
                                              shipment_id=f'SHP-{dk}-{ship_no:06d}', order_id=oid, order_line_no=1, wave_key=k['DIM-415'][f'WV-{h[:2]}-FRESH-1'])
                            T['FACT-012'].add(date_key=dk, shipment_id=f'SHP-{dk}-{ship_no:06d}', line_no=1, from_warehouse_key=k['DIM-403'][f'WH-{h[:2]}-LC'],
                                              customer_key=c['key'], delivery_line_key=c['line'], distribution_channel_key=k['DIM-405']['VIA-LC'],
                                              product_key=vd['prod'], lot_key=self.plid_lot.get(plid), product_lot_key=plk, wave_key=k['DIM-415'][f'WV-{h[:2]}-FRESH-1'],
                                              dispatch_ts=self.ts(to, 6), arrival_ts=self.ts(to, 9), boxes=int(b), weight_kg=b * 5.0,
                                              transit_min=180, cargo_temp_avg_c=round(float(rng.normal(3.5, 0.5)), 2),
                                              cargo_temp_max_c=round(float(rng.normal(5, 0.7)) + (3 if self.t_out[h][t] > 28 else 0), 2),
                                              freight_cost_usd=round(b * P.DELIVERY_COST_USD_PER_BOX, 2), order_id=oid, order_line_no=1)
                            ic_local, _ = self.price[(vd['prod'], 'Intercompany')]
                            unit = ic_local * 5 * P.CUSTOMER_PRICE_MARKUP / 5  # per box price below
                            sales_doc += 1
                            amt = round(ic_local * P.CUSTOMER_PRICE_MARKUP * b, 0)
                            T['FACT-014'].add(date_key=dk, event_ts=self.ts(to, 9), sales_doc_id=f'INV-{dk}-{sales_doc:06d}', line_no=1,
                                              legal_entity_key=k['DIM-606']['ENT-KR'], sale_basis='OWN' if c['internal'] else 'CONSIGNMENT',
                                              consignor_entity_key=None if c['internal'] else self.owner_key(plid),
                                              customer_key=c['key'], store_key=c['store'], product_key=vd['prod'], lot_key=self.plid_lot.get(plid), product_lot_key=plk, shipment_id=f'SHP-{dk}-{ship_no:06d}',
                                              sales_channel_key=c['channel'], location_key=hk, quantity=int(b), unit_price_local=round(ic_local * P.CUSTOMER_PRICE_MARKUP, 0),
                                              currency_code='KRW', sales_amount_local=amt, fx_rate_to_usd=1 / P.FX_KRW_PER_USD,
                                              sales_amount_usd=round(amt / P.FX_KRW_PER_USD, 2), returned_qty=0, order_id=oid, order_line_no=1)
                            if c['internal']:   # own stores, kitchen, bakery: Korea buys the boxes when they leave the logistics center
                                self.settle[(self.owner(plid), 'PROD', vd['prod'])] += np.array([b, b * 5.0, ic_local * b])
                            else:
                                self.settle[(self.owner(plid), 'CONS', vd['prod'])] += np.array([b, b * 5.0, amt])
                            cost_month[(h, 'LOG-FRT', self.date(to).strftime('%Y%m'))] += b * P.DELIVERY_COST_USD_PER_BOX
                        for plid, n, ht, bx in lots_used:
                            T['FACT-011'].add(date_key=dk, event_ts=self.ts(to, 6), warehouse_key=k['DIM-403'][f'WH-{h[:2]}-LC'], legal_entity_key=self.owner_key(plid),
                                              product_key=vd['prod'], product_lot_id=plid, product_lot_key=self.pl_key[plid], lot_key=self.plid_lot.get(plid), storage_days=t - ht, movement_type='ISSUE', quantity_boxes=int(n), quantity_kg=n * 5.0,
                                              storage_location_key=k['DIM-414'][f'WH-{h[:2]}-LC-PICK-01'])

            # ---------------- expiry: unsold boxes still belong to the producer (FACT-020 RETURN, or FEED to another hub's poultry farm) ----------------
            for (h, v), q in stock.items():
                expired = []
                while q and t - q[0][0] >= P.SHELF_LIFE_DAYS:
                    expired.append((q[0][2], q[0][1], q[0][0])); q.popleft()
                exp = sum(x[1] for x in expired)
                if exp:
                    self.ds.on_feed(h, exp * 5.0)
                if exp and write:
                    vd = self.var[v]
                    fl, fkey = self.price[(vd['prod'], 'Feed-use')]
                    for own, n in self.by_owner(expired).items():
                        same = own == h[:2]
                        self.add_ic(T, to, 'RETURN' if same else 'FEED', own, vd['prod'], n, n * 5.0, 0.0 if same else fl * n,
                                    seller='ENT-KR' if same else f'ENT-APC-{own}', buyer=f'ENT-APC-{h[:2]}', from_site=f'{h[:2]}01-LC', to_site=f'{h[:2]}01-PF',
                                    price_key=None if same else fkey)
                    for plid, n, ht in expired:
                        T['FACT-011'].add(date_key=dk, event_ts=self.ts(to, 22), warehouse_key=k['DIM-403'][f'WH-{h[:2]}-LC'], legal_entity_key=self.owner_key(plid),
                                          product_key=vd['prod'], product_lot_id=plid, product_lot_key=self.pl_key[plid], lot_key=self.plid_lot.get(plid), movement_type='ADJUST', quantity_boxes=int(n), quantity_kg=n * 5.0, storage_days=t - ht)

            # ---------------- inter-hub transfers for tomorrow (AL-07, FACT-019) ----------------
            trips = {}
            for v, vd in self.var.items():
                bal = {}; fc1 = {}
                min_ht = t + 1 - P.SHELF_LIFE_DAYS + P.AI_TRANSFER_MIN_LIFE_DAYS   # AI: boxes harvested before this would arrive nearly expired
                for h in self.hubs:
                    if self.ai:
                        f1, r1 = self.fc(self.hub_sa[h], v, to + 1); fc1[h] = (f1, r1)
                        on_hand = sum(x[1] for x in stock[(h, v)] if x[0] > t + 1 - P.SHELF_LIFE_DAYS) * 5
                        bal[h] = on_hand + exp_harvest.get((h, v, t + 1), 0.0) - f1 * (1 + P.AI_SERVICE_Z * r1)
                    else:
                        on_hand = sum(x[1] for x in stock[(h, v)]) * 5
                        nxt = exp_harvest.get((h, v, t + 1), 0.0) * 0.97
                        need = self.exp_demand(self.hub_sa[h], v, to + 1) * (1 + P.SAFETY_STOCK_FRAC)
                        bal[h] = on_hand + nxt - need
                for h in sorted(self.hubs, key=lambda x: bal[x]):
                    if bal[h] >= -5:
                        continue
                    order = [self.partner.get(h)] + [x for x in self.hubs if self.hub_axis[x] == self.hub_axis[h]] + list(self.hubs)
                    if self.ai:   # AI: largest projected surplus first, partner breaks ties
                        order = sorted(set(order) - {None, h}, key=lambda x: (-bal[x], x != self.partner.get(h)))
                    seen = set()
                    for d_ in order:
                        if d_ is None or d_ == h or d_ in seen:
                            continue
                        seen.add(d_)
                        q = stock[(d_, v)]
                        avail = sum(x[1] for x in q if (x[0] >= min_ht if self.ai else True))
                        give = int(min(-bal[h], bal[d_]) // 5)
                        give = min(give, avail)
                        if give <= 0:
                            continue
                        moved = 0; sent = []; trid = f'TRF-{dk}-{trf_no + 1:05d}'
                        ev_l = self.ev_on('Logistics disruption', to, hub=d_) or self.ev_on('Logistics disruption', to, hub=h) if self.events else None
                        lag = 2 if ev_l else 1
                        if self.ai:   # ship the oldest boxes that still have enough shelf life
                            for x in q:
                                if moved >= give:
                                    break
                                if x[0] < min_ht or x[1] == 0:
                                    continue
                                take = min(give - moved, x[1]); x[1] -= take; moved += take
                                sent.append((x[2], take, x[0], x[3]))
                                transfers_in[t + lag].append((h, v, take, x[2], x[0], d_, x[3], trid)); x[3] += take
                            while q and q[0][1] == 0:
                                q.popleft()
                            for x in list(q):
                                if x[1] == 0:
                                    q.remove(x)
                        else:
                            while moved < give and q:
                                take = min(give - moved, q[-1][1])  # ship the freshest boxes
                                q[-1][1] -= take; moved += take
                                sent.append((q[-1][2], take, q[-1][0], q[-1][3]))
                                transfers_in[t + lag].append((h, v, take, q[-1][2], q[-1][0], d_, q[-1][3], trid)); q[-1][3] += take
                                if q[-1][1] == 0:
                                    q.pop()
                        bal[h] += moved * 5; bal[d_] -= moved * 5
                        if write and moved:
                            trf_no += 1
                            trip = f'TRP-{d_[:2]}-{dk}-{h[:2]}-TRANSFER-01'; tr = trips.setdefault(trip, dict(a=d_, b=h, kg=0.0, back=self.ts(to + lag, 5))); tr['kg'] += moved * 5.0
                            lcs = self.lc_site(d_)
                            for ln, (plid, n, ht, bx) in enumerate(sent, 1):
                                plk = self.pl_key[plid]
                                T['FACT-019'].add(date_key=dk, transfer_id=trid, line_no=ln, trip_id=trip, from_location_key=k['DIM-002'][d_], to_location_key=k['DIM-002'][h],
                                                  hub_relationship_key=self.rel_key.get((h, d_)), axis_key=k['DIM-601'][self.hub_axis[d_]], variety_key=vd['key'],
                                                  product_key=vd['prod'], lot_key=self.plid_lot.get(plid), product_lot_key=plk, vehicle_key=k['DIM-404'][f'VH-{d_[:2]}-T1'],
                                                  transfer_reason='Shortage' if h in self.producers[self.var[v]['profile']] else 'Not grown at hub',
                                                  planned_boxes=int(n), shipped_boxes=int(n), received_boxes=int(n), shipped_kg=n * 5.0,
                                                  dispatch_ts=self.ts(to, 20), receipt_ts=self.ts(to + lag, 5),
                                                  transfer_cost_usd=round(n * P.TRANSFER_COST_USD_PER_BOX, 2),
                                                  **({'decision_id': f'DEC-TRF-{dk}-{trf_no:05d}'} if self.ai else {}))
                                T['FACT-011'].add(date_key=dk, event_ts=self.ts(to, 20), warehouse_key=k['DIM-403'][f'WH-{d_[:2]}-LC'], legal_entity_key=self.owner_key(plid),
                                                  product_key=vd['prod'], product_lot_id=plid, product_lot_key=plk, lot_key=self.plid_lot.get(plid), storage_days=t - ht,
                                                  movement_type='ISSUE', quantity_boxes=int(n), quantity_kg=n * 5.0)
                                self.box.scan('LOAD', self.ts(to, 20), d_, plid, bx, int(n), lcs, self.pl_producer[plk], self.parties.site[lcs], self.parties.site[self.lc_site(h)],
                                              warehouse_key=k['DIM-403'][f'WH-{d_[:2]}-LC'], transfer_id=trid, trip_id=trip, vehicle_key=k['DIM-404'][f'VH-{d_[:2]}-T1'])
                            cost_month[(d_, 'LOG-FRT', self.date(to).strftime('%Y%m'))] += moved * P.TRANSFER_COST_USD_PER_BOX
                            if self.ai:
                                f1, r1 = fc1[h]
                                pid = dem_pid.get((self.hub_sa[h], v, to + 1, 1))
                                price_usd = self.price[(vd['prod'], 'Intercompany')][0] * P.CUSTOMER_PRICE_MARKUP / P.FX_KRW_PER_USD
                                T['FACT-018'].add(date_key=dk, decision_ts=self.ts(to, 19), decision_id=f'DEC-TRF-{dk}-{trf_no:05d}', run_key=self.exec_key(6, to),
                                                  model_key=6, decision_type_key=kDT['TRANSFER'], optimization_target_key=kOT['LOSTSALES'],
                                                  location_key=k['DIM-002'][h], based_on_prediction_id=pid, decision_value=int(moved),
                                                  decision_payload=json.dumps(dict(from_hub=d_, to_hub=h, variety=v, boxes=int(moved), forecast_kg=round(f1, 1),
                                                                                   deficit_kg=round(-(bal[h] - moved * 5), 1), donor_surplus_kg=round(bal[d_] + moved * 5, 1))),
                                                  approval_status='Auto-approved (simulation)', execution_ref=f'TRF-{dk}-{trf_no:05d}',
                                                  expected_benefit_usd=round(moved * 5 * price_usd - moved * P.TRANSFER_COST_USD_PER_BOX, 2))
                        if bal[h] >= -5:
                            break

            # ---------------- end-of-day stock snapshot ----------------
            if write:
                for trip, x in sorted(trips.items()):
                    T['FACT-058'].add(date_key=dk, trip_id=trip, trip_type='TRANSFER', location_key=k['DIM-002'][x['a']], warehouse_key=k['DIM-403'][f"WH-{x['a'][:2]}-LC"],
                                      to_location_key=k['DIM-002'][x['b']], vehicle_key=k['DIM-404'][f"VH-{x['a'][:2]}-T1"], stop_count=1, load_kg=x['kg'],
                                      depart_ts=self.ts(to, 20), last_stop_ts=x['back'])
                for (h, v), q in stock.items():
                    temp = round(float(rng.normal(3, 0.5)), 2)
                    # one row per product LOT on hand; one row with zero boxes when the product is sold out
                    for ht, n, plid, _ in [x for x in q if x[1]] or [(None, 0, None, None)]:
                        T['FACT-011'].add(date_key=dk, event_ts=self.ts(to, 23, 59), warehouse_key=k['DIM-403'][f'WH-{h[:2]}-LC'],
                                          legal_entity_key=self.owner_key(plid) if plid else k['DIM-606'][f'ENT-APC-{h[:2]}'], product_key=self.var[v]['prod'],
                                          product_lot_id=plid, product_lot_key=self.pl_key.get(plid), lot_key=self.plid_lot.get(plid), movement_type='SNAPSHOT',
                                          quantity_boxes=int(n), quantity_kg=n * 5.0, storage_days=t - ht if plid else None, storage_temp_c=temp)
                # weekly regional materials on Mondays (FACT-021)
                if self.date(to).weekday() == 0:
                    rm = self.M['DIM-609']
                    inv_l = {int(r.iloc[0]): r.hub_id for _, r in self.M['DIM-002'].iterrows()}
                    for _, r in rm.iterrows():
                        o = inv_l[int(r.origin_location_key)]
                        other = 'AX-E' if self.hub_axis[o] == 'AX-W' else 'AX-W'
                        recv = [x for x in self.hubs if self.hub_axis[x] == other]
                        if o not in self.hubs or not recv:
                            continue     # staged opening: both axes need an open hub
                        T['FACT-021'].add(date_key=dk, transfer_id=f'XAX-{dk}-{r.regional_material_code[3:]}', from_axis_key=k['DIM-601'][self.hub_axis[o]],
                                          to_axis_key=k['DIM-601'][other], origin_location_key=k['DIM-002'][o], receiving_location_key=k['DIM-002'][recv[len(recv) // 2]],
                                          regional_material_key=int(r.iloc[0]), vehicle_key=k['DIM-404'][f'VH-{o[:2]}-T1'], quantity=P.REGIONAL_MATERIAL_KG_PER_WEEK,
                                          unit='kg', onward_split_count=len(recv), transfer_cost_usd=round(P.REGIONAL_MATERIAL_KG_PER_WEEK / 5 * P.TRANSFER_COST_USD_PER_BOX, 2))
            # ---------------- seed, substrate and hygiene (FACT-024 to FACT-028, FACT-042) ----------------
            hub_mods = defaultdict(list)
            for m in self.modules:
                hub_mods[m['hub']].append(m)
            self.hy.end_of_day(t, to, write, harvested, hub_mods)
            # ---------------- Korea downstream and resource loop (FACT-029 to FACT-040) ----------------
            self.ds.end_of_day(t, to, write, harvested)
            if write:
                self.flush_settlement(T, to)
            if t % 15 == 0:
                log(f'  day {to:4d} ({self.date(to)})')
        self.hy.finish(self.N - 1)

        # ---------------- weekly demand (FACT-016) and monthly cost (FACT-015) ----------------
        for (wk, sa_id, v), (dem, lost) in sorted(demand_week.items()):
            d0 = dt.date.fromisocalendar(wk[0], wk[1], 7)
            if d0 < self.start or d0 > self.date(self.N - 1):
                continue
            T['FACT-016'].add(date_key=int(d0.strftime('%Y%m%d')), market_key=k['DIM-408'][f'MKT-{sa_id}'], product_key=self.var[v]['prod'],
                              actual_demand_qty=round(dem, 1), lost_sales_qty=round(lost, 1), unit='kg', data_source='Orders')
        self._monthly_cost(cost_month)
        self.parties.receipts()
        self.parties.fill()
        return self

    def _monthly_cost(self, cost_month):
        """FACT-015 cost, FACT-043 labour by cost group and FACT-046 asset balances, month by month.

        Yearly amounts are the lines of finance.py, spread by day, so the cost facts and the profit by entity use one basis.
        """
        T, k = self.T, self.k
        ndays = defaultdict(int)
        for d in range(self.N):
            ndays[self.date(d).strftime('%Y%m')] += 1
        units = {(h, t): sum(1 for m in self.modules if m['hub'] == h and m['cls'].startswith(t)) for h in self.hubs for t in ('SS', 'CS')}
        st = self.M['DIM-608'].merge(self.M['DIM-602'][['service_area_key', 'service_area_id']], on='service_area_key')
        stores = st.groupby([st.service_area_id.str[3:5] + '-01', 'store_type']).size().to_dict()
        layer = dict(zip(self.M['DIM-308'].labor_group_code, self.M['DIM-308'].cost_layer.str[2:]))
        last = {ym: int(max(self.date(d) for d in range(self.N) if self.date(d).strftime('%Y%m') == ym).strftime('%Y%m%d')) for ym in ndays}
        n = 0

        def cost(h, cat, ym, usd, basis, group=None, ent=None):
            nonlocal n
            n += 1
            acc = f'PL-LAB-{F.ACCOUNT_OF_LAYER[layer[group]]}' if group else F.ACCOUNT_OF_CATEGORY[cat]
            local = round(usd * P.FX_KRW_PER_USD, 0)
            T['FACT-015'].add(date_key=last[ym], cost_entry_id=f'CST-{ym}-{n:05d}', legal_entity_key=k['DIM-606'][ent or f'ENT-APC-{h[:2]}'],
                              location_key=k['DIM-002'][h] if h else None, cost_category_key=k['DIM-307'][cat],
                              labor_cost_group_key=k['DIM-308'][group] if group else None, account_key=k['DIM-613'][acc],
                              amount_local=local, currency_code='KRW', amount_usd=round(usd, 2), allocation_basis=basis)

        for ym, nd in sorted(ndays.items()):
            yr = nd / 365.0
            for h in self.hubs:
                for line, cat in F.SS_LINE_CATEGORY.items():
                    usd = F.SS_FIXED_USD[line] * units[h, 'SS'] + (F.CS_FIXED_USD[line] * units[h, 'CS'] if line in F.CS_FIXED_USD else 0)
                    cost(h, cat, ym, usd * yr, 'Plan, by day')
            for g, (people, drv, per_head, cat, team) in F.LABOR_GROUPS.items():
                korea = layer[g] in ('SALES_DELIVERY', 'KITCHEN_STORE')
                for h in ([None] if drv == 'COUNTRY' else self.hubs):
                    u = {'COUNTRY': 1, 'HUB': 1}.get(drv) or (units[h, drv] if drv in ('SS', 'CS') else stores.get((h, drv), 0))
                    if not u:
                        continue
                    fte = people * u; usd = fte * per_head * yr
                    ent = 'ENT-KR' if korea else f'ENT-APC-{h[:2]}'
                    T['FACT-043'].add(date_key=last[ym], labor_cost_id=f'LBC-{ym}-{h[:2] if h else "KR"}-{g}', legal_entity_key=k['DIM-606'][ent],
                                      location_key=k['DIM-002'][h] if h else None, org_unit_key=k['DIM-011'][f'ORG-{h[:2] if h else "KR"}-{team}'],
                                      labor_cost_group_key=k['DIM-308'][g], cost_category_key=k['DIM-307'][cat], amount_basis='PLAN', headcount_fte=float(fte),
                                      amount_local=round(usd * P.FX_KRW_PER_USD, 0), currency_code='KRW', amount_usd=round(usd, 2),
                                      is_small_group=fte < F.SMALL_GROUP)
                    cost(h, cat, ym, usd, 'Plan, by day', g, ent)
            # asset balances: production building and equipment of each hub, in service from the start of the run or 1 January of the opening year
            order = F.build_order()
            end = dt.date(last[ym] // 10000, last[ym] // 100 % 100, last[ym] % 100)
            for h in self.hubs:
                total, bld = F.capex_split(units[h, 'SS'], units[h, 'CS'], F.learning_factor(order.index(h) + 1 if h in order else 1))
                began = dt.date(F.OPENING_YEAR[h], 1, 1) if self.staged and h in F.OPENING_YEAR else self.start
                used = max((end - began).days + 1, 0) / 365.0
                for code, val, life in (('BLDG', bld, F.BUILDING_LIFE_YEARS), ('EQUIP', total - bld, F.EQUIPMENT_LIFE_YEARS)):
                    acc = val * min(used / life, 1); dep = acc - val * min(max(used - yr, 0) / life, 1)
                    fx = P.FX_KRW_PER_USD
                    T['FACT-046'].add(date_key=last[ym], asset_key=k['DIM-612'][f'AST-{h.replace("-", "")}-{code}'], legal_entity_key=k['DIM-606'][f'ENT-APC-{h[:2]}'],
                                      location_key=k['DIM-002'][h], acquisition_cost_local=round(val * fx, 0), additions_local=0.0,
                                      depreciation_local=round(dep * fx, 0), accumulated_depreciation_local=round(acc * fx, 0),
                                      book_value_local=round((val - acc) * fx, 0), currency_code='KRW', depreciation_usd=round(dep, 2), book_value_usd=round(val - acc, 2))
        for (h, cat, ym), usd in sorted(cost_month.items()):
            if ym in ndays:
                cost(h, cat, ym, usd, 'By box' if cat in ('LOG-FRT', 'MAT-PACK') else 'By kg' if cat == 'MAT-SEED' else 'By crate', ent='ENT-KR' if cat == 'LOG-FRT' else None)
