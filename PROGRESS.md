# Thesis progress

*Enabling IoMT Security on Edge Nodes via Intelligent Traffic Classification* (MSc thesis).
Dataset: CICIoMT2024, WiFi + MQTT traffic, 19 labels (benign + 18 attacks), 45 flow features.
This page is updated at the end of every working session. Newest entries come first.

**Current goal:** research-plan tasks 1 to 3 finished by **2026-12-29**.

## Research plan status

| # | Task (from the proposal) | Status | Where |
|---|---|---|---|
| 1 | Literature review and dataset study | In progress | [literature/](literature/), dataset study in stages 1 to 3 |
| 2 | Pre-processing and baseline model, tuned | In progress: run_04 running | [README](README.md), [run_04 report](runs/run_04/REPORT.md) |
| 3 | Proposed hybrid deep-learning model: design, training, first evaluation | Not started | |
| 4 | Edge deployment on a real device | Not started (latency on a PC is measured in stage 11) | `edge/` |
| 5 | Analysis and comparison | Not started | |
| 6 | Thesis writing | Not started | |

## Updates

### 2026-12-15
- **One baseline: XGBoost with class weighting.** It was the strongest classical model on the official
  19-class test in run_03 (macro-F1 0.914 to 0.917, against decision tree 0.865, random forest 0.82 to
  0.85, k-NN about 0.80). The other classical models remain only as the evidence for this choice.
- **Rows are in time order.** Inside every CSV, neighbouring rows are near-copies (lag-1
  autocorrelation up to 0.98). A random row split puts a training neighbour directly next to about 91%
  of the internal test rows, which inflates the internal score. The new main protocol splits whole
  blocks of consecutive rows (block 70/15/15); a training neighbour then sits next to 0.03% of test rows.
  Cross-validation folds are grouped by block too. The official test files stay the headline result.
- **Pipeline rebuilt to 14 stages** (code used for run_01 to run_03 is kept in
  [archive/](archive/code_used_for_run_01-03)). New: a statistics stage (bootstrap 95% confidence
  intervals, seed spread, McNemar tests, ROC and precision-recall curves, calibration, a binary
  threshold chosen for a target false-alarm rate, SHAP), more metrics (MCC, Cohen's kappa, per-class
  specificity and miss rate, ROC-AUC, Brier score), model complexity, latency by batch size and threads,
  and a model trained without IAT, Number and Weight as a leakage check.
- **Tuning (block-grouped 5-fold CV):** depth 6 and learning rate 0.3 for all three tasks; settings
  within 0.2 points of the best CV macro-F1 count as a tie and the smallest model wins. The 19-class
  model is about 1.9 MB, against 12.5 MB in run_03.
- run_04 launched; results will be added here when it finishes.
- This repository created.

### 2026-11-10 to 2026-11-11: run_02 and run_03
- 3 split seeds per protocol (30 models), random stratified 70/15/15, 70/20/10 and 2-way splits,
  pool of 310,848 rows, class-weighted XGBoost, plus balancing, edge and paper-reproduction stages.
- Official test, 19 classes, 70/15/15: macro-F1 0.899 (run_02) and 0.914 (run_03), averaged over seeds.
- Removing IAT drops the 19-class macro-F1 from 0.918 to 0.678: it carries the DoS vs DDoS information.
- run_03 stopped during the paper-reproduction stage, so it has no REPORT.md.

### 2026-11-07: pipeline built, run_01
- Stage-by-stage pipeline written; 37% of the official training rows turned out to be exact duplicates.
- Official test, 19 classes, 70/15/15: macro-F1 0.881; binary macro-F1 0.971.

### Before this repository (October to early November 2026)
- 2026-10-22 meeting: first XGBoost baseline, official test accuracy 99.45%, macro-F1 0.907, benign
  false-alarm rate 10.5%, model about 2.2 MB.
- 2026-11-06 revision: binary model, R-squared cross-validation, three sampling strategies, exact-label
  comparison with a published paper.

## Runs

| Run | Date | Split protocol | Official test macro-F1, 19 classes | Official test macro-F1, binary | Report |
|---|---|---|---|---|---|
| run_04 | 2026-12-15 | **block** 70/15/15 (main), block 70/20/10, block 2-way, random 70/15/15; 3 seeds | running | running | [REPORT](runs/run_04/REPORT.md) |
| run_03 | 2026-11-11 | random 70/15/15, 70/20/10, 2-way; 3 seeds | 0.914 | 0.981 | [results](runs/run_03/07_evaluate/) |
| run_02 | 2026-11-10 | random 70/15/15, 70/20/10, 2-way; 3 seeds | 0.899 | 0.985 | [REPORT](runs/run_02/REPORT.md) |
| run_01 | 2026-11-07 | random 70/15/15, 70/20/10, 2-way; 1 seed | 0.881 | 0.971 | [REPORT](runs/run_01/REPORT.md) |

Values are for the 70/15/15 split, averaged over seeds. Runs 1 to 3 used the archived code.

## Supervisor's comments and where they are answered

| Comment | Where (stage, run_04 report section) | Status |
|---|---|---|
| Works on multiple datasets; general purpose | `config/datasets/`; planned after CICIoMT2024 is finished | Planned |
| Lightweight | 5 (smallest model among ties), 11 | Done |
| Edge deployable (main goal) | 11 (PC); real device in task 4 | Partly |
| Reduce features only when strongly correlated | 4 | Done |
| Confusion matrix | 7 | Done |
| Hyperparameters and tuning | 5 | Done |
| Data split and its effects; 70/15/15 vs 70/20/10 | 3, 7 | Done |
| Stratification | 3 | Done |
| Loss function; loss vs rounds | 6 | Done |
| Regenerate a paper's results | 12 | Done |
| Test on an external dataset | after CICIoMT2024 | Planned |
| Cross-validation only with a 2-way split; is CV happening | 5 | Done |
| Results too good to be true | 2, 3, 9 | Done |
| R-squared CV for the binary classifier | 5 | Done |
| Effect of class balancing on per-class precision, recall, accuracy | 10 | Done |
| Papers on this dataset predicting attack types; papers also testing other datasets | 13 | In progress |
| Per-class comparison only on the exact same class | 13 | In progress |

## Next steps
- Review the run_04 results and add the headline numbers above.
- Fill the per-class results of the remaining papers in `literature/` (task 1).
- Select, build and train the proposed hybrid model (task 3).
- External datasets once CICIoMT2024 is complete.
