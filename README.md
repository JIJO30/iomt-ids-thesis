# Lightweight IoMT intrusion detection (CICIoMT2024)

Code and results of an MSc thesis, *Enabling IoMT Security on Edge Nodes via Intelligent Traffic
Classification*. **Progress, dated updates and an index of all runs: [PROGRESS.md](PROGRESS.md).**
Latest full report: [runs/run_05/REPORT.md](runs/run_05/REPORT.md) (XGBoost baseline on the entire dataset).
The previous run with the deep-learning stages: [runs/run_04/REPORT.md](runs/run_04/REPORT.md).

A stage-by-stage pipeline that you run yourself, one stage at a time, and inspect between stages.
Every stage prints what it does, which professor comment it answers, its results, and the files it wrote.

**Data.** The CICIoMT2024 dataset is not included. Download it from the Canadian Institute for
Cybersecurity ([CICIoMT2024 page](https://www.unb.ca/cic/datasets/iomt-dataset-2024.html)) and put the
`WiFI_and_MQTT/attacks/CSV/train` and `.../test` folders under `../Dataset/` next to this folder, or
change `path` in `config/datasets/ciciomt2024.json`. Dataset paper: Dadkhah et al., *CICIoMT2024: A
benchmark dataset for multi-protocol security assessment in IoMT*, Internet of Things, 2024.
Large intermediate arrays and trained models are not in the repository either; `run.py` rebuilds them.

## 1. Set up once

You need Python 3.10+ with the packages in `requirements.txt`.
The existing environment `E:\Thesis Work\XGBoost_Baseline\.venv` already has all of them, so the
quickest way is to use that Python:

```powershell
cd E:\Thesis-Work-and-Thesis-GPT-Knowledge-Base\iomt_ids
& 'E:\Thesis Work\XGBoost_Baseline\.venv\Scripts\python.exe' run.py
```

Or make a fresh environment inside this folder:

```powershell
cd E:\Thesis-Work-and-Thesis-GPT-Knowledge-Base\iomt_ids
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

The deep-learning part (proposed model) also needs PyTorch; see `requirements-dl.txt` for the
command (CUDA 12.6 build, or the CPU build without an NVIDIA GPU).

`START_MENU.cmd` opens the menu by double-click (it uses `.venv` here if present, otherwise the existing one).

## 2. Run the stages

```text
python run.py            menu: type a stage number, look at the output, press Enter, next stage
python run.py 5          only stage 5
python run.py 6-9        stages 6 to 9
python run.py status     which stages are done
python stages/s07_evaluate.py   any stage directly
```

A stage refuses to start if a stage it depends on has not finished. Results go to
`runs/<run_name>/<NN_stage>/`. To keep old results, change `run_name` in `config/settings.json`
before running again.

Since run_04 (Dec 2026) the pipeline is the **XGBoost baseline** of the thesis, with a time-order-safe
(block) protocol and the full set of statistics. Code used for run_01 to run_03 is kept in
`archive/code_used_for_run_01-03` (old numbering: sanity was stage 8 ... report stage 13).

**Current scope (run_05, from 16 Dec 2026): the XGBoost baseline only, on the entire dataset.** Every
de-duplicated official-train row is used for train / validation / internal test (`experiment_pool.max_rows_per_class: null`),
and every official-test row for the headline numbers. Stages listed in `settings.json -> skip_stages`
(12 paper reproduction with other models, 15-18 deep learning) are paused: `run.py` skips them, and
their code stays in the repository. The comparison models of stages 11 and 14 are switched off in
`edge.light_models` and `final_model.decision_tree_check`. Stage 6 resumes after an interruption:
models already saved with the same tuned settings are reused.

| # | Stage | What you see | Professor comments |
|---|---|---|---|
| 1 | inspect | files, rows per class (imbalance 2,211 : 1), feature quality | data understanding |
| 2 | prepare | all 8.8 M rows loaded, exact duplicates removed, train/test overlap, row position in file | too good to be true |
| 3 | split | blocks of consecutive rows; pool of whole blocks; block 70/15/15 (main), block 70/20/10, block 2-way (85/15), random 70/15/15; neighbour-leakage measurement | split, stratification, CV only with 2 splits, too good to be true |
| 4 | features | correlation heatmap; a feature with \|r\| >= 0.95 is removed only if validation macro-F1 does not drop; leakage-check set without IAT | feature reduction only when strongly correlated; it is complicated |
| 5 | tune_cv | block-grouped stratified 5-fold CV grid search (class-weighted), mean +- std, ties within 0.2 pp go to the smallest model, binary R-squared (train and CV folds) | hyperparameters & tuning, is CV happening, R-squared CV |
| 6 | train | final class-weighted models for 4 splits x 3 seeds + 2 extra feature sets, loss vs boosting rounds, complexity (trees, leaves, depth) | loss function, loss vs rounds graphs |
| 7 | evaluate | confusion matrices, per-class precision / recall / F1 / specificity / miss rate / ROC-AUC / AP, MCC, kappa, Brier, calibration error, split effect (mean +- std), block vs random, train vs test, feature-set effect, top confusions | confusion matrix, change the split and compare |
| 8 | statistics | bootstrap 95% CIs + seed spread, McNemar tests vs every alternative, ROC / PR curves, calibration, binary threshold for target false-alarm rates, SHAP and gain importance | standard results-chapter statistics |
| 9 | sanity | neighbouring rows (block vs random), label shuffle, single-feature screen, without-IAT models, learning curve | too good to be true |
| 10 | balance | natural / capped / undersampled / oversampled / class-weighted training: per-class changes | effect of balancing on per-class precision, recall, accuracy |
| 11 | edge | size, RAM, 1-thread latency, latency by batch size and threads, throughput, complexity, light models (selection evidence only), edge bundle | lightweight, edge deployable |
| 12 | paper_reproduction | CICIoMT2024 paper protocol (LR, AdaBoost, RF, DNN) and Mezina & Nurmi 2025 protocol (resampling, QuantileTransformer, their tuned RF/DT/MLP/k-NN/LR), next to the published numbers | regenerate the authors' results |
| 13 | literature | papers on CICIoMT2024 and their other datasets; per-class comparison, exact same label only | which papers use this dataset; exact attack classes; papers testing other datasets |
| 14 | final_model | XGBoost refit on train + validation after tuning (the final baseline model); a decision tree tuned by the same block-grouped CV, both over 3 seeds, with McNemar tests and per-class F1 | one baseline, tuned; is XGBoost the right choice |
| 15 | windows | raw flows of the pool blocks placed in their blocks; causal windows of consecutive flows (same file, same block) | proposed model: time order inside each capture |
| 16 | dl_tune | proposed CNN-GRU: window length (1 to 16 flows) x width, on the validation blocks; ties go to the smallest model | hyperparameters & tuning of the proposed model; does time context help |
| 17 | dl_train | proposed model (all tasks) and the Mezina & Nurmi 2025 UNet++-LSTM rebuilt from the paper, 3 seeds, early stopping then refit on train + validation, loss vs epochs | loss function, loss curves |
| 18 | dl_evaluate | official test: proposed vs XGBoost (one flow, and averaged over the same window) vs Mezina; CIs, McNemar, per-class F1, size and CPU latency | proposed model vs baseline; lightweight, edge deployable |
| 19 | report | `runs/<run>/REPORT.md` with all tables and figures | everything for the meeting |

A quick test of all stages on a small pool: point the environment variable `IOMT_SETTINGS` to a copy of
`settings.json` with smaller numbers (and a `run_name` of its own), then `python run.py 3-19`. Stages 15-18 need PyTorch (`requirements-dl.txt`).

## 3. Where the code is

```text
config/settings.json        every choice (splits, CV folds, grid, caps, thresholds) - edit here
config/datasets/*.json      dataset description (path, label rule, 6-class grouping)
ids/                        shared library
  data.py      reading CSVs, labels for each task, duplicate fingerprints
  splits.py    experiment pool, stratified splits, undersampling
  features.py  correlation-only feature reduction
  models.py    XGBoost settings, light models, class weights
  metrics.py   all metrics (definitions at the top), confusion matrix and loss plots
  context.py   gives later stages the prepared data
stages/s01 ... s13           one file per stage; read the docstring at the top first
edge/edge_predict.py        predictor for an edge device (numpy + xgboost only)
literature/                 papers.csv (papers on this dataset), paper_reported_results.csv and
                            paper_per_class_results.csv (numbers copied from paper tables, with source);
                            add more rows by hand following HOW_TO_FILL.txt
```

## 4. Important design decisions (say these in the thesis)

* **Tasks**: binary (Benign/Attack), 6 families (Benign, Spoofing, Recon, MQTT, DoS, DDoS), 19 exact labels.
  The label is read from the file name (`TCP_IP-DDoS-ICMP3_train.pcap.csv` -> `TCP_IP-DDoS-ICMP`).
* **Duplicates**: identical feature rows are kept once in training; otherwise a random split puts
  copies in both train and test. Rows with identical features but different labels would be removed.
* **Time order and blocks**: rows inside every CSV are in capture order and neighbouring rows are near-copies
  (lag-1 autocorrelation up to 0.98). A random row split puts a training neighbour next to about 91% of test
  rows. The main protocol therefore assigns whole blocks of consecutive rows (with a small gap at each end)
  to train / validation / test, and cross-validation folds are grouped by block. The random split is kept only
  to show how much it inflates the internal test. The official test files remain the headline result.
* **Two test sets**: the internal TEST part of the split, and the untouched official TEST files.
* **Experiment pool**: whole blocks, at most about `max_rows_per_class` rows per class (default 20,000)
  from the de-duplicated official train, to keep runs fast. Set it to `null` to use all rows.
  Stage 10 shows what this capping (and other balancing) does to each class.
* **Model**: XGBoost (the single baseline of the thesis; decision tree, random forest, logistic regression
  and MLP appear only in the edge stage as the evidence for that choice); loss = log loss / multi-class log
  loss; rounds chosen by early stopping on validation. Hyperparameters are chosen by cross-validation on the
  2-way TRAIN part only; settings within 0.2 percentage points of the best CV macro-F1 count as a tie and
  the smallest model wins (lightweight goal).
* **Class weighting (equal representation)**: every class gets the same total weight in training
  (`weight = rows / (classes x rows of that class)`), so each class counts equally without discarding
  or copying rows. Set in `settings.json -> class_weighting`. Test data is never balanced.
  Stage 10 shows why: in run_01 it beat natural, capped, and undersampled training on 19 classes.
* **Feature reduction** is proposed only for strongly correlated pairs (training rows) and accepted
  only if validation macro-F1 does not drop. Pearson correlation alone is not enough: in run_01,
  removing IAT (r = 0.998 with Number) cut 19-class official accuracy from 99% to 72%.
* **Split comparison** is repeated with 3 random seeds, so differences can be judged against noise;
  McNemar tests (stage 8) check whether two models on the same test rows really differ.
* **Statistics** (stage 8): bootstrap 95% confidence intervals on the official test plus the spread over
  seeds, ROC / PR curves, calibration, a binary decision threshold chosen on validation for a target
  false-alarm rate, and SHAP feature attributions.
* **Edge**: measured on one CPU thread of this PC; copy `runs/<run>/11_edge/edge_bundle` to the
  device and run `edge_predict.py` there for a real device measurement.

## 5. Adding another dataset later

Copy `config/datasets/ciciomt2024.json`, change the path, file patterns, label rule and class
grouping, set `"dataset"` in `settings.json` and a new `run_name`, and run the stages again.
A dataset with different features needs its own training; testing a CICIoMT-trained model on another
dataset is only valid when that dataset has the same 45 features computed the same way.
