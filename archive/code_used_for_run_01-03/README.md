# Lightweight IoMT intrusion detection (CICIoMT2024)

A stage-by-stage pipeline that you run yourself, one stage at a time, and inspect between stages.
Every stage prints what it does, which professor comment it answers, its results, and the files it wrote.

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

| # | Stage | What you see | Professor comments |
|---|---|---|---|
| 1 | inspect | files, rows per class (imbalance 2,211 : 1), feature quality | data understanding |
| 2 | prepare | all 8.8 M rows loaded, exact duplicates removed, train/test overlap | too good to be true |
| 3 | split | experiment pool, stratified 70/15/15, 70/20/10, 2-way (85/15) | split, stratification, CV only with 2 splits |
| 4 | features | correlation heatmap; a feature with \|r\| >= 0.95 is removed only if validation macro-F1 does not drop | feature reduction only when strongly correlated; it is complicated |
| 5 | tune_cv | stratified 5-fold CV grid search (class-weighted), mean +- std, model size, binary R-squared (train and CV folds) | hyperparameters & tuning, is CV happening, R-squared CV |
| 6 | train | final class-weighted models for 3 splits x 3 random seeds, loss vs boosting rounds | loss function, loss vs rounds graphs |
| 7 | evaluate | confusion matrices, per-class metrics, split effect (mean +- std over seeds), feature-set effect | confusion matrix, change the split and compare |
| 8 | sanity | label shuffle, single-feature screen, leakage-suspect removal, learning curve | too good to be true |
| 9 | balance | natural / capped / undersampled / oversampled / class-weighted training: per-class changes | effect of balancing on per-class precision, recall, accuracy |
| 10 | edge | size, RAM, 1-thread latency, throughput, light models, edge bundle | lightweight, edge deployable |
| 11 | paper_reproduction | CICIoMT2024 paper protocol (LR, AdaBoost, RF, DNN) and Mezina & Nurmi 2025 protocol (resampling, QuantileTransformer, their tuned RF/DT/MLP/k-NN/LR), next to the published numbers | regenerate the authors' results |
| 12 | literature | papers on CICIoMT2024 and their other datasets; per-class comparison, exact same label only | which papers use this dataset; exact attack classes; papers testing other datasets |
| 13 | report | `runs/<run>/REPORT.md` with all tables and figures | everything for the meeting |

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
* **Two test sets**: the internal TEST part of the split, and the untouched official TEST files.
* **Experiment pool**: at most `max_rows_per_class` rows per class (default 20,000) from the
  de-duplicated official train, to keep runs fast. Set it to `null` to use all rows.
  Stage 9 shows what this capping (and other balancing) does to each class.
* **Model**: XGBoost; loss = log loss / multi-class log loss; rounds chosen by early stopping on
  validation. Hyperparameters are chosen by cross-validation on the 2-way TRAIN part only; among
  near-equal settings the smallest model wins (lightweight goal).
* **Class weighting (equal representation)**: every class gets the same total weight in training
  (`weight = rows / (classes x rows of that class)`), so each class counts equally without discarding
  or copying rows. Set in `settings.json -> class_weighting`. Test data is never balanced.
  Stage 9 shows why: in run_01 it beat natural, capped, and undersampled training on 19 classes.
* **Feature reduction** is proposed only for strongly correlated pairs (training rows) and accepted
  only if validation macro-F1 does not drop. Pearson correlation alone is not enough: in run_01,
  removing IAT (r = 0.998 with Number) cut 19-class official accuracy from 99% to 72%.
* **Split comparison** is repeated with 3 random seeds, so differences can be judged against noise.
* **Edge**: measured on one CPU thread of this PC; copy `runs/<run>/10_edge/edge_bundle` to the
  device and run `edge_predict.py` there for a real device measurement.

## 5. Adding another dataset later

Copy `config/datasets/ciciomt2024.json`, change the path, file patterns, label rule and class
grouping, set `"dataset"` in `settings.json` and a new `run_name`, and run the stages again.
A dataset with different features needs its own training; testing a CICIoMT-trained model on another
dataset is only valid when that dataset has the same 45 features computed the same way.
