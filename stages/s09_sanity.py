"""STAGE 9 - 'IS THE RESULT TOO GOOD TO BE TRUE?'  SIX CHECKS.

A. Duplicates / overlap   - from stage 2: how many official test rows also occur in train.
B. Neighbouring rows      - from stages 3 and 7: rows are in capture order, so a random row split puts
                            a near-copy of almost every test row into training. Compared here: how many
                            test rows have a training neighbour, and how much higher the internal test
                            scores than the untouched official test, for block vs random splits.
C. Label-shuffle test     - train on randomly shuffled labels. A sound pipeline must then score
                            near chance. A high score would reveal leakage in the pipeline itself.
D. Single-feature screen  - a small tree using ONE feature at a time. If one feature alone nearly
                            solves the task, it may be an artefact of how the data was captured
                            (e.g. a timestamp-like value) rather than real attack behaviour.
E. Leakage-suspect removal- the models trained WITHOUT settings.sanity.leakage_suspects (IAT) and the
                            features correlated >= threshold with them (stage 6/7), against the main models.
F. Learning curve         - score vs amount of training data. Very high scores with 1% of the data
                            mean the task is easy for these features, not that the model is special.
All training here uses the main split (settings.main_split) and the tuned hyperparameters.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.tree import DecisionTreeClassifier

from ids.common import Stage, read_json, show, task_list
from ids.context import Data
from ids.metrics import evaluate
from ids.models import best_rounds, main_weights, xgb_model
from ids.splits import per_class_sample

TASKS = ['binary', 'attack_type']


def fit_eval(st, d, task, params, cols, seed, train_pos=None, shuffle=False, extra_sets=True):
    s = st.settings
    tr = d.positions(d.main, seed, 'train') if train_pos is None else train_pos
    y, names = d.labels(d.y[tr], task)
    if shuffle:
        y = np.random.default_rng(seed).permutation(y)
    vpos, tpos = d.positions(d.main, seed, 'validation'), d.positions(d.main, seed, 'test')
    yv, _ = d.labels(d.y[vpos], task)
    m = xgb_model(s, params, len(names))
    m.fit(d.X[tr][:, cols], y, sample_weight=main_weights(s, y), eval_set=[(d.X[vpos][:, cols], yv)], verbose=False)
    yt, _ = d.labels(d.y[tpos], task)
    out = {'internal': evaluate(yt, m.predict_proba(d.X[tpos][:, cols]), names)}
    if extra_sets:
        Xo, yo, _ = d.official_test(task)
        out['official'] = evaluate(yo, m.predict_proba(Xo[:, cols]), names)
    return out, best_rounds(m)


def main():
    st = Stage(9, 'sanity', ['"The result itself is too good to be true" - six independent checks'])
    s = st.settings
    d = Data(st)
    seed = s['split_seeds'][0]
    best = read_json(st.needs(5, 'tune_cv') / 'best_params.json')
    params = {t: {k: best[t][k] for k in s['xgboost_grid']} for t in best}
    all_cols = d.cols('all')
    ev = st.needs(7, 'evaluate')

    # A ------------------------------------------------------------------
    meta = d.meta
    print(f'\nA. Duplicates: {meta["train_duplicate_rows_removed"]:,} of {meta["train_rows"]:,} official train rows '
          f'were exact copies and were removed. {meta["test_rows_seen_in_train_%"]:.2f}% of official test rows '
          f'also occur in train (they are kept; see official_unseen results in stage 7).')

    # B ------------------------------------------------------------------
    leak = pd.read_csv(st.needs(3, 'split') / 'neighbour_leakage.csv')
    leak = leak.groupby(['split', 'window_rows'])['test_rows_with_train_neighbour_%'].mean().unstack().add_prefix('test_rows_with_train_neighbour_within_')
    gap = pd.read_csv(ev / 'internal_vs_official_by_split.csv')
    gap = gap.pivot(index='split', columns='task', values='internal_minus_official_pp').add_prefix('internal_minus_official_macro_f1_pp_')
    neighbours = leak.join(gap).reset_index()
    st.save_csv(neighbours, 'neighbour_effect.csv')
    show(neighbours, 'B. Neighbouring rows: test rows with a training neighbour (%) and how much the internal test overstates the official test')

    # C ------------------------------------------------------------------
    print('\nC. Label-shuffle test ...', flush=True)
    shuffle_rows = []
    for task in TASKS:
        real, _ = fit_eval(st, d, task, params[task], all_cols, seed, extra_sets=False)
        fake, _ = fit_eval(st, d, task, {**params[task], 'n_estimators': 100}, all_cols, seed, shuffle=True, extra_sets=False)
        n_classes = 2 if task == 'binary' else len(d.classes)
        shuffle_rows.append({'task': task, 'macro_f1_real_labels': real['internal'][0]['macro_f1'],
                             'macro_f1_shuffled_labels': fake['internal'][0]['macro_f1'],
                             'accuracy_shuffled_labels': fake['internal'][0]['accuracy'],
                             'mcc_shuffled_labels': fake['internal'][0]['mcc'],
                             'chance_macro_f1_approx': 1 / n_classes if task != 'binary' else 0.5})
    shuffle_tab = pd.DataFrame(shuffle_rows)
    st.save_csv(shuffle_tab, 'label_shuffle_test.csv')
    show(shuffle_tab, 'C. Label-shuffle test (internal test). Shuffled should be near chance (MCC near 0)')

    # D ------------------------------------------------------------------
    print('D. Single-feature screen ...', flush=True)
    tr = d.positions(d.main, seed, 'train')
    sub = tr[per_class_sample(d.y[tr], s['sanity']['single_feature_rows_per_class'], seed)]
    folds = list(StratifiedGroupKFold(3, shuffle=True, random_state=seed).split(sub, d.y[sub], d.block[sub]))
    single = []
    for task in TASKS:
        y, _ = d.labels(d.y[sub], task)
        for j, f in enumerate(d.features):
            score = cross_val_score(DecisionTreeClassifier(max_depth=4, random_state=seed), d.X[sub][:, [j]], y,
                                    cv=folds, scoring='f1_macro').mean()
            single.append({'task': task, 'feature': f, 'cv_macro_f1_one_feature': score})
    single = pd.DataFrame(single)
    st.save_csv(single, 'single_feature_screen.csv')
    for task in TASKS:
        show(single[single.task == task].sort_values('cv_macro_f1_one_feature', ascending=False).head(10),
             f'D. {task}: best single features (depth-4 tree, 3-fold block-grouped CV, balanced sample)')

    # E ------------------------------------------------------------------
    group = read_json(st.needs(4, 'features') / 'leakage_group.json')['removed_group']
    ov = pd.read_csv(ev / 'overall_metrics.csv')
    ov = ov[(ov.split == d.main) & (ov.seed == seed) & ov.partition.isin(['internal_test', 'official_test'])]
    abl_rows, abl_pc = [], []
    for task in task_list(s):
        for part in ['internal_test', 'official_test']:
            a = ov[(ov.task == task) & (ov.partition == part) & (ov.feature_set == 'all')].iloc[0]
            b = ov[(ov.task == task) & (ov.partition == part) & (ov.feature_set == 'without_leakage_suspects')].iloc[0]
            abl_rows.append({'task': task, 'partition': part, 'macro_f1_all_features': a.macro_f1,
                             'macro_f1_without_suspects': b.macro_f1, 'change_pp': 100 * (b.macro_f1 - a.macro_f1),
                             'mcc_all': a.mcc, 'mcc_without': b.mcc, 'accuracy_all': a.accuracy, 'accuracy_without': b.accuracy,
                             'benign_false_alarm_all': a.benign_false_alarm_rate,
                             'benign_false_alarm_without': b.benign_false_alarm_rate})
        pa = pd.read_csv(ev / f'{task}__{d.main}__seed{seed}__all' / 'official_test_per_class.csv')
        pb = pd.read_csv(ev / f'{task}__{d.main}__seed{seed}__without_leakage_suspects' / 'official_test_per_class.csv')
        abl_pc.append(pd.DataFrame({'task': task, 'label': pa.label, 'f1_all': pa.f1, 'f1_without_suspects': pb.f1,
                                    'f1_change_pp': 100 * (pb.f1 - pa.f1)}))
    abl = pd.DataFrame(abl_rows)
    st.save_csv(abl, 'leakage_suspect_removal.csv')
    st.save_csv(pd.concat(abl_pc), 'leakage_suspect_removal_per_class.csv')
    show(abl, f'E. Main models vs models trained without {group}')

    # F ------------------------------------------------------------------
    print('F. Learning curve (attack_type) ...', flush=True)
    curve = []
    rng = np.random.default_rng(seed)
    for frac in s['sanity']['learning_curve_fractions']:
        if frac >= 1:
            pos = tr
        else:                                   # whole blocks, per class, so the curve is not helped by neighbours
            keep = []
            for c in np.unique(d.y[tr]):
                rows = tr[d.y[tr] == c]
                blocks = np.unique(d.block[rows])
                n = max(1, int(round(frac * len(blocks))))
                keep.append(rows[np.isin(d.block[rows], rng.choice(blocks, n, replace=False))])
            pos = np.sort(np.concatenate(keep))
        res, rounds = fit_eval(st, d, 'attack_type', params['attack_type'], all_cols, seed, train_pos=pos)
        curve.append({'train_fraction': frac, 'train_rows': len(pos), 'rounds': rounds,
                      'internal_macro_f1': res['internal'][0]['macro_f1'], 'official_macro_f1': res['official'][0]['macro_f1'],
                      'official_mcc': res['official'][0]['mcc'], 'official_accuracy': res['official'][0]['accuracy']})
        print(f'   {frac:>5.0%}: {len(pos):>7,} rows -> official macro-F1 {curve[-1]["official_macro_f1"]:.4f}', flush=True)
    curve = pd.DataFrame(curve)
    st.save_csv(curve, 'learning_curve.csv')
    show(curve, 'F. Learning curve (19-class)')

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(curve.train_rows, curve.internal_macro_f1, 'o-', label='internal test')
    axes[0].plot(curve.train_rows, curve.official_macro_f1, 's-', label='official test')
    axes[0].set(xscale='log', xlabel='training rows', ylabel='macro-F1', title='Learning curve (19 classes)')
    axes[0].legend()
    axes[0].grid(alpha=0.3)
    top = single[single.task == 'attack_type'].sort_values('cv_macro_f1_one_feature').tail(15)
    axes[1].barh(top.feature, top.cv_macro_f1_one_feature)
    axes[1].set(xlabel='macro-F1 with this ONE feature', title='Single-feature screen (19 classes)')
    st.save_fig(fig, 'sanity_overview.png')
    st.done({'leakage_group': group})


if __name__ == '__main__':
    main()
