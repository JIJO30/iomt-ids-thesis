"""Feature reduction ONLY for strongly correlated features (professor's rule).

A feature is removed only if it has |Pearson r| >= threshold with another
feature that is kept. Correlations are computed on TRAINING rows only, so the
test set never influences the choice. Nothing is removed for being 'unimportant',
and constant features are reported but not removed by this rule.
"""
import numpy as np
import pandas as pd


def correlation_matrix(X, features):
    return pd.DataFrame(X, columns=features).astype(np.float64).corr()


def correlated_features_to_drop(corr, threshold):
    """Greedy rule: for each strongly correlated pair (strongest first), drop the member
    that is more correlated with all other features; the partner is then protected so
    every dropped feature keeps a retained partner that carries its information."""
    a = corr.abs()
    features = list(a.columns)
    off = a.where(~np.eye(len(a), dtype=bool))
    mean_corr = off.mean()
    pairs = []
    for i in range(len(features)):
        for j in range(i + 1, len(features)):
            r = a.iat[i, j]
            if pd.notna(r) and r >= threshold:
                pairs.append((r, features[i], features[j]))
    pairs.sort(reverse=True)
    dropped, protected = {}, set()
    for r, f1, f2 in pairs:
        if f1 in dropped or f2 in dropped:
            continue
        drop, keep = (f1, f2) if mean_corr[f1] >= mean_corr[f2] else (f2, f1)
        if drop in protected:
            drop, keep = keep, drop
            if drop in protected:
                continue
        dropped[drop] = (keep, float(corr.loc[drop, keep]))
        protected.add(keep)
    table = pd.DataFrame([{'dropped_feature': d, 'kept_partner': k, 'pearson_r': r}
                          for d, (k, r) in dropped.items()])
    return table


def constant_features(X, features):
    X = np.asarray(X)
    return [f for j, f in enumerate(features) if np.nanmin(X[:, j]) == np.nanmax(X[:, j])]
