"""STAGE 8 - STATISTICS FOR THE MAIN MODELS (the measurements a thesis results chapter needs).

For the main model of every task (settings.main_split, first seed, all features), on the OFFICIAL TEST:
  A. 95% confidence intervals
       - bootstrap over test rows (1,000 resamples of the confusion matrix): accuracy, balanced
         accuracy, macro precision / recall / F1, MCC, Cohen's kappa, false-alarm and detection rate,
         and per-class F1
       - spread over the split seeds (mean, std, t-interval) for the same model trained on 3 different splits
  B. Significance tests (McNemar): main model vs every alternative of the same task (other split ratio,
     random split, 2-way split, correlation-reduced features, without IAT) on the same test rows
  C. ROC and precision-recall curves, one class against the rest (AUC values are in stage 7 per-class tables)
  D. Calibration: reliability diagram of P(Attack) for the binary model, Brier score, calibration error
  E. Binary decision threshold: chosen on VALIDATION rows for target false-alarm rates (1%, 2%, 5%)
     and for the best validation macro-F1, then checked on the official test
  F. Feature importance: XGBoost total gain, and mean |SHAP| (TreeSHAP) on a stratified official-test
     sample, overall and the top features of every class
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, read_json, show, task_list
from ids.context import Data
from ids.models import booster_proba, load_booster
from ids.splits import per_class_sample
from ids.stats import (bootstrap_cm, mcnemar, pr_points, reliability, roc_points, seed_interval, shap_values,
                       threshold_for_far, threshold_scores)
from ids.metrics import calibration_error

SEED_METRICS = ['accuracy', 'balanced_accuracy', 'macro_f1', 'mcc', 'benign_false_alarm_rate', 'attack_detection_rate']


def main():
    st = Stage(8, 'statistics', ['Confidence intervals and significance of the results (standard for a thesis)',
                                 'Change the data split / feature set and compare: is the difference significant?',
                                 'ROC / precision-recall curves, calibration, decision threshold, feature importance'])
    s, cfg = st.settings, st.settings['statistics']
    d = Data(st)
    seed0, main = s['split_seeds'][0], s['main_split']
    trained, ev = st.needs(6, 'train'), st.needs(7, 'evaluate')
    overall = pd.read_csv(ev / 'overall_metrics.csv')
    with np.load(ev / 'official_test_predictions_first_seed.npz') as a:
        preds = {k: a[k] for k in a.files}
    import matplotlib.pyplot as plt

    ci_all, ci_pc, seed_rows, mc_rows, shap_rows, shap_class_rows, gain_rows = [], [], [], [], [], [], []
    tasks = task_list(s)
    fig_roc, ax_roc = plt.subplots(2, len(tasks), figsize=(6 * len(tasks), 10), squeeze=False)
    for ti, task in enumerate(tasks):
        mid = f'{task}__{main}__seed{seed0}__all'
        meta = read_json(trained / 'models' / mid / 'meta.json')
        booster = load_booster(trained / 'models' / mid / 'model.ubj')
        Xo, yo, names = d.official_test(task)
        b = names.index('Benign')
        print(f'\n===== {task}: {mid} =====', flush=True)

        # A. confidence intervals ------------------------------------------------
        cm = pd.read_csv(ev / mid / 'official_test_confusion_counts.csv', index_col=0).to_numpy()
        ci, pc = bootstrap_cm(cm, cfg['bootstrap'], seed0, b, names)
        ci.insert(0, 'task', task)
        pc.insert(0, 'task', task)
        ci_all.append(ci)
        ci_pc.append(pc)
        ov = overall[(overall.task == task) & (overall.split == main) & (overall.feature_set == 'all')
                     & (overall.partition == 'official_test')]
        for m in SEED_METRICS:
            seed_rows.append({'task': task, 'metric': m, **seed_interval(ov[m])})
        show(ci[['metric', 'value', 'ci95_low', 'ci95_high']], f'A. {task}: bootstrap 95% confidence intervals (official test)')

        # B. McNemar vs alternatives ------------------------------------------------
        correct_main = preds[mid] == yo
        for other in sorted(k for k in preds if k.startswith(f'{task}__') and k != mid):
            r = mcnemar(correct_main, preds[other] == yo)
            mc_rows.append({'task': task, 'model_A_main': mid, 'model_B': other, **r})

        # C. ROC / PR curves -------------------------------------------------------
        proba = booster_proba(booster, Xo).astype(np.float64)
        proba /= proba.sum(1, keepdims=True)
        classes_to_plot = [1] if task == 'binary' else range(len(names))
        cmap = plt.get_cmap('tab20')
        for k, c in enumerate(classes_to_plot):
            yb = (yo == c).astype(int)
            fpr, tpr = roc_points(yb, proba[:, c])
            rec, prec = pr_points(yb, proba[:, c])
            label = names[c] if task != 'binary' else 'Attack vs Benign'
            ax_roc[0, ti].plot(fpr, tpr, color=cmap(k % 20), lw=1, label=label)
            ax_roc[1, ti].plot(rec, prec, color=cmap(k % 20), lw=1, label=label)
            if task == 'binary':
                pd.DataFrame({'false_positive_rate': fpr, 'true_positive_rate': tpr}).to_csv(st.path('binary_roc_points.csv'), index=False)
        ax_roc[0, ti].set(xscale='log', xlim=(1e-5, 1), ylim=(0, 1.01), xlabel='false positive rate (log)',
                          ylabel='true positive rate', title=f'{task}: ROC, one class vs rest')
        ax_roc[1, ti].set(xlim=(0, 1), ylim=(0, 1.01), xlabel='recall', ylabel='precision', title=f'{task}: precision-recall')
        for ax in ax_roc[:, ti]:
            ax.grid(alpha=0.3)
            ax.legend(fontsize=6, ncol=2 if len(names) > 6 else 1)

        # D. calibration -------------------------------------------------------------
        if task == 'binary':
            rel = reliability(proba[:, 1], (yo == 1).astype(int), cfg['calibration_bins'])
            rel.to_csv(st.path('binary_reliability.csv'), index=False)
            st.files.append('binary_reliability.csv')
            fig, ax = plt.subplots(figsize=(5, 5))
            ax.plot([0, 1], [0, 1], 'k--', lw=1, label='perfect calibration')
            ax.plot(rel.mean_predicted, rel.observed_share, 'o-', label='main binary model')
            ax.set(xlabel='predicted P(Attack)', ylabel='observed share of attacks',
                   title=f'Reliability (official test), ECE {calibration_error(proba, yo):.4f}')
            ax.legend()
            ax.grid(alpha=0.3)
            st.save_fig(fig, 'binary_reliability.png')

            # E. threshold ---------------------------------------------------------
            Xv, yv, _ = d.part(main, seed0, 'validation', task)
            pv = booster_proba(booster, Xv)[:, 1]
            grid = np.round(np.arange(0.01, 1.0, 0.01), 2)
            val_f1 = [threshold_scores(yv, pv, t)['macro_f1'] for t in grid]
            choices = [('default 0.5', 0.5), ('best validation macro-F1', float(grid[int(np.argmax(val_f1))]))]
            choices += [(f'validation false alarms <= {100 * t:g}%', threshold_for_far(yv, pv, t)) for t in cfg['far_targets']]
            rows = []
            for rule, t in choices:
                rows.append({'rule': rule, **{f'validation_{k}': v for k, v in threshold_scores(yv, pv, t).items() if k != 'threshold'},
                             **threshold_scores(yo, proba[:, 1], t)})
            thr = pd.DataFrame(rows)
            st.save_csv(thr, 'binary_threshold_choices.csv')
            show(thr[['rule', 'threshold', 'validation_benign_false_alarm_rate', 'benign_false_alarm_rate',
                      'attack_detection_rate', 'macro_f1']], 'E. Binary threshold chosen on VALIDATION, result on the OFFICIAL TEST')
            sweep = pd.DataFrame([threshold_scores(yo, proba[:, 1], t) for t in grid])
            st.save_csv(sweep, 'binary_threshold_sweep_official.csv')
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.plot(sweep.threshold, sweep.benign_false_alarm_rate, label='benign false-alarm rate')
            ax.plot(sweep.threshold, 1 - sweep.attack_detection_rate, label='attack miss rate')
            ax.plot(sweep.threshold, sweep.macro_f1, label='macro-F1')
            ax.set(xlabel='decision threshold on P(Attack)', yscale='log', title='Binary model: official test vs threshold')
            ax.legend()
            ax.grid(alpha=0.3)
            st.save_fig(fig, 'binary_threshold_sweep.png')

        # F. importance ----------------------------------------------------------
        feats = meta['features']
        gain = booster.get_score(importance_type='total_gain')
        g = pd.Series({feats[int(k[1:])]: v for k, v in gain.items()}).reindex(feats).fillna(0)
        g = g / g.sum()
        rows_pc = cfg['shap_binary_rows_per_class'] if task == 'binary' else cfg['shap_rows_per_class']
        idx = per_class_sample(yo, rows_pc, seed0)
        print(f'F. SHAP on {len(idx):,} official-test rows ({rows_pc} per class) ...', flush=True)
        sv = np.abs(shap_values(booster, Xo[idx]))                   # rows x classes x features
        mean_abs = pd.Series(sv.mean((0, 1)), index=feats)
        for f in feats:
            gain_rows.append({'task': task, 'feature': f, 'total_gain_share': g[f], 'mean_abs_shap': mean_abs[f]})
        if task != 'binary':
            for c, name in enumerate(names):
                m = yo[idx] == c
                if m.any():
                    top = pd.Series(sv[m, c, :].mean(0), index=feats).sort_values(ascending=False).head(5)
                    shap_class_rows.append({'task': task, 'label': name, **{f'top{i + 1}': f'{f} ({v:.3f})' for i, (f, v) in enumerate(top.items())}})
        show(pd.DataFrame({'mean_abs_shap': mean_abs, 'gain_share': g}).sort_values('mean_abs_shap', ascending=False).head(10),
             f'F. {task}: most important features')

    st.save_fig(fig_roc, 'roc_pr_curves.png')
    ci_all = pd.concat(ci_all, ignore_index=True)
    st.save_csv(ci_all, 'bootstrap_ci_official_test.csv')
    st.save_csv(pd.concat(ci_pc, ignore_index=True), 'bootstrap_ci_per_class_f1.csv')
    seeds = pd.DataFrame(seed_rows)
    st.save_csv(seeds, 'seed_spread_official_test.csv')
    show(seeds, 'A. Spread over split seeds (official test): mean, std, 95% t-interval')

    headline = ci_all[ci_all.metric.isin(SEED_METRICS)].merge(
        seeds.rename(columns={'mean': 'seed_mean', 'std': 'seed_std', 'ci95_low': 'seed_ci95_low', 'ci95_high': 'seed_ci95_high'}),
        on=['task', 'metric'], how='left')
    st.save_csv(headline, 'headline_results_with_ci.csv')
    show(headline[['task', 'metric', 'value', 'ci95_low', 'ci95_high', 'seed_mean', 'seed_std']],
         'Headline results of the main models, official test (bootstrap CI and seed spread)')

    mc = pd.DataFrame(mc_rows)
    st.save_csv(mc, 'mcnemar_tests.csv')
    show(mc[['task', 'model_B', 'only_A_correct', 'only_B_correct', 'accuracy_A_minus_B_pp', 'p_value']],
         'B. McNemar: main model (A) vs alternatives (B) on the same official-test rows', max_rows=60)
    print('Read: p < 0.05 means the two models err on different rows more often than chance; with 1.6 M rows even '
          'tiny differences are significant, so judge the size of accuracy_A_minus_B_pp as well.')

    imp = pd.DataFrame(gain_rows)
    st.save_csv(imp, 'feature_importance.csv')
    if shap_class_rows:
        st.save_csv(pd.DataFrame(shap_class_rows), 'top_features_per_class.csv')
        show(pd.DataFrame(shap_class_rows), 'F. Top-5 features (mean |SHAP|) for each class (19 classes)', max_rows=60)
    fig, axes = plt.subplots(1, len(tasks), figsize=(5.5 * len(tasks), 6), squeeze=False)
    for ax, task in zip(axes[0], tasks):
        t = imp[imp.task == task].sort_values('mean_abs_shap').tail(20)
        ax.barh(t.feature, t.mean_abs_shap)
        ax.set(xlabel='mean |SHAP| (log-odds units)', title=f'{task}: top 20 features')
    st.save_fig(fig, 'shap_importance.png')
    st.done({'tasks': tasks})


if __name__ == '__main__':
    main()
