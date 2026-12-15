"""Experiment pool, stratified splits and the class-balancing strategies."""
import numpy as np
from sklearn.model_selection import train_test_split


def per_class_sample(y, max_per_class, seed):
    """Random indices with at most max_per_class rows of every class (small classes kept whole)."""
    rng = np.random.default_rng(seed)
    out = []
    for c in np.unique(y):
        idx = np.flatnonzero(y == c)
        if max_per_class is not None and len(idx) > max_per_class:
            idx = rng.choice(idx, max_per_class, replace=False)
        out.append(idx)
    idx = np.concatenate(out)
    idx.sort()
    return idx


def make_splits(y, split_settings, seed):
    """Stratified TRAIN / VALIDATION / TEST positions for every split in settings.

    Stratified = each part keeps the same class proportions as the whole pool.
    Stratification always uses the 19 exact attack labels, so the 6-class and
    binary tasks inherit the same balanced allocation.
    'two_way' reuses the 70_15_15 TEST rows; its TRAIN = 70_15_15 train + validation.
    """
    positions = np.arange(len(y))
    splits = {}
    for name, s in split_settings.items():
        if name.startswith('_') or name == 'two_way':
            continue
        rest, test = train_test_split(positions, test_size=s['test'], stratify=y, random_state=seed)
        val_share = s['validation'] / (s['train'] + s['validation'])
        train, val = train_test_split(rest, test_size=val_share, stratify=y[rest], random_state=seed)
        splits[name] = {'train': np.sort(train), 'validation': np.sort(val), 'test': np.sort(test)}
    if 'two_way' in split_settings:
        base = splits['70_15_15']
        splits['two_way'] = {'train': np.sort(np.concatenate([base['train'], base['validation']])),
                             'test': base['test']}
    return splits


def oversample_equal(y, seed):
    """Copy rows of smaller classes (random, with replacement) until every class matches the largest."""
    rng = np.random.default_rng(seed)
    counts = np.bincount(y)
    target = counts.max()
    out = []
    for c in np.flatnonzero(counts):
        idx = np.flatnonzero(y == c)
        extra = rng.choice(idx, target - len(idx), replace=True) if len(idx) < target else np.array([], int)
        out.append(np.concatenate([idx, extra]))
    return np.concatenate(out)


def undersample_equal(y, seed):
    """Keep the same number of rows for every class = size of the smallest class (no duplication)."""
    counts = np.bincount(y)
    target = counts[counts > 0].min()
    return per_class_sample(y, target, seed)
