"""Diagnostic for run_05 stage 10: the 'natural' 19-class arm stopped at 8 rounds.
Retrain that exact arm (same rows, same params, same validation rows) WITHOUT early stopping, up to the
class_weight arm's 229 rounds, and score the official test at several round counts. Writes
runs/run_05/10_balance/natural_rounds_check.csv. Does not touch any other stage file."""
import sys
from pathlib import Path

ROOT = Path(r'E:\Thesis-Work-and-Thesis-GPT-Knowledge-Base\iomt_ids')
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from ids.common import Stage, read_json
from ids.context import Data
from ids.metrics import evaluate
from ids.models import xgb_model

st = Stage(10, 'balance')
s = st.settings
d = Data(st)
seed = s['split_seeds'][0]
best = read_json(st.needs(5, 'tune_cv') / 'best_params.json')
rng = np.random.default_rng(seed + 1)
tr = d.positions(d.main, seed, 'train')
vpos, tpos = d.positions(d.main, seed, 'validation'), d.positions(d.main, seed, 'test')
holdout_hashes = np.concatenate([d.hash[vpos], d.hash[tpos]])
holdout_blocks = np.unique(np.concatenate([d.block[vpos], d.block[tpos]]))
candidates = np.flatnonzero(~np.isin(d.train_all['hash'], holdout_hashes) & (d.unique_block >= 0)
                            & ~np.isin(d.unique_block, holdout_blocks))
natural_idx = np.sort(rng.choice(candidates, len(tr), replace=False))

task = 'attack_type'
params = {k: best[task][k] for k in s['xgboost_grid']}
yv, names = d.labels(d.y[vpos], task)
yt, _ = d.labels(d.y[tpos], task)
Xo, yo, _ = d.official_test(task)
X = d.train_all['X'][natural_idx]
y, _ = d.labels(d.train_all['y'][natural_idx], task)

s2 = dict(s, max_boost_rounds=229)
m = xgb_model(s2, params, len(names), early_stopping=False)
m.fit(X, y, eval_set=[(d.X[vpos], yv)], verbose=False)
vloss = m.evals_result()['validation_0']['mlogloss']
print('validation mlogloss: round 8 =', round(vloss[7], 5), ' min =', round(min(vloss), 5),
      'at round', int(np.argmin(vloss)) + 1, ' round 229 =', round(vloss[-1], 5), flush=True)

rows = []
for r in [8, 30, 60, 100, 150, 229]:
    for part, (Xe, ye) in {'internal_test': (d.X[tpos], yt), 'official_test': (Xo, yo)}.items():
        res, _, _ = evaluate(ye, m.predict_proba(Xe, iteration_range=(0, r)), names)
        rows.append({'task': task, 'strategy': 'natural (no early stopping)', 'rounds': r, 'partition': part,
                     'validation_mlogloss': vloss[r - 1],
                     **{k: res.get(k) for k in ['accuracy', 'balanced_accuracy', 'macro_f1', 'mcc',
                                                'benign_false_alarm_rate']}})
        print(f'  rounds {r:>3}  {part:<13} macro-F1 {res["macro_f1"]:.4f}', flush=True)
out = pd.DataFrame(rows)
out.to_csv(st.dir / 'natural_rounds_check.csv', index=False)
print('written', st.dir / 'natural_rounds_check.csv')
