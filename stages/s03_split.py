"""STAGE 3 - BLOCKS, EXPERIMENT POOL AND STRATIFIED SPLITS.

Why blocks: rows inside every CSV file are in capture (time) order and neighbouring rows are
near-copies. A random row split puts the neighbours of almost every test row into training, so
the internal test looks better than it is. Here:
  1. The de-duplicated official TRAIN rows of every class (still in capture order) are cut into
     blocks of consecutive rows (settings: blocks). The first and last few rows of every block
     are left out as a gap, so two blocks never touch.
  2. The experiment pool is made of WHOLE blocks: at most `max_rows_per_class` rows per class
     (settings: experiment_pool); small classes are kept whole.
  3. The pool is split, STRATIFIED by the 19 exact labels, for every seed:
        block_70_15_15  : whole blocks -> TRAIN 70 / TEST 15 / VALIDATION 15   (MAIN protocol)
        block_70_20_10  : whole blocks -> TRAIN 70 / TEST 20 / VALIDATION 10
        block_two_way   : TRAIN 85 / TEST 15 (same TEST blocks as block_70_15_15; for cross-validation)
        random_70_15_15 : random rows  -> 70 / 15 / 15 (old protocol; shows the neighbour effect)
     Every split uses exactly the same pool rows, so only the way rows are assigned differs.
     With the same seed the shuffled blocks are filled test first, then validation, then train, so
     block_70_15_15 and block_70_20_10 train on the SAME 70% of blocks: the ratio comparison isolates
     what really changes (validation size for early stopping, test size). The 3 seeds give 3 different draws.
  4. Measures 'neighbour leakage': the share of TEST rows that have a TRAIN row right next to them
     (within 1 and within 10 positions in capture order).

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

from ids.common import Stage, show, split_names
from ids.data import load_prepared
from ids.splits import block_pool, make_blocks, make_splits, neighbour_leakage


def main():
    st = Stage(3, 'split', ['What is the data split and what are its effects',
                            '70/15/15 or 70/20/10 train/test/validation', 'Stratification',
                            'Cross validation can be done if only 2 split is followed',
                            '"Too good to be true": neighbouring (time-ordered) rows are kept out of the test'])
    s = st.settings
    meta, train, _ = load_prepared(st)
    classes = meta['classes']
    cap = s['experiment_pool']['max_rows_per_class']

    block_id, info = make_blocks(train['y'], cap, s['blocks'])
    info = pd.DataFrame(info)
    info.insert(0, 'label', [classes[c] for c in info.class_id])
    st.save_csv(info.drop(columns='class_id'), 'blocks_per_class.csv')
    show(info.drop(columns='class_id'), 'Blocks of consecutive rows per class (de-duplicated official train)')

    pool = block_pool(train['y'], block_id, cap, s['seed'])
    y, groups = train['y'][pool], block_id[pool]
    print(f'\nExperiment pool: {len(pool):,} of {len(train["y"]):,} unique official-train rows '
          f'in {len(np.unique(groups)):,} whole blocks (cap {cap} rows per class)')

    arrays = {'pool_index': pool, 'pool_block': groups, 'unique_block': block_id}
    counts, leak = [], []
    names = split_names(s)
    for seed in s['split_seeds']:
        for name, parts in make_splits(y, s['splits'], seed, groups).items():
            for part, pos in parts.items():
                arrays[f'{name}__seed{seed}__{part}'] = pos
                for i, c in enumerate(np.bincount(y[pos], minlength=len(classes))):
                    counts.append({'split': name, 'seed': seed, 'part': part, 'label': classes[i], 'rows': int(c)})
            for window in (1, 10):
                leak.append({'split': name, 'seed': seed, 'window_rows': window,
                             'test_rows_with_train_neighbour_%': 100 * neighbour_leakage(
                                 pool[parts['test']], pool[parts['train']], len(train['y']), window)})
    np.savez(st.path('splits.npz'), **arrays)
    st.files.append('splits.npz')

    counts = pd.DataFrame(counts)
    st.save_csv(counts, 'split_class_counts.csv')
    seed0 = s['split_seeds'][0]
    pool_share = np.bincount(y, minlength=len(classes)) / len(y)
    strat = []
    for name in names:
        t = counts[(counts.split == name) & (counts.seed == seed0)].pivot(index='label', columns='part', values='rows')
        share = t / t.sum()
        worst = (share.sub(pool_share, axis=0)).abs().max()
        t['total'] = t.sum(axis=1)
        show(t, f'Split {name} (seed {seed0}): rows per class')
        part_share = (t.drop(columns='total').sum() / t['total'].sum() * 100).round(2).to_dict()
        strat.append({'split': name, **{f'{p}_%_of_pool': v for p, v in part_share.items()},
                      'largest_class_share_difference_pp': 100 * float(worst.max())})
    strat = pd.DataFrame(strat)
    st.save_csv(strat, 'stratification_check.csv')
    show(strat, 'Part sizes and stratification check (largest difference between a part\'s class share and the pool share)')

    leak = pd.DataFrame(leak)
    st.save_csv(leak, 'neighbour_leakage.csv')
    lk = leak.groupby(['split', 'window_rows'])['test_rows_with_train_neighbour_%'].agg(['mean', 'std']).reset_index()
    show(lk, 'Neighbour leakage: % of TEST rows with a TRAIN row within +-window rows in capture order (mean, std over seeds)')
    print('Read: random splits put a training neighbour next to almost every test row; block splits only at block edges.')

    import matplotlib.pyplot as plt
    main_split = s['main_split']
    t = counts[(counts.split == main_split) & (counts.seed == seed0)].pivot(index='label', columns='part', values='rows')
    fig, ax = plt.subplots(figsize=(9, 6))
    t[['train', 'validation', 'test']].plot.barh(stacked=True, ax=ax)
    ax.set(xlabel='Rows', title=f'{main_split} split of the experiment pool (whole blocks, stratified)')
    st.save_fig(fig, f'split_{main_split}.png')

    # one class in capture order: which part each block went to (block vs random)
    c = classes.index('Recon-OS_Scan') if 'Recon-OS_Scan' in classes else int(np.bincount(y).argmin())
    fig, axes = plt.subplots(2, 1, figsize=(11, 3.2), sharex=True)
    colours = {'train': 0, 'validation': 1, 'test': 2}
    for ax, name in zip(axes, [main_split, 'random_70_15_15']):
        if f'{name}__seed{seed0}__train' not in arrays:
            continue
        part_of = np.full(len(y), -1)
        for p, k in colours.items():
            part_of[arrays[f'{name}__seed{seed0}__{p}']] = k
        sel = np.flatnonzero(y == c)
        ax.imshow(part_of[sel][None, :], aspect='auto', cmap=plt.matplotlib.colors.ListedColormap(['#4C72B0', '#DD8452', '#C44E52']),
                  vmin=0, vmax=2, interpolation='nearest')
        ax.set(yticks=[], ylabel=name)
    axes[-1].set_xlabel(f'{classes[c]} pool rows in capture order (blue train, orange validation, red test)')
    st.save_fig(fig, 'block_vs_random_example.png')
    st.done({'pool_rows': int(len(pool)), 'blocks': int(len(np.unique(groups)))})


if __name__ == '__main__':
    main()
