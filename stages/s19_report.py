"""STAGE 19 - COLLECT EVERYTHING INTO ONE REPORT (runs/<run>/REPORT.md).

No computation: it only reads the files of stages 1-18 that exist and lays out, for every
professor comment, the table or figure that answers it. Open REPORT.md in VS Code (Ctrl+Shift+V)
or any Markdown viewer; figure links are relative, so keep the run folder together.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from ids.common import Stage, read_json, task_list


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
    st = Stage(19, 'report', ['Everything in one place for the meeting'])
    run, s = st.run_dir, st.settings
    seed, main_split = s['split_seeds'][0], s['main_split']
    tasks = task_list(s)
    out = [f'# IoMT intrusion detection - XGBoost baseline, results of {run.name}', '',
           f'Dataset: {st.data_cfg["name"]}. Baseline model: XGBoost (class-weighted). Main protocol: `{main_split}` '
           '(whole blocks of consecutive rows, stratified), tuned by block-grouped cross-validation, headline numbers on '
           'the untouched OFFICIAL TEST files. All numbers are produced by the stage scripts; paths are relative to this folder.', '']
    skip = s.get('skip_stages', [])
    pool_cap = s['experiment_pool']['max_rows_per_class']
    out.append(f'**Data used:** {"the ENTIRE de-duplicated official train (every row of every class)" if pool_cap is None else f"at most {pool_cap:,} rows per class"} '
               f'for train / validation / internal test; '
               f'{"a random subset of the official test (debug setting)" if s.get("debug", {}).get("official_test_rows") else "every row of the official test files"}. '
               f'Hyperparameter CV uses up to {s["cv"]["tuning_rows_per_class"]:,} rows per class of the CV TRAIN part.')
    if skip:
        out.append(f'\n**Stages skipped in this run (settings.skip_stages):** {", ".join(map(str, skip))}.')
    out.append('')

    def section(title, comment):
        out.extend(['', f'## {title}', f'*Professor comment / purpose: {comment}*', ''])

    def table(path, cols=None, query=None, **kw):
        p = run / path
        if p.exists():
            df = pd.read_csv(p)
            if query is not None:
                df = df.query(query)
            if cols:
                df = df[[c for c in cols if c in df.columns]]
            out.extend([md_table(df, **kw), ''])
        else:
            out.append(f'_(not available: run the stage that writes `{path}`)_\n')

    def figure(path, caption):
        if (run / path).exists():
            out.extend([f'![{caption}]({path.replace(" ", "%20")})', f'*{caption}*', ''])

    with_tree = s.get('final_model', {}).get('decision_tree_check', True)
    section('0. Final baseline model' + (' and the check of the baseline choice' if with_tree else '') + ' (stage 14)',
            'one baseline model, tuned; the final model is refit on train + validation after tuning')
    out.append(('XGBoost and a decision tree tuned by the same block-grouped CV, each' if with_tree else 'XGBoost')
               + ' trained on TRAIN only and on TRAIN + VALIDATION, for every split seed. Official test, mean and std over seeds:\n')
    table('14_final_model/comparison_summary.csv',
          ['task', 'model', 'macro_f1_mean', 'macro_f1_std', 'macro_f1_seed_ci95_low', 'macro_f1_seed_ci95_high', 'mcc_mean',
           'benign_false_alarm_rate_mean', 'attack_detection_rate_mean', 'internal_test_macro_f1_mean', 'model_KB_mean'])
    out.append(f'**Bootstrap 95% intervals, seed {seed}:**\n')
    table('14_final_model/bootstrap_ci_first_seed.csv', query="metric in ['macro_f1', 'mcc', 'benign_false_alarm_rate']", max_rows=40)
    out.append(f'**McNemar tests, seed {seed} (A vs B on the same official-test rows):**\n')
    table('14_final_model/mcnemar_first_seed.csv', ['task', 'model_A', 'model_B', 'only_A_correct', 'only_B_correct',
                                                    'accuracy_A_minus_B_pp', 'p_value'])
    p = run / '14_final_model/decision_tree_best_params.json'
    if p.exists():
        out.extend(['**Decision-tree settings chosen by CV:**\n',
                    md_table(pd.DataFrame(read_json(p)).T.reset_index().rename(columns={'index': 'task'})), ''])
    out.append(f'**Per-class F1 on the official test, seed {seed}:**\n')
    table('14_final_model/per_class_f1_first_seed_wide.csv', max_rows=40)
    figure('14_final_model/final_model_comparison.png', 'Official-test macro-F1 per seed, train only vs train + validation'
           + (', XGBoost vs decision tree' if with_tree else ''))

    proposed_model_section(out, section, table, figure, seed, skip)
    baseline_sections(out, section, table, figure, run, s, seed, main_split, tasks, skip)

    report = run / 'REPORT.md'
    report.write_text('\n'.join(out) + '\n', encoding='utf-8')
    st.files.append(str(report))
    st.done()


def proposed_model_section(out, section, table, figure, seed, skip):
    if set(range(15, 19)) <= set(skip):
        return
    section('P. Proposed model: CNN-GRU over consecutive flows (stages 15-18)',
            'proposed hybrid model vs the baseline and the reproduced reference model (research-plan task 3)')
    out.append('The proposed model classifies each flow from itself and the flows recorded just before it in the same '
               'capture file (a causal window). It is compared with the final XGBoost baseline on one flow, with the '
               'SAME baseline averaged over the same window (so a gain is not only from seeing several flows), and with '
               'the Mezina & Nurmi 2025 UNet++-LSTM rebuilt from their paper (one flow). Same blocks, seeds and official '
               'test as the baseline. Limitation: every CICIoMT2024 file holds one class, so every window holds one class.\n')
    table('18_dl_evaluate/comparison_summary.csv',
          ['task', 'model', 'macro_f1_mean', 'macro_f1_std', 'macro_f1_seed_ci95_low', 'macro_f1_seed_ci95_high', 'mcc_mean',
           'benign_false_alarm_rate_mean', 'attack_detection_rate_mean', 'internal_test_macro_f1_mean'], max_rows=60)
    figure('18_dl_evaluate/comparison.png', 'Official-test macro-F1 per seed')
    out.append(f'**McNemar tests, seed {seed} (proposed final model A vs B):**\n')
    table('18_dl_evaluate/mcnemar_first_seed.csv', ['task', 'model_B', 'only_A_correct', 'only_B_correct',
                                                    'accuracy_A_minus_B_pp', 'p_value'])
    out.append(f'**Bootstrap 95% intervals, seed {seed}:**\n')
    table('18_dl_evaluate/bootstrap_ci_first_seed.csv', query="metric in ['macro_f1', 'benign_false_alarm_rate']", max_rows=60)
    out.append('**Tuning (validation blocks): window length and width:**\n')
    table('16_dl_tune/tuning_results.csv', ['window', 'width', 'parameters', 'validation_macro_f1', 'best_epoch', 'seconds'])
    figure('16_dl_tune/tuning.png', 'Validation macro-F1 by window length, and per epoch')
    out.append('**Training (loss vs epochs, early stopping, refit on train + validation):**\n')
    table('17_dl_train/models.csv', ['model_id', 'parameters', 'loss_function', 'best_epoch', 'best_validation_macro_f1',
                                     'seconds_per_epoch'], query=f'seed == {seed}')
    figure('17_dl_train/loss_curves_first_seed.png', 'Loss and validation macro-F1 per epoch (first seed)')
    out.append(f'**Per-class F1 on the official test, seed {seed}:**\n')
    table('18_dl_evaluate/per_class_f1_first_seed_wide.csv', max_rows=40)
    out.append('**Edge: size and one-thread CPU latency per window:**\n')
    table('18_dl_evaluate/edge_comparison.csv')
    out.append('**Windows: raw rows of the pool per class:**\n')
    table('15_windows/windows_per_class.csv')


def baseline_sections(out, section, table, figure, run, s, seed, main_split, tasks, skip):
    section('0b. Statistics of the stage-6 models trained on TRAIN only (official test, 95% confidence intervals)',
            'confidence intervals and spread over split seeds')
    table('08_statistics/headline_results_with_ci.csv',
          ['task', 'metric', 'value', 'ci95_low', 'ci95_high', 'seed_mean', 'seed_std', 'seed_ci95_low', 'seed_ci95_high'], max_rows=30)

    section('1. Data and class imbalance', 'what is the data; stratification and balancing depend on it')
    table('01_inspect/rows_per_class.csv')
    figure('01_inspect/class_sizes.png', 'Rows per class in the official train files (log scale)')

    section('2. Duplicates and train/test overlap', 'the result itself is too good to be true')
    table('02_prepare/duplicates_per_class.csv')

    section('3. Data split, blocks and stratification',
            'data split and its effects; 70/15/15 or 70/20/10; stratification; neighbouring rows')
    out.append('Rows inside every CSV are in capture order and neighbouring rows are near-copies, so the pool is cut into '
               'blocks of consecutive rows and whole blocks are assigned to train / validation / test.\n')
    table('03_split/blocks_per_class.csv')
    table('03_split/stratification_check.csv')
    table('03_split/neighbour_leakage.csv', query=f'seed == {seed}')
    figure(f'03_split/split_{main_split}.png', f'{main_split} split of the experiment pool')
    figure('03_split/block_vs_random_example.png', 'Block split vs random split for one class, rows in capture order')

    section('4. Feature reduction (only strongly correlated features)', 'reduce features only when strongly correlated')
    table('04_features/reduction_decisions.csv')
    figure('04_features/correlation_heatmap.png', 'Feature correlation on training rows')

    section('5. Hyperparameter tuning with cross-validation',
            'hyperparameters and tuning; is cross-validation happening; R-squared CV for the binary classifier')
    p = run / '05_tune_cv/best_params.json'
    if p.exists():
        out.extend([md_table(pd.DataFrame(read_json(p)).T.reset_index().rename(columns={'index': 'task'})), ''])
    table('05_tune_cv/cv_summary.csv', ['task', 'config', 'max_depth', 'learning_rate', 'min_child_weight', 'cv_macro_f1_mean',
                                        'cv_macro_f1_std', 'cv_mcc_mean', 'train_macro_f1_mean', 'rounds_mean', 'model_KB_mean'], max_rows=40)
    table('05_tune_cv/binary_r2_per_fold.csv')
    figure('05_tune_cv/cv_hyperparameters.png', 'CV macro-F1 for each hyperparameter combination')
    figure('05_tune_cv/binary_r2_per_fold.png', 'Binary R-squared on training and CV folds')

    section('6. Loss function, loss vs boosting rounds, model complexity', 'loss function; graphs of classification loss vs rounds')
    table('06_train/models.csv', ['model_id', 'loss_function', 'rounds_kept', 'trees', 'leaves', 'max_tree_depth', 'model_bytes',
                                  'fit_seconds', 'train_rows', 'validation_rows', 'final_train_loss', 'final_validation_loss'],
          query=f'seed == {seed}', max_rows=60)
    for task in tasks:
        figure(f'06_train/models/{task}__{main_split}__seed{seed}__all/loss_curve.png', f'{task}: training and validation loss per round')

    section('7. Results, confusion matrices, split and feature effects', 'confusion matrix; change the data split and compare')
    out.append('**Effect of the split (mean and std over the split seeds):**\n')
    table('07_evaluate/split_effect.csv', max_rows=60)
    out.append('**Internal test vs official test by split (random splits overstate the internal score):**\n')
    table('07_evaluate/internal_vs_official_by_split.csv')
    out.append('**Overfitting check, macro-F1 on training rows vs test rows (first seed):**\n')
    table('07_evaluate/train_vs_test_macro_f1.csv')
    p = run / '07_evaluate/overall_metrics.csv'
    if p.exists():
        ov = pd.read_csv(p)
        ov = ov[(ov.seed == seed) & ov.partition.isin(['internal_test', 'official_test'])]
        out.extend(['**All models, first seed:**\n', md_table(ov[['task', 'split', 'feature_set', 'partition', 'accuracy', 'macro_f1', 'mcc',
                                                                  'cohen_kappa', 'benign_false_alarm_rate', 'macro_roc_auc', 'model_bytes']],
                                                              max_rows=80), ''])
    for task in tasks:
        base = f'07_evaluate/{task}__{main_split}__seed{seed}__all'
        figure(f'{base}/official_test_confusion.png', f'{task}: confusion matrix on the official test')
        out.append(f'**{task}: per-class results on the official test**\n')
        table(f'{base}/official_test_per_class.csv', ['label', 'support', 'precision', 'recall', 'f1', 'specificity',
                                                      'miss_rate', 'roc_auc', 'average_precision'])
        table(f'{base}/official_test_top_confusions.csv')

    section('8. Statistics: significance, curves, calibration, threshold, feature importance',
            'is a difference between splits / feature sets real; how confident are the numbers')
    table('08_statistics/mcnemar_tests.csv', ['task', 'model_B', 'only_A_correct', 'only_B_correct', 'accuracy_A_minus_B_pp',
                                              'p_value', 'test'], max_rows=40)
    figure('08_statistics/roc_pr_curves.png', 'ROC and precision-recall curves, one class vs rest (official test)')
    figure('08_statistics/binary_reliability.png', 'Calibration of P(Attack), binary model')
    table('08_statistics/binary_threshold_choices.csv', ['rule', 'threshold', 'validation_benign_false_alarm_rate',
                                                         'benign_false_alarm_rate', 'attack_detection_rate', 'attack_precision', 'macro_f1'])
    figure('08_statistics/binary_threshold_sweep.png', 'Binary model: false alarms and misses vs decision threshold')
    figure('08_statistics/shap_importance.png', 'Mean |SHAP| feature importance')
    table('08_statistics/top_features_per_class.csv', max_rows=30)
    table('08_statistics/bootstrap_ci_per_class_f1.csv', max_rows=40)

    section('9. Too good to be true? Sanity checks', 'the result itself is too good to be true')
    for f in ['neighbour_effect.csv', 'label_shuffle_test.csv', 'leakage_suspect_removal.csv', 'learning_curve.csv']:
        table(f'09_sanity/{f}')
    figure('09_sanity/sanity_overview.png', 'Learning curve and single-feature screen')

    section('10. Class balancing and per-class metrics', 'effects of balancing on per-class precision, recall, accuracy')
    table('10_balance/overall_by_strategy.csv')
    for task in s['balance']['tasks']:
        figure(f'10_balance/per_class_by_strategy_{task}.png', f'{task}: per-class metrics by training strategy')

    section('11. Lightweight and edge deployment', 'light weight; edge deployable (measured on this PC; real device in task 4)')
    table('11_edge/edge_comparison.csv')
    table('11_edge/xgboost_latency_by_batch_and_threads.csv', max_rows=40)
    figure('11_edge/size_vs_accuracy.png', 'Model size vs official-test macro-F1')

    if 12 not in skip:
        section('12. Reproducing published results', 'regenerate the results of the authors')
        table('12_paper_reproduction/reproduced_results.csv')
        table('12_paper_reproduction/reproduced_vs_reported.csv')

    section('13. Papers on this dataset and exact-class comparison',
            'which papers predict attack types on this dataset; compare only the exact same class')
    table('13_literature/papers_on_this_dataset.csv')
    table('13_literature/exact_class_comparison.csv', max_rows=120)


if __name__ == '__main__':
    main()
