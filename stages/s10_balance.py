"""STAGE 9 - EFFECT OF CLASS BALANCING ON PER-CLASS PRECISION, RECALL AND ACCURACY.

Ways to build the TRAINING data (settings.balance.strategies), everything else identical (same
hyperparameters, same validation rows for early stopping, same internal and official test rows):
  natural           - random rows from the de-duplicated official train, keeping its real class
                      proportions (same number of rows as the TRAIN part; with the entire dataset as the
                      pool this is the whole TRAIN part). Rows of the validation / test BLOCKS and the gap
                      rows next to them are excluded, so no test neighbour leaks in.
  capped            - large classes cut to settings.balance.capped_rows_per_class TRAIN rows (partly
                      balanced; the reduced classes of runs 1-4). Without that setting: the pool's TRAIN part.
  undersample_equal - every class cut to the size of the smallest class (fully balanced, data discarded)
  oversample_equal  - rows of smaller classes copied until every class matches the largest (balanced,
                      nothing discarded, but repeated rows can be memorised)
  class_weight      - the TRAIN part, each row weighted 1/(class frequency) (balanced, nothing discarded,
                      nothing copied). This is the MAIN model's setting (settings.class_weighting).
Changes are reported in percentage points relative to 'natural' and to 'capped'.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, read_json, show
from ids.context import Data
from ids.metrics import evaluate
from ids.models import balanced_weights, best_rounds, xgb_model
from ids.splits import oversample_equal, per_class_sample, undersample_equal

METRICS = ['precision', 'recall', 'f1', 'accuracy_one_vs_rest']


def main():
    st = Stage(10, 'balance', ['After I reduced the classes to make it balanced, what are the effects on per-class '
                               'precision, recall, accuracy'])
    s = st.settings
    d = Data(st)
    seed = s['split_seeds'][0]
    best = read_json(st.needs(5, 'tune_cv') / 'best_params.json')
    rng = np.random.default_rng(seed + 1)
    tr = d.positions(d.main, seed, 'train')
    vpos, tpos = d.positions(d.main, seed, 'validation'), d.positions(d.main, seed, 'test')
    holdout_hashes = np.concatenate([d.hash[vpos], d.hash[tpos]])
    holdout_blocks = np.unique(np.concatenate([d.block[vpos], d.block[tpos]]))
    candidates = np.flatnonzero(~np.isin(d.train_all['hash'], holdout_hashes) & (d.unique_block >= 0)
                                & ~np.isin(d.unique_block, holdout_blocks))
    natural_idx = np.sort(rng.choice(candidates, len(tr), replace=False))

    overall, per_class, counts = [], [], []
    for task in s['balance']['tasks']:
        params = {k: best[task][k] for k in s['xgboost_grid']}
        yv, names = d.labels(d.y[vpos], task)
        yt, _ = d.labels(d.y[tpos], task)
        Xo, yo, _ = d.official_test(task)
        for arm in s['balance']['strategies']:
            weights = None
            if arm == 'natural':
                X, y_att = d.train_all['X'][natural_idx], d.train_all['y'][natural_idx]
                y, _ = d.labels(y_att, task)
            else:
                cap = s['balance'].get('capped_rows_per_class')
                rows = tr[per_class_sample(d.y[tr], cap, seed)] if arm == 'capped' and cap else tr
                X = d.X[rows]
                y, _ = d.labels(d.y[rows], task)
                if arm == 'undersample_equal':
                    keep = undersample_equal(y, seed)
                    X, y = X[keep], y[keep]
                if arm == 'oversample_equal':
                    keep = oversample_equal(y, seed)
                    X, y = X[keep], y[keep]
                if arm == 'class_weight':
                    weights = balanced_weights(y)
            for i, c in enumerate(np.bincount(y, minlength=len(names))):
                counts.append({'task': task, 'strategy': arm, 'label': names[i], 'training_rows': int(c)})
            m = xgb_model(s, params, len(names))
            m.fit(X, y, sample_weight=weights, eval_set=[(d.X[vpos], yv)], verbose=False)
            for part, (Xe, ye) in {'internal_test': (d.X[tpos], yt), 'official_test': (Xo, yo)}.items():
                res, pc, _ = evaluate(ye, m.predict_proba(Xe), names)
                overall.append({'task': task, 'strategy': arm, 'partition': part, 'training_rows': len(y),
                                'rounds': best_rounds(m), **{k: res.get(k) for k in
                                ['accuracy', 'balanced_accuracy', 'macro_precision', 'macro_recall', 'macro_f1', 'mcc',
                                 'benign_false_alarm_rate', 'attack_detection_rate']}})
                pc.insert(0, 'partition', part)
                pc.insert(0, 'strategy', arm)
                pc.insert(0, 'task', task)
                per_class.append(pc)
            print(f'  {task:<11} {arm:<18} {len(y):>8,} training rows -> official macro-F1 {overall[-1]["macro_f1"]:.4f}', flush=True)

    overall = pd.DataFrame(overall)
    per_class = pd.concat(per_class, ignore_index=True)
    counts = pd.DataFrame(counts).pivot_table(index=['task', 'label'], columns='strategy', values='training_rows')
    st.save_csv(overall, 'overall_by_strategy.csv')
    st.save_csv(per_class, 'per_class_by_strategy.csv')
    st.save_csv(counts, 'training_rows_by_strategy.csv', index=True)
    show(counts, 'Training rows per class for each strategy', max_rows=60)
    show(overall, 'Overall results by strategy')

    deltas = []
    for baseline in [b for b in ['natural', 'capped'] if b in s['balance']['strategies']]:
        ref = per_class[per_class.strategy == baseline].set_index(['task', 'partition', 'label'])[METRICS]
        for arm in [a for a in s['balance']['strategies'] if a != baseline]:
            other = per_class[per_class.strategy == arm].set_index(['task', 'partition', 'label'])[METRICS]
            ch = (100 * (other - ref)).add_suffix('_change_pp').reset_index()
            ch.insert(0, 'compared_to', baseline)
            ch.insert(1, 'strategy', arm)
            deltas.append(ch)
    deltas = pd.concat(deltas, ignore_index=True)
    st.save_csv(deltas, 'per_class_changes_pp.csv')
    view = deltas[(deltas.compared_to == 'natural') & (deltas.partition == 'official_test') & (deltas.task == 'attack_type')]
    show(view.pivot(index='label', columns='strategy', values=['precision_change_pp', 'recall_change_pp']).round(1),
         '19-class, official test: change vs NATURAL distribution (percentage points)')

    import matplotlib.pyplot as plt
    for task in s['balance']['tasks']:
        sub = per_class[(per_class.task == task) & (per_class.partition == 'official_test')]
        fig, axes = plt.subplots(3, 1, figsize=(13, 11), sharex=True)
        for ax, metric in zip(axes, ['precision', 'recall', 'f1']):
            sub.pivot(index='label', columns='strategy', values=metric)[s['balance']['strategies']].plot.bar(ax=ax, width=0.8)
            ax.set(ylabel=metric, ylim=(0, 1.02))
            ax.legend(fontsize=7, ncol=4)
        axes[-1].tick_params(axis='x', labelsize=7)
        axes[0].set_title(f'{task}: per-class metrics on the official test, by training strategy')
        st.save_fig(fig, f'per_class_by_strategy_{task}.png')
    st.done()


if __name__ == '__main__':
    main()
