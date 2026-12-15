"""STAGE 11 - REGENERATE PUBLISHED RESULTS YOURSELF, WITH EACH PAPER'S OWN PROTOCOL.

Protocol 'dadkhah2024' - the CICIoMT2024 dataset paper:
  Logistic Regression, AdaBoost, Random Forest, DNN; 2, 6 and 19 classes;
  train on official TRAIN rows (natural proportions, `train_rows` random de-duplicated rows),
  test on ALL official TEST rows. Their numbers: literature/paper_reported_results.csv.

Protocol 'mezina2025' - Mezina & Nurmi 2025 (IEEE Access), the reference paper of this thesis:
  training data resampled to equal class sizes - binary: the smallest class size; 19 classes: the
  median class size (large classes reduced, small classes copied up) - capped at
  `max_rows_per_class` to fit this PC; QuantileTransformer; their tuned RF, DT, MLP, k-NN, LR.
  The paper does not say clearly whether the test set was resampled (its accuracy equals its
  balanced accuracy, which suggests a balanced test), so both are reported:
    test_natural  - random official-test rows (real proportions)
    test_balanced - up to N official-test rows per class
Their deep UNet++/LSTM model is not re-implemented here; its numbers are shown for reference.
Any setting the paper does not state uses the scikit-learn default; say so in the thesis.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import ROOT, Stage, show
from ids.context import Data
from ids.metrics import evaluate
from ids.models import mezina_model, sklearn_model
from ids.splits import per_class_sample

SCORES = ['accuracy', 'balanced_accuracy', 'macro_precision', 'macro_recall', 'macro_f1',
          'weighted_precision', 'weighted_recall', 'weighted_f1']


def resample_to(y, target, seed):
    """Every class to exactly `target` rows: random reduction, or random copies when smaller."""
    rng = np.random.default_rng(seed)
    out = []
    for c in np.unique(y):
        idx = np.flatnonzero(y == c)
        out.append(rng.choice(idx, target, replace=len(idx) < target))
    return np.concatenate(out)


def dadkhah(st, d, rows):
    s, p = st.settings, st.settings['paper_reproduction']['dadkhah2024']
    rng = np.random.default_rng(s['seed'])
    n = len(d.train_all['y'])
    idx = np.arange(n) if not p['train_rows'] or p['train_rows'] >= n else np.sort(rng.choice(n, p['train_rows'], replace=False))
    X = d.train_all['X'][idx]
    print(f'\n[dadkhah2024] {len(idx):,} random unique official-train rows (natural proportions) -> all official test rows')
    for task in [t for t in s['tasks'] if not t.startswith('_')]:
        y, names = d.labels(d.train_all['y'][idx], task)
        Xo, yo, _ = d.official_test(task)
        for name in p['models']:
            m = sklearn_model(name, s['seed'])
            t0 = time.perf_counter()
            m.fit(X, y)
            secs = time.perf_counter() - t0
            res, pc, _ = evaluate(yo, m.predict_proba(Xo), names)
            st.save_csv(pc, f'per_class/dadkhah2024_{task}_{name}.csv')
            rows.append({'protocol': 'dadkhah2024', 'test_set': 'official_all', 'task': task, 'model': name,
                         'train_rows': len(y), 'fit_seconds': secs, **{k: res[k] for k in SCORES}})
            print(f'  {task:<11} {name:<20} accuracy {res["accuracy"]:.4f}  macro-F1 {res["macro_f1"]:.4f}  ({secs:.0f}s)', flush=True)


def mezina(st, d, rows):
    s, p = st.settings, st.settings['paper_reproduction']['mezina2025']
    seed = s['seed']
    print('\n[mezina2025] note: binary RF settings are not readable in the paper; the attack-classification RF settings are used.')
    for task in p['tasks']:
        y_all, names = d.labels(d.train_all['y'], task)
        counts = np.bincount(y_all)
        target = int(counts.min() if task == 'binary' else np.median(counts))
        cap = p['max_rows_per_class']
        used = min(target, cap) if cap else target
        idx = resample_to(y_all, used, seed)
        X, y = d.train_all['X'][idx], y_all[idx]
        print(f'  {task}: paper rule gives {target:,} rows per class; using {used:,} per class ({len(y):,} rows)', flush=True)
        Xo_all, yo_all, _ = d.official_test(task)
        rng = np.random.default_rng(seed)
        nat = np.sort(rng.choice(len(yo_all), min(p['test_natural_rows'], len(yo_all)), replace=False))
        bal = per_class_sample(yo_all, p['test_balanced_rows_per_class'], seed)
        for name in p['models']:
            m = mezina_model(name, task, seed)
            t0 = time.perf_counter()
            m.fit(X, y)
            secs = time.perf_counter() - t0
            for test_name, pos in [('test_natural', nat), ('test_balanced', bal)]:
                res, pc, _ = evaluate(yo_all[pos], m.predict_proba(Xo_all[pos]), names)
                st.save_csv(pc, f'per_class/mezina2025_{task}_{name}_{test_name}.csv')
                rows.append({'protocol': 'mezina2025', 'test_set': test_name, 'task': task, 'model': name,
                             'train_rows': len(y), 'fit_seconds': secs, **{k: res[k] for k in SCORES}})
            print(f'  {task:<11} {name:<20} natural-test acc {rows[-2]["accuracy"]:.4f} | balanced-test acc '
                  f'{rows[-1]["accuracy"]:.4f}, macro-F1 {rows[-1]["macro_f1"]:.4f}  ({secs:.0f}s)', flush=True)


def main():
    st = Stage(12, 'paper_reproduction', ['Regenerate the results that the authors have generated in their paper by me'])
    d = Data(st)
    rows = []
    dadkhah(st, d, rows)
    mezina(st, d, rows)
    ours = pd.read_csv(st.needs(7, 'evaluate') / 'overall_metrics.csv')
    seed = st.settings['split_seeds'][0]
    ours = ours[(ours.split == st.settings['main_split']) & (ours.feature_set == 'all') & (ours.partition == 'official_test')
                & (ours.seed == seed)]
    for r in ours.itertuples():
        rows.append({'protocol': 'this_thesis', 'test_set': 'official_all', 'task': r.task, 'model': 'xgboost (class-weighted)',
                     **{k: getattr(r, k) for k in SCORES if hasattr(r, k)}})
    table = pd.DataFrame(rows)
    st.save_csv(table, 'reproduced_results.csv')
    show(table.drop(columns=['fit_seconds']), 'Reproduced results', max_rows=100)

    rep = pd.read_csv(ROOT / 'literature' / 'paper_reported_results.csv')
    long = table.melt(id_vars=['protocol', 'test_set', 'task', 'model'], value_vars=SCORES,
                      var_name='metric', value_name='reproduced')
    cmp = rep.merge(long, on=['protocol', 'task', 'model', 'metric'], how='left')
    cmp['difference_pp'] = 100 * (cmp.reproduced - cmp.reported)
    st.save_csv(cmp, 'reproduced_vs_reported.csv')
    show(cmp[['paper', 'task', 'model', 'metric', 'test_set', 'reported', 'reproduced', 'difference_pp']],
         'Reproduced vs reported (empty "reproduced" = model not re-implemented or metric averaging not stated)', max_rows=120)
    st.done()


if __name__ == '__main__':
    main()
