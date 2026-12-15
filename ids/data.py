"""Reading the dataset, building labels for each task, and finding duplicate rows."""
import glob
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd


# ----------------------------------------------------------------------------
# Files and labels
# ----------------------------------------------------------------------------
def list_files(cfg, part):
    """Return the CSV files of the 'train' or 'test' part, sorted by name."""
    files = sorted(glob.glob(os.path.join(cfg['path'], cfg[f'{part}_glob'])))
    if not files:
        raise SystemExit(f'No {part} files found with {cfg[f"{part}_glob"]} in {cfg["path"]}')
    return files


def label_from_filename(cfg, filename):
    """'TCP_IP-DDoS-ICMP3_train.pcap.csv' -> 'TCP_IP-DDoS-ICMP' (numbered file parts share one label)."""
    m = re.match(cfg['label_from_filename_regex'], Path(filename).name)
    if not m:
        raise ValueError(f'Cannot read a label from file name {filename}')
    return m.group('label')


def read_feature_columns(cfg):
    first = list_files(cfg, 'train')[0]
    cols = list(pd.read_csv(first, nrows=0).columns)
    return [c for c in cols if c not in cfg.get('drop_columns', [])]


def read_part(cfg, part, features, classes, chunk_rows=500_000, verbose=True):
    """Read every CSV of one part into float32 features X and integer labels y.

    Infinite values are turned into NaN (XGBoost handles NaN as 'missing').
    Returns X, y, file_index (which file each row came from), row_in_file (0-based position of the
    row inside its file; rows are in capture order), files.
    """
    files = list_files(cfg, part)
    class_id = {c: i for i, c in enumerate(classes)}
    Xs, ys, fs, rs = [], [], [], []
    for k, f in enumerate(files):
        label = label_from_filename(cfg, f)
        rows = 0
        for chunk in pd.read_csv(f, chunksize=chunk_rows, low_memory=False):
            X = np.array(chunk.reindex(columns=features).apply(pd.to_numeric, errors='coerce'),
                         dtype=np.float32, copy=True)            # writable copy (pandas 3 is copy-on-write)
            X[~np.isfinite(X)] = np.nan
            Xs.append(X)
            ys.append(np.full(len(X), class_id[label], np.int16))
            fs.append(np.full(len(X), k, np.int16))
            rs.append(np.arange(rows, rows + len(X), dtype=np.int32))
            rows += len(X)
        if verbose:
            print(f'  {part} {k + 1:>2}/{len(files)}  {Path(f).name:<45} {label:<26} {rows:>10,} rows', flush=True)
    return np.concatenate(Xs), np.concatenate(ys), np.concatenate(fs), np.concatenate(rs), files


# ----------------------------------------------------------------------------
# Task labels
# ----------------------------------------------------------------------------
def category_names(cfg):
    names = []
    for c in cfg['categories'].values():
        if c not in names:
            names.append(c)
    return names


def task_labels(y_attack, task, classes, cfg):
    """Convert 19-class attack labels into the labels of a task.

    binary      -> 0 = Benign, 1 = Attack
    category    -> 6 attack families
    attack_type -> the 19 exact labels (unchanged)
    """
    y_attack = np.asarray(y_attack)
    if task == 'attack_type':
        return y_attack.astype(np.int32), list(classes)
    if task == 'binary':
        benign = classes.index(cfg['benign_label'])
        return (y_attack != benign).astype(np.int32), ['Benign', 'Attack']
    if task == 'category':
        names = category_names(cfg)
        lookup = np.array([names.index(cfg['categories'][c]) for c in classes], np.int32)
        return lookup[y_attack], names
    raise ValueError(task)


# ----------------------------------------------------------------------------
# Duplicate detection
# ----------------------------------------------------------------------------
def row_hash(X):
    """64-bit fingerprint of each row's exact feature values (FNV-1a over float32 bits).

    Two rows get the same fingerprint when every feature value is identical.
    """
    X = np.ascontiguousarray(X, dtype=np.float32) + np.float32(0.0)   # turns -0.0 into 0.0
    X[np.isnan(X)] = np.nan                                           # one NaN bit pattern
    bits = X.view(np.uint32)
    h = np.full(len(X), 14695981039346656037, dtype=np.uint64)
    prime = np.uint64(1099511628211)
    with np.errstate(over='ignore'):
        for j in range(bits.shape[1]):
            h ^= bits[:, j].astype(np.uint64)
            h *= prime
    return h


# ----------------------------------------------------------------------------
# Cached arrays written by stage 2
# ----------------------------------------------------------------------------
def load_prepared(stage):
    """Load the cleaned arrays saved by stage 2 (prepare)."""
    folder = stage.needs(2, 'prepare')
    from .common import read_json
    meta = read_json(folder / 'prepared_meta.json')
    with np.load(folder / 'train_unique.npz') as a:
        train = {k: a[k] for k in a.files}
    with np.load(folder / 'test_all.npz') as a:
        test = {k: a[k] for k in a.files}
    return meta, train, test
