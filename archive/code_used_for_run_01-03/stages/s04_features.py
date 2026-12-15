"""STAGE 4 - FEATURE REDUCTION, ONLY FOR STRONGLY CORRELATED FEATURES, AND ONLY IF NOTHING IS LOST.

What it does
  1. Computes the Pearson correlation of all 45 features on the 70_15_15 TRAIN rows only.
  2. Lists every pair with |r| >= correlation_threshold (settings.json, default 0.95) and proposes
     to remove one member of each pair (its partner is kept).
  3. CHECKS every proposal: a quick class-weighted XGBoost is trained with and without the
     feature; the feature is removed only if VALIDATION macro-F1 of BOTH the binary and the
     19-class model drops by no more than `feature_reduction_tolerance`.
     Why the check: Pearson r measures a straight-line relation only. Two features can have
     r = 0.998 and still carry different detail for a tree (e.g. IAT has ~136,000 distinct values,
     its partner Number only ~55). In run_01, removing IAT this way cut 19-class accuracy from 99% to 72%.
  4. Saves two feature sets for later stages: 'all' and 'correlation_reduced' (validated).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, show
from ids.context import Data
from ids.features import constant_features, correlated_features_to_drop, correlation_matrix
from ids.metrics import evaluate
from ids.models import balanced_weights, xgb_model
from ids.splits import per_class_sample

QUICK = {'max_depth': 6, 'learning_rate': 0.3, 'min_child_weight': 1}
TASKS = ['binary', 'attack_type']


def main():
    st = Stage(4, 'features', ['Feature reduction should be done only when the features are strongly correlated',
                               'Feature reduction is a complicated task (every proposal is tested on validation data)'])
    s = st.settings
    d = Data(st, need_features=False)
    seed = s['split_seeds'][0]
    tr = d.positions('70_15_15', seed, 'train')
    va = d.positions('70_15_15', seed, 'validation')
    thr, tol = s['correlation_threshold'], s['feature_reduction_tolerance']

    corr = correlation_matrix(d.X[tr], d.features)
    st.save_csv(corr, 'correlation_matrix_train.csv', index=True)
    proposals = correlated_features_to_drop(corr, thr)
    constants = constant_features(d.X[tr], d.features)
    print(f'\nThreshold |r| >= {thr} (computed on {len(tr):,} training rows)')
    show(proposals, 'Proposed removals (strongly correlated with a kept partner)')

    # quick models on a balanced subsample of TRAIN, scored on the full VALIDATION part
    sub = tr[per_class_sample(d.y[tr], 5000, seed)]

    def score(columns, task):
        y, names = d.labels(d.y[sub], task)
        yv, _ = d.labels(d.y[va], task)
        m = xgb_model({**s, 'max_boost_rounds': 300, 'early_stopping_rounds': 20}, QUICK, len(names))
        cols = [d.features.index(c) for c in columns]
        m.fit(d.X[sub][:, cols], y, sample_weight=balanced_weights(y),
              eval_set=[(d.X[va][:, cols], yv)], verbose=False)
        return evaluate(yv, m.predict_proba(d.X[va][:, cols]), names)[0]['macro_f1']

    base = {t: score(d.features, t) for t in TASKS}
    print(f'Validation macro-F1 with all {len(d.features)} features: ' + ', '.join(f'{t} {v:.4f}' for t, v in base.items()))
    kept, decisions = list(d.features), []
    for row in proposals.itertuples():
        trial = [f for f in kept if f != row.dropped_feature]
        new = {t: score(trial, t) for t in TASKS}
        change = {t: new[t] - base[t] for t in TASKS}
        accept = all(c >= -tol for c in change.values())
        if accept:
            kept = trial
        decisions.append({'feature': row.dropped_feature, 'kept_partner': row.kept_partner, 'pearson_r': row.pearson_r,
                          **{f'{t}_macro_f1_change_pp': 100 * change[t] for t in TASKS},
                          'decision': 'removed' if accept else 'KEPT (removal loses information)'})
        print(f'  {row.dropped_feature:<11} r={row.pearson_r:+.4f} with {row.kept_partner:<8} -> '
              + ', '.join(f'{t} {100 * change[t]:+.2f} pp' for t in TASKS) + f'  => {decisions[-1]["decision"]}', flush=True)
    decisions = pd.DataFrame(decisions)
    removed = decisions[decisions.decision == 'removed']
    show(decisions, 'Decision for every strongly correlated feature')
    print(f'Kept {len(kept)} of {len(d.features)} features.')
    print('Constant on training rows (reported only, NOT removed by the correlation rule):', constants or 'none')
    st.save_csv(decisions, 'reduction_decisions.csv')
    st.save_csv(removed[['feature', 'kept_partner', 'pearson_r']].rename(columns={'feature': 'dropped_feature'}), 'removed_features.csv')
    st.save_json({'correlation_reduced': kept}, 'feature_sets.json')
    st.save_json({'threshold': thr, 'tolerance': tol, 'baseline_validation_macro_f1': base,
                  'decisions': decisions.to_dict('records'), 'constant_on_train': constants}, 'reduction_details.json')

    import matplotlib.pyplot as plt
    a = corr.abs().fillna(0).to_numpy()
    fig, ax = plt.subplots(figsize=(12, 10))
    im = ax.imshow(a, cmap='viridis', vmin=0, vmax=1)
    ax.set_xticks(range(len(d.features)), d.features, rotation=90, fontsize=7)
    ax.set_yticks(range(len(d.features)), d.features, fontsize=7)
    ys, xs = np.where((a >= thr) & ~np.eye(len(a), dtype=bool))
    ax.scatter(xs, ys, marker='s', s=18, facecolors='none', edgecolors='red', lw=0.8)
    ax.set_title(f'|Pearson r| between features (training rows). Red boxes: |r| >= {thr}')
    fig.colorbar(im, ax=ax, fraction=0.046)
    st.save_fig(fig, 'correlation_heatmap.png')
    st.done({'kept': len(kept), 'removed': int(len(removed)), 'proposed': int(len(proposals))})


if __name__ == '__main__':
    main()
