"""STAGE 14 - THE FINAL BASELINE MODEL, AND A CHECK OF THE BASELINE CHOICE.

A. Final XGBoost model: refit on TRAIN + VALIDATION.
   Stage 6 trains on the 70% TRAIN blocks and uses the 15% VALIDATION blocks only to decide when to
   stop boosting. Once the settings are fixed, the usual last step is to refit the chosen model on all
   the rows it may see (TRAIN + VALIDATION) with the number of rounds early stopping found. The 15% TEST
   blocks and the official test files stay untouched. Block training covers only some stretches of each
   capture, so the extra 15% of blocks can matter (run_04: the 2-way model, trained on 85% of the blocks,
   scored higher on the official test than the 70% model).
B. Baseline check: XGBoost vs a decision tree.
   The decision tree is tuned with the same block-grouped cross-validation as XGBoost in stage 5 (same
   rows, same folds, same class weighting, same tie rule: settings within cv.tie_tolerance of the best
   mean CV macro-F1 count as a tie and the smallest model wins). Both are then trained for every split
   seed, on TRAIN only and on TRAIN + VALIDATION, and scored on the official test and on the internal
   TEST blocks. (In run_04, an untuned decision tree with one seed scored above XGBoost on 19 classes.)
   Part B runs only when settings.final_model.decision_tree_check is true (off in the XGBoost-only scope).
Statistics: mean and std over seeds with a t-interval, bootstrap 95% intervals on the first seed,
McNemar tests between the models on the first seed, per-class F1 on the first seed.
"""
import itertools
import pickle
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier

from ids.common import Stage, read_json, show, task_list
from ids.context import Data
from ids.metrics import evaluate
from ids.models import booster_proba, load_booster, main_weights, xgb_model
from ids.splits import per_class_sample, split_method
from ids.stats import booster_complexity, bootstrap_cm, mcnemar, seed_interval
from stages.s05_tune_cv import make_folds

SCORES = ['macro_f1', 'mcc', 'accuracy', 'balanced_accuracy', 'benign_false_alarm_rate', 'attack_detection_rate']
XGB_TRAIN, XGB_REFIT = 'xgboost, train only', 'xgboost, train + validation'
DT_TRAIN, DT_REFIT = 'decision_tree, train only', 'decision_tree, train + validation'
PAIRS = [(XGB_REFIT, XGB_TRAIN), (XGB_REFIT, DT_REFIT), (XGB_TRAIN, DT_TRAIN), (DT_REFIT, DT_TRAIN)]


def tree(params, balanced, seed):
    return DecisionTreeClassifier(**params, class_weight='balanced' if balanced else None, random_state=seed)


def tree_proba(m, X, k):
    """Probabilities for all k classes (a fold could miss a class; the columns stay aligned)."""
    p = np.zeros((len(X), k))
    p[:, m.classes_] = m.predict_proba(X)
    return p


def tree_info(m):
    return {'nodes': int(m.tree_.node_count), 'leaves': int(m.get_n_leaves()), 'max_tree_depth': int(m.get_depth()),
            'model_bytes': len(pickle.dumps(m))}


def tune_tree(st, d, balanced):
    """Block-grouped CV of the decision-tree grid on exactly the rows and folds of stage 5."""
    s = st.settings
    seed, k = s['split_seeds'][0], s['cv']['folds']
    pos = d.positions(s['cv_split'], seed, 'train')
    sub = pos[per_class_sample(d.y[pos], s['cv']['tuning_rows_per_class'], seed)]
    X = d.X[sub]
    groups = d.block[sub] if split_method(s, s['cv_split']) == 'block' else None
    keys = [key for key in s['decision_tree_grid'] if not key.startswith('_')]
    grid = [dict(zip(keys, v)) for v in itertools.product(*(s['decision_tree_grid'][key] for key in keys))]
    print(f'\nB1. Decision-tree tuning: {len(sub):,} rows of the {s["cv_split"]} TRAIN part, {k} folds '
          f'{"grouped by block" if groups is not None else "stratified"}, {len(grid)} settings', flush=True)
    records = []
    for task in task_list(s):
        y, names = d.labels(d.y[sub], task)
        folds = make_folds(X, d.y[sub], groups, k, seed)         # identical to stage 5
        for ci, params in enumerate(grid):
            for f, (fit, score) in enumerate(folds, 1):
                m = tree(params, balanced, seed)
                t0 = time.perf_counter()
                m.fit(X[fit], y[fit])
                secs = time.perf_counter() - t0
                tr, _, _ = evaluate(y[fit], tree_proba(m, X[fit], len(names)), names)
                cv, _, _ = evaluate(y[score], tree_proba(m, X[score], len(names)), names)
                records.append({'task': task, 'config': ci, 'fold': f, 'train_macro_f1': tr['macro_f1'],
                                'cv_macro_f1': cv['macro_f1'], 'cv_mcc': cv['mcc'], 'seconds': secs, **tree_info(m)})
        t = pd.DataFrame([r for r in records if r['task'] == task]).groupby('config').cv_macro_f1.mean()
        print(f'  {task}: best mean CV macro-F1 {t.max():.4f}', flush=True)
    folds_table = pd.DataFrame(records)
    summary = folds_table.groupby(['task', 'config']).agg(
        cv_macro_f1_mean=('cv_macro_f1', 'mean'), cv_macro_f1_std=('cv_macro_f1', 'std'), cv_mcc_mean=('cv_mcc', 'mean'),
        train_macro_f1_mean=('train_macro_f1', 'mean'), nodes_mean=('nodes', 'mean'),
        depth_mean=('max_tree_depth', 'mean'), model_KB_mean=('model_bytes', lambda v: v.mean() / 1024)).reset_index()
    for key in keys:
        summary.insert(2, key, [grid[c][key] for c in summary.config])
    best = {}
    for task in task_list(s):
        t = summary[summary.task == task]
        near = t[t.cv_macro_f1_mean >= t.cv_macro_f1_mean.max() - s['cv']['tie_tolerance']].sort_values('nodes_mean')
        row = near.iloc[0]
        best[task] = {**grid[int(row.config)], 'config': int(row.config), 'cv_macro_f1_mean': float(row.cv_macro_f1_mean),
                      'cv_macro_f1_std': float(row.cv_macro_f1_std), 'tied_settings': len(near)}
        print(f'  {task}: {len(near)} setting(s) within {s["cv"]["tie_tolerance"]} of the best -> smallest chosen: {best[task]}')
    st.save_csv(folds_table, 'decision_tree_cv_folds.csv')
    st.save_csv(summary, 'decision_tree_cv_summary.csv')
    st.save_json(best, 'decision_tree_best_params.json')
    return best


def main():
    st = Stage(14, 'final_model', ['Hyperparameters and tuning (the final model is refit after tuning)',
                                   'Light weight; one baseline model (is XGBoost the right choice?)'])
    s = st.settings
    d = Data(st)
    main_split, seeds, tasks = s['main_split'], s['split_seeds'], task_list(s)
    trained = st.needs(6, 'train')
    best_x = read_json(st.needs(5, 'tune_cv') / 'best_params.json')
    models_csv = pd.read_csv(trained / 'models.csv').set_index('model_id')
    balanced = s['class_weighting']['main_model'] == 'balanced'
    with_tree = s.get('final_model', {}).get('decision_tree_check', True)
    best_t = tune_tree(st, d, balanced) if with_tree else None
    pairs = PAIRS if with_tree else [(XGB_REFIT, XGB_TRAIN)]

    rows, per_class, ci_rows, mc_rows = [], [], [], []
    for seed in seeds:
        for task in tasks:
            Xtr, ytr, names = d.part(main_split, seed, 'train', task)
            Xv, yv, _ = d.part(main_split, seed, 'validation', task)
            Xte, yte, _ = d.part(main_split, seed, 'test', task)
            Xtv, ytv = np.vstack([Xtr, Xv]), np.concatenate([ytr, yv])
            Xo, yo, _ = d.official_test(task)
            k, b = len(names), names.index('Benign')
            mid = f'{task}__{main_split}__seed{seed}__all'
            rounds = int(models_csv.loc[mid, 'rounds_kept'])
            xparams = {key: best_x[task][key] for key in s['xgboost_grid']}
            tparams = {key: best_t[task][key] for key in s['decision_tree_grid'] if not key.startswith('_')} if with_tree else None
            print(f'\n{task}, seed {seed}: {len(ytr):,} train + {len(yv):,} validation rows; XGBoost {xparams}, '
                  f'{rounds} rounds' + (f'; decision tree {tparams}' if with_tree else ''), flush=True)
            fitted = {}

            # XGBoost on TRAIN only: the stage-6 model itself
            booster = load_booster(trained / 'models' / mid / 'model.ubj', s['n_jobs'])
            fitted[XGB_TRAIN] = (lambda X, bo=booster: booster_proba(bo, X),
                                 {**booster_complexity(booster), 'model_bytes': len(booster.save_raw('ubj')),
                                  'train_rows': len(ytr), 'fit_seconds': float(models_csv.loc[mid, 'fit_seconds'])})
            # XGBoost refit on TRAIN + VALIDATION with the rounds early stopping chose
            m = xgb_model(s, {**xparams, 'n_estimators': rounds}, k, early_stopping=False)
            t0 = time.perf_counter()
            m.fit(Xtv, ytv, sample_weight=main_weights(s, ytv), verbose=False)
            secs = time.perf_counter() - t0
            refit = m.get_booster()
            refit.save_model(str(st.path(f'models/{task}__seed{seed}__xgboost_train_validation/model.ubj')))
            fitted[XGB_REFIT] = (lambda X, bo=refit: booster_proba(bo, X),
                                 {**booster_complexity(refit), 'model_bytes': len(refit.save_raw('ubj')),
                                  'train_rows': len(ytv), 'fit_seconds': secs})
            # decision tree, both ways
            for name, (X, y) in ([(DT_TRAIN, (Xtr, ytr)), (DT_REFIT, (Xtv, ytv))] if with_tree else []):
                t = tree(tparams, balanced, seed)
                t0 = time.perf_counter()
                t.fit(X, y)
                fitted[name] = (lambda Z, t=t: tree_proba(t, Z, k),
                                {**tree_info(t), 'train_rows': len(y), 'fit_seconds': time.perf_counter() - t0})

            preds = {}
            for name, (proba, info) in fitted.items():
                po = proba(Xo)
                ov, pc, cm = evaluate(yo, po, names)
                it, _, _ = evaluate(yte, proba(Xte), names)
                rows.append({'task': task, 'seed': seed, 'model': name, **{key: ov[key] for key in SCORES},
                             'internal_test_macro_f1': it['macro_f1'], **info})
                print(f'  {name:<36} official macro-F1 {ov["macro_f1"]:.4f}  MCC {ov["mcc"]:.4f}  '
                      f'false alarms {ov["benign_false_alarm_rate"]:.4f}  internal test macro-F1 {it["macro_f1"]:.4f}  '
                      f'{info["model_bytes"] / 1024:,.0f} KB', flush=True)
                if seed == seeds[0]:
                    preds[name] = po.argmax(1)
                    per_class.append(pc[['label', 'support', 'precision', 'recall', 'f1']].assign(task=task, model=name))
                    ci, _ = bootstrap_cm(cm, s['statistics']['bootstrap'], seed, b)
                    ci_rows.append(ci[ci.metric.isin(SCORES)].assign(task=task, model=name))
                del po
            del Xtv, ytv
            for a, bb in pairs:
                if seed == seeds[0]:
                    mc_rows.append({'task': task, 'model_A': a, 'model_B': bb, **mcnemar(preds[a] == yo, preds[bb] == yo)})

    by_seed = pd.DataFrame(rows)
    st.save_csv(by_seed, 'comparison_by_seed.csv')
    summary = []
    for (task, model), g in by_seed.groupby(['task', 'model'], sort=False):
        r = {'task': task, 'model': model, 'seeds': len(g)}
        for key in SCORES + ['internal_test_macro_f1']:
            r[f'{key}_mean'], r[f'{key}_std'] = g[key].mean(), g[key].std()
        si = seed_interval(g.macro_f1)
        r['macro_f1_seed_ci95_low'], r['macro_f1_seed_ci95_high'] = si['ci95_low'], si['ci95_high']
        r['model_KB_mean'] = g.model_bytes.mean() / 1024
        summary.append(r)
    summary = pd.DataFrame(summary)
    st.save_csv(summary, 'comparison_summary.csv')
    show(summary[['task', 'model', 'macro_f1_mean', 'macro_f1_std', 'mcc_mean', 'benign_false_alarm_rate_mean',
                  'internal_test_macro_f1_mean', 'model_KB_mean']],
         'Official test, mean and std over split seeds')

    ci = pd.concat(ci_rows)[['task', 'model', 'metric', 'value', 'ci95_low', 'ci95_high']]
    st.save_csv(ci, 'bootstrap_ci_first_seed.csv')
    mc = pd.DataFrame(mc_rows)
    st.save_csv(mc, 'mcnemar_first_seed.csv')
    show(mc[['task', 'model_A', 'model_B', 'only_A_correct', 'only_B_correct', 'accuracy_A_minus_B_pp', 'p_value']],
         f'McNemar tests on the official test (seed {seeds[0]})')
    pcf = pd.concat(per_class)
    wide = pcf.pivot_table(index=['task', 'label'], columns='model', values='f1', sort=False).reset_index()
    st.save_csv(pcf, 'per_class_first_seed.csv')
    st.save_csv(wide, 'per_class_f1_first_seed_wide.csv')
    show(wide[wide.task == tasks[-1]], f'{tasks[-1]}: per-class F1 on the official test (seed {seeds[0]})')

    import matplotlib.pyplot as plt
    order = [XGB_TRAIN, XGB_REFIT] + ([DT_TRAIN, DT_REFIT] if with_tree else [])
    fig, axes = plt.subplots(1, len(tasks), figsize=(5 * len(tasks), 4), squeeze=False)
    for ax, task in zip(axes[0], tasks):
        for i, name in enumerate(order):
            v = by_seed[(by_seed.task == task) & (by_seed.model == name)].macro_f1
            ax.plot([i] * len(v), v, 'o', color='tab:blue' if 'xgboost' in name else 'tab:orange', alpha=0.7)
            ax.hlines(v.mean(), i - 0.25, i + 0.25, color='black')
        ax.set_xticks(range(len(order)), [o.replace(', ', '\n') for o in order], fontsize=7)
        ax.set(title=task, ylabel='official-test macro-F1 (dots = seeds, line = mean)')
        ax.grid(alpha=0.3, axis='y')
    st.save_fig(fig, 'final_model_comparison.png')
    st.done({task: {m: round(float(summary[(summary.task == task) & (summary.model == m)].macro_f1_mean.iloc[0]), 4)
                    for m in order} for task in tasks})


if __name__ == '__main__':
    main()
