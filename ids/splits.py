"""Experiment pool, block / random splits and the class-balancing strategies.

Why blocks: inside every CICIoMT2024 CSV the rows are in capture (time) order, and neighbouring
rows are near-copies (lag-1 autocorrelation up to 0.98). A RANDOM row split therefore puts the
neighbours of almost every test row into training, and the internal test score is inflated.
A BLOCK split keeps runs of consecutive rows together: a whole block goes to train, validation
or test, and a small gap at both ends of every block is left out, so blocks never touch.
"""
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


# ----------------------------------------------------------------------------
# Blocks of consecutive rows
# ----------------------------------------------------------------------------
def make_blocks(y, max_per_class, block_settings):
    """Cut the rows of every class (kept in capture order) into consecutive blocks.

    Returns block_id (one per row, -1 for gap rows left out), and a table (list of dicts)
    with the block size and gap used for each class. Block ids are unique over all classes.
    """
    b = block_settings
    block_id = np.full(len(y), -1, np.int64)
    info, next_id = [], 0
    for c in np.unique(y):
        idx = np.flatnonzero(y == c)                         # already in capture order
        pool_rows = len(idx) if max_per_class is None else min(len(idx), max_per_class)
        size = int(np.clip(pool_rows // b['min_blocks_per_class'], b['min_rows'], b['max_rows']))
        gap = int(min(b['max_gap_rows'], np.floor(size * b['gap_fraction'])))
        n_blocks = int(np.ceil(len(idx) / size))
        pos = np.arange(len(idx))
        local = pos // size
        offset = pos - local * size
        block_len = np.minimum(size, len(idx) - local * size)
        interior = (offset >= gap) & (offset < block_len - gap)
        block_id[idx[interior]] = next_id + local[interior]
        info.append({'class_id': int(c), 'rows': int(len(idx)), 'block_rows': size, 'gap_rows': gap,
                     'blocks': n_blocks, 'rows_lost_to_gaps': int((~interior).sum())})
        next_id += n_blocks
    return block_id, info


def block_pool(y, block_id, max_per_class, seed):
    """Experiment pool made of WHOLE blocks: for every class, random blocks are added until the
    class has at least max_per_class rows (small classes: every block). Returns sorted indices."""
    rng = np.random.default_rng(seed)
    out = []
    for c in np.unique(y):
        rows = np.flatnonzero((y == c) & (block_id >= 0))
        blocks, sizes = np.unique(block_id[rows], return_counts=True)
        if max_per_class is not None and sizes.sum() > max_per_class:
            order = rng.permutation(len(blocks))
            take = order[:np.searchsorted(np.cumsum(sizes[order]), max_per_class) + 1]
            rows = rows[np.isin(block_id[rows], blocks[take])]
        out.append(rows)
    return np.sort(np.concatenate(out))


def _block_parts(y, groups, shares, seed):
    """Assign whole groups (blocks) to parts, per class, so each part gets about its share of rows.
    shares: dict part -> fraction, filled in the given order (e.g. test, validation, then train)."""
    rng = np.random.default_rng(seed)
    parts = {p: [] for p in shares}
    order = list(shares)
    for c in np.unique(y):
        rows = np.flatnonzero(y == c)
        g, sizes = np.unique(groups[rows], return_counts=True)
        perm = rng.permutation(len(g))
        g, sizes = g[perm], sizes[perm]
        if len(g) < len(order):
            raise ValueError(f'class {c} has only {len(g)} blocks; lower blocks.min_rows')
        cum = np.cumsum(sizes) / sizes.sum()
        cuts, prev = [], 0
        for i, bound in enumerate(np.cumsum([shares[p] for p in order[:-1]])):
            j = int(np.searchsorted(cum, bound))
            last = min([k for k in (j - 1, j) if 0 <= k < len(g)], key=lambda k: abs(cum[k] - bound))
            cut = max(last + 1, prev + 1)                            # at least one block in this part
            cut = min(cut, len(g) - (len(order) - 1 - i))            # and one for every later part
            cuts.append(cut)
            prev = cut
        starts = np.concatenate([[0], cuts])
        ends = np.concatenate([cuts, [len(g)]])
        for p, a, e in zip(order, starts, ends):
            parts[p].append(rows[np.isin(groups[rows], g[a:e])])
    return {p: np.sort(np.concatenate(v)) for p, v in parts.items()}


def make_splits(y, split_settings, seed, groups=None):
    """TRAIN / VALIDATION / TEST positions (into the pool) for every split in settings.

    method 'random': stratified random rows (the old protocol).
    method 'block' : whole blocks (groups) per part, stratified per class (time-order safe).
    Stratification always uses the 19 exact attack labels, so the 6-class and binary tasks
    inherit the same allocation. A split with 'two_way_of' merges train + validation of that
    split into TRAIN and keeps its TEST rows.
    """
    positions = np.arange(len(y))
    splits = {}
    for name, s in split_settings.items():
        if name.startswith('_') or 'two_way_of' in s:
            continue
        if s.get('method', 'random') == 'block':
            if groups is None:
                raise ValueError('block split needs block ids')
            splits[name] = _block_parts(y, groups, {'test': s['test'], 'validation': s['validation'],
                                                    'train': s['train']}, seed)
        else:
            rest, test = train_test_split(positions, test_size=s['test'], stratify=y, random_state=seed)
            val_share = s['validation'] / (s['train'] + s['validation'])
            train, val = train_test_split(rest, test_size=val_share, stratify=y[rest], random_state=seed)
            splits[name] = {'train': np.sort(train), 'validation': np.sort(val), 'test': np.sort(test)}
    for name, s in split_settings.items():
        if not name.startswith('_') and 'two_way_of' in s:
            base = splits[s['two_way_of']]
            splits[name] = {'train': np.sort(np.concatenate([base['train'], base['validation']])), 'test': base['test']}
    return splits


def split_method(settings, split):
    s = settings['splits'][split]
    if 'two_way_of' in s:
        return settings['splits'][s['two_way_of']].get('method', 'random')
    return s.get('method', 'random')


def neighbour_leakage(test_pos, train_pos, n_rows, window):
    """Share of TEST rows that have a TRAIN row within +-window positions in capture order.
    Positions index the de-duplicated train rows, which are in file / capture order."""
    in_train = np.zeros(n_rows + 2 * window + 2, bool)
    in_train[train_pos + window] = True
    hit = np.zeros(len(test_pos), bool)
    for k in range(1, window + 1):
        hit |= in_train[test_pos + window + k] | in_train[test_pos + window - k]
    return float(hit.mean()) if len(hit) else float('nan')


# ----------------------------------------------------------------------------
# Balancing strategies
# ----------------------------------------------------------------------------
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
