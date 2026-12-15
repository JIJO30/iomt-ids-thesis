"""Minimal edge predictor: needs only numpy and xgboost (no pandas, no scikit-learn).

Usage (from inside an edge bundle folder):
    python edge_predict.py attack_type  path/to/features.csv
    python edge_predict.py binary       path/to/features.csv

The CSV must contain the same feature columns (same names and units) as the
training data; extra columns are ignored, the order does not matter.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import xgboost as xgb

HERE = Path(__file__).resolve().parent


def load(task):
    schema = json.loads((HERE / task / 'schema.json').read_text(encoding='utf-8'))
    booster = xgb.Booster()
    booster.load_model(str(HERE / task / 'model.ubj'))
    booster.set_param({'nthread': 1})
    return booster, schema


def read_csv(path, features):
    with open(path, encoding='utf-8') as f:
        header = [h.strip() for h in f.readline().split(',')]
    missing = [c for c in features if c not in header]
    if missing:
        raise SystemExit(f'CSV is missing feature columns: {missing}')
    cols = [header.index(c) for c in features]
    data = np.loadtxt(path, delimiter=',', skiprows=1, usecols=cols, dtype=np.float32, ndmin=2)
    data[~np.isfinite(data)] = np.nan
    return data


def predict(booster, schema, X):
    p = booster.inplace_predict(X)
    if p.ndim == 1:
        p = np.column_stack([1 - p, p])
    return [schema['class_names'][i] for i in p.argmax(1)], p.max(1)


if __name__ == '__main__':
    task, csv_path = sys.argv[1], sys.argv[2]
    booster, schema = load(task)
    X = read_csv(csv_path, schema['feature_columns'])
    t0 = time.perf_counter()
    labels, confidence = predict(booster, schema, X)
    ms = 1000 * (time.perf_counter() - t0)
    values, counts = np.unique(labels, return_counts=True)
    print(f'{len(labels):,} rows predicted in {ms:.1f} ms ({ms / max(len(labels), 1):.4f} ms per row, 1 thread)')
    for v, c in sorted(zip(values, counts), key=lambda t: -t[1]):
        print(f'  {v:<28} {c:>10,}')
