"""STAGE 13 - COLLECT EVERYTHING INTO ONE REPORT (runs/<run>/REPORT.md).

No computation: it only reads the files of stages 1-12 that exist and lays out, for every
professor comment, the table or figure that answers it. Open REPORT.md in VS Code (Ctrl+Shift+V)
or any Markdown viewer; figure links are relative, so keep the run folder together.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from ids.common import Stage, read_json


def md_table(df, digits=4, max_rows=40):
    df = df.head(max_rows).copy()
    for c in df.columns:
        if pd.api.types.is_float_dtype(df[c]):
            df[c] = df[c].map(lambda v: '' if pd.isna(v) else f'{v:.{digits}f}')
    head = '| ' + ' | '.join(map(str, df.columns)) + ' |'
    sep = '|' + '---|' * len(df.columns)
    body = ['| ' + ' | '.join(map(str, r)) + ' |' for r in df.itertuples(index=False)]
    return '\n'.join([head, sep] + body)


def main():
    st = Stage(13, 'report', ['Everything in one place for the meeting'])
    run, s = st.run_dir, st.settings
    seed = s['split_seeds'][0]
    out = [f'# IoMT intrusion detection - results of {run.name}', '',
           f'Dataset: {st.data_cfg["name"]}. Main model: XGBoost. All numbers below are produced by the stage scripts; '
           'file paths are relative to this run folder.', '']

    def section(title, comment):
        out.extend(['', f'## {title}', f'*Professor comment: {comment}*', ''])

    def table(path, **kw):
        p = run / path
        if p.exists():
            out.extend([md_table(pd.read_csv(p), **kw), ''])
        else:
            out.append(f'_(not available: run the stage that writes `{path}`)_\n')

    def figure(path, caption):
        if (run / path).exists():
            out.extend([f'![{caption}]({path.replace(" ", "%20")})', f'*{caption}*', ''])

    section('1. Data and class imbalance', 'what is the data; stratification and balancing depend on it')
    table('01_inspect/rows_per_class.csv')
    figure('01_inspect/class_sizes.png', 'Rows per class in the official train files (log scale)')

    section('2. Duplicates and train/test overlap', 'the result itself is too good to be true')
    table('02_prepare/duplicates_per_class.csv')

    section('3. Data split and stratification', 'data split and its effects; 70/15/15 or 70/20/10; stratification')
    figure('03_split/split_70_15_15.png', '70/15/15 split of the experiment pool')

    section('4. Feature reduction (only strongly correlated features)', 'reduce features only when strongly correlated')
    table('04_features/reduction_decisions.csv')
    figure('04_features/correlation_heatmap.png', 'Feature correlation on training rows')

    section('5. Hyperparameter tuning with cross-validation', 'hyperparameters and tuning; is cross-validation happening; R-squared CV for the binary classifier')
    p = run / '05_tune_cv/best_params.json'
    if p.exists():
        best = read_json(p)
        out.extend([md_table(pd.DataFrame(best).T.reset_index().rename(columns={'index': 'task'})), ''])
    table('05_tune_cv/binary_r2_per_fold.csv')
    figure('05_tune_cv/cv_hyperparameters.png', 'CV macro-F1 for each hyperparameter combination')
    figure('05_tune_cv/binary_r2_per_fold.png', 'Binary R-squared on training and CV folds')

    section('6. Loss function and loss vs boosting rounds', 'loss function; graphs of classification loss vs rounds')
    table('06_train/models.csv')
    for task in [t for t in s['tasks'] if not t.startswith('_')]:
        figure(f'06_train/models/{task}__70_15_15__seed{seed}__all/loss_curve.png', f'{task}: training and validation loss per round')

    section('7. Results, confusion matrices, split and feature effects', 'confusion matrix; change the data split and compare')
    out.append('**Effect of the split (mean and std over the random split seeds):**\n')
    table('07_evaluate/split_effect.csv', max_rows=60)
    out.append('**Effect of validated correlation-based feature reduction:**\n')
    table('07_evaluate/feature_reduction_effect.csv')
    p = run / '07_evaluate/overall_metrics.csv'
    if p.exists():
        ov = pd.read_csv(p)
        ov = ov[ov.seed == seed]
        out.extend(['**All models, first seed:**\n', md_table(ov[['task', 'split', 'feature_set', 'partition', 'accuracy', 'macro_f1',
                                                                  'benign_false_alarm_rate', 'model_bytes']], max_rows=60), ''])
    for task in [t for t in s['tasks'] if not t.startswith('_')]:
        base = f'07_evaluate/{task}__70_15_15__seed{seed}__all'
        figure(f'{base}/official_test_confusion.png', f'{task}: confusion matrix on the official test')
        out.append(f'Per-class table: `{base}/official_test_per_class.csv`\n')

    section('8. Too good to be true? Sanity checks', 'the result itself is too good to be true')
    for f in ['label_shuffle_test.csv', 'leakage_suspect_removal.csv', 'learning_curve.csv', 'internal_vs_official_gap.csv']:
        table(f'08_sanity/{f}')
    figure('08_sanity/sanity_overview.png', 'Learning curve and single-feature screen')

    section('9. Class balancing and per-class metrics', 'effects of balancing on per-class precision, recall, accuracy')
    table('09_balance/overall_by_strategy.csv')
    for task in s['balance']['tasks']:
        figure(f'09_balance/per_class_by_strategy_{task}.png', f'{task}: per-class metrics by training strategy')

    section('10. Lightweight and edge deployment', 'light weight; edge deployable')
    table('10_edge/edge_comparison.csv')
    figure('10_edge/size_vs_accuracy.png', 'Model size vs official-test macro-F1')

    section('11. Reproducing published results', 'regenerate the results of the authors')
    table('11_paper_reproduction/reproduced_results.csv')
    table('11_paper_reproduction/reproduced_vs_reported.csv')

    section('12. Papers on this dataset and exact-class comparison',
            'which papers predict attack types on this dataset; compare only the exact same class; papers that also test other datasets')
    table('12_literature/papers_on_this_dataset.csv')
    table('12_literature/exact_class_comparison.csv', max_rows=120)

    report = run / 'REPORT.md'
    report.write_text('\n'.join(out) + '\n', encoding='utf-8')
    st.files.append(str(report))
    st.done()


if __name__ == '__main__':
    main()
