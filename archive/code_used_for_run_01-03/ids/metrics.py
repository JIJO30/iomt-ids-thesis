"""Metrics and the standard plots (confusion matrix, loss curve).

Per-class definitions used everywhere:
  precision            = TP / (TP + FP)   of the rows predicted as this class, how many really are
  recall               = TP / (TP + FN)   of the rows that really are this class, how many were found
                                          (this is also the 'accuracy within the class')
  f1                   = 2 * precision * recall / (precision + recall)
  accuracy_one_vs_rest = (TP + TN) / all rows   (looks high for rare classes because TN is huge)
Macro scores average the classes equally, so rare classes count as much as large ones.

R-squared (binary only):
  R2 = 1 - sum((y - p)^2) / sum((y - mean(y))^2), with y = 0 (Benign) / 1 (Attack).
  r2_probability uses p = predicted P(Attack); r2_hard uses the 0/1 decision at 0.5.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import (balanced_accuracy_score, confusion_matrix, log_loss,
                             r2_score, roc_auc_score)


def predict_labels(proba):
    return proba.argmax(1)


def evaluate(y_true, proba, names, benign_name='Benign'):
    """All metrics for one model on one evaluation set.

    Returns (overall: dict, per_class: DataFrame, cm: ndarray of counts).
    """
    y_true = np.asarray(y_true)
    pred = predict_labels(proba)
    k = len(names)
    cm = confusion_matrix(y_true, pred, labels=np.arange(k))
    tp = np.diag(cm).astype(float)
    support, predicted, total = cm.sum(1), cm.sum(0), cm.sum()
    fp, fn = predicted - tp, support - tp
    tn = total - tp - fp - fn
    with np.errstate(divide='ignore', invalid='ignore'):
        precision = np.where(predicted > 0, tp / predicted, 0.0)
        recall = np.where(support > 0, tp / support, np.nan)
        f1 = np.where(precision + recall > 0, 2 * precision * recall / (precision + recall), 0.0)
    present = support > 0
    per_class = pd.DataFrame({
        'label': names, 'support': support, 'TP': tp.astype(int), 'FP': fp.astype(int),
        'FN': fn.astype(int), 'TN': tn.astype(int), 'precision': precision, 'recall': recall,
        'f1': f1, 'accuracy_one_vs_rest': (tp + tn) / total,
        'false_positive_rate': np.where(fp + tn > 0, fp / np.maximum(fp + tn, 1), np.nan)})
    overall = {
        'rows': int(total),
        'accuracy': float(tp.sum() / total),
        'balanced_accuracy': float(balanced_accuracy_score(y_true, pred)),
        'macro_precision': float(precision[present].mean()),
        'macro_recall': float(recall[present].mean()),
        'macro_f1': float(f1[present].mean()),
        'weighted_precision': float(np.nansum(precision * support) / total),
        'weighted_recall': float(np.nansum(recall * support) / total),
        'weighted_f1': float(np.nansum(f1 * support) / total),
    }
    try:
        overall['logloss'] = float(log_loss(y_true, np.clip(proba, 1e-7, 1), labels=np.arange(k)))
    except ValueError:
        overall['logloss'] = None
    if benign_name in names:
        b = names.index(benign_name)
        if support[b]:
            overall['benign_false_alarm_rate'] = float(1 - cm[b, b] / support[b])
        attack_rows = support.sum() - support[b]
        if attack_rows:
            overall['attack_detection_rate'] = float((cm[np.arange(k) != b][:, np.arange(k) != b].sum()) / attack_rows)
    if k == 2:
        overall.update(r2_binary(y_true, proba[:, 1]))
        if len(np.unique(y_true)) == 2:
            overall['roc_auc'] = float(roc_auc_score(y_true, proba[:, 1]))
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
