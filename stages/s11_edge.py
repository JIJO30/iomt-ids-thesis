"""STAGE 10 - LIGHTWEIGHT / EDGE-DEPLOYABILITY MEASUREMENTS.

For the main XGBoost models and a set of small comparison models it measures, on ONE CPU thread
(an edge device usually has few cores):
  model size on disk, RAM needed to load it (measured in a fresh process),
  single-row prediction latency (median and 95th percentile),
  batch throughput (rows per second), and accuracy / macro-F1 on the official test.
  For the XGBoost models also: latency per row for several batch sizes and thread counts
  (settings.edge.batch_sizes / thread_counts) and the model complexity (trees, leaves, depth).
The small comparison models (decision tree, random forest, logistic regression, MLP) are NOT
baselines; they are the evidence for choosing XGBoost as the single baseline.
All models use the same class weighting as the main model (settings.class_weighting).
It also writes an edge bundle (model + schema + a predictor needing only numpy + xgboost).

Note: this is measured on this PC. A real edge claim needs the same script on the target
device (e.g. Raspberry Pi); the bundle is made for exactly that.
"""
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from ids.common import ROOT, Stage, read_json, show, task_list, write_json
from ids.context import Data
from ids.metrics import evaluate
from ids.models import balanced_weights, booster_proba, load_booster, sklearn_model


def timing(predict_one, predict_batch, X, repeats, batch_size, rng):
    rows = X[rng.integers(0, len(X), repeats)]
    for i in range(10):
        predict_one(rows[i:i + 1])                      # warm-up
    t = []
    for i in range(repeats):
        t0 = time.perf_counter()
        predict_one(rows[i:i + 1])
        t.append(time.perf_counter() - t0)
    batch = X[rng.integers(0, len(X), batch_size)]
    t0 = time.perf_counter()
    for _ in range(20):
        predict_batch(batch)
    per_sec = 20 * batch_size / (time.perf_counter() - t0)
    t = np.array(t) * 1000
    return {'latency_median_ms': float(np.median(t)), 'latency_p95_ms': float(np.percentile(t, 95)),
            'throughput_rows_per_s': float(per_sec)}


def memory(kind, path, n_features):
    """RAM needed in a fresh process (see edge/measure_memory.py)."""
    import json
    import subprocess
    out = subprocess.run([sys.executable, str(ROOT / 'edge' / 'measure_memory.py'), kind, str(path), str(n_features)],
                         capture_output=True, text=True)
    if out.returncode:
        print('   memory measurement failed:', out.stderr.strip().splitlines()[-1:])
        return {}
    m = json.loads(out.stdout)
    return {'model_RAM_MB': round(m['model_load_cost_MB'], 2), 'process_peak_RAM_MB': round(m['peak_total_MB'], 1)}


def main():
    st = Stage(11, 'edge', ['It should be light weight', 'It should be edge deployable (prime concern)'])
    s, e = st.settings, st.settings['edge']
    d = Data(st)
    seed = s['split_seeds'][0]
    rng = np.random.default_rng(seed)
    trained = st.needs(6, 'train')
    rows, sweep = [], []
    bundle = st.path('edge_bundle')
    for task in task_list(s):
        Xo, yo, names = d.official_test(task)
        # main XGBoost model
        mid = f'{task}__{d.main}__seed{seed}__all'
        meta = read_json(trained / 'models' / mid / 'meta.json')
        booster = load_booster(trained / 'models' / mid / 'model.ubj', n_jobs=e['threads'])
        res, _, _ = evaluate(yo, booster_proba(booster, Xo), names)
        tm = timing(lambda x: booster.inplace_predict(x), lambda x: booster.inplace_predict(x), Xo,
                    e['latency_repeats'], e['batch_size'], rng)
        mem = memory('xgboost', trained / 'models' / mid / 'model.ubj', len(meta['features']))
        rows.append({'task': task, 'model': 'xgboost (main)', 'size_KB': meta['model_bytes'] / 1024,
                     'trees': meta['trees'], 'leaves': meta.get('leaves'), 'max_tree_depth': meta.get('max_tree_depth'),
                     'comparisons_per_row_upper_bound': meta.get('comparisons_per_row_upper_bound'),
                     **tm, **mem, 'official_accuracy': res['accuracy'], 'official_macro_f1': res['macro_f1'],
                     'official_mcc': res['mcc'], 'fit_seconds': meta.get('fit_seconds')})
        for threads in e.get('thread_counts', [e['threads']]):
            b2 = load_booster(trained / 'models' / mid / 'model.ubj', n_jobs=threads)
            for bs in e.get('batch_sizes', [1]):
                batch = Xo[rng.integers(0, len(Xo), bs)]
                reps = max(5, min(e['latency_repeats'], 20000 // bs))
                for _ in range(3):
                    b2.inplace_predict(batch)
                t0 = time.perf_counter()
                for _ in range(reps):
                    b2.inplace_predict(batch)
                per_call = (time.perf_counter() - t0) / reps
                sweep.append({'task': task, 'threads': threads, 'batch_size': bs, 'ms_per_call': 1000 * per_call,
                              'ms_per_row': 1000 * per_call / bs, 'rows_per_s': bs / per_call})
        (bundle / task).mkdir(parents=True, exist_ok=True)
        shutil.copy(trained / 'models' / mid / 'model.ubj', bundle / task / 'model.ubj')
        write_json(bundle / task / 'schema.json', {'task': task, 'feature_columns': meta['features'],
                                                    'class_names': meta['class_names']})
        print(f'  {task:<11} xgboost: {meta["model_bytes"] / 1024:.0f} KB, {tm["latency_median_ms"]:.3f} ms/row', flush=True)

        if task == 'category' or not e['light_models']:
            continue
        Xtr, ytr, _ = d.part(d.main, seed, 'train', task)
        balanced = s['class_weighting']['main_model'] == 'balanced'
        for name in e['light_models']:
            m = sklearn_model(name, seed, class_weight='balanced' if balanced else None)
            t0 = time.perf_counter()
            if balanced and name == 'mlp_small':
                try:      # equal class influence through sample weights (MLP has no class_weight option)
                    m.fit(Xtr, ytr, mlpclassifier__sample_weight=balanced_weights(ytr))
                except TypeError:
                    print('   (this scikit-learn MLP cannot take sample weights: trained unweighted)')
                    m.fit(Xtr, ytr)
            else:
                m.fit(Xtr, ytr)
            fit_s = time.perf_counter() - t0
            if hasattr(m[-1], 'n_jobs'):
                m[-1].n_jobs = e['threads']
            path = st.path(f'light_models/{task}_{name}.joblib')
            joblib.dump(m, path)
            with threadpool_limits(e['threads']):
                res, _, _ = evaluate(yo, m.predict_proba(Xo), names)
                tm = timing(m.predict, m.predict, Xo, e['latency_repeats'], e['batch_size'], rng)
            mem = memory('sklearn', path, Xtr.shape[1])
            rows.append({'task': task, 'model': name, 'size_KB': path.stat().st_size / 1024, 'trees': None, **tm, **mem,
                         'official_accuracy': res['accuracy'], 'official_macro_f1': res['macro_f1'], 'fit_seconds': fit_s})
            print(f'  {task:<11} {name}: {path.stat().st_size / 1024:.0f} KB, {tm["latency_median_ms"]:.3f} ms/row, '
                  f'macro-F1 {res["macro_f1"]:.4f}', flush=True)
    shutil.copy(ROOT / 'edge' / 'edge_predict.py', bundle / 'edge_predict.py')
    shutil.copy(ROOT / 'edge' / 'measure_memory.py', bundle / 'measure_memory.py')
    st.files.append('edge_bundle/')

    table = pd.DataFrame(rows)
    st.save_csv(table, 'edge_comparison.csv')
    show(table.drop(columns=['fit_seconds'], errors='ignore'), f'Edge comparison ({e["threads"]} thread, this PC)')
    sweep = pd.DataFrame(sweep)
    st.save_csv(sweep, 'xgboost_latency_by_batch_and_threads.csv')
    show(sweep, 'Main XGBoost models: latency by batch size and thread count (this PC)')

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for ax, task in zip(axes, ['binary', 'attack_type']):
        t = table[table.task == task]
        ax.scatter(t.size_KB, t.official_macro_f1, s=60)
        for r in t.itertuples():
            ax.annotate(f'{r.model}\n{r.latency_median_ms:.2f} ms', (r.size_KB, r.official_macro_f1), fontsize=7)
        ax.set(xscale='log', xlabel='model size (KB, log)', ylabel='official-test macro-F1', title=task)
        ax.grid(alpha=0.3)
    st.save_fig(fig, 'size_vs_accuracy.png')
    st.done()


if __name__ == '__main__':
    main()
