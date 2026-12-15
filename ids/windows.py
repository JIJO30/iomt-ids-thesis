"""Windows of consecutive flows, for the deep-learning models.

Rows inside every CSV file are in capture order. The window that ends at row t holds rows
t-k+1 ... t of the SAME run: the same file (and, inside the experiment pool, the same block of
consecutive rows). Windows are causal: a flow is classified from itself and the k-1 flows recorded
just before it, which is what an edge device watching the traffic stream can do. At the start of a
run the missing earlier rows are filled with the run's first row, so every row gets a prediction.

Windows use RAW rows (repeated rows kept): a deployed detector sees every flow record. Raw training
rows are placed in the blocks of stage 3 through their position in the file: a raw row belongs to
the block of the last distinct (kept) row at or before it in the same file.

Limitation (stated in the report): every CICIoMT2024 file holds one class, so every window holds one
class. Real traffic would interleave flows of several hosts.
"""
import numpy as np


def run_starts(*keys, positions=None):
    """For every row, the index of the first row of its run.

    A new run starts where any key changes, or where `positions` does not continue by one."""
    n = len(keys[0])
    change = np.zeros(n, bool)
    change[0] = True
    for k in keys:
        change[1:] |= k[1:] != k[:-1]
    if positions is not None:
        change[1:] |= np.diff(positions.astype(np.int64)) != 1
    starts = np.flatnonzero(change)
    return starts[np.cumsum(change) - 1]


def full_window_rows(run_start, k):
    """Rows whose window of k rows lies completely inside their run (no padding)."""
    return np.flatnonzero(np.arange(len(run_start)) - run_start >= k - 1)


def window_index(ends, run_start, k):
    """(len(ends), k) row indices of the causal windows ending at `ends` (works on numpy or torch)."""
    if type(ends).__module__.startswith('torch'):       # torch tensors (numpy 2 arrays also have .device)
        import torch
        offs = torch.arange(-(k - 1), 1, device=ends.device)
        return torch.maximum(ends[:, None] + offs[None, :], run_start[ends][:, None])
    offs = np.arange(-(k - 1), 1)
    return np.maximum(ends[:, None] + offs[None, :], run_start[ends][:, None])


def raw_row_blocks(raw_file, raw_pos, kept_file, kept_pos, kept_block):
    """Block id of every raw row: the block of the last kept (distinct) row at or before it in the
    same file; -1 when there is none (the row then belongs to no block and is not used)."""
    big = np.int64(1) << 32
    kept_key = kept_file.astype(np.int64) * big + kept_pos.astype(np.int64)
    raw_key = raw_file.astype(np.int64) * big + raw_pos.astype(np.int64)
    if not np.all(np.diff(kept_key) > 0):
        raise ValueError('kept rows are not in file / capture order')
    j = np.searchsorted(kept_key, raw_key, side='right') - 1
    jj = np.clip(j, 0, None)
    ok = (j >= 0) & (kept_file[jj] == raw_file)
    return np.where(ok, kept_block[jj], -1)


class PoolWindows:
    """Raw rows of the experiment pool written by stage 15, with their blocks and runs."""
    def __init__(self, stage, d):
        with np.load(stage.needs(15, 'windows') / 'pool_raw.npz') as a:
            arrays = {k: a[k] for k in a.files}
        self.X, self.y, self.block, self.run_start = arrays['X'], arrays['y'], arrays['block'], arrays['run_start']
        self.d = d
        self.k_max = stage.settings['dl']['max_window']
        self.full = (np.arange(len(self.y)) - self.run_start) >= self.k_max - 1

    def rows(self, split, seed, parts, full_only=True):
        """Raw rows in the blocks of one or more parts ('train', 'validation', 'test') of a split.
        full_only: only rows with a full window of max_window rows (the same rows for every window length)."""
        parts = [parts] if isinstance(parts, str) else parts
        blocks = np.unique(np.concatenate([self.d.block[self.d.positions(split, seed, p)] for p in parts]))
        m = np.isin(self.block, blocks)
        if full_only:
            m &= self.full
        return np.flatnonzero(m)


def capped_per_class(rows, labels, cap, seed):
    """At most `cap` rows per class (a fixed random choice), sorted."""
    rng = np.random.default_rng(seed)
    out = []
    for c in np.unique(labels[rows]):
        r = rows[labels[rows] == c]
        out.append(r if len(r) <= cap else rng.choice(r, cap, replace=False))
    return np.sort(np.concatenate(out))


def ends_per_class(rows, labels, n_classes):
    return [rows[labels[rows] == c] for c in range(n_classes)]


def windowed_mean(p, ends, run_start, k, chunk=200_000):
    """Mean of per-row probabilities p over the causal window of every row in `ends` (same padding)."""
    out = np.empty((len(ends), p.shape[1]), np.float32)
    for a in range(0, len(ends), chunk):
        idx = window_index(ends[a:a + chunk], run_start, k)
        out[a:a + chunk] = p[idx].mean(1)
    return out
