"""STAGE 15 - WINDOWS OF CONSECUTIVE FLOWS FOR THE DEEP-LEARNING MODELS.

The proposed model classifies a flow from itself and the flows recorded just before it (a causal
window of consecutive rows of the same capture file). This stage prepares the rows for that:
  1. Reads the RAW official train rows again (repeated rows kept: a deployed detector sees every flow).
  2. Places every raw row in a block of stage 3 through its position in the file (the block of the last
     distinct row at or before it). Rows of blocks outside the experiment pool, and gap rows, are dropped.
     So the deep-learning models use exactly the same blocks, and the same train / validation / test
     assignment for every split seed, as XGBoost.
  3. Marks runs (same file, same block, consecutive positions); a window never crosses a run boundary.
  4. Counts, per class and part, how many rows have a full window of settings.dl.max_window rows.
The official test files keep all rows; their runs are whole files.
Limitation: each CICIoMT2024 file holds one class, so every window holds one class. Real traffic would
interleave flows of several hosts; the report states this, and the comparison with XGBoost averaged over
the same windows shows how much of any gain comes only from seeing several flows.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, show
from ids.context import Data
from ids.data import read_part
from ids.windows import full_window_rows, raw_row_blocks, run_starts


def main():
    st = Stage(15, 'windows', ['Proposed model: windows of consecutive flows (time order inside each capture)'])
    s = st.settings
    d = Data(st, need_features=False)
    k_max = s['dl']['max_window']

    print('\nReading the RAW official train rows (repeated rows kept) ...', flush=True)
    X, y, f, pos, _ = read_part(st.data_cfg, 'train', d.features, d.classes, verbose=False)
    block = raw_row_blocks(f, pos, d.train_all['source_file'], d.train_all['row_in_file'], d.unique_block)
    keep = np.isin(block, np.unique(d.block))
    print(f'  {len(y):,} raw rows; {keep.sum():,} lie in the {len(np.unique(d.block)):,} blocks of the experiment pool')
    X, y, f, pos, block = X[keep], y[keep], f[keep], pos[keep], block[keep]
    del keep
    rs = run_starts(f, block, positions=pos)
    full = np.zeros(len(y), bool)
    full[full_window_rows(rs, k_max)] = True

    # same block -> same class, always (blocks never mix classes)
    per_block = pd.DataFrame({'b': block, 'y': y}).groupby('b').y.nunique()
    if (per_block > 1).any():
        raise RuntimeError('a block holds rows of more than one class')

    seed = s['split_seeds'][0]
    part_of = np.full(len(y), '', object)
    for part in ['train', 'validation', 'test']:
        blocks = np.unique(d.block[d.positions(s['main_split'], seed, part)])
        part_of[np.isin(block, blocks)] = part
    rows = []
    for c, name in enumerate(d.classes):
        m = y == c
        r = {'label': name, 'distinct_rows_in_pool': int((d.y == c).sum()), 'raw_rows_in_pool': int(m.sum()),
             'runs': int(len(np.unique(rs[m]))), 'median_run_length': float(np.median(np.bincount(rs[m])[np.unique(rs[m])]))}
        for part in ['train', 'validation', 'test']:
            r[f'{part}_full_windows_seed{seed}'] = int((m & full & (part_of == part)).sum())
        rows.append(r)
    table = pd.DataFrame(rows)
    st.save_csv(table, 'windows_per_class.csv')
    show(table, f'Raw rows of the pool, runs, and rows with a full window of {k_max} flows (split {s["main_split"]}, seed {seed})')

    test_rs = run_starts(d.test['source_file'], positions=d.test['row_in_file'])
    test_full = len(full_window_rows(test_rs, k_max)) / len(test_rs)
    print(f'\nOfficial test: {len(test_rs):,} rows in {len(np.unique(test_rs)):,} runs (files); '
          f'{100 * test_full:.3f}% have a full window of {k_max} flows, the rest are padded with the first row of their file.')

    np.savez(st.path('pool_raw.npz'), X=X, y=y, source_file=f, row_in_file=pos, block=block, run_start=rs)
    st.files.append('pool_raw.npz')
    st.done({'raw_pool_rows': int(len(y)), 'runs': int(len(np.unique(rs))), 'max_window': k_max,
             'official_test_rows_with_full_window_%': round(100 * test_full, 3)})


if __name__ == '__main__':
    main()
