"""STAGE 1 - INSPECT THE RAW DATA (nothing is trained or changed).

What it does
  1. Lists every official TRAIN and TEST CSV and the label taken from its file name.
  2. Counts the rows of every file and every class (the real class imbalance).
  3. Checks that every file has the same 45 columns.
  4. On a small sample per file: data types, missing / infinite values, constant columns,
     and basic statistics of each feature.

Why: before any modelling you must know how big and how imbalanced the data is.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, show
from ids.data import label_from_filename, list_files, read_feature_columns


def count_rows(path):
    with open(path, 'rb') as f:
        lines = sum(chunk.count(b'\n') for chunk in iter(lambda: f.read(1 << 24), b''))
    return lines - 1                                     # minus header


def main():
    st = Stage(1, 'inspect', ['What is the data and how imbalanced is it (needed for split, stratification, balancing)'])
    cfg = st.data_cfg
    features = read_feature_columns(cfg)
    print(f'\nDataset: {cfg["name"]}\nFolder : {cfg["path"]}\nFeatures ({len(features)}): {", ".join(features)}')

    rows, samples = [], []
    for part in ['train', 'test']:
        for f in list_files(cfg, part):
            cols = list(pd.read_csv(f, nrows=0).columns)
            n = count_rows(f)
            rows.append({'part': part, 'file': Path(f).name, 'label': label_from_filename(cfg, f),
                         'rows': n, 'same_columns': [c for c in cols if c not in cfg.get('drop_columns', [])] == features})
            s = pd.read_csv(f, nrows=2000, low_memory=False)
            s['label'] = label_from_filename(cfg, f)
            samples.append(s)
            print(f'  counted {part:<5} {Path(f).name:<45} {n:>10,} rows', flush=True)
    files = pd.DataFrame(rows)
    st.save_csv(files, 'files.csv')
    if not files.same_columns.all():
        print('WARNING: some files have different columns:', files[~files.same_columns].file.tolist())

    per_class = files.pivot_table(index='label', columns='part', values='rows', aggfunc='sum').fillna(0).astype(int)
    per_class['train_share_%'] = 100 * per_class['train'] / per_class['train'].sum()
    per_class['test_share_%'] = 100 * per_class['test'] / per_class['test'].sum()
    per_class['category'] = [cfg['categories'][c] for c in per_class.index]
    per_class = per_class.sort_values('train', ascending=False)
    st.save_csv(per_class, 'rows_per_class.csv', index=True)
    show(per_class, 'Rows per class (official files)')
    biggest, smallest = per_class['train'].max(), per_class['train'].min()
    print(f'Imbalance: largest train class has {biggest:,} rows, smallest {smallest:,} -> ratio {biggest / smallest:,.0f} : 1')

    sample = pd.concat(samples, ignore_index=True)
    num = sample[features].apply(pd.to_numeric, errors='coerce')
    quality = pd.DataFrame({
        'dtype_in_file': sample[features].dtypes.astype(str),
        'missing_in_sample': num.isna().sum(),
        'infinite_in_sample': np.isinf(num.to_numpy(float)).sum(0),
        'distinct_values_in_sample': num.nunique(),
        'min': num.min(), 'median': num.median(), 'max': num.max()})
    st.save_csv(quality, 'feature_quality_sample.csv', index=True)
    show(quality, f'Feature quality on a sample ({len(sample):,} rows: first 2,000 of every file)')
    constant = quality.index[quality.distinct_values_in_sample <= 1].tolist()
    print('Constant in the sample (carry no information there):', constant or 'none')

    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 6))
    per_class['train'].sort_values().plot.barh(ax=ax, log=True, color='#4C72B0')
    ax.set(xlabel='Rows in official TRAIN files (log scale)', title='CICIoMT2024 class sizes')
    st.save_fig(fig, 'class_sizes.png')

    st.done({'train_rows': int(per_class['train'].sum()), 'test_rows': int(per_class['test'].sum()),
             'classes': len(per_class), 'features': len(features), 'imbalance_ratio': float(biggest / smallest)})


if __name__ == '__main__':
    main()
