"""Statistics used by the statistics stage: confidence intervals, significance tests, curves,
calibration, decision thresholds, model complexity and SHAP feature attributions."""
import numpy as np
import pandas as pd
from scipy import stats as sps

from .metrics import cm_scores


# ----------------------------------------------------------------------------
# Confidence intervals
# ----------------------------------------------------------------------------
def bootstrap_cm(cm, n_boot, seed, benign_index=None, names=None):
    """95% bootstrap confidence intervals of the overall scores (and per-class F1).

    Every score here depends only on the confusion matrix, so resampling the test ROWS with
    replacement is the same as drawing a new confusion matrix from a multinomial distribution
    with the observed cell shares. This makes 1,000 resamples of 1.6 M rows take a second.
    Caveat: it treats test rows as independent; neighbouring rows of one capture are similar,
    so these intervals are a lower bound on the true uncertainty (the seed-to-seed spread is
    reported next to them).
    """
    cm = np.asarray(cm, np.int64)
    k = cm.shape[0]
    rng = np.random.default_rng(seed)
    draws = rng.multinomial(cm.sum(), (cm / cm.sum()).ravel(), size=n_boot).reshape(n_boot, k, k)
    point = cm_scores(cm, benign_index)
    boot = cm_scores(draws, benign_index)
    rows = []
    for key, v in point.items():
        lo, hi = np.nanpercentile(boot[key], [2.5, 97.5])
        rows.append({'metric': key, 'value': v, 'ci95_low': float(lo), 'ci95_high': float(hi),
                     'bootstrap_std': float(np.nanstd(boot[key]))})
    overall = pd.DataFrame(rows)
    per_class = None
    if names is not None:
        tp = np.diagonal(draws, axis1=1, axis2=2).astype(float)
        sup, pred = draws.sum(2), draws.sum(1)
        with np.errstate(divide='ignore', invalid='ignore'):
            p = np.where(pred > 0, tp / pred, 0)
            r = np.where(sup > 0, tp / sup, np.nan)
            f1 = np.where(p + r > 0, 2 * p * r / (p + r), 0)
        lo, hi = np.nanpercentile(f1, [2.5, 97.5], axis=0)
        per_class = pd.DataFrame({'label': names, 'f1_ci95_low': lo, 'f1_ci95_high': hi})
    return overall, per_class


def seed_interval(values):
    """Mean, std and t-based 95% interval of a score over split seeds."""
    v = np.asarray(values, float)
    v = v[~np.isnan(v)]
    if len(v) < 2:
        return {'mean': float(v.mean()) if len(v) else np.nan, 'std': np.nan, 'ci95_low': np.nan, 'ci95_high': np.nan, 'n': len(v)}
    half = sps.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    return {'mean': float(v.mean()), 'std': float(v.std(ddof=1)), 'ci95_low': float(v.mean() - half),
            'ci95_high': float(v.mean() + half), 'n': len(v)}


# ----------------------------------------------------------------------------
# Significance test between two models on the same test rows
# ----------------------------------------------------------------------------
def mcnemar(correct_a, correct_b):
    """McNemar test: do models A and B make errors on the same rows?
    b = rows only A gets right, c = rows only B gets right. Exact binomial test when b + c < 25,
    otherwise chi-square with continuity correction. With 1.6 M test rows even tiny differences
    are 'significant', so read the size of the accuracy difference too."""
    a, bb = np.asarray(correct_a, bool), np.asarray(correct_b, bool)
    b = int((a & ~bb).sum())
    c = int((~a & bb).sum())
    if b + c == 0:
        stat, p, test = 0.0, 1.0, 'none (identical errors)'
    elif b + c < 25:
        stat, p, test = float(min(b, c)), float(sps.binomtest(min(b, c), b + c, 0.5).pvalue), 'exact binomial'
    else:
        stat = (abs(b - c) - 1) ** 2 / (b + c)
        p, test = float(sps.chi2.sf(stat, 1)), 'chi-square (continuity corrected)'
    return {'only_A_correct': b, 'only_B_correct': c, 'statistic': float(stat), 'p_value': p, 'test': test,
            'accuracy_A_minus_B_pp': 100 * (a.mean() - bb.mean())}


# ----------------------------------------------------------------------------
# Curves (thinned for plotting) and calibration
# ----------------------------------------------------------------------------
def roc_points(y_bin, score, n=400):
    from sklearn.metrics import roc_curve
    fpr, tpr, _ = roc_curve(y_bin, score)
    grid = np.unique(np.concatenate([[0], np.logspace(-6, 0, n)]))
    return grid, np.interp(grid, fpr, tpr)


def pr_points(y_bin, score, n=400):
    from sklearn.metrics import precision_recall_curve
    prec, rec, _ = precision_recall_curve(y_bin, score)
    order = np.argsort(rec)
    grid = np.linspace(0, 1, n)
    return grid, np.interp(grid, rec[order], prec[order])


def reliability(p_pos, y_bin, bins=15):
    """Observed share of positives per bin of predicted probability (binary)."""
    edges = np.linspace(0, 1, bins + 1)
    which = np.clip(np.digitize(p_pos, edges[1:-1]), 0, bins - 1)
    rows = []
    for b in range(bins):
        m = which == b
        if m.any():
            rows.append({'bin_low': edges[b], 'bin_high': edges[b + 1], 'rows': int(m.sum()),
                         'mean_predicted': float(p_pos[m].mean()), 'observed_share': float(y_bin[m].mean())})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------
# Binary decision threshold
# ----------------------------------------------------------------------------
def threshold_scores(y, p_attack, t):
    pred = (p_attack >= t).astype(int)
    benign, attack = y == 0, y == 1
    tp = int((pred[attack] == 1).sum()); fn = int(attack.sum() - tp)
    fp = int((pred[benign] == 1).sum()); tn = int(benign.sum() - fp)
    prec_a = tp / (tp + fp) if tp + fp else 0.0
    prec_b = tn / (tn + fn) if tn + fn else 0.0
    rec_a, rec_b = tp / max(attack.sum(), 1), tn / max(benign.sum(), 1)
    f1 = lambda p, r: 2 * p * r / (p + r) if p + r else 0.0
    return {'threshold': float(t), 'benign_false_alarm_rate': fp / max(benign.sum(), 1),
            'attack_detection_rate': rec_a, 'attack_precision': prec_a,
            'macro_f1': (f1(prec_a, rec_a) + f1(prec_b, rec_b)) / 2, 'accuracy': (tp + tn) / len(y)}


def threshold_for_far(y_val, p_val, target):
    """Smallest threshold whose false-alarm rate on VALIDATION benign rows is <= target."""
    benign_scores = np.sort(p_val[y_val == 0])
    if not len(benign_scores):
        return 0.5
    k = int(np.floor(target * len(benign_scores)))            # benign rows allowed above the threshold
    return float(np.nextafter(benign_scores[-k - 1], 1)) if k < len(benign_scores) else 0.0


# ----------------------------------------------------------------------------
# Model complexity and attributions
# ----------------------------------------------------------------------------
def booster_complexity(booster):
    """Size of a trained XGBoost model in 'learned values': trees, split nodes, leaves.
    A leaf holds one learned number, so 'leaves' is the closest analogue of a neural network's
    parameter count; each prediction walks one root-to-leaf path in every tree."""
    df = booster.trees_to_dataframe()
    leaves = int((df.Feature == 'Leaf').sum())
    trees = int(df.Tree.nunique())
    depth = _tree_depths(df)
    return {'trees': trees, 'split_nodes': int(len(df) - leaves), 'leaves': leaves,
            'max_tree_depth': int(depth.max()) if len(depth) else 0,
            'mean_leaf_depth': float(depth.mean()) if len(depth) else 0.0,
            'comparisons_per_row_upper_bound': int(trees * (depth.max() if len(depth) else 0))}


def _tree_depths(df):
    """Depth of every leaf (root = depth 0)."""
    depth = {}
    out = []
    for r in df.itertuples():
        d = depth.get(r.ID, 0)
        if r.Feature == 'Leaf':
            out.append(d)
        else:
            depth[r.Yes] = d + 1
            depth[r.No] = d + 1
    return np.array(out)


def shap_values(booster, X):
    """TreeSHAP contributions from XGBoost itself (no extra package).
    Returns array (rows, classes, features); the bias column is dropped. Binary -> 1 'class' (Attack)."""
    import xgboost as xgb
    contrib = booster.predict(xgb.DMatrix(X), pred_contribs=True)
    if contrib.ndim == 2:
        contrib = contrib[:, None, :]
    return contrib[:, :, :-1]
