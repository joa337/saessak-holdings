"""Seed, substrate and hygiene records (FACT-024 to FACT-028, FACT-042, DIM-118).

Generated with a separate random stream so harvest, sales and finance stay the same.
Use per crate is not written as a measurement: the stock lines (FACT-025) carry
opening, receipts, adjustments and the counted closing stock, and use per crate is
back-calculated from them, as it would be in operation.
Seed is ordered ahead (FACT-042) from the sowing plan and received against the order
number. One seed lot serves one hub, variety and month, so an order never covers more
than the rest of that month.
"""
import datetime as dt
import math
from collections import defaultdict

import numpy as np
import pandas as pd

from . import params as P


class Hygiene:
    def __init__(self, sim, seed):
        self.sim = sim
        self.rng = np.random.default_rng(seed + 5151)
        M = sim.M; k = sim.k
        self.k = k
        var = M['DIM-007']
        meth = dict(zip(M['DIM-117'].iloc[:, 0], M['DIM-117'].method_code))
        mixc = dict(zip(M['DIM-119'].iloc[:, 0], M['DIM-119'].mix_id))
        self.vinfo = {}
        for _, r in var.iterrows():
            self.vinfo[r.variety_id] = dict(tsw=float(r.standard_tsw_g),
                                            method=meth.get(int(r.default_seed_method_key)) if pd.notna(r.default_seed_method_key) else None,
                                            mix=mixc[int(r.default_substrate_mix_key)])
        self.meth = {r.method_code: r for _, r in M['DIM-117'].iterrows()}
        self.mix = {r.mix_id: r for _, r in M['DIM-119'].iterrows()}
        comp = M['DIM-120']
        mat = dict(zip(M['DIM-305'].iloc[:, 0], M['DIM-305'].material_id))
        self.mix_comp = defaultdict(list)
        for _, r in comp.iterrows():
            self.mix_comp[mixc[int(r.mix_key)]].append((mat[int(r.material_key)], float(r.share_pct) / 100))
        sup = M['DIM-012']
        self.seed_sup = [int(x) for x in sup.loc[sup.supplier_category == 'Seed'].iloc[:, 0]]
        self.sub_sup = int(sup.loc[sup.supplier_category == 'Substrate'].iloc[0, 0])
        z = M['DIM-121']
        self.zone_key = dict(zip(z.zone_id, z.iloc[:, 0]))
        self.zone_class = dict(zip(z.iloc[:, 0], z.hygiene_class))
        # people per hub (production, quality, maintenance, shipping) with home zone
        org = M['DIM-011']; emp = M['DIM-014']
        org_hub = {int(r.iloc[0]): (r.org_unit_id.split('-')[1], r.org_unit_id.split('-')[2]) for _, r in org.iterrows()}
        self.staff = defaultdict(list)
        for _, e in emp.iterrows():
            hc, code = org_hub[int(e.org_unit_key)]
            if code in ('PROD', 'QUAL', 'MAINT', 'SHIP') and pd.notna(e.home_zone_key):
                self.staff[hc].append((int(e.iloc[0]), int(e.home_zone_key)))
        # state
        self.batches = []                    # DIM-118 rows
        self.seed_batch = {}                 # (hub, var, to) -> batch dict
        self.sub_batch = {}                  # (hub, mix, to) -> batch dict
        self.lot_attr = {}                   # seed lot key -> extra attributes
        self.sub_attr = {}                   # substrate key -> extra attributes
        self.day_use = defaultdict(lambda: [0, 0.0, 0.0])   # (item_type, key) -> [crates, true use, standard use]
        self.stock = {}                      # (item_type, key) -> dict(qty, hub, ...)
        self.seed_orders = []                # FACT-042 rows in the making
        self.first_receipt = {}              # seed lot key -> date of its first receipt
        self.n_spo = defaultdict(int)
        self.current = {}                    # (hub, item group) -> key in use
        self.incidents = []                  # (facility key, zone code, start t, end t, size)
        self.pipe_load = defaultdict(lambda: 1.0)
        self.washes = defaultdict(float)     # module key -> cumulative crates washed
        self.n_san = defaultdict(int); self.n_smp = defaultdict(int); self.n_rcv = defaultdict(int)

    # ------------------------------------------------------------ attributes
    def seed_lot_extra(self, sl, v):
        if sl['key'] not in self.lot_attr:
            r = self.rng
            tsw = self.vinfo[v]['tsw'] * (1 + r.normal(0, P.SEED_TSW_LOT_SD))
            dirty = r.random() < P.SEED_DIRTY_LOT_P
            self.lot_attr[sl['key']] = dict(
                supplier_lot_no=f"SL-{int(r.integers(10, 99))}-{int(r.integers(10000, 99999))}", tsw=round(tsw, 3),
                grade='S' if tsw < self.vinfo[v]['tsw'] * 0.95 else ('L' if tsw > self.vinfo[v]['tsw'] * 1.05 else 'M'),
                supplier=self.seed_sup[int(r.integers(len(self.seed_sup)))], bias=1 + r.normal(0, P.SEED_LOT_RATE_BIAS_SD),
                load=r.normal(P.SEED_APC_LOG_MEAN, 0.6) + (P.SEED_DIRTY_EXTRA_LOG if dirty else 0.0), dirty=dirty, var=v)
        return self.lot_attr[sl['key']]

    def substrate_batch(self, h, to, mat):
        sim = self.sim
        d = sim.date(to); kk = (h, d.strftime('%Y%m'), mat)
        if kk not in sim.substrates:
            sim.substrates[kk] = dict(key=len(sim.substrates) + 1, id=f'SUB-{h[:2]}-{kk[1]}-{mat[4:]}', mat=mat,
                                      received=(d.replace(day=1) - dt.timedelta(days=7)).isoformat())
            self.sub_attr[sim.substrates[kk]['key']] = dict(bias=1 + self.rng.normal(0, 0.02), hub=h)
        return sim.substrates[kk]

    def _batch(self, target, h, to, method, seed_lot=None, sub=None, tag=''):
        n = len(self.batches) + 1
        b = dict(key=n, id=f"{'STB' if target == 'SEED' else 'SBB'}-{h[:2]}-{tag}-{self.sim.dkey(to)}-01", target=target,
                 seed_lot=seed_lot, sub=sub, method=method, hub=h, date=self.sim.date(to).isoformat(), qty=0.0, to=to)
        self.batches.append(b)
        return b

    # ------------------------------------------------------------ at sowing
    def on_sow(self, h, v, m, sl, crates, to):
        """Called for every LOT; returns the keys stored on the LOT."""
        sim = self.sim
        vi = self.vinfo[v]; mix = vi['mix']
        out = dict(seed_treatment_batch_key=None, substrate_mix_key=self.k['DIM-119'][mix], substrate_treatment_batch_key=None)
        rate = sim.var[v]['seed_rate']
        if pd.notna(rate) and rate:
            la = self.seed_lot_extra(sl, v)
            if vi['method']:
                kk = (h, v, to)
                if kk not in self.seed_batch:
                    self.seed_batch[kk] = self._batch('SEED', h, to, vi['method'], seed_lot=sl['key'], tag=v[4:])
                b = self.seed_batch[kk]
                out['seed_treatment_batch_key'] = b['key']
            true_g = crates * rate * la['bias'] * (1 + self.rng.normal(0, 0.01))
            if vi['method']:
                b['qty'] += true_g / 1000
            u = self.day_use[('SEED', sl['key'])]
            u[0] += crates; u[1] += true_g / 1000; u[2] += crates * rate / 1000
            self.stock.setdefault(('SEED', sl['key']), dict(qty=0.0, hub=h, var=v, group=(h, 'SEED', v), sl=sl))
        mr = self.mix[mix]
        stz = self.meth_code(mr.sterilization_method_key)
        if stz != 'SB-NONE':
            kk = (h, mix, to)
            if kk not in self.sub_batch:
                self.sub_batch[kk] = self._batch('SUBSTRATE', h, to, stz, sub=self.substrate_batch(h, to, self.mix_comp[mix][0][0])['key'], tag=mix[4:].replace('-', ''))
            self.sub_batch[kk]['qty'] += crates * float(mr.volume_l_per_crate)
            out['substrate_treatment_batch_key'] = self.sub_batch[kk]['key']
        main = None
        for mat, sh in self.mix_comp[mix]:
            sb = self.substrate_batch(h, to, mat)
            main = main or sb
            std = crates * float(mr.volume_l_per_crate) * sh
            u = self.day_use[('SUBSTRATE', sb['key'])]
            u[0] += crates; u[1] += std * self.sub_attr[sb['key']]['bias'] * (1 + self.rng.normal(0, 0.01)); u[2] += std
            self.stock.setdefault(('SUBSTRATE', sb['key']), dict(qty=0.0, hub=h, var=None, group=(h, 'SUB', mat), sb=sb))
        out['substrate_key'] = main['key']
        return out

    def meth_code(self, key):
        for c, r in self.meth.items():
            if int(r.iloc[0]) == int(key):
                return c

    # ------------------------------------------------------------ helpers
    def _san_id(self, h, dk):
        self.n_san[dk] += 1
        return f'SAN-{dk}-{h[:2]}-{self.n_san[dk]:05d}'

    def _smp_id(self, h, dk):
        self.n_smp[dk] += 1
        return f'SMP-{dk}-{h[:2]}-{self.n_smp[dk]:05d}'

    def _test(self, T, dk, ts, h, stype, stage, hz, value, san=None, zone=None, module=None, pos=None, eq=None, lot=None, sl=None, sb=None, lr=None, detected=None):
        k = self.k
        lim = P.ACTION_LIMIT.get(hz)
        if detected is None:
            detected = value is not None and value > 0
        exc = bool(detected) if lim is None else (value is not None and value >= lim)
        T['FACT-027'].add(date_key=dk, sample_id=self._smp_id(h, dk), sample_ts=ts, sample_type=stype, sample_stage=stage,
                          sanitation_event_id=san, location_key=k['DIM-002'][h], zone_key=zone, module_key=module, position_key=pos,
                          equipment_key=eq, hazard_key=k['DIM-303'][hz], lot_key=lot, seed_lot_key=sl, substrate_key=sb,
                          result_value=None if value is None else round(float(value), 3), is_detected=bool(detected), exceeds_limit=bool(exc),
                          log_reduction=None if lr is None else round(float(lr), 2), result_code='ACTION' if exc else 'PASS')

    def _dose(self, code):
        r = self.meth[code]; low = self.rng.random() < P.LOW_DOSE_P
        f = (0.75 if low else 1.0) * (1 + self.rng.normal(0, 0.04))
        conc = None if pd.isna(r.standard_concentration_ppm) else float(r.standard_concentration_ppm) * f
        temp = None if pd.isna(r.standard_temp_c) else float(r.standard_temp_c) + self.rng.normal(0, 0.8) - (5 if low else 0)
        dur = None if pd.isna(r.standard_duration_min) else float(r.standard_duration_min) * (1 + self.rng.normal(0, 0.05))
        return conc, temp, dur, low

    def _incident_level(self, fac, zone, t):
        lv = 0.0
        order = ['F5', 'F4', 'F3', 'F2', 'HARV']
        for f, z, s, e, size in self.incidents:
            if f != fac or t > e + P.INCIDENT_SPREAD_DAYS * 4:
                continue
            if z == zone and s <= t <= e:
                lv = max(lv, size)
            elif z in order and zone in order:
                step = order.index(zone) - order.index(z)
                if step > 0 and s + step * P.INCIDENT_SPREAD_DAYS <= t <= e + step * P.INCIDENT_SPREAD_DAYS:
                    lv = max(lv, size * 0.5 ** step)
        return lv

    # ------------------------------------------------------------ end of day
    def end_of_day(self, t, to, write, harvested, hub_mods):
        """harvested: list of (module dict, lot dict, crates) harvested today."""
        sim = self.sim; k = self.k; T = sim.T; r = self.rng
        dk = sim.dkey(to)
        d = sim.date(to); summer = 1.0 + 0.5 * max(0.0, math.cos(2 * math.pi * (d.timetuple().tm_yday - 200) / 365))
        hubs = sorted({m['hub'] for m in sim.modules})
        facs = {m['hub']: m['fac'] for m in sim.modules}
        # incidents
        for h in hubs:
            if r.random() < P.INCIDENT_P_PER_FACILITY_DAY:
                z = ['F4', 'F4', 'F3', 'F2', 'F5'][int(r.integers(5))]
                self.incidents.append((facs[h], z, t, t + int(r.integers(*P.INCIDENT_DAYS)), float(r.uniform(1.0, 2.5))))
        self.incidents = [x for x in self.incidents if t <= x[3] + P.INCIDENT_SPREAD_DAYS * 5]
        # ---- stock and receipts (FACT-024, FACT-025)
        used_today = dict(self.day_use); self.day_use.clear()
        latest = {}
        for (it, key), st in self.stock.items():
            if (it, key) in used_today:
                latest[st['group']] = key if st['group'] not in latest else max(latest[st['group']], key)
        for (it, key), st in list(self.stock.items()):
            u = used_today.get((it, key))
            opening = st['qty']
            if u is None:
                if opening <= 0:
                    continue
                if latest.get(st['group'], key) != key:     # a newer lot is in use: close the leftover
                    if write:
                        self._stock_row(T, dk, it, key, st, opening, 0.0, 0.0, opening, 0, None, None)
                    for o in st.get('orders', []):
                        o['status'] = 'CANCELLED'       # the lot it belonged to is closed
                    del self.stock[(it, key)]
                continue
            crates, true_use, std_use = u
            rec = 0.0
            if it == 'SEED':
                rec = self._seed_supply(T, dk, to, key, st, opening, true_use, std_use, write)
            elif opening < true_use:
                pack = P.SUBSTRATE_PACK_L
                rec = math.ceil(true_use * (P.SUBSTRATE_RECEIPT_DAYS if opening == 0 else 14) * 1.1 / pack) * pack
                if write:
                    self._receipt(T, dk, it, key, st, rec)
            closing_true = opening + rec - true_use
            closing = max(0.0, closing_true + r.normal(0, P.STOCK_COUNT_ERROR * max(closing_true, true_use)))
            st['qty'] = closing
            if it == 'SEED':
                self._seed_reorder(to, key, st, closing)
            if write:
                self._stock_row(T, dk, it, key, st, opening, rec, closing, 0.0, crates, std_use, true_use)
        if not write:
            return
        # ---- seed disinfection and verification
        for (h, v, d_), b in [(kk, b) for kk, b in self.seed_batch.items() if kk[2] == to]:
            code = b['method']; mr = self.meth[code]; conc, temp, dur, low = self._dose(code)
            soak = float(mr.standard_soak_min) * (1 + r.normal(0, 0.05)) if pd.notna(mr.standard_soak_min) and mr.standard_soak_min else 0.0
            san = self._san_id(h, dk); fac = facs.get(h)
            zone = self.zone_key.get(f'{h}-F01-Z-PRE')
            start = sim.ts(to, 0, 30)
            end = (dt.datetime.combine(d, dt.time(0, 30)) + dt.timedelta(minutes=(dur or 0) + soak + 10)).strftime('%Y-%m-%dT%H:%M:%SZ')
            T['FACT-026'].add(date_key=dk, sanitation_event_id=san, start_ts=start, end_ts=end, target_type='SEED',
                              method_key=k['DIM-117'][code], location_key=k['DIM-002'][h], facility_key=fac, zone_key=zone,
                              treatment_batch_key=b['key'], seed_lot_key=b['seed_lot'], equipment_key=k['DIM-015'].get(f'EQ-{h}-F01-SDT-1'),
                              item_count=None, quantity=round(b['qty'], 3), unit='kg', actual_concentration_ppm=None if conc is None else round(conc, 1),
                              actual_temp_c=None if temp is None else round(temp, 1), contact_min=None if dur is None else round(dur, 1),
                              soak_min=round(soak, 1), agent_used_l=round(b['qty'] * 2.0, 2) if conc else None,
                              result_code='RETREAT' if low else 'RELEASED')
            la = self.lot_attr[b['seed_lot']]
            before = la['load'] + r.normal(0, 0.3)
            lr = max(0.0, P.LOG_REDUCTION.get(code, 0) * (0.5 if low else 1.0) + r.normal(0, 0.4))
            la['after'] = max(0.0, before - lr)
            self._test(T, dk, start, h, 'SEED', 'BEFORE', 'APC', before, san=san, zone=zone, sl=b['seed_lot'])
            self._test(T, dk, end, h, 'SEED', 'AFTER', 'APC', la['after'], san=san, zone=zone, sl=b['seed_lot'], lr=before - la['after'])
        # ---- substrate sterilization
        for (h, mix, d_), b in [(kk, b) for kk, b in self.sub_batch.items() if kk[2] == to]:
            code = b['method']; conc, temp, dur, low = self._dose(code)
            san = self._san_id(h, dk); zone = self.zone_key.get(f'{h}-F01-Z-PRE')
            T['FACT-026'].add(date_key=dk, sanitation_event_id=san, start_ts=sim.ts(to, 1), end_ts=sim.ts(to, 2), target_type='SUBSTRATE',
                              method_key=k['DIM-117'][code], location_key=k['DIM-002'][h], facility_key=facs.get(h), zone_key=zone,
                              treatment_batch_key=b['key'], substrate_key=b['sub'], equipment_key=k['DIM-015'].get(f'EQ-{h}-F01-SST-1'),
                              quantity=round(b['qty'], 1), unit='L', actual_temp_c=None if temp is None else round(temp, 1),
                              contact_min=None if dur is None else round(dur, 1), result_code='RETREAT' if low else 'DONE')
            before = 4.0 + r.normal(0, 0.5); after = max(0.0, before - P.LOG_REDUCTION[code] * (0.5 if low else 1.0) + r.normal(0, 0.4))
            self._test(T, dk, sim.ts(to, 1), h, 'SUBSTRATE', 'BEFORE', 'YM', before, san=san, zone=zone, sb=b['sub'])
            self._test(T, dk, sim.ts(to, 2), h, 'SUBSTRATE', 'AFTER', 'YM', after, san=san, zone=zone, sb=b['sub'], lr=before - after)
        # ---- per hub: water, zones, air, pests, people
        for h in hubs:
            fac = facs[h]; fid = f'{h}-F01'
            water_m3 = sum(len(m['cols']) for m in hub_mods[h]) * 0.0 + sum(c for (mm, _, c) in harvested if mm['hub'] == h) * P.WATER_L_PER_CRATE / 1000
            san = self._san_id(h, dk)
            T['FACT-026'].add(date_key=dk, sanitation_event_id=san, start_ts=sim.ts(to), end_ts=sim.ts(to, 23, 59), target_type='WATER',
                              method_key=k['DIM-117']['WT-CHLOR'], location_key=k['DIM-002'][h], facility_key=fac,
                              equipment_key=k['DIM-015'].get(f'EQ-{fid}-WCL-1'), quantity=round(water_m3, 2), unit='m3',
                              actual_concentration_ppm=round(P.WATER_FCL_MG_L * (1 + r.normal(0, 0.1)), 2), result_code='DONE')
            self._test(T, dk, sim.ts(to, 8), h, 'WATER', 'ROUTINE', 'APC', max(0.0, r.normal(1.0, 0.4)),
                       san=san, eq=k['DIM-015'].get(f'EQ-{fid}-WTK-1'))
            self._test(T, dk, sim.ts(to, 8), h, 'WATER', 'ROUTINE', 'ECOLI', None, san=san, eq=k['DIM-015'].get(f'EQ-{fid}-WTK-1'),
                       detected=r.random() < 0.001)
            # surface cleaning in every zone, before/after check in one zone a day (rotating)
            zones = [z for z in self.zone_key if z.startswith(fid + '-Z-')]
            chk = zones[to % len(zones)]
            for z in zones:
                zc = z.split('-Z-')[1]; zk = self.zone_key[z]
                san = self._san_id(h, dk)
                conc, temp, dur, low = self._dose('SF-DAILY')
                T['FACT-026'].add(date_key=dk, sanitation_event_id=san, start_ts=sim.ts(to, 20), end_ts=sim.ts(to, 21), target_type='SURFACE',
                                  method_key=k['DIM-117']['SF-DAILY'], location_key=k['DIM-002'][h], facility_key=fac, zone_key=zk,
                                  result_code='RETREAT' if low else 'DONE')
                if z == chk:
                    before = 3.0 + (1.0 if self.zone_class[zk] == 'DIRTY' else 0.0) + self._incident_level(fac, zc, t) + r.normal(0, 0.4)
                    after = max(0.0, before - P.LOG_REDUCTION['SF-DAILY'] * (0.5 if low else 1.0) + r.normal(0, 0.3))
                    self._test(T, dk, sim.ts(to, 19, 50), h, 'SURFACE_SWAB', 'BEFORE', 'APC', before, san=san, zone=zk)
                    self._test(T, dk, sim.ts(to, 21, 10), h, 'SURFACE_SWAB', 'AFTER', 'APC', after, san=san, zone=zk, lr=before - after)
            # weekly air and pest checks in growing zones (Mondays)
            if d.weekday() == 0:
                for zc in ('F5', 'F4', 'F3', 'F2', 'HARV'):
                    zk = self.zone_key[f'{fid}-Z-{zc}']; lv = self._incident_level(fac, zc, t)
                    self._test(T, dk, sim.ts(to, 10), h, 'AIR', 'ROUTINE', 'SPORE', P.SPORE_BASE_CFU_M3 * summer * (10 ** (lv * 0.5)) * math.exp(r.normal(0, 0.3)), zone=zk)
                    self._test(T, dk, sim.ts(to, 10), h, 'PEST_TRAP', 'ROUTINE', 'GNAT', r.poisson(P.GNAT_BASE_PER_TRAP * summer * (1 + lv)), zone=zk)
                    self._test(T, dk, sim.ts(to, 10), h, 'SURFACE_SWAB', 'ROUTINE', 'YM', max(0.0, 2.0 + lv + r.normal(0, 0.4)), zone=zk)
            # air filter change every 90 days per floor unit
            for i in range(1, 6):
                if (to + i * 17) % 90 == 0:
                    T['FACT-026'].add(date_key=dk, sanitation_event_id=self._san_id(h, dk), start_ts=sim.ts(to, 14), end_ts=sim.ts(to, 15), target_type='AIR',
                                      method_key=k['DIM-117']['AR-FILTER'], location_key=k['DIM-002'][h], facility_key=fac,
                                      equipment_key=k['DIM-015'].get(f'EQ-{fid}-AHUF-{i}'), item_count=1, result_code='DONE')
            # people moving between zones (3 moves a day each)
            for emp, home in self.staff.get(h[:2], []):
                other = self.zone_key[f"{fid}-Z-{['PACK', 'WASH', 'RCV', 'HARV', 'SOW', 'PRE'][int(r.integers(6))]}"]
                for hh, a, b_ in ((6, self.zone_key[f'{fid}-Z-RCV'], home), (12, home, other), (13, other, home)):
                    if a == b_:
                        continue
                    need = self.zone_class[b_] == 'CLEAN' and self.zone_class[a] != 'CLEAN'
                    hw = r.random() < P.HYGIENE_STEP_P; gw = r.random() < P.HYGIENE_STEP_P
                    ok = (not need) or (hw and gw)
                    T['FACT-028'].add(date_key=dk, move_ts=sim.ts(to, hh, int(r.integers(60))), employee_key=emp, location_key=k['DIM-002'][h],
                                      from_zone_key=a, to_zone_key=b_, hand_wash_done=bool(hw), gowning_done=bool(gw), is_allowed_route=bool(ok),
                                      result_code='OK' if ok else 'BREACH')
        # ---- per module: crate and frame washing, pipes; product samples
        for m in sim.modules:
            h = m['hub']; fac = m['fac']
            crates = sum(c for (mm, _, c) in harvested if mm['key'] == m['key'])
            if crates:
                pool = len(m['cols']) * m['tph'] * m['cycle'] * (1 + P.CRATE_SPARE_SHARE)
                self.washes[m['key']] += crates
                zk = self.zone_key[f'{h}-F01-Z-WASH']
                for tg, code, eqs in (('CRATE', 'CR-WASH', 'CWASH'), ('FRAME', 'FR-WASH', 'FWASH')):
                    conc, temp, dur, low = self._dose(code)
                    san = self._san_id(h, dk)
                    T['FACT-026'].add(date_key=dk, sanitation_event_id=san, start_ts=sim.ts(to, 9), end_ts=sim.ts(to, 17), target_type=tg,
                                      method_key=k['DIM-117'][code], location_key=k['DIM-002'][h], facility_key=fac, zone_key=zk, module_key=m['key'],
                                      equipment_key=k['DIM-015'].get(f"EQ-{m['id']}-{eqs}"), item_count=int(crates),
                                      avg_reuse_count=round(self.washes[m['key']] / pool, 1), dry_min=round(30 * (1 + r.normal(0, 0.1)), 1),
                                      result_code='RETREAT' if low else 'DONE')
                    if d.weekday() == 2:
                        self._test(T, dk, sim.ts(to, 17, 30), h, 'SURFACE_SWAB', 'AFTER', 'APC', max(0.0, r.normal(1.0 + (1.5 if low else 0), 0.4)),
                                   san=san, zone=zk, module=m['key'], eq=k['DIM-015'].get(f"EQ-{m['id']}-{eqs}"))
            # pipes: biofilm grows, flushed weekly (floor f on weekday f-1)
            for f in range(1, 6):
                pk = (m['key'], f)
                self.pipe_load[pk] += P.BIOFILM_LOG_PER_DAY * (1 + r.normal(0, 0.2))
                if d.weekday() == f - 1:
                    eq = k['DIM-015'].get(f"EQ-{m['id']}-PIPE-F{f}")
                    san = self._san_id(h, dk); conc, temp, dur, low = self._dose('PP-FLUSH')
                    before = self.pipe_load[pk] + r.normal(0, 0.2)
                    self.pipe_load[pk] = max(0.5, before - P.LOG_REDUCTION['PP-FLUSH'] * (0.5 if low else 1.0) + r.normal(0, 0.2))
                    T['FACT-026'].add(date_key=dk, sanitation_event_id=san, start_ts=sim.ts(to, 22), end_ts=sim.ts(to, 23), target_type='PIPE',
                                      method_key=k['DIM-117']['PP-FLUSH'], location_key=k['DIM-002'][h], facility_key=fac, module_key=m['key'],
                                      equipment_key=eq, result_code='RETREAT' if low else 'DONE')
                    self._test(T, dk, sim.ts(to, 21, 50), h, 'WATER', 'BEFORE', 'APC', before, san=san, module=m['key'], eq=eq)
                    self._test(T, dk, sim.ts(to, 23, 10), h, 'WATER', 'AFTER', 'APC', self.pipe_load[pk], san=san, module=m['key'], eq=eq,
                               lr=before - self.pipe_load[pk])
        # one product sample per hub a day: indicator counts follow the seed lot load and zone incidents
        for h in hubs:
            cand = [(mm, lot) for (mm, lot, c) in harvested if mm['hub'] == h]
            if not cand:
                continue
            mm, lot = cand[int(r.integers(len(cand)))]
            la = self.lot_attr.get(lot['seed']['key'])
            seed_after = la.get('after', 1.0) if la else 1.0
            lv = self._incident_level(mm['fac'], 'HARV', t)
            pos = int(mm['pos_key'][np.nonzero(lot['mask'])[0][0]])
            zk = self.zone_key[f'{h}-F01-Z-HARV']
            apc = P.PRODUCT_APC_BASE + 0.4 * (seed_after - 1.0) + 0.6 * lv + r.normal(0, 0.5)
            dirty = bool(la and la['dirty'])
            self._test(T, dk, sim.ts(to, 11), h, 'PRODUCT', 'ROUTINE', 'APC', apc, zone=zk, module=mm['key'], pos=pos, lot=lot['key'], sl=lot['seed']['key'])
            self._test(T, dk, sim.ts(to, 11), h, 'PRODUCT', 'ROUTINE', 'ECOLI', max(0.0, r.normal(0.3 + (0.8 if dirty else 0) + 0.3 * lv, 0.4)),
                       zone=zk, module=mm['key'], pos=pos, lot=lot['key'], sl=lot['seed']['key'])
            if d.weekday() == 3:
                for hz in ('SALM', 'LIST'):
                    p = P.PATHOGEN_P * (5 if dirty else 1) * (1 + lv)
                    self._test(T, dk, sim.ts(to, 11), h, 'PRODUCT', 'ROUTINE', hz, None, zone=zk, module=mm['key'], pos=pos,
                               lot=lot['key'], sl=lot['seed']['key'], detected=r.random() < p)
        # spent substrate to the poultry farm
        for h in hubs:
            vol = sum(c * float(self.mix[self.vinfo[lot['var']]['mix']].volume_l_per_crate) for (mm, lot, c) in harvested if mm['hub'] == h)
            if vol:
                T['FACT-026'].add(date_key=dk, sanitation_event_id=self._san_id(h, dk), start_ts=sim.ts(to, 16), end_ts=sim.ts(to, 17), target_type='WASTE',
                                  method_key=k['DIM-117']['WS-POULTRY'], location_key=k['DIM-002'][h], facility_key=facs[h],
                                  zone_key=self.zone_key[f'{h}-F01-Z-WASTE'], quantity=round(vol, 1), unit='L', result_code='DONE')

    # ------------------------------------------------------------ seed orders (FACT-042)
    def _seed_plan(self, st, a, b):
        """Planned seed use in kg for sowing days a to b (inclusive), at the use per crate seen so far."""
        rate = self.sim.var[st['var']]['seed_rate']
        ratio = st['used'] / st['std'] if st.get('std') else 1.0
        return sum(self.sim.planned_crates(st['hub'], st['var'], x) for x in range(a, b + 1)) * rate / 1000 * ratio

    def _month_end(self, to):
        d = self.sim.date(to)
        return to + ((d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - d).days - 1

    def _seed_order(self, st, key, to, need, end, lead, on_hand, floor=0.0):
        """Raise one order on day `to` for sowing days need to end; delivered `lead` days later."""
        plan = self._seed_plan(st, need, end)
        on_order = sum(o['qty'] for o in st['orders'])
        prop = max(plan * (1 + P.SEED_ORDER_MARGIN) - on_hand - on_order, floor)
        qty = max(1, math.ceil(prop / P.SEED_PACK_KG)) * P.SEED_PACK_KG
        rq = self.sim.dkey(to); self.n_spo[rq] += 1
        o = dict(id=f"SPO-{rq}-{st['hub'][:2]}-{self.n_spo[rq]:04d}", to=to, need=need, due=to + lead, lead=lead, key=key, st=st, plan=plan,
                 days=end - need + 1, on_hand=on_hand, on_order=on_order, qty=qty, status='ORDERED', got=None,
                 rop=self._seed_plan(st, need, min(end, need + P.SEED_LEAD_DAYS + P.SEED_SAFETY_DAYS - 1)))
        self.seed_orders.append(o); st['orders'].append(o)
        return o

    def _seed_supply(self, T, dk, to, key, st, opening, true_use, std_use, write):
        """Receive what is due today; returns the kg received."""
        end = self._month_end(to)
        if 'orders' not in st:                          # first sowing from this lot: it was ordered ahead
            st['orders'] = []; st['used'] = st['std'] = 0.0
            surprise = st['sl']['id'].endswith('W') or key in self.first_receipt     # lot change nobody planned for
            lead = P.SEED_EXPEDITE_DAYS if surprise else P.SEED_LEAD_DAYS
            self._seed_order(st, key, to - lead, to, end, lead, 0.0, floor=true_use)
        rec = 0.0
        due = [o for o in st['orders'] if o['due'] <= to]
        if opening + sum(o['qty'] for o in due) < true_use:      # count error or heavy use: same-day delivery
            short = true_use - opening - sum(o['qty'] for o in due)
            due.append(self._seed_order(st, key, to, to, end, 0, opening, floor=short))
        for o in due:
            st['orders'].remove(o)
            o['status'] = 'RECEIVED'; o['got'] = to; rec += o['qty']
            self.first_receipt.setdefault(key, self.sim.date(to).isoformat())
            if write:
                self._receipt(T, dk, 'SEED', key, st, o['qty'], order=o['id'])
        st['used'] += true_use; st['std'] += std_use
        return rec

    def _seed_reorder(self, to, key, st, closing):
        """Daily check after closing: order when stock and open orders fall to the reorder point."""
        end = self._month_end(to)
        if to >= end:
            return
        point = self._seed_plan(st, to + 1, min(end, to + P.SEED_LEAD_DAYS + P.SEED_SAFETY_DAYS))
        if closing + sum(o['qty'] for o in st['orders']) >= point:
            return
        wait = to + P.SEED_LEAD_DAYS <= end and closing >= self._seed_plan(st, to + 1, to + P.SEED_LEAD_DAYS - 1)
        self._seed_order(st, key, to, to + 1, end, P.SEED_LEAD_DAYS if wait else P.SEED_EXPEDITE_DAYS, closing)

    def finish(self, last):
        """After the last day: order seed for the coming month where it is already due, then write FACT-042."""
        nxt = self._month_end(last) + 1
        if nxt - P.SEED_LEAD_DAYS <= last:
            for h, v in sorted({(st['hub'], st['var']) for (it, _), st in self.stock.items() if it == 'SEED'}):
                if self.sim.planned_crates(h, v, nxt):
                    st = dict(hub=h, var=v, orders=[], supplier=self.seed_sup[int(self.rng.integers(len(self.seed_sup)))])
                    self._seed_order(st, None, nxt - P.SEED_LEAD_DAYS, nxt, self._month_end(nxt), P.SEED_LEAD_DAYS, 0.0)
        sim = self.sim; k = self.k
        for o in sorted(self.seed_orders, key=lambda x: x['id']):
            if (o['got'] is not None and o['got'] < 0) or (o['status'] == 'CANCELLED' and o['to'] < 0):
                continue                                # closed before the period that is written
            st = o['st']; hr = 9 if o['lead'] else 0       # after the daily check, or first thing for a same-day delivery
            sim.T['FACT-042'].add(
                date_key=sim.dkey(o['to']), seed_order_id=o['id'], location_key=k['DIM-002'][st['hub']], variety_key=sim.var[st['var']]['key'],
                supplier_key=self.lot_attr[o['key']]['supplier'] if o['key'] else st['supplier'],
                seed_lot_key=o['key'] if o['got'] is not None else None, order_type='STOCK' if o['lead'] >= P.SEED_LEAD_DAYS else 'EXPEDITE',
                order_status=o['status'], requested_ts=sim.ts(o['to'], hr, 0), approved_ts=sim.ts(o['to'], hr, 30), ordered_ts=sim.ts(o['to'], hr + 1),
                needed_date=sim.date(o['need']).isoformat(), due_date=sim.date(o['due']).isoformat(),
                received_ts=sim.ts(o['got'], 3) if o['got'] is not None else None, forecast_use_kg=round(o['plan'], 3), cover_days=o['days'],
                on_hand_kg=round(o['on_hand'], 3), on_order_kg=round(o['on_order'], 3), reorder_point_kg=round(o['rop'], 3),
                proposed_qty_kg=round(o['qty'], 3), ordered_qty_kg=round(o['qty'], 3), received_qty_kg=round(o['qty'], 3) if o['got'] is not None else 0.0,
                lead_time_days=o['lead'])

    # ------------------------------------------------------------ rows
    def _receipt(self, T, dk, it, key, st, qty, order=None):
        k = self.k; h = st['hub']; r = self.rng
        self.n_rcv[dk] += 1
        rid = f'RCV-{dk}-{h[:2]}-{self.n_rcv[dk]:04d}'
        if it == 'SEED':
            la = self.lot_attr[key]
            T['FACT-024'].add(date_key=dk, receipt_id=rid, seed_order_id=order, item_type='SEED', location_key=k['DIM-002'][h], seed_lot_key=key,
                              variety_key=self.sim.var[st['var']]['key'], supplier_key=la['supplier'], received_qty=round(qty, 3), unit='kg',
                              germination_test_pct=st['sl']['rate'], thousand_seed_weight_g=round(la['tsw'] * (1 + r.normal(0, 0.01)), 2),
                              purity_pct=round(min(100.0, r.normal(99.3, 0.3)), 2), amount_usd=None, result_code='ACCEPT')
        else:
            sb = st['sb']
            T['FACT-024'].add(date_key=dk, receipt_id=rid, item_type='SUBSTRATE', location_key=k['DIM-002'][h], substrate_key=key,
                              material_key=k['DIM-305'][sb['mat']], supplier_key=self.sub_sup, received_qty=round(qty, 1), unit='L',
                              ph=round(r.normal(5.8, 0.3), 2) if sb['mat'] != 'MAT-PERL' else round(r.normal(7.0, 0.2), 2),
                              ec_ds_m=round(abs(r.normal(0.5, 0.15)), 2), moisture_pct=round(r.normal(50, 5), 1), amount_usd=None, result_code='ACCEPT')

    def _stock_row(self, T, dk, it, key, st, opening, rec, closing, adj, crates, std_use, true_use):
        k = self.k
        cons = opening + rec - adj - closing
        if it == 'SEED':
            upc = cons * 1000 / crates if crates else None
            std = std_use * 1000 / crates if crates else None
            cnt = int(round(upc / self.lot_attr[key]['tsw'] * 1000)) if upc else None
            T['FACT-025'].add(date_key=dk, item_type='SEED', location_key=k['DIM-002'][st['hub']], seed_lot_key=key,
                              variety_key=self.sim.var[st['var']]['key'], unit='kg', opening_qty=round(opening, 3), received_qty=round(rec, 3),
                              closing_qty=round(closing, 3), adjustment_qty=round(adj, 3), consumed_qty=round(cons, 3), crates_sown=int(crates),
                              use_per_crate=None if upc is None else round(upc, 2), seed_count_per_crate=cnt,
                              standard_use_per_crate=None if std is None else round(std, 2),
                              variance_pct=None if not std else round(100 * (upc / std - 1), 2))
        else:
            upc = cons / crates if crates else None
            std = std_use / crates if crates else None
            T['FACT-025'].add(date_key=dk, item_type='SUBSTRATE', location_key=k['DIM-002'][st['hub']], substrate_key=key,
                              material_key=k['DIM-305'][st['sb']['mat']], unit='L', opening_qty=round(opening, 1), received_qty=round(rec, 1),
                              closing_qty=round(closing, 1), adjustment_qty=round(adj, 1), consumed_qty=round(cons, 1), crates_sown=int(crates),
                              use_per_crate=None if upc is None else round(upc, 3), standard_use_per_crate=None if std is None else round(std, 3),
                              variance_pct=None if not std else round(100 * (upc / std - 1), 2))
