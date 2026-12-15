"""STAGE 2 - LOAD, CLEAN AND DE-DUPLICATE.

What it does
  1. Reads ALL official train and test rows (about 7.2 M + 1.6 M) as float32.
  2. Infinite values become NaN (XGBoost treats NaN as 'missing').
  3. Finds rows whose 45 feature values are exactly identical (fingerprints).
       - TRAIN: keeps one copy of each distinct row. Copies would otherwise land in both
         the training and the test part of a random split and inflate the scores.
       - Rows whose identical features appear with DIFFERENT labels are removed from
         training (no model can separate them) and counted.
       - TEST: every row is kept (real traffic contains repeats), but each test row is
         flagged if the same feature row exists in TRAIN.
  4. Saves the cleaned arrays for the later stages.

Why: duplicates and train/test overlap are a main reason results look 'too good to be true'.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, show
from ids.data import read_feature_columns, read_part, row_hash


def main():
    st = Stage(2, 'prepare', ['"The result itself is too good to be true": duplicates and train/test overlap are measured here'])
    cfg = st.data_cfg
    features = read_feature_columns(cfg)
    classes = sorted(cfg['categories'])

    print('\nReading official TRAIN files ...')
    Xtr, ytr, ftr, rtr, train_files = read_part(cfg, 'train', features, classes)
    print('\nReading official TEST files ...')
    Xte, yte, fte, rte, test_files = read_part(cfg, 'test', features, classes)

    print('\nFingerprinting rows ...', flush=True)
    htr, hte = row_hash(Xtr), row_hash(Xte)

    # rows with identical features but different labels
    pairs = pd.DataFrame({'h': htr, 'y': ytr}).drop_duplicates()
    labels_per_hash = pairs.groupby('h').y.nunique()
    conflicting = labels_per_hash.index[labels_per_hash > 1].to_numpy()
    in_conflict = np.isin(htr, conflicting)

    keep = ~in_conflict
    _, first = np.unique(htr[keep], return_index=True)
    unique_rows = np.flatnonzero(keep)[np.sort(first)]
    seen = np.isin(hte, htr)

    table = []
    for i, c in enumerate(classes):
        m, t = ytr == i, yte == i
        u = ytr[unique_rows] == i
        table.append({'label': c, 'train_rows': int(m.sum()), 'train_unique_kept': int(u.sum()),
                      'train_duplicate_%': 100 * (1 - u.sum() / max(m.sum(), 1)),
                      'train_conflicting_label_rows': int((m & in_conflict).sum()),
                      'test_rows': int(t.sum()),
                      'test_rows_also_in_train_%': 100 * seen[t].mean() if t.any() else np.nan})
    table = pd.DataFrame(table).set_index('label')
    st.save_csv(table, 'duplicates_per_class.csv', index=True)
    show(table, 'Duplicates and train/test overlap per class')

    summary = {
        'train_rows': int(len(ytr)), 'train_unique_rows_kept': int(len(unique_rows)),
        'train_duplicate_rows_removed': int(keep.sum() - len(unique_rows)),
        'train_conflicting_label_rows_removed': int(in_conflict.sum()),
        'test_rows': int(len(yte)), 'test_rows_seen_in_train': int(seen.sum()),
        'test_rows_seen_in_train_%': float(100 * seen.mean()),
        'missing_values_train': int(np.isnan(Xtr).sum()), 'missing_values_test': int(np.isnan(Xte).sum())}
    for k, v in summary.items():
        print(f'  {k:<40} {v:,.2f}' if isinstance(v, float) else f'  {k:<40} {v:,}')

    print('\nSaving cleaned arrays (this can take a minute) ...', flush=True)
    # unique_rows is sorted, so the kept rows stay in file / capture order (needed for block splits)
    np.savez(st.path('train_unique.npz'), X=Xtr[unique_rows], y=ytr[unique_rows], hash=htr[unique_rows],
             source_file=ftr[unique_rows], row_in_file=rtr[unique_rows])
    np.savez(st.path('test_all.npz'), X=Xte, y=yte, hash=hte, source_file=fte, row_in_file=rte, seen_in_train=seen)
    st.files += ['train_unique.npz', 'test_all.npz']
    st.save_json({'features': features, 'classes': classes, 'train_files': train_files,
                  'test_files': test_files, **summary}, 'prepared_meta.json')
    st.done(summary)


if __name__ == '__main__':
    main()
