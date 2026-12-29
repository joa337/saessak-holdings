"""Load the exported models and predict from a cut-off day. Needs numpy, pandas and onnxruntime only."""
import json
import os

import numpy as np
import pandas as pd

from . import features as F
from .olap import series
from .registry import HORIZONS


class Models:
    def __init__(self, folder):
        self.folder = folder
        self.meta = json.load(open(os.path.join(folder, 'metrics.json')))
        self._s = {}

    def raw(self, code, X):
        import onnxruntime as rt
        if code not in self._s:
            self._s[code] = rt.InferenceSession(os.path.join(self.folder, self.meta[code]['file']), providers=['CPUExecutionProvider'])
        if not len(X):
            return np.zeros(0)
        out = self._s[code].run(None, {'x': np.asarray(X, np.float32)})
        return (out[1][:, 1] if code in ('QUALITY', 'CONTAM') else out[0].ravel()).astype(float)

    def _half(self, code, h):
        hw = {int(k): v for k, v in self.meta[code]['half_width'].items()}
        return hw.get(h, hw[min(hw, key=lambda k: abs(k - h))])

    # each method returns a table: entity keys, target_day, horizon, value, lower, upper
    def series(self, db, code, t, horizons=None):
        m = self.meta[code]
        if m['status'] == 'NOT_TRAINABLE':
            return None
        ent, Y = series(db, code)
        out = []
        for h in horizons or HORIZONS[code]:
            X, s, b = F.series_x(db, code, t, h, ent, Y)
            ok = np.isfinite(X).all(1) & np.isfinite(s)
            v = np.zeros(len(ent))                      # nothing used in 28 days: forecast zero
            v[ok] = np.maximum(0, self.raw(code, X[ok]) * s[ok]) if m['status'] == 'TRAINED' else b[ok]
            hw = np.where(ok, self._half(code, h) * np.nan_to_num(s), 0)
            keep = ok | (np.nan_to_num(Y[t]) == 0) if code != 'EGG_LAY' else ok
            out.append(ent.assign(target_day=t + h, horizon=h, value=v, lower=np.maximum(0, v - hw), upper=v + hw)[keep])
        return pd.concat(out, ignore_index=True)

    def lots(self, db, code, t):
        L = F.lots(db)
        m = self.meta[code]
        if code == 'GROWTH':
            L = L[(L.e == t + 3) & (L.s >= 0) & (L.module_class == 'SS')]
        else:
            L = L[(L.s + F.DARK <= t) & (L.e > t) & (L.s >= 0)]
        L = L[L.germ_obs.notna()]
        cut = np.full(len(L), t) if code == 'GROWTH' else (L.s + F.DARK).to_numpy()
        X = F.lot_x(db, L, cut)
        if code != 'GROWTH':
            X[:, 11:] = 0.0
        ok = np.isfinite(X).all(1); L, X = L[ok], X[ok]
        base = L.variety_key.map(lambda v: m['simple_rule_table'].get(str(v), np.mean(list(m['simple_rule_table'].values())))).to_numpy(float)
        if m['status'] != 'TRAINED':
            p = base
        else:
            p = self.raw(code, X) * (1 if code == 'QUALITY' else base)
        hw = 0 if code == 'QUALITY' else m['half_width'] * base
        r = L[['lot', 'location_key', 'module_key', 'variety_key', 'crate_count', 's', 'e']].assign(target_day=L.e, horizon=L.e - t, value=p, lower=np.maximum(0, p - hw), upper=p + hw)
        if code == 'QUALITY':
            r['lower'] = r['upper'] = np.nan
        return r.reset_index(drop=True)

    def zones(self, db, t):
        z, X = F.zone_x(db, t)
        ok = np.isfinite(X).all(1)
        loc = db.dim('Dim_Facility', 'facility_key', 'location_key').set_index('facility_key').location_key
        return pd.DataFrame(dict(zone_key=z.hygiene_zone_key[ok], zone_id=z.zone_id[ok], location_key=z.facility_key[ok].map(loc), target_day=t + 7, horizon=7,
                                 value=self.raw('CONTAM', X[ok]) if self.meta['CONTAM']['status'] == 'TRAINED' else X[ok, F.ZONE_FEATURES.index('load_last')], lower=np.nan, upper=np.nan)).reset_index(drop=True)
