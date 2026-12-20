"""Step 6 AI models. Plain numpy, no external service, no language model.

The models only see what operation would see: past orders, LOT records,
seed test results, recipe version and sensor readings up to the decision day.
They learn from data that the simulator's own rules produce, so their skill
here says nothing about real accuracy until they are retrained on pilot data.
"""
import math
from collections import defaultdict

import numpy as np

from . import params as P


class DemandForecaster:
    """Weekday-seasonal exponential smoothing per (service area, variety)."""

    def __init__(self, alpha=P.AI_DEMAND_ALPHA, gamma=P.AI_DEMAND_GAMMA, beta=P.AI_ERROR_BETA):
        self.a, self.g, self.b = alpha, gamma, beta
        self.level = {}
        self.season = defaultdict(lambda: np.ones(7))
        self.rel_var = defaultdict(lambda: 0.04)
        self.n = defaultdict(int)

    def update(self, key, weekday, y):
        S = self.season[key]
        if key not in self.level:
            self.level[key] = max(y, 1e-6)
            self.n[key] = 1
            return
        L = self.level[key]
        f = L * S[weekday]
        if f > 0 and self.n[key] > 14:
            e = (y - f) / f
            self.rel_var[key] = (1 - self.b) * self.rel_var[key] + self.b * e * e
        self.level[key] = self.a * (y / S[weekday]) + (1 - self.a) * L
        S[weekday] = self.g * (y / self.level[key]) + (1 - self.g) * S[weekday]
        S *= 7 / S.sum()
        self.n[key] += 1

    def forecast(self, key, weekday):
        if key not in self.level:
            return 0.0, 0.5
        return self.level[key] * self.season[key][weekday], math.sqrt(self.rel_var[key])


class LotModel:
    """Yield ratio (kg per crate / base) and defect rate (%) from LOT features known at the end of the dark stage."""

    FEATURES = ['const', 'germ_tested', 'recipe_T', 'recipe_L', 'dark_temp_dev', 'dark_rh_hours',
                'p_SMALL_SALAD', 'p_LEAFY', 'p_LARGE']

    def __init__(self):
        self.X, self.y, self.d, self.t = [], [], [], []
        self.wy = None
        self.wd = None
        self.trained_on = 0

    @staticmethod
    def features(germ_tested, version, dark_dev, rh_hours, profile):
        return [1.0, germ_tested / P.GERMINATION_REF_PCT, 1.0 if version == 'v1.1-T' else 0.0,
                1.0 if version == 'v1.1-L' else 0.0, dark_dev, rh_hours / 10,
                1.0 if profile == 'SMALL_SALAD' else 0.0, 1.0 if profile == 'LEAFY' else 0.0, 1.0 if profile == 'LARGE' else 0.0]

    def add(self, t, x, yield_ratio, defect_pct):
        self.X.append(x); self.y.append(yield_ratio); self.d.append(defect_pct); self.t.append(t)

    def train(self, t):
        keep = [i for i, ti in enumerate(self.t) if ti >= t - P.AI_TRAIN_WINDOW_DAYS]
        if len(keep) < P.AI_MIN_TRAIN_LOTS:
            return False
        X = np.array([self.X[i] for i in keep]); y = np.array([self.y[i] for i in keep]); d = np.array([self.d[i] for i in keep])
        lam = P.AI_RIDGE_LAMBDA * np.eye(X.shape[1]); lam[0, 0] = 0
        A = X.T @ X + lam
        self.wy = np.linalg.solve(A, X.T @ y)
        self.wd = np.linalg.solve(A, X.T @ d)
        res = y - X @ self.wy
        self.sd_y = float(np.std(res))
        self.trained_on = len(keep)
        return True

    def predict(self, x):
        if self.wy is None:
            return x[1], max(0.0, P.BASE_DEFECT_PROB * 100), 0.1     # before training: tested germination only
        x = np.asarray(x)
        return float(x @ self.wy), max(0.0, float(x @ self.wd)), self.sd_y


def confidence_band(rel_sd):
    """Map relative uncertainty to the LOW / MED / HIGH bands of Dim_Confidence_Level."""
    conf = max(0.0, 1 - 2 * rel_sd) * 100
    return 'HIGH' if conf >= 80 else 'MED' if conf >= 60 else 'LOW'
