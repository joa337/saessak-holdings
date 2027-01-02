"""Box records: what is in each box (FACT-050) and where it was scanned (FACT-051).

Written only when a run is started with --boxes, because a 90-day run packs more than one million boxes.
A box number is the product LOT and a serial number. Boxes are filled in harvest order (an assumption to confirm
with the machine supplier), so a box holds the harvest units that overlap its 5 kg.
"""
import numpy as np


class BoxLog:
    def __init__(self, sim, on):
        self.sim = sim; self.on = on; self.n = 0

    @staticmethod
    def ids(plid, start, n):
        return [f'{plid}-{i:04d}' for i in range(start, start + n)]

    def content(self, to, h, plid, boxes, units, prod):
        """units: list of (harvest unit IDs, position keys, production LOT key, net kg) in harvest order."""
        if not self.on or not boxes:
            return
        s = self.sim
        hu = [x for u in units for x in u[0]]; pos = np.concatenate([u[1] for u in units]); lot = np.concatenate([np.full(len(u[1]), u[2]) for u in units])
        hi = np.cumsum(np.concatenate([u[3] for u in units])); hi = hi / hi[-1] * boxes; lo = np.concatenate([[0.0], hi[:-1]])
        cuts = np.unique(np.concatenate([[0.0], hi, np.arange(1, boxes + 1, dtype=float)]))
        a, b = cuts[:-1], cuts[1:]
        keep = b - a > 1e-4; a, b = a[keep], b[keep]; mid = (a + b) / 2
        u = np.minimum(np.searchsorted(hi, mid), len(hi) - 1); box = np.minimum(mid.astype(int), boxes - 1)
        s.T['FACT-050'].add_many(len(u), date_key=s.dkey(to), packed_ts=s.ts(to, 5), location_key=s.k['DIM-002'][h], box_id=[f'{plid}-{i + 1:04d}' for i in box],
                                 harvest_unit_id=[hu[i] for i in u], position_key=pos[u], lot_key=lot[u], product_lot_key=s.pl_key[plid], product_key=prod,
                                 weight_kg=np.round((b - a) * 5.0, 3))

    def scan(self, step, t_ts, h, plid, start, n, site, owner, holder=None, counter=None, **kw):
        if not self.on or not n:
            return
        s = self.sim; i0 = self.n; self.n += n
        s.T['FACT-051'].add_many(n, date_key=int(t_ts[:10].replace('-', '')), scan_id=[f'SCN-{i0 + i + 1:09d}' for i in range(n)], box_id=self.ids(plid, start, n), scan_step=step,
                                 scan_ts=t_ts, received_ts=t_ts, location_key=s.k['DIM-002'][h], product_lot_key=s.pl_key[plid], product_key=s.pl_prod[plid],
                                 lot_key=s.plid_lot.get(plid), site_key=site, input_method='SCANNER', condition_code='OK',
                                 owner_party_key=owner, holder_party_key=holder, counter_party_key=counter, **kw)
