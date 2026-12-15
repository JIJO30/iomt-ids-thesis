"""STAGE 18 - PROPOSED MODEL vs BASELINE vs REFERENCE, ON THE OFFICIAL TEST.

Every row of the official test files is classified (1.6 M rows, all kept). A window model sees the row
and the flows recorded just before it in the same file (padded with the file's first row at the start).
Compared, for every split seed:
  xgboost (final), one flow          - the baseline of stage 14 (refit on train + validation)
  xgboost (final), mean of k flows    - the SAME baseline, its probabilities averaged over the same causal
                                        window as the proposed model. A fair check: any gain of the proposed
                                        model beyond this comes from learning across flows, not only from
                                        seeing several flows of a single-class capture.
  proposed CNN-GRU, train only / final (train + validation)
  Mezina UNet++-LSTM, train only / final (reference, one flow, paper settings)
Also scored on the internal TEST blocks (raw rows, the same causal windows).
Statistics as for the baseline: mean and std over seeds with a t-interval, bootstrap 95% intervals and
McNemar tests on the first seed, per-class F1. Edge: parameters, size, one-thread CPU latency per window.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import torch

from ids.common import Stage, read_json, show
from ids.context import Data
from ids.dl import DEVICE, Rows, build, cpu_latency, model_bytes, n_parameters, predict
from ids.metrics import evaluate
from ids.models import booster_proba, load_booster
from ids.stats import bootstrap_cm, mcnemar, seed_interval
from ids.windows import PoolWindows, run_starts, windowed_mean

SCORES = ['macro_f1', 'mcc', 'accuracy', 'balanced_accuracy', 'benign_false_alarm_rate', 'attack_detection_rate']
LABELS = {('proposed', 'train_only'): 'proposed CNN-GRU, train only',
          ('proposed', 'train_validation'): 'proposed CNN-GRU (final)',
          ('mezina', 'train_only'): 'Mezina UNet++-LSTM, train only',
          ('mezina', 'train_validation'): 'Mezina UNet++-LSTM (final)'}


def load_model(path):
    ck = torch.load(path, map_location=DEVICE, weights_only=False)
    m = build(ck['kind'], ck['n_features'], ck['n_classes'], ck['config'])
    m.load_state_dict(ck['state_dict'])
    return m.to(DEVICE).eval()


def main():
    st = Stage(18, 'dl_evaluate', ['Proposed model vs the XGBoost baseline and the reproduced reference model',
                                   'Confusion matrix / per-class results; is the difference significant?',
                                   'Light weight and edge deployable: parameters, size, CPU latency'])
    s, cfg = st.settings, st.settings['dl']
    d = Data(st, need_features=False)
    pw = PoolWindows(st, d)
    trained, final = st.needs(17, 'dl_train'), st.needs(14, 'final_model')
    best = read_json(st.needs(16, 'dl_tune') / 'best_proposed.json')
    k = int(best['window'])
    seeds, main_split = s['split_seeds'], s['main_split']
    xgb_one, xgb_win = 'xgboost (final), one flow', f'xgboost (final), mean of {k} flows'
    proposed_final, mezina_final = LABELS['proposed', 'train_validation'], LABELS['mezina', 'train_validation']

    test_rs = run_starts(d.test['source_file'], positions=d.test['row_in_file'])
    official_ends = np.arange(len(test_rs))
    official = Rows(d.test['X'], test_rs)
    pool = Rows(pw.X, pw.run_start)

    out, per_class, ci_rows, mc_rows = [], [], [], []
    for seed in seeds:
        internal = pw.rows(main_split, seed, 'test', full_only=False)
        for task in cfg['tasks']:
            yo, names = d.labels(d.test['y'], task)
            yi, _ = d.labels(pw.y[internal], task)
            b = names.index('Benign')
            print(f'\n===== {task}, seed {seed} =====', flush=True)
            variants = {}
            booster = load_booster(final / 'models' / f'{task}__seed{seed}__xgboost_train_validation' / 'model.ubj', s['n_jobs'])
            po = booster_proba(booster, d.test['X']).astype(np.float32)
            pp = booster_proba(booster, pw.X).astype(np.float32)
            variants[xgb_one] = (po, pp[internal])
            variants[xgb_win] = (windowed_mean(po, official_ends, test_rs, k), windowed_mean(pp, internal, pw.run_start, k))
            del pp
            for (kind, variant), label in LABELS.items():
                path = trained / 'models' / f'{task}__seed{seed}__{kind}__{variant}.pt'
                if path.exists():
                    m = load_model(path)
                    batch = cfg['inference_batch'] if kind == 'proposed' else cfg['mezina_inference_batch']
                    variants[label] = (predict(m, official, official_ends, batch), predict(m, pool, internal, batch))
                    del m
                    torch.cuda.empty_cache()
            preds = {}
            for name, (p_off, p_int) in variants.items():
                ov, pc, cm = evaluate(yo, p_off, names)
                it, _, _ = evaluate(yi, p_int, names)
                out.append({'task': task, 'seed': seed, 'model': name, **{key: ov[key] for key in SCORES},
                            'internal_test_macro_f1': it['macro_f1']})
                print(f'  {name:<34} official macro-F1 {ov["macro_f1"]:.4f}  MCC {ov["mcc"]:.4f}  '
                      f'false alarms {ov["benign_false_alarm_rate"]:.4f}  internal test macro-F1 {it["macro_f1"]:.4f}', flush=True)
                if seed == seeds[0]:
                    preds[name] = p_off.argmax(1)
                    per_class.append(pc[['label', 'support', 'precision', 'recall', 'f1']].assign(task=task, model=name))
                    ci, _ = bootstrap_cm(cm, s['statistics']['bootstrap'], seed, b)
                    ci_rows.append(ci[ci.metric.isin(SCORES)].assign(task=task, model=name))
                    pd.DataFrame(cm, index=names, columns=names).to_csv(
                        st.path(f'confusion/{task}__{name.replace(" ", "_").replace(",", "")}.csv'))
            if seed == seeds[0]:
                for other in [xgb_one, xgb_win, mezina_final, LABELS['proposed', 'train_only']]:
                    if other in preds and proposed_final in preds:
                        mc_rows.append({'task': task, 'model_A': proposed_final, 'model_B': other,
                                        **mcnemar(preds[proposed_final] == yo, preds[other] == yo)})
            del variants

    by_seed = pd.DataFrame(out)
    st.save_csv(by_seed, 'comparison_by_seed.csv')
    summary = []
    for (task, model), g in by_seed.groupby(['task', 'model'], sort=False):
        r = {'task': task, 'model': model, 'seeds': len(g)}
        for key in SCORES + ['internal_test_macro_f1']:
            r[f'{key}_mean'], r[f'{key}_std'] = g[key].mean(), g[key].std()
        si = seed_interval(g.macro_f1)
        r['macro_f1_seed_ci95_low'], r['macro_f1_seed_ci95_high'] = si['ci95_low'], si['ci95_high']
        summary.append(r)
    summary = pd.DataFrame(summary)
    st.save_csv(summary, 'comparison_summary.csv')
    show(summary[['task', 'model', 'macro_f1_mean', 'macro_f1_std', 'mcc_mean', 'benign_false_alarm_rate_mean',
                  'internal_test_macro_f1_mean']], 'Official test, mean and std over split seeds')
    st.save_csv(pd.concat(ci_rows)[['task', 'model', 'metric', 'value', 'ci95_low', 'ci95_high']], 'bootstrap_ci_first_seed.csv')
    mc = pd.DataFrame(mc_rows)
    st.save_csv(mc, 'mcnemar_first_seed.csv')
    show(mc[['task', 'model_A', 'model_B', 'only_A_correct', 'only_B_correct', 'accuracy_A_minus_B_pp', 'p_value']],
         f'McNemar tests on the official test (seed {seeds[0]})')
    pcf = pd.concat(per_class)
    st.save_csv(pcf, 'per_class_first_seed.csv')
    wide = pcf.pivot_table(index=['task', 'label'], columns='model', values='f1', sort=False).reset_index()
    st.save_csv(wide, 'per_class_f1_first_seed_wide.csv')
    show(wide[wide.task == cfg['tasks'][-1]], f'{cfg["tasks"][-1]}: per-class F1 (seed {seeds[0]})')

    # edge: size and one-thread CPU latency of the final models (first seed)
    edge = []
    for kind in ['proposed', 'mezina']:
        for task in cfg['tasks']:
            path = trained / 'models' / f'{task}__seed{seeds[0]}__{kind}__train_validation.pt'
            if path.exists():
                m = load_model(path)
                edge.append({'task': task, 'model': LABELS[kind, 'train_validation'], 'window': m.window,
                             'parameters': n_parameters(m), 'size_KB': model_bytes(m) / 1024,
                             **cpu_latency(m, len(d.features), cfg['latency_repeats'])})
    xe = st.run_dir / '11_edge' / 'edge_comparison.csv'
    if xe.exists():
        x = pd.read_csv(xe)
        x = x[x.model == 'xgboost (main)']
        for r in x.itertuples():
            edge.append({'task': r.task, 'model': 'xgboost (main), stage 11', 'window': 1, 'parameters': r.leaves,
                         'size_KB': r.size_KB, 'latency_median_ms': r.latency_median_ms, 'latency_p95_ms': r.latency_p95_ms,
                         'throughput_windows_per_s_1_thread': np.nan})
    edge = pd.DataFrame(edge)
    st.save_csv(edge, 'edge_comparison.csv')
    show(edge, 'Size and one-thread CPU latency per window (XGBoost: parameters = leaves)')

    import matplotlib.pyplot as plt
    models = list(dict.fromkeys(by_seed.model))
    fig, axes = plt.subplots(1, len(cfg['tasks']), figsize=(5.5 * len(cfg['tasks']), 4.5), squeeze=False)
    for ax, task in zip(axes[0], cfg['tasks']):
        t = by_seed[by_seed.task == task]
        present = [m for m in models if m in set(t.model)]
        for i, name in enumerate(present):
            v = t[t.model == name].macro_f1
            color = 'tab:blue' if name.startswith('xgboost') else 'tab:red' if name.startswith('proposed') else 'tab:gray'
            ax.plot([i] * len(v), v, 'o', color=color, alpha=0.7)
            ax.hlines(v.mean(), i - 0.25, i + 0.25, color='black')
        ax.set_xticks(range(len(present)), [p.replace(', ', '\n').replace(' (final)', '\n(final)') for p in present],
                      fontsize=6, rotation=0)
        ax.set(title=task, ylabel='official-test macro-F1 (dots = seeds)')
        ax.grid(alpha=0.3, axis='y')
    st.save_fig(fig, 'comparison.png')
    st.done({task: {m: round(float(summary[(summary.task == task) & (summary.model == m)].macro_f1_mean.iloc[0]), 4)
                    for m in summary[summary.task == task].model} for task in cfg['tasks']})


if __name__ == '__main__':
    main()
