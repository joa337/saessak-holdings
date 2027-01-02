"""Owner, holder and counterparty of every fact row (docs/architecture/19), delivery receipts and the party tree.

owner   the party whose record it is; for goods on consignment the farming corporation that made them, until they are sold
holder  who has the goods, or acts, for the owner; empty when that is the owner
counter the other side: customer, supplier, receiving site or other company
"""
import pandas as pd

CONSIGNED_TYPES = ('Raw produce', 'Egg', 'Fertilizer')
DECISION_SITE = {'KITCH_PLAN': 'CK', 'PO_REORDER': 'CK', 'SHIP': 'LC', 'TRANSFER': 'LC', 'STORE_REPL': 'LC', 'LC_WAVE': 'LC', 'LC_AMR_TASK': 'LC',
                 'ROUTE': 'LC', 'FERT_BATCH': 'FP', 'ALLOC': 'KR'}          # all others: the production hub
PREDICTION_SITE = {'DEMAND': 'KR', 'POS_DEMAND': 'KR', 'INGR_USE': 'CK', 'LC_WORKLOAD': 'LC', 'ON_TIME': 'LC', 'FERT_OUT': 'FP'}
SITE_CODE = {'Production hub': 'PROD', 'Logistics center': 'LC', 'Central kitchen': 'CK', 'Fertilizer plant': 'FP'}
BY_HUB = ('FACT-001', 'FACT-004', 'FACT-006', 'FACT-009', 'FACT-010', 'FACT-022', 'FACT-023', 'FACT-024', 'FACT-025', 'FACT-026', 'FACT-027', 'FACT-028',
          'FACT-035', 'FACT-042', 'FACT-049', 'FACT-050', 'FACT-056')
BY_MODULE = ('FACT-002', 'FACT-003', 'FACT-005', 'FACT-007', 'FACT-008')
BY_SITE = ('FACT-029', 'FACT-030', 'FACT-031', 'FACT-032', 'FACT-036', 'FACT-038', 'FACT-057')
BY_ENTITY = ('FACT-014', 'FACT-015', 'FACT-043', 'FACT-045', 'FACT-046', 'FACT-047')
FROM_SUPPLIER = ('FACT-006', 'FACT-024', 'FACT-029', 'FACT-042', 'FACT-045')


class Parties:
    def __init__(self, sim):
        M = self.M = sim.M
        self.sim = sim
        p = M['DIM-614']
        by = lambda col: {int(a): int(b) for a, b in zip(p[col], p.party_key) if pd.notna(a)}
        self.ent, self.site, self.store, self.cus, self.sup = (by(c) for c in ('legal_entity_key', 'site_key', 'store_key', 'customer_key', 'supplier_key'))
        self.korea = int(p.loc[p.party_type == 'KOREA', 'party_key'].iloc[0])
        self.inside = set(p.loc[p.party_type.isin(('STORE', 'SITE')), 'party_key'].astype(int))
        self.at = {c: {} for c in SITE_CODE.values()}     # site code -> hub location key -> party of that site
        self.farm = {}                                    # hub location key -> farming corporation
        s = M['DIM-607']
        for r in s.itertuples():
            c = SITE_CODE.get(r.site_type)
            if c:
                self.at[c][int(r.location_key)] = self.site[int(r.site_key)]
            if c == 'PROD':
                self.farm[int(r.location_key)] = self.ent[int(r.legal_entity_key)]
        self.site_type = dict(zip(s.site_key, s.site_type)); self.site_loc = {int(a): int(b) for a, b in zip(s.site_key, s.location_key) if pd.notna(b)}
        w = M['DIM-403']
        self.wh_site = {int(a): int(b) for a, b in zip(w.warehouse_key, w.site_key)}
        st = M['DIM-608']
        self.store_loc = {int(a): self.site_loc[int(b)] for a, b in zip(st.store_key, st.site_key)}
        fac = dict(zip(M['DIM-003'].facility_key, M['DIM-003'].location_key))
        self.mod_loc = {int(a): int(fac[b]) for a, b in zip(M['DIM-004'].module_key, M['DIM-004'].facility_key)}
        pr = M['DIM-010']
        self.consigned = set(pr.loc[pr.product_type.isin(CONSIGNED_TYPES), 'product_key'].astype(int))

    # --------------------------------------------------------------- rules by fact
    def owners(self, tid, d, n):
        """(owner, holder, counter) as lists; d is the column store of the fact."""
        col = lambda c: pd.Series(d[c], dtype='object') if c in d else pd.Series([None] * n, dtype='object')
        none = pd.Series([None] * n, dtype='object')
        kr = pd.Series([self.korea] * n, dtype='object')
        hub = lambda c='location_key', code='PROD': col(c).map(self.at[code])
        wsite = lambda c: col(c).map(self.wh_site)
        own, hold, other = none, none, none
        producer = lambda: col('product_lot_key').map(self.sim.pl_producer)
        if tid in BY_HUB:
            own = hub()
        elif tid in BY_MODULE:
            own = col('module_key').map(self.mod_loc).map(self.at['PROD'])
        elif tid in BY_SITE:
            own = col('site_key').map(self.site)
        elif tid in BY_ENTITY:
            own = col('legal_entity_key').map(self.ent)
        elif tid in ('FACT-013', 'FACT-016', 'FACT-048', 'FACT-055', 'FACT-020'):
            own = kr
        elif tid in ('FACT-017', 'FACT-018'):
            m, key, sites = ((self.M['DIM-504'], 'decision_type_key', DECISION_SITE) if tid == 'FACT-018' else (self.M['DIM-502'], 'prediction_type_key', PREDICTION_SITE))
            code = col(key).map(dict(zip(m.iloc[:, 0], m.iloc[:, 1]))).map(lambda c: sites.get(c, 'PROD'))
            own = pd.Series([self.korea if c == 'KR' else self.at[c][l] for c, l in zip(code, col('location_key'))], dtype='object')
        elif tid in ('FACT-039', 'FACT-040', 'FACT-058'):
            own = wsite('warehouse_key').map(self.site)
        elif tid in ('FACT-052', 'FACT-053', 'FACT-054'):
            own = hub('from_location_key' if tid == 'FACT-052' else 'location_key', 'LC')
        elif tid in ('FACT-034', 'FACT-041'):
            own = col('store_key').map(self.store)
        elif tid == 'FACT-021':
            own, other = hub('origin_location_key'), hub('receiving_location_key')
        elif tid == 'FACT-044':
            own, other = col('receiving_entity_key').map(self.ent), col('paying_entity_key').map(self.ent)

        if tid in FROM_SUPPLIER:
            other = col('supplier_key').map(self.sup)
        elif tid in ('FACT-013', 'FACT-014', 'FACT-016'):
            other = col('customer_key').map(self.cus)
        elif tid in ('FACT-012', 'FACT-039'):
            other = col('customer_key').map(self.cus); other = other.where(other.notna(), col('to_site_key').map(self.site))
        elif tid == 'FACT-043':
            other = col('charged_entity_key').map(self.ent)
        elif tid == 'FACT-048':
            other = col('location_key').map(self.farm)
        elif tid == 'FACT-049':
            other = hub(code='LC')
        elif tid == 'FACT-053':
            other = col('signer_party_key')
        elif tid == 'FACT-055':
            other = producer()
        elif tid in ('FACT-052', 'FACT-058'):
            other = hub('to_location_key', 'LC')
        elif tid in ('FACT-051', 'FACT-054'):
            other = col('counter_party_key')        # set where the row is written

        # ---- sale on consignment: the farming corporation owns the goods, Saessak Holdings Korea holds and sells them
        if tid == 'FACT-011':
            site = wsite('warehouse_key'); sp = site.map(self.site); co = col('legal_entity_key').map(self.ent)
            held = (site.map(self.site_type) == 'Logistics center') & (co != self.korea)
            own, hold = co.where(held, sp), sp.where(held, None)
        elif tid == 'FACT-012':
            site = wsite('from_warehouse_key'); loc = site.map(self.site_loc)
            held = col('product_key').isin(self.consigned) & ~other.isin(self.inside)
            maker = producer(); maker = maker.where(maker.notna(), loc.map(self.farm))
            own, hold = maker.where(held, site.map(self.site)), loc.map(self.at['LC']).where(held, None)
        elif tid == 'FACT-014':
            held = col('sale_basis') == 'CONSIGNMENT'
            own, hold = col('consignor_entity_key').map(self.ent).where(held, own), kr.where(held, None)
        elif tid == 'FACT-019':
            own, hold, other = producer(), hub('from_location_key', 'LC'), hub('to_location_key', 'LC')
        elif tid == 'FACT-033':
            sp = col('store_key').map(self.store); held = col('sale_basis') == 'CONSIGNMENT'
            own, hold = col('store_key').map(self.store_loc).map(self.farm).where(held, sp), sp.where(held, None)
        elif tid == 'FACT-037':
            sp = col('from_site_key').map(self.site); held = col('residue_type') == 'LEFTOVER_SPROUT'
            own, hold, other = col('location_key').map(self.farm).where(held, sp), sp.where(held, None), col('to_site_key').map(self.site)
        elif tid == 'FACT-020':
            a, b = col('seller_entity_key').map(self.ent), col('buyer_entity_key').map(self.ent)
            other = b.where(a == self.korea, a)
        elif tid == 'FACT-051':
            own, hold = col('owner_party_key'), col('holder_party_key')
        return own, hold, other

    def fill(self):
        for tid, t in self.sim.T.items():
            if not t.n:
                continue
            for c, v in zip(('owner_party_key', 'holder_party_key', 'counter_party_key'), self.owners(tid, t.data, t.n)):
                if c in t.cols:
                    t.data[c] = [None if pd.isna(x) else int(x) for x in v]
            bad = sum(x is None for x in t.data['owner_party_key'])
            if bad:
                raise ValueError(f'{tid}: {bad} rows without an owner')

    # --------------------------------------------------------------- one signature per shipment (FACT-053)
    def receipts(self):
        """The simulator makes no refusals: every shipment is signed for in full when it arrives."""
        T = self.sim.T; d = T['FACT-012'].data; n = T['FACT-012'].n
        if not n:
            return
        rid = [f'RCV-{s}' for s in d['shipment_id']]
        d['receipt_id'] = rid; d['accepted_boxes'] = list(d['boxes'])
        b = T['FACT-051'].data
        if T['FACT-051'].n:          # the trip is known only after the wave is planned
            trip = dict(zip(d['shipment_id'], d['trip_id']))
            b['trip_id'] = [x if x is not None else trip.get(y) for x, y in zip(b['trip_id'], b['shipment_id'])]
        signer = [self.cus[c] if c is not None and not pd.isna(c) else self.site[s] for c, s in zip(d['customer_key'], d['to_site_key'])]
        loc = [self.site_loc[self.wh_site[w]] for w in d['from_warehouse_key']]
        T['FACT-053'].add_many(n, date_key=[int(a[:10].replace('-', '')) for a in d['arrival_ts']], receipt_id=rid, shipment_id=d['shipment_id'], trip_id=d['trip_id'],
                               location_key=loc, signed_ts=d['arrival_ts'], signer_party_key=signer, signer_role='Receiver',
                               sign_method=['CONFIRM' if s in self.inside else 'SIGNATURE' for s in signer], accepted_boxes=d['boxes'],
                               refused_boxes=[None if b is None else 0 for b in d['boxes']], accepted_kg=d['weight_kg'])


def party_tree(parties):
    """SUP-007: each party with itself and everything below it. same_company is false once the path enters another company."""
    parent = {int(a): None if pd.isna(b) else int(b) for a, b in zip(parties.party_key, parties.parent_party_key)}
    company = set(parties.loc[parties.legal_entity_key.notna(), 'party_key'].astype(int))
    rows = []
    for p in parent:
        a, same = p, True
        while a is not None:
            rows.append((a, p, same))
            same = same and a not in company; a = parent[a]
    return pd.DataFrame(rows, columns=['ancestor_key', 'descendant_key', 'same_company']).sort_values(['ancestor_key', 'descendant_key']).reset_index(drop=True)
