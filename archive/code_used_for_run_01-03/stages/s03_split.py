"""STAGE 3 - EXPERIMENT POOL AND STRATIFIED SPLITS.

What it does
  1. Draws the experiment pool from the de-duplicated official TRAIN rows:
     at most `max_rows_per_class` rows per class (settings.json). Small classes are kept whole.
  2. Splits the pool, STRATIFIED by the 19 exact labels, into
        70_15_15 : TRAIN 70 / TEST 15 / VALIDATION 15
        70_20_10 : TRAIN 70 / TEST 20 / VALIDATION 10
        two_way  : TRAIN 85 / TEST 15  (same TEST rows as 70_15_15; used for cross-validation)
  3. Shows the class counts in every part and checks that the proportions really match.

  TRAIN      -> fits the model
  VALIDATION -> watched while training; picks the number of boosting rounds (early stopping)
  TEST       -> used once, at the end, to report results
  The OFFICIAL TEST files are never part of the pool; they are a second, untouched test.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, show
from ids.data import load_prepared
from ids.splits import make_splits, per_class_sample


def main():
    st = Stage(3, 'split', ['What is the data split and what are its effects',
                            '70/15/15 or 70/20/10 train/test/validation', 'Stratification',
                            'Cross validation can be done if only 2 split is followed'])
    s = st.settings
    meta, train, _ = load_prepared(st)
    classes = meta['classes']
    pool = per_class_sample(train['y'], s['experiment_pool']['max_rows_per_class'], s['seed'])
    y = train['y'][pool]
    print(f'\nExperiment pool: {len(pool):,} of {len(train["y"]):,} unique official-train rows '
          f'(cap {s["experiment_pool"]["max_rows_per_class"]} per class)')

    arrays = {'pool_index': pool}
    counts = []
    for seed in s['split_seeds']:
        for name, parts in make_splits(y, s['splits'], seed).items():
            for part, pos in parts.items():
                arrays[f'{name}__seed{seed}__{part}'] = pos
                for i, c in enumerate(np.bincount(y[pos], minlength=len(classes))):
                    counts.append({'split': name, 'seed': seed, 'part': part, 'label': classes[i], 'rows': int(c)})
    np.savez(st.path('splits.npz'), **arrays)
    st.files.append('splits.npz')

    counts = pd.DataFrame(counts)
    st.save_csv(counts, 'split_class_counts.csv')
    seed0 = s['split_seeds'][0]
    for name in [k for k in s['splits'] if not k.startswith('_')]:
        t = counts[(counts.split == name) & (counts.seed == seed0)].pivot(index='label', columns='part', values='rows')
        share = t / t.sum()
        t['total'] = t.sum(1)
        show(t, f'Split {name} (seed {seed0}): rows per class')
        pool_share = np.bincount(y, minlength=len(classes)) / len(y)
        worst = (share.sub(pool_share, axis=0)).abs().max().max()
        print(f'Stratification check: largest difference between a part\'s class share and the pool share = {100 * worst:.3f} percentage points')

    import matplotlib.pyplot as plt
    t = counts[(counts.split == '70_15_15') & (counts.seed == seed0)].pivot(index='label', columns='part', values='rows')
    fig, ax = plt.subplots(figsize=(9, 6))
    t[['train', 'validation', 'test']].plot.barh(stacked=True, ax=ax)
    ax.set(xlabel='Rows', title='70/15/15 split of the experiment pool (stratified)')
    st.save_fig(fig, 'split_70_15_15.png')
    st.done({'pool_rows': int(len(pool))})


if __name__ == '__main__':
    main()
