"""Metrics and the standard plots (confusion matrix, loss curve).

Per-class definitions used everywhere:
  precision            = TP / (TP + FP)   of the rows predicted as this class, how many really are
  recall               = TP / (TP + FN)   of the rows that really are this class, how many were found
                                          (this is also the 'accuracy within the class' / detection rate)
  f1                   = 2 * precision * recall / (precision + recall)
  specificity          = TN / (TN + FP)   (true negative rate)
  false_positive_rate  = FP / (FP + TN)   = 1 - specificity
  miss_rate            = FN / (FN + TP)   = 1 - recall (false negative rate)
  accuracy_one_vs_rest = (TP + TN) / all rows   (looks high for rare classes because TN is huge)
  roc_auc / average_precision (extended only): one class against the rest, from the predicted probability
Macro scores average the classes equally, so rare classes count as much as large ones.

Overall scores that use the whole confusion matrix:
  mcc          Matthews correlation coefficient (multi-class form); 1 perfect, 0 chance level.
               Robust to class imbalance, unlike accuracy.
  cohen_kappa  agreement beyond chance; 1 perfect, 0 chance level.
  brier        mean over rows of sum_k (p_k - [y = k])^2 (probability error; lower is better).
  ece          expected calibration error of the top-class probability (15 equal-width bins).
  benign_false_alarm_rate  share of Benign rows NOT predicted Benign (false alarms).
  attack_detection_rate    share of attack rows predicted as ANY attack class.

R-squared (binary only):
  R2 = 1 - sum((y - p)^2) / sum((y - mean(y))^2), with y = 0 (Benign) / 1 (Attack).
  r2_probability uses p = predicted P(Attack); r2_hard uses the 0/1 decision at 0.5.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import (average_precision_score, confusion_matrix, log_loss, r2_score,
                             roc_auc_score)


def predict_labels(proba):
    return proba.argmax(1)


# ----------------------------------------------------------------------------
# Scores computed from a confusion matrix (also used for bootstrap confidence intervals)
# ----------------------------------------------------------------------------
def cm_scores(cm, benign_index=None):
    """Overall scores from confusion-matrix counts. cm may be (k, k) or a stack (n, k, k)."""
    cm = np.asarray(cm, np.float64)
    single = cm.ndim == 2
    if single:
        cm = cm[None]
    tp = np.diagonal(cm, axis1=1, axis2=2)
    support, predicted = cm.sum(2), cm.sum(1)
    total = cm.sum((1, 2))
    present = support > 0
    with np.errstate(divide='ignore', invalid='ignore'):
        precision = np.where(predicted > 0, tp / predicted, 0.0)
        recall = np.where(support > 0, tp / support, 0.0)
        f1 = np.where(precision + recall > 0, 2 * precision * recall / (precision + recall), 0.0)
        npres = present.sum(1)
        out = {
            'accuracy': tp.sum(1) / total,
            'balanced_accuracy': (recall * present).sum(1) / npres,
            'macro_precision': (precision * present).sum(1) / npres,
            'macro_recall': (recall * present).sum(1) / npres,
            'macro_f1': (f1 * present).sum(1) / npres,
            'weighted_precision': (precision * support).sum(1) / total,
            'weighted_recall': (recall * support).sum(1) / total,
            'weighted_f1': (f1 * support).sum(1) / total,
        }
        c, s = tp.sum(1), total
        pk_tk = (predicted * support).sum(1)
        out['mcc'] = (c * s - pk_tk) / np.sqrt((s ** 2 - (predicted ** 2).sum(1)) * (s ** 2 - (support ** 2).sum(1)))
        pe = pk_tk / s ** 2
        out['cohen_kappa'] = (c / s - pe) / (1 - pe)
        if benign_index is not None:
            b = benign_index
            k = cm.shape[1]
            attack = np.arange(k) != b
            out['benign_false_alarm_rate'] = 1 - cm[:, b, b] / support[:, b]
            out['attack_detection_rate'] = cm[:, attack][:, :, attack].sum((1, 2)) / support[:, attack].sum(1)
    if single:
        out = {k: float(v[0]) for k, v in out.items()}
    return out


def per_class_table(cm, names):
    cm = np.asarray(cm)
    tp = np.diag(cm).astype(float)
    support, predicted, total = cm.sum(1), cm.sum(0), cm.sum()
    fp, fn = predicted - tp, support - tp
    tn = total - tp - fp - fn
    with np.errstate(divide='ignore', invalid='ignore'):
        precision = np.where(predicted > 0, tp / predicted, 0.0)
        recall = np.where(support > 0, tp / support, np.nan)
        f1 = np.where(precision + recall > 0, 2 * precision * recall / (precision + recall), 0.0)
        return pd.DataFrame({
            'label': names, 'support': support, 'TP': tp.astype(int), 'FP': fp.astype(int),
            'FN': fn.astype(int), 'TN': tn.astype(int), 'precision': precision, 'recall': recall,
            'f1': f1, 'specificity': np.where(fp + tn > 0, tn / (fp + tn), np.nan),
            'false_positive_rate': np.where(fp + tn > 0, fp / (fp + tn), np.nan),
            'miss_rate': np.where(support > 0, fn / support, np.nan),
            'accuracy_one_vs_rest': (tp + tn) / total})


def calibration_error(proba, y_true, bins=15):
    """Expected calibration error of the top-class probability (equal-width bins)."""
    conf = proba.max(1)
    correct = proba.argmax(1) == y_true
    edges = np.linspace(0, 1, bins + 1)
    which = np.clip(np.digitize(conf, edges[1:-1]), 0, bins - 1)
    ece = 0.0
    for b in range(bins):
        m = which == b
        if m.any():
            ece += m.mean() * abs(correct[m].mean() - conf[m].mean())
    return float(ece)


def evaluate(y_true, proba, names, benign_name='Benign', extended=False):
    """All metrics for one model on one evaluation set.

    extended=True adds one-vs-rest ROC-AUC and average precision per class (and their macro
    means), the Brier score and the calibration error. They need a pass over all rows per class,
    so they are used for final evaluations, not inside the cross-validation loops.
    Returns (overall: dict, per_class: DataFrame, cm: ndarray of counts).
    """
    y_true = np.asarray(y_true)
    proba = np.asarray(proba, np.float64)
    proba = proba / np.clip(proba.sum(1, keepdims=True), 1e-12, None)     # float32 rounding: rows sum to exactly 1
    pred = predict_labels(proba)
    k = len(names)
    cm = confusion_matrix(y_true, pred, labels=np.arange(k))
    b = names.index(benign_name) if benign_name in names else None
    overall = {'rows': int(cm.sum()), **cm_scores(cm, b if b is not None and cm[b].sum() else None)}
    per_class = per_class_table(cm, names)
    try:
        overall['logloss'] = float(log_loss(y_true, np.clip(proba, 1e-7, 1), labels=np.arange(k)))
    except ValueError:
        overall['logloss'] = None
    if k == 2:
        overall.update(r2_binary(y_true, proba[:, 1]))
        if len(np.unique(y_true)) == 2:
            overall['roc_auc'] = float(roc_auc_score(y_true, proba[:, 1]))
            overall['average_precision_attack'] = float(average_precision_score(y_true, proba[:, 1]))
    if extended:
        auc, ap = np.full(k, np.nan), np.full(k, np.nan)
        for c in range(k):
            pos = y_true == c
            if 0 < pos.sum() < len(y_true):
                auc[c] = roc_auc_score(pos, proba[:, c])
                ap[c] = average_precision_score(pos, proba[:, c])
        per_class['roc_auc'], per_class['average_precision'] = auc, ap
        overall['macro_roc_auc'] = float(np.nanmean(auc))
        overall['macro_average_precision'] = float(np.nanmean(ap))
        onehot = np.zeros_like(proba)
        onehot[np.arange(len(y_true)), y_true] = 1
        overall['brier'] = float(((proba - onehot) ** 2).sum(1).mean())
        overall['ece'] = calibration_error(proba, y_true)
    return overall, per_class, cm


def r2_binary(y_true, p_attack):
    y_true = np.asarray(y_true, float)
    if len(np.unique(y_true)) < 2:
        return {'r2_probability': None, 'r2_hard': None}
    return {'r2_probability': float(r2_score(y_true, p_attack)),
            'r2_hard': float(r2_score(y_true, (p_attack >= 0.5).astype(float)))}


# ----------------------------------------------------------------------------
# Plots
# ----------------------------------------------------------------------------
def confusion_figure(cm, names, title):
    import matplotlib.pyplot as plt
    cm = np.asarray(cm, float)
    rows = cm.sum(1, keepdims=True)
    norm = np.divide(cm, rows, out=np.zeros_like(cm), where=rows > 0)
    size = max(5, 0.55 * len(names) + 3)
    fig, ax = plt.subplots(figsize=(size + 1.5, size))
    im = ax.imshow(norm, cmap='Blues', vmin=0, vmax=1)
    ax.set_xticks(range(len(names)), names, rotation=90, fontsize=8)
    ax.set_yticks(range(len(names)), names, fontsize=8)
    ax.set_xlabel('Predicted class')
    ax.set_ylabel('Actual class')
    ax.set_title(title + '\n(each row sums to 100%: share of that actual class)', fontsize=10)
    for i in range(len(names)):
        for j in range(len(names)):
            if norm[i, j] >= 0.005:
                ax.text(j, i, f'{100 * norm[i, j]:.0f}', ha='center', va='center', fontsize=7,
                        color='white' if norm[i, j] > 0.5 else 'black')
    fig.colorbar(im, ax=ax, fraction=0.046)
    return fig


def loss_figure(history, metric, title, best_round=None):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4))
    for key, label in [('validation_0', 'Training'), ('validation_1', 'Validation')]:
        if key in history:
            v = history[key][metric]
            ax.plot(np.arange(1, len(v) + 1), v, label=label)
    if best_round:
        ax.axvline(best_round, color='gray', ls='--', lw=1, label=f'kept rounds = {best_round}')
    ax.set(xlabel='Boosting round', ylabel=f'{metric} (lower is better)', title=title, yscale='log')
    ax.legend()
    ax.grid(alpha=0.3)
    return fig
