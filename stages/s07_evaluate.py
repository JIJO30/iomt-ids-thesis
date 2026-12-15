"""STAGE 7 - EVALUATE: CONFUSION MATRICES, PER-CLASS METRICS, SPLIT AND FEATURE EFFECTS.

Every model from stage 6 is evaluated (no training happens here) on
  train              - its own TRAINING rows (first seed only): the gap to the test shows overfitting
  internal_test      - the TEST part of its own split (from the official TRAIN files)
  official_test      - ALL rows of the official TEST files (never used before) <- the headline number
  official_unseen    - official test rows whose exact feature row does not appear in train
Metrics: accuracy, balanced accuracy, macro / weighted precision, recall, F1, MCC, Cohen's kappa,
log loss, benign false-alarm rate, attack detection rate, R-squared (binary), and on the two test
sets also one-vs-rest ROC-AUC and average precision per class, Brier score and calibration error.
Outputs: overall and per-class tables, confusion matrices (counts and figures), the most frequent
confusions, and comparison tables for the split, the split method (block vs random) and the feature set.
Predicted labels on the official test are saved (first seed) for the significance tests of stage 8.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, read_json, show
from ids.context import Data
from ids.metrics import confusion_figure, evaluate
from ids.models import booster_proba, load_booster

KEYS = ['accuracy', 'balanced_accuracy', 'macro_precision', 'macro_recall', 'macro_f1', 'weighted_f1', 'mcc',
        'cohen_kappa', 'logloss', 'benign_false_alarm_rate', 'attack_detection_rate', 'r2_probability', 'r2_hard',
        'roc_auc', 'average_precision_attack', 'macro_roc_auc', 'macro_average_precision', 'brier', 'ece']
COMPARE = ['macro_f1', 'mcc', 'accuracy', 'balanced_accuracy', 'benign_false_alarm_rate']


def top_confusions(cm, names, n=10):
    cm = np.asarray(cm)
    rows = []
    for i in range(len(names)):
        for j in range(len(names)):
            if i != j and cm[i, j]:
                rows.append({'actual': names[i], 'predicted_as': names[j], 'rows': int(cm[i, j]),
                             'share_of_actual_%': 100 * cm[i, j] / cm[i].sum()})
    return pd.DataFrame(rows).sort_values('rows', ascending=False).head(n) if rows else pd.DataFrame()


def main():
    st = Stage(7, 'evaluate', ['Confusion matrix', 'What is the data split and what are its effects',
                               'Change the data split and compare the result',
                               'Feature reduction only when strongly correlated: does it change the results?',
                               'Per-class precision, recall, accuracy', 'The result is too good to be true (block vs random split)'])
    s = st.settings
    d = Data(st)
    trained = st.needs(6, 'train')
    models = pd.read_csv(trained / 'models.csv')
    seed0 = s['split_seeds'][0]
    overall, predictions = [], {}
    for r in models.itertuples():
        meta = read_json(trained / 'models' / r.model_id / 'meta.json')
        booster = load_booster(trained / 'models' / r.model_id / 'model.ubj')
        sets = {'internal_test': d.part(r.split, r.seed, 'test', r.task, r.feature_set),
                'official_test': d.official_test(r.task, r.feature_set),
                'official_unseen': d.official_test(r.task, r.feature_set, unseen_only=True)}
        if r.seed == seed0:
            sets = {'train': d.part(r.split, r.seed, 'train', r.task, r.feature_set), **sets}
        for part, (X, y, names) in sets.items():
            proba = booster_proba(booster, X)
            res, per_class, cm = evaluate(y, proba, names, extended=part in ('internal_test', 'official_test'))
            overall.append({'model_id': r.model_id, 'task': r.task, 'split': r.split, 'seed': r.seed, 'feature_set': r.feature_set,
                            'partition': part, 'rows': res['rows'], **{k: res.get(k) for k in KEYS},
                            'model_bytes': meta['model_bytes'], 'rounds': meta['rounds_kept'], 'leaves': meta.get('leaves')})
            base = f'{r.model_id}/{part}'
            st.save_csv(per_class, f'{base}_per_class.csv')
            st.save_csv(pd.DataFrame(cm, index=names, columns=names), f'{base}_confusion_counts.csv', index=True)
            if part in ('internal_test', 'official_test') and r.seed == seed0:
                st.save_fig(confusion_figure(cm, names, f'{r.task} | {r.split} | {r.feature_set} | {part}'),
                            f'{base}_confusion.png')
                if part == 'official_test':
                    st.save_csv(top_confusions(cm, names), f'{base}_top_confusions.csv')
            if part == 'official_test' and r.seed == seed0:
                predictions[r.model_id] = proba.argmax(1).astype(np.int8)
        print(f'  evaluated {r.model_id}', flush=True)

    np.savez_compressed(st.path('official_test_predictions_first_seed.npz'), **predictions)
    st.files.append('official_test_predictions_first_seed.npz')
    overall = pd.DataFrame(overall)
    st.save_csv(overall, 'overall_metrics.csv')
    show(overall[['model_id', 'partition', 'rows', 'accuracy', 'macro_f1', 'mcc', 'benign_false_alarm_rate', 'rounds']],
         'Overall results', max_rows=300)

    # effect of the split (ratio and method), all features, mean and std over seeds
    allf = overall[(overall.feature_set == 'all') & overall.partition.isin(['internal_test', 'official_test'])]
    split_effect = allf.groupby(['task', 'partition', 'split'])[COMPARE].agg(['mean', 'std'])
    split_effect.columns = [f'{a}_{b}' for a, b in split_effect.columns]
    split_effect = split_effect.reset_index()
    split_effect['seeds'] = allf.seed.nunique()
    st.save_csv(split_effect, 'split_effect.csv')
    show(split_effect, f'Effect of the data split (all features; mean and std over {allf.seed.nunique()} split seeds)', max_rows=100)
    print('Read: if the difference between splits is smaller than the std across seeds, the split choice does not matter.')

    # internal test vs official test: how optimistic is each split's own test?
    gap = allf.pivot_table(index=['task', 'split', 'seed'], columns='partition', values='macro_f1').reset_index()
    gap['internal_minus_official_pp'] = 100 * (gap['internal_test'] - gap['official_test'])
    gap = gap.groupby(['task', 'split'])[['internal_test', 'official_test', 'internal_minus_official_pp']].mean().reset_index()
    st.save_csv(gap, 'internal_vs_official_by_split.csv')
    show(gap, 'Macro-F1: own internal test vs official test, by split (mean over seeds). Random splits inflate the internal test')

    # overfitting: train vs tests (first seed, all features)
    fit = overall[(overall.seed == seed0) & (overall.feature_set == 'all') & (overall.partition != 'official_unseen')]
    fit = fit.pivot_table(index=['task', 'split'], columns='partition', values='macro_f1').reset_index()
    st.save_csv(fit, 'train_vs_test_macro_f1.csv')
    show(fit, 'Macro-F1 on training rows vs test rows (first seed): a large gap means overfitting')

    # feature-set effect on the main split, first seed
    feat = overall[(overall.split == s['main_split']) & (overall.seed == seed0) & overall.partition.isin(['internal_test', 'official_test'])]
    feat = feat.pivot_table(index=['task', 'partition'], columns='feature_set', values=['macro_f1', 'mcc', 'accuracy', 'model_bytes'])
    st.save_csv(feat, 'feature_set_effect.csv', index=True)
    show(feat, f'Effect of the feature set ({s["main_split"]}, first seed)')

    for task in models.task.unique():
        pc = pd.read_csv(st.path(f'{task}__{s["main_split"]}__seed{seed0}__all/official_test_per_class.csv'))
        show(pc[['label', 'support', 'precision', 'recall', 'f1', 'specificity', 'miss_rate', 'roc_auc', 'average_precision']],
             f'{task}: per-class results on the OFFICIAL TEST (main model)')
        tc = st.path(f'{task}__{s["main_split"]}__seed{seed0}__all/official_test_top_confusions.csv')
        if tc.exists() and tc.stat().st_size > 2:
            show(pd.read_csv(tc), f'{task}: most frequent confusions on the official test (main model)')
    st.done({'evaluations': len(overall)})


if __name__ == '__main__':
    main()
