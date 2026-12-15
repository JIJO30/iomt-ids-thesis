# Thesis progress

*Enabling IoMT Security on Edge Nodes via Intelligent Traffic Classification* (MSc thesis).
Dataset: CICIoMT2024, WiFi + MQTT traffic, 19 labels (benign + 18 attacks), 45 flow features.
This page is updated at the end of every working session. Newest entries come first.

**Current goal:** research-plan tasks 1 to 3 finished by **2026-12-29**.

## Research plan status

| # | Task (from the proposal) | Status | Where |
|---|---|---|---|
| 1 | Literature review and dataset study | In progress | [literature/](literature/), dataset study in stages 1 to 3 |
| 2 | Pre-processing and baseline model, tuned | Done: XGBoost confirmed, final model refit on train + validation (run_04) | [README](README.md), [run_04 report](runs/run_04/REPORT.md) |
| 3 | Proposed hybrid deep-learning model: design, training, first evaluation | First evaluation done: below the baseline; IAT leakage found; protocol decision open | stages 15 to 18, [run_04 report](runs/run_04/REPORT.md) |
| 4 | Edge deployment on a real device | Not started (latency on a PC is measured in stage 11) | `edge/` |
| 5 | Analysis and comparison | Not started | |
| 6 | Thesis writing | Not started | |

## Updates

### 2026-12-15 (night): first results of the proposed model, and a leakage finding
- **Built stages 15 to 18:**
  - causal windows of consecutive flows inside the same blocks as XGBoost
  - the proposed CNN-GRU (13,619 parameters, 56 KB)
  - the Mezina & Nurmi 2025 UNet++-LSTM rebuilt from their paper as the reference (1.98 M parameters, 7.8 MB; it reads one flow at a time)

  Tuning on validation chose a window of 16 flows and width 32. On 19 classes, validation macro-F1 rose
  from 0.67 with one flow to 0.82 with 16.
- **Official test, mean ± std over 3 seeds (macro-F1):**

  | Task | XGBoost final, one flow | XGBoost final, mean of 16 flows | Proposed CNN-GRU (final) | Mezina UNet++-LSTM (final) |
  |---|---|---|---|---|
  | Binary | 0.977 ± 0.002 | 0.9997 ± 0.0003 | 0.955 ± 0.010 | 0.962 ± 0.006 |
  | 6 categories | 0.885 ± 0.005 | 0.998 ± 0.002 | 0.706 ± 0.006 | not trained |
  | 19 classes | 0.857 ± 0.026 | 0.948 ± 0.021 | 0.661 ± 0.043 | 0.564 ± 0.057 |

- **The proposed model does not beat the baseline.** It is 20 points below XGBoost on 19 classes. It does beat
  the Mezina reference by 10 points with 145 times fewer parameters and 8 times less CPU time per window
  (0.55 ms against 4.6 ms on one thread).
- **Why XGBoost wins: IAT is a capture timestamp.** IAT values are around 84.7 million and every attack sits
  in its own narrow band (DoS-UDP 84,675,200 to 84,679,184; DDoS-UDP 84,696,584 to 84,696,920); the
  official test continues the same timeline. XGBoost separates DoS from DDoS by these time bands. After
  the network's log scaling the bands are indistinguishable, and the network fails exactly there:
  96% of TCP_IP-DDoS-UDP rows are predicted as DoS-UDP, 90% of MQTT DDoS publish rows as DoS. Without
  IAT, Number and Weight, XGBoost itself falls to 0.651 on 19 classes (stage 7), about the network's level.
- **Windows inside single-class files are too easy.** XGBoost averaged over the same 16 flows reaches 0.998
  (6 categories) and 0.9997 (binary) with 0.1% false alarms. Every CICIoMT2024 file holds one attack, so a
  window never mixes traffic; a real benefit of time context can only be measured on mixed traffic streams.

### 2026-12-15 (evening): start of task 3, deep-learning setup
- PyTorch 2.14.1 (CUDA 12.6 build) installed; trains on the laptop GPU (RTX 3050, 4 GB). A test
  CNN-GRU network with 11,315 parameters over windows of 16 flows takes 3.3 ms per training step
  (batch 1,024) on the GPU and 0.43 ms per window on one CPU thread. Install command in `requirements-dl.txt`.

### 2026-12-15 (later): final model, and a check of the baseline choice
- **New stage 14 (final model).** XGBoost is refit on the training + validation blocks with the number
  of rounds early stopping chose. A decision tree is tuned with the same block-grouped CV (same rows,
  folds, class weighting and tie rule) and both are trained for 3 seeds. The report is now stage 15.
- **Official test, mean ± std over 3 seeds (macro-F1):**

  | Task | XGBoost, train only | XGBoost, train + validation (final) | Decision tree, train + validation |
  |---|---|---|---|
  | Binary | 0.976 ± 0.001 | **0.977 ± 0.002** | 0.956 ± 0.011 |
  | 6 categories | 0.880 ± 0.007 | **0.885 ± 0.005** | 0.892 ± 0.001 |
  | 19 classes | 0.844 ± 0.022 | **0.857 ± 0.026** | 0.825 ± 0.033 |

  Final model, seed 42, with bootstrap 95% intervals: 19 classes 0.880 [0.877, 0.883]; binary 0.979
  [0.978, 0.979] with 6.8% benign false alarms.
- **The final model is refit on train + validation.** On average it gains 0.05 points (binary),
  0.5 (6 categories) and 1.3 (19 classes), never loses more than 0.2 points on any seed, and keeps about
  the same size and speed (same number of rounds).
- **XGBoost stays the baseline.** Tuned and over 3 seeds, the decision tree is worse on binary (15%
  benign false alarms against 8%) and 3 points lower on 19 classes; it is ahead only on 6 categories
  (by 0.7 points). The earlier one-seed result (0.866 against 0.848) came from seed 42, where the
  train-only XGBoost happened to be weak. The tree does separate the MQTT DoS and DDoS publish floods
  better (F1 0.94 to 0.95 against 0.80 to 0.86), but it is worse on the Recon classes and on benign traffic.
- **On 19 classes the seed matters:** the same final model scores 0.83 to 0.88 depending on which blocks
  are drawn for training. The thesis should report the 3-seed mean ± std, not one seed.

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
- **run_04 results (official test, main model, 95% bootstrap interval; 3-seed mean and std).**
  The 19-class model (1.6 MB, 836 trees) is 7 times smaller than in run_03; the binary model is 123 KB.

  | Task | Macro-F1 | 3 seeds | MCC | Benign false alarms | Attacks detected |
  |---|---|---|---|---|---|
  | Binary | 0.976 [0.975, 0.977] | 0.976 ± 0.001 | 0.953 | 7.6% | 99.96% |
  | 6 categories | 0.888 [0.886, 0.891] | 0.880 ± 0.007 | 0.992 | 10.4% | 99.99% |
  | 19 classes | 0.848 [0.844, 0.851] | 0.844 ± 0.022 | 0.989 | 11.2% | 99.99% |

- **Why the 19-class score is lower than run_03 (0.914).** With the same tuned settings, a random split
  gives 0.901 and the block split 0.844: block training covers fewer stretches of the capture. Most of
  the gap is one pair of classes: 75% of MQTT-DDoS-Publish_Flood rows are predicted as
  MQTT-DoS-Publish_Flood (recall 0.24). With more training blocks (block 2-way, 85% of the pool)
  that recall rises to 0.93 and the 19-class score to 0.870. The rest of the gap comes from the smaller
  model and the different pool. The other weak spot is benign traffic labelled ARP_Spoofing (9% of
  benign rows), which is most of the 19-class false alarms.
- **Internal test still overstates the official test** by 5 to 9 points on the multi-class tasks, even with
  blocks: the official test is a separate capture, so the gap is a distribution shift, not neighbour leakage.
- **Binary threshold chosen on validation:** a threshold set for at most 1% validation false alarms gives
  2.0% false alarms on the official test (down from 7.6%) while still detecting 99.83% of attacks.
- **Leakage check:** without IAT, Number and Weight the 19-class score falls to 0.651 and the binary
  to 0.949 (McNemar p < 0.001). Removing the 5 correlated features changes almost nothing (0.841).
- **Edge (this PC, one thread, one row at a time):** 0.14 ms (binary) to 0.22 ms (19 classes), 5 to 12 MB of
  model memory. A decision tree scored 0.866 on 19 classes in this one-seed check, above XGBoost's 0.848;
  this needs a multi-seed comparison before the baseline choice is final (done the same day, see above:
  XGBoost confirmed).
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
| run_04 | 2026-12-15 | **block** 70/15/15 (main), block 70/20/10, block 2-way, random 70/15/15; 3 seeds | 0.857 (final model); 0.844 (block, train only); 0.901 (random) | 0.977 (final model); 0.976 (block, train only); 0.978 (random) | [REPORT](runs/run_04/REPORT.md) |
| run_03 | 2026-11-11 | random 70/15/15, 70/20/10, 2-way; 3 seeds | 0.914 | 0.981 | [results](runs/run_03/07_evaluate/) |
| run_02 | 2026-11-10 | random 70/15/15, 70/20/10, 2-way; 3 seeds | 0.899 | 0.985 | [REPORT](runs/run_02/REPORT.md) |
| run_01 | 2026-11-07 | random 70/15/15, 70/20/10, 2-way; 1 seed | 0.881 | 0.971 | [REPORT](runs/run_01/REPORT.md) |

Values are for the 70/15/15 split, averaged over seeds. Runs 1 to 3 used the archived code.

## Supervisor's comments and where they are answered

| Comment | Where (stage, run_04 report section) | Status |
|---|---|---|
| Works on multiple datasets; general purpose | `config/datasets/`; planned after CICIoMT2024 is finished | Planned |
| Lightweight | 5 (smallest model among ties), 11, 14 | Done |
| Edge deployable (main goal) | 11 (PC); real device in task 4 | Partly |
| Reduce features only when strongly correlated | 4 | Done |
| Confusion matrix | 7 | Done |
| Hyperparameters and tuning | 5, 14 | Done |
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
- Fill the per-class results of the remaining papers in `literature/` (task 1).
- Decide whether IAT, Number and Weight are treated as leakage and removed for every model (baseline and
  proposed), and test window models on mixed traffic streams, so the comparison measures real traffic
  properties.
- Improve the proposed model under that protocol (task 3).
- External datasets once CICIoMT2024 is complete.
