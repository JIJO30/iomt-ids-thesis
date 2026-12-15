"""Measure the RAM an edge predictor needs: run in a FRESH process so nothing else is loaded.

    python measure_memory.py xgboost  path/to/model.ubj  n_features
    python measure_memory.py sklearn  path/to/model.joblib n_features

Prints JSON: memory after importing the libraries, after loading the model, after predicting
one row and a 1,024-row batch (resident set size, MB). The model's own cost is the difference
between 'after_load' and 'after_imports'.
"""
import json
import sys

import psutil


def rss_mb():
    return psutil.Process().memory_info().rss / 2 ** 20


kind, path, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
start = rss_mb()
import numpy as np  # noqa: E402

if kind == 'xgboost':
    import xgboost as xgb
    imported = rss_mb()
    model = xgb.Booster()
    model.load_model(path)
    model.set_param({'nthread': 1})
    predict = model.inplace_predict
else:
    import joblib
    import sklearn  # noqa: F401
    imported = rss_mb()
    model = joblib.load(path)
    predict = model.predict
loaded = rss_mb()
X = np.random.default_rng(0).random((1024, n), dtype=np.float32)
predict(X[:1])
one = rss_mb()
predict(X)
batch = rss_mb()
print(json.dumps({'python_start_MB': start, 'after_imports_MB': imported, 'after_load_MB': loaded,
                  'after_1_row_MB': one, 'after_1024_rows_MB': batch,
                  'model_load_cost_MB': loaded - imported, 'peak_total_MB': max(loaded, one, batch)}))
