"""STAGE 7 - EVALUATE: CONFUSION MATRICES, PER-CLASS METRICS, SPLIT AND FEATURE EFFECTS.

Every model from stage 6 is evaluated (no training happens here) on
  internal_test      - the TEST part of its own split (from the official TRAIN files)
  official_test      - ALL rows of the official TEST files (never used before)
  official_unseen    - official test rows whose exact feature row does not appear in train
Outputs: overall metrics, per-class precision / recall / F1 / accuracy, confusion matrices,
and two comparison tables: effect of the data split, effect of correlation-based reduction.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from ids.common import Stage, read_json, show
from ids.context import Data
from ids.metrics import confusion_figure, evaluate
from ids.models import booster_proba, load_booster

KEYS = ['accuracy', 'balanced_accuracy', 'macro_precision', 'macro_recall', 'macro_f1', 'weighted_f1',
        'logloss', 'benign_false_alarm_rate', 'attack_detection_rate', 'r2_probability', 'r2_hard', 'roc_auc']


def main():
    st = Stage(7, 'evaluate', ['Confusion matrix', 'What is the data split and what are its effects',
                               'Change the data split and compare the result',
                               'Feature reduction only when strongly correlated: does it change the results?',
                               'Per-class precision, recall, accuracy'])
    d = Data(st)
    trained = st.needs(6, 'train')
    models = pd.read_csv(trained / 'models.csv')
    overall = []
    for r in models.itertuples():
        meta = read_json(trained / 'models' / r.model_id / 'meta.json')
        booster = load_booster(trained / 'models' / r.model_id / 'model.ubj')
        sets = {'internal_test': d.part(r.split, r.seed, 'test', r.task, r.feature_set)}
        for unseen in (False, True):
            sets['official_unseen' if unseen else 'official_test'] = d.official_test(r.task, r.feature_set, unseen_only=unseen)
        for part, (X, y, names) in sets.items():
            res, per_class, cm = evaluate(y, booster_proba(booster, X), names)
            overall.append({'model_id': r.model_id, 'task': r.task, 'split': r.split, 'seed': r.seed, 'feature_set': r.feature_set,
                            'partition': part, 'rows': res['rows'], **{k: res.get(k) for k in KEYS},
                            'model_bytes': meta['model_bytes'], 'rounds': meta['rounds_kept']})
            base = f'{r.model_id}/{part}'
            st.save_csv(per_class, f'{base}_per_class.csv')
            st.save_csv(pd.DataFrame(cm, index=names, columns=names), f'{base}_confusion_counts.csv', index=True)
            if part != 'official_unseen' and r.seed == models.seed.iloc[0]:
                st.save_fig(confusion_figure(cm, names, f'{r.task} | {r.split} | {r.feature_set} | {part}'),
                            f'{base}_confusion.png')
        print(f'  evaluated {r.model_id}', flush=True)

    overall = pd.DataFrame(overall)
    st.save_csv(overall, 'overall_metrics.csv')
    show(overall[['model_id', 'partition', 'rows', 'accuracy', 'macro_f1', 'benign_false_alarm_rate', 'rounds']],
         'Overall results', max_rows=200)

    allf = overall[(overall.feature_set == 'all') & (overall.partition != 'official_unseen')]
    split_effect = allf.groupby(['task', 'partition', 'split'])[['macro_f1', 'accuracy', 'benign_false_alarm_rate']].agg(['mean', 'std'])
    split_effect.columns = [f'{a}_{b}' for a, b in split_effect.columns]
    split_effect = split_effect.reset_index()
    split_effect['seeds'] = allf.seed.nunique()
    st.save_csv(split_effect, 'split_effect.csv')
    show(split_effect, f'Effect of the data split (all features; mean and std over {allf.seed.nunique()} random split seeds)')
    print('Read: if the difference between splits is smaller than the std across seeds, the split choice does not matter.')

    first = overall.seed == models.seed.iloc[0]
    feat = overall[(overall.split == '70_15_15') & first].pivot_table(
        index=['task', 'partition'], columns='feature_set', values=['macro_f1', 'accuracy', 'model_bytes'])
    st.save_csv(feat, 'feature_reduction_effect.csv', index=True)
    show(feat, 'Effect of correlation-based feature reduction (70_15_15)')

    seed = models.seed.iloc[0]
    for task in models.task.unique():
        pc = pd.read_csv(st.path(f'{task}__70_15_15__seed{seed}__all/official_test_per_class.csv'))
        show(pc[['label', 'support', 'precision', 'recall', 'f1', 'accuracy_one_vs_rest', 'false_positive_rate']],
             f'{task}: per-class results on the OFFICIAL TEST (main model)')
    st.done({'evaluations': len(overall)})


if __name__ == '__main__':
    main()
