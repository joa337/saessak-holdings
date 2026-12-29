"""Turn the yield and quality models into one small JSON file that a web page can run by itself.

    python -m saessak_ai.browser --db <training OLAP> --models models --out ../assets/aimodel.json

The page walks the same trees as the ONNX files, so no server and no key are needed.
Ranges come from the training data: outside them the page says that the model has few examples.
"""
import argparse
import json
import os

import numpy as np

from . import features as F
from .olap import Olap

I = {n: F.LOT_FEATURES.index(n) for n in ('germination_seed_test', 'germination_observed', 'seed_weight_g', 'dark_temp', 'dark_temp_max', 'dark_rh', 'dark_rh_max')}


def trees(path):
    """[base, [[feature, threshold, yes, no, leaf value], ...] per tree]; feature -1 marks a leaf."""
    import onnx
    node = [n for n in onnx.load(path).graph.node if n.op_type.startswith('TreeEnsemble')][0]
    a = {x.name: x for x in node.attribute}
    p = 'class' if node.op_type.endswith('Classifier') else 'target'
    assert set(a['nodes_modes'].strings) <= {b'BRANCH_LEQ', b'LEAF'}
    leaf = dict(zip(zip(a[f'{p}_treeids'].ints, a[f'{p}_nodeids'].ints), a[f'{p}_weights'].floats))
    T = {}
    for t, n, f, v, m, y, z in zip(*(a[f'nodes_{k}'].ints for k in ('treeids', 'nodeids', 'featureids')), a['nodes_values'].floats, a['nodes_modes'].strings, a['nodes_truenodeids'].ints, a['nodes_falsenodeids'].ints):
        assert n == len(T.setdefault(t, []))
        T[t].append([-1, 0, 0, 0, leaf.get((t, n), 0.0)] if m == b'LEAF' else [f, v, y, z, 0])
    return [a['base_values'].floats[0], list(T.values())]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--db', required=True); ap.add_argument('--models', default='models'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    db = Olap(a.db); X, y, g, e = F.lot_set(db, 'YIELD')
    M = json.load(open(os.path.join(a.models, 'metrics.json')))
    names = db.dim('Dim_Variety', 'variety_key', 'variety_id', 'variety_name').set_index('variety_key')
    V = []
    for v in np.unique(g):
        S = X[g == v]; med = np.median(S, 0)
        rng = lambda s: [round(float(q), 3) for q in np.percentile(s, [1, 99])]
        c = {k: S[:, i] for k, i in I.items()}
        V.append(dict(id=names.variety_id[v], name=names.variety_name[v], x=[round(float(z), 4) for z in med], mean=M['YIELD']['simple_rule_table'][str(v)],
                      range=dict(test=rng(c['germination_seed_test']), obs=rng(c['germination_observed']), temp=rng(c['dark_temp']), rh=rng(c['dark_rh']), gap=rng(c['germination_observed'] - c['germination_seed_test'])),
                      peak=[round(float(np.median(c['dark_temp_max'] - c['dark_temp'])), 3), round(float(np.median(c['dark_rh_max'] - c['dark_rh'])), 3)]))
    out = dict(notice='Trained on SYNTHETIC simulator data. Not real yields.', version=M['_data']['version'], feature_index=I, half_width=M['YIELD']['half_width'], varieties=V,
               **{'yield': trees(os.path.join(a.models, M['YIELD']['file'])), 'below_a': trees(os.path.join(a.models, M['QUALITY']['file']))})
    with open(a.out, 'w') as f:
        json.dump(out, f, separators=(',', ':'))
    print(a.out, os.path.getsize(a.out))


if __name__ == '__main__':
    main()
