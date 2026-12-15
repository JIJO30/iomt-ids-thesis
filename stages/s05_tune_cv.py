"""STAGE 5 - HYPERPARAMETER TUNING WITH STRATIFIED K-FOLD CROSS-VALIDATION.

Protocol: the 2-way split (settings.cv_split: TRAIN 85 / TEST 15). Cross-validation happens ONLY
inside TRAIN: TRAIN is cut into k folds (settings: cv.folds, default 5) with the same class mix in each.
With a block split the folds are GROUPED by block (StratifiedGroupKFold): all rows of one block of
consecutive rows fall in the same fold, so a scoring fold never has its time-neighbours in the
fitting folds (otherwise CV would be inflated in the same way as a random test split).
  For every hyperparameter combination, k models are trained; each uses k-1 folds for fitting
  and is scored on the remaining fold it has never seen. The k scores give mean +- std.
  (Inside the fitting folds, about 10% of the blocks are held aside only to stop boosting at the best round.)
  The TEST part is not touched here.

Hyperparameters searched (settings: xgboost_grid)
  max_depth        - how deep each tree may grow (bigger = more complex, larger model)
  learning_rate    - how much each new tree corrects the previous ones
  min_child_weight - minimum data a leaf needs (bigger = smoother, less overfitting)
  number of rounds - chosen automatically by early stopping
Selection: highest mean CV macro-F1; settings within cv.tie_tolerance (0.2 percentage points, the same
tolerance used for feature reduction) count as a tie, and a tie goes to the SMALLEST model (lightweight goal).
Class weighting (settings.class_weighting) is applied to the fitting rows inside every fold, exactly as in
final training; the early-stopping rows and the scoring folds are never re-weighted or resampled.
Note on R-squared: class weighting deliberately shifts predicted probabilities toward the rare class, so the
probabilities are no longer calibrated to the real class mix; R-squared (a calibration-sensitive score) is
therefore lower than for an unweighted model even when macro-F1 / false alarms improve.

R-squared (binary task): reported on the TRAINING folds AND on the CV scoring folds, for both the
predicted probability and the hard 0/1 decision. A large train-vs-CV gap would mean overfitting.
"""
import itertools
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, train_test_split

from ids.common import Stage, show, task_list
from ids.context import Data
from ids.metrics import evaluate
from ids.models import best_rounds, main_weights, raw_model_bytes, xgb_model
from ids.splits import per_class_sample, split_method


def make_folds(X, y, groups, k, seed):
    if groups is None:
        return list(StratifiedKFold(k, shuffle=True, random_state=seed).split(X, y))
    return list(StratifiedGroupKFold(k, shuffle=True, random_state=seed).split(X, y, groups))


def early_stop_part(fit, y, groups, seed):
    """About 10% of the fitting rows (whole blocks when grouped) used only for early stopping."""
    if groups is None:
        return train_test_split(fit, test_size=0.1, stratify=y[fit], random_state=seed)
    inner = StratifiedGroupKFold(10, shuffle=True, random_state=seed)
    a, b = next(inner.split(fit, y[fit], groups[fit]))
    return fit[a], fit[b]


def main():
    st = Stage(5, 'tune_cv', ['Hyperparameters of the model and how can I tune it', 'Is cross validation happening? (yes: here)',
                              'Cross validation can be done if only 2 split is followed',
                              'R squared CV for the binary classifier, on training and validation folds'])
    s = st.settings
    d = Data(st)
    seed, k = s['split_seeds'][0], s['cv']['folds']
    cv_split = s['cv_split']
    pos = d.positions(cv_split, seed, 'train')
    sub = pos[per_class_sample(d.y[pos], s['cv']['tuning_rows_per_class'], seed)]
    X = d.X[sub]
    groups = d.block[sub] if split_method(s, cv_split) == 'block' else None
    grid_keys = list(s['xgboost_grid'])
    grid = [dict(zip(grid_keys, v)) for v in itertools.product(*s['xgboost_grid'].values())]
    tasks = task_list(s)
    print(f'\nCV data: {len(sub):,} rows of the {cv_split} TRAIN part (at most {s["cv"]["tuning_rows_per_class"]} per class), '
          f'folds {"grouped by block (StratifiedGroupKFold)" if groups is not None else "stratified random rows"}')
    print(f'{len(grid)} hyperparameter combinations x {k} folds x {len(tasks)} tasks = {len(grid) * k * len(tasks)} fits\n')

    records = []
    for task in tasks:
        y, names = d.labels(d.y[sub], task)
        folds = make_folds(X, d.y[sub], groups, k, seed)          # stratified by the 19 exact labels
        for ci, params in enumerate(grid):
            for f, (fit, score) in enumerate(folds, 1):
                fit_main, fit_stop = early_stop_part(fit, d.y[sub], groups, seed)
                m = xgb_model(s, params, len(names))
                t0 = time.perf_counter()
                m.fit(X[fit_main], y[fit_main], sample_weight=main_weights(s, y[fit_main]),
                      eval_set=[(X[fit_stop], y[fit_stop])], verbose=False)
                secs = time.perf_counter() - t0
                tr, _, _ = evaluate(y[fit_main], m.predict_proba(X[fit_main]), names)
                cv, _, _ = evaluate(y[score], m.predict_proba(X[score]), names)
                rec = {'task': task, 'config': ci, **params, 'fold': f, 'rounds': best_rounds(m),
                       'model_KB': raw_model_bytes(m) / 1024,
                       'fit_rows': len(fit_main), 'score_rows': len(score), 'seconds': secs}
                for name, r in [('train', tr), ('cv', cv)]:
                    for key in ['macro_f1', 'accuracy', 'mcc', 'logloss', 'r2_probability', 'r2_hard', 'roc_auc']:
                        if key in r:
                            rec[f'{name}_{key}'] = r[key]
                records.append(rec)
                print(f'  {task:<11} config {ci + 1}/{len(grid)} {params} fold {f}/{k}: '
                      f'CV macro-F1 {cv["macro_f1"]:.4f}  rounds {rec["rounds"]}  ({secs:.1f}s)', flush=True)

    folds_table = pd.DataFrame(records)
    st.save_csv(folds_table, 'cv_folds.csv')
    metric_cols = [c for c in folds_table.columns if c.startswith(('train_', 'cv_'))] + ['rounds', 'model_KB', 'seconds']
    summary = folds_table.groupby(['task', 'config'] + grid_keys)[metric_cols].agg(['mean', 'std'])
    summary.columns = [f'{a}_{b}' for a, b in summary.columns]
    summary = summary.reset_index()
    st.save_csv(summary, 'cv_summary.csv')

    best = {}
    for task in tasks:
        t = summary[summary.task == task].copy()
        top = t.cv_macro_f1_mean.max()
        near = t[t.cv_macro_f1_mean >= top - s['cv']['tie_tolerance']].sort_values(['model_KB_mean'])   # smallest of the tied
        print(f'\n{task}: best mean CV macro-F1 {top:.4f}; {len(near)} setting(s) within {s["cv"]["tie_tolerance"]} '
              f'-> the smallest of them is chosen')
        row = near.iloc[0]
        best[task] = {**{kk: (row[kk].item() if hasattr(row[kk], 'item') else row[kk]) for kk in grid_keys},
                      'cv_macro_f1_mean': float(row.cv_macro_f1_mean), 'cv_macro_f1_std': float(row.cv_macro_f1_std),
                      'cv_rounds_median': int(folds_table[(folds_table.task == task) & (folds_table.config == row.config)].rounds.median()),
                      'config': int(row.config)}
        cols = ['config'] + grid_keys + ['cv_macro_f1_mean', 'cv_macro_f1_std', 'train_macro_f1_mean', 'cv_logloss_mean',
                                         'rounds_mean', 'model_KB_mean']
        if task == 'binary':
            cols += ['train_r2_probability_mean', 'cv_r2_probability_mean', 'cv_r2_probability_std', 'cv_r2_hard_mean']
        show(t[cols].sort_values('cv_macro_f1_mean', ascending=False), f'{task}: CV results ({k} folds), best first')
        print(f'Selected for {task}: {best[task]}')
    st.save_json(best, 'best_params.json')

    # R-squared detail for the selected binary configuration
    if 'binary' in best:
        r2 = folds_table[(folds_table.task == 'binary') & (folds_table.config == best['binary']['config'])][
            ['fold', 'train_r2_probability', 'cv_r2_probability', 'train_r2_hard', 'cv_r2_hard', 'cv_macro_f1']]
        r2_mean = r2.drop(columns='fold').agg(['mean', 'std'])
        st.save_csv(r2, 'binary_r2_per_fold.csv')
        show(r2, 'Binary classifier: R-squared per fold (selected hyperparameters)')
        show(r2_mean, 'Binary R-squared CV: mean and standard deviation over folds')

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, len(tasks), figsize=(5.5 * len(tasks), 4), squeeze=False)
    for ax, task in zip(axes[0], tasks):
        t = summary[summary.task == task]
        labels = [f'd{r.max_depth} lr{r.learning_rate} m{r.min_child_weight}' for r in t.itertuples()]
        ax.errorbar(range(len(t)), t.cv_macro_f1_mean, yerr=t.cv_macro_f1_std, fmt='o', capsize=3, label='CV folds')
        ax.plot(range(len(t)), t.train_macro_f1_mean, 'x', color='gray', label='training folds')
        ax.set_xticks(range(len(t)), labels, rotation=60, fontsize=7)
        ax.set(title=task, ylabel='macro-F1 (mean +- std)')
        ax.legend(fontsize=7)
    st.save_fig(fig, 'cv_hyperparameters.png')
    if 'binary' in best:
        fig, ax = plt.subplots(figsize=(6, 4))
        for col, style in [('train_r2_probability', 'o-'), ('cv_r2_probability', 's-'), ('train_r2_hard', 'o--'), ('cv_r2_hard', 's--')]:
            ax.plot(r2.fold, r2[col], style, label=col)
        ax.set(xlabel='CV fold', ylabel='R-squared', title='Binary classifier R-squared per fold', xticks=list(r2.fold))
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
        st.save_fig(fig, 'binary_r2_per_fold.png')
    st.done({t: {kk: v for kk, v in b.items()} for t, b in best.items()})


if __name__ == '__main__':
    main()
