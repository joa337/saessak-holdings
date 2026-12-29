"""Read-only access to the OLAP database, turned into day-indexed arrays."""
import sqlite3

import numpy as np
import pandas as pd


class Olap:
    def __init__(self, path):
        self.path = path
        self.con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
        d = self.q("SELECT MIN(date_key) a, MAX(date_key) b FROM Fact_Harvest").iloc[0]
        self.first = pd.Timestamp(str(int(d.a)))
        self.last = pd.Timestamp(str(int(d.b)))
        self.T = (self.last - self.first).days + 1
        self._cache = {}

    def q(self, sql):
        return pd.read_sql_query(sql, self.con)

    def dim(self, name, *cols):
        key = (name, cols)
        if key not in self._cache:
            self._cache[key] = self.q(f"SELECT {', '.join(cols) if cols else '*'} FROM {name}")
        return self._cache[key]

    def day(self, date_key):
        """YYYYMMDD (or ISO date) -> day index, 0 = first written day."""
        s = pd.to_datetime(pd.Series(date_key).astype(str), format='mixed')
        return ((s - self.first).dt.days).to_numpy()

    def date(self, t):
        return self.first + pd.Timedelta(days=int(t))

    def weekday(self, t):
        return (self.first.weekday() + np.asarray(t)) % 7

    def cats(self, table, key, code):
        d = self.dim(table, key, code)
        return dict(zip(d[code], d[key]))


def panel(db, df, keys, value, fill):
    """Long table -> (entity table, matrix day x entity). Days without a row become `fill`."""
    df = df.dropna(subset=keys)
    ent = df[keys].drop_duplicates().sort_values(keys).reset_index(drop=True)
    idx = ent.reset_index().rename(columns={'index': '_e'})
    m = df.merge(idx, on=keys)
    Y = np.full((db.T, len(ent)), np.nan)
    t = db.day(m['date_key'])
    ok = (t >= 0) & (t < db.T)
    Y[t[ok], m['_e'].to_numpy()[ok]] = m[value].to_numpy(float)[ok]
    if fill is not None:
        Y = np.where(np.isnan(Y), fill, Y)
    return ent, Y


SERIES_SQL = {
    # daily order lines give FACT-016 demand at day grain; 1 box = net_weight_kg of the product
    'DEMAND': ("""SELECT o.date_key, l.service_area_key, o.location_key, o.product_key, SUM(o.ordered_qty * p.net_weight_kg) y
                  FROM Fact_Order o JOIN Dim_Product p ON p.product_key = o.product_key JOIN Dim_Location l ON l.location_key = o.location_key
                  WHERE p.variety_key IS NOT NULL GROUP BY 1, 2, 3, 4""", ['location_key', 'product_key'], 0.0),
    'POS_DEMAND': ("""SELECT f.date_key, s.location_key, f.store_key, f.menu_item_key, SUM(f.items_sold) y FROM Fact_POS_Sales f
                      JOIN Dim_Store st ON st.store_key = f.store_key JOIN Dim_Site s ON s.site_key = st.site_key
                      GROUP BY 1, 2, 3, 4""", ['location_key', 'store_key', 'menu_item_key'], 0.0),
    'INGR_USE': ("""SELECT f.date_key, s.location_key, f.warehouse_key, f.material_key, SUM(f.issued_qty) y FROM Fact_Ingredient_Stock f
                    JOIN Dim_Site s ON s.site_key = f.site_key GROUP BY 1, 2, 3, 4""", ['location_key', 'warehouse_key', 'material_key'], 0.0),
    'EGG_LAY': ("SELECT date_key, location_key, flock_key, SUM(eggs_collected) y FROM Fact_Flock_Daily GROUP BY 1, 2, 3", ['location_key', 'flock_key'], None),
    'FERT_OUT': ("SELECT date_key, location_key, SUM(output_kg) y FROM Fact_Fertilizer_Batch GROUP BY 1, 2", ['location_key'], 0.0),
    'LC_WORKLOAD': ("""SELECT f.date_key, s.location_key, f.wave_key, SUM(f.order_lines) y FROM Fact_Delivery_Wave_Run f JOIN Dim_Warehouse w ON w.warehouse_key = f.warehouse_key
                       JOIN Dim_Site s ON s.site_key = w.site_key GROUP BY 1, 2, 3""", ['location_key', 'wave_key'], 0.0),
    'ON_TIME': ("""SELECT f.date_key, s.location_key, f.wave_key, AVG(f.on_time_pct) y FROM Fact_Delivery_Wave_Run f JOIN Dim_Warehouse w ON w.warehouse_key = f.warehouse_key
                   JOIN Dim_Site s ON s.site_key = w.site_key GROUP BY 1, 2, 3""", ['location_key', 'wave_key'], None),
}


def series(db, code):
    if ('series', code) not in db._cache:
        sql, keys, fill = SERIES_SQL[code]
        db._cache[('series', code)] = panel(db, db.q(sql), keys, 'y', fill)
    return db._cache[('series', code)]
