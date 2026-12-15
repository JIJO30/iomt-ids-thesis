"""STAGE 16 - TUNE THE PROPOSED MODEL (window length and width).

The proposed CNN-GRU is tried with every combination in settings.dl.proposed_grid:
    window - how many consecutive flows it sees (1 = the flow alone, no time context)
    width  - size of the embedding, the convolution and the GRU (32 or 64; the model size grows with it)
Each setting is trained on the TRAIN blocks of the main split (first seed) and scored on the VALIDATION
blocks (macro-F1, the same rows for every window length). Training stops when validation macro-F1 has
not improved for early_stopping_patience epochs; the best epoch is kept.
Selection: the highest validation macro-F1; settings within cv.tie_tolerance (0.2 percentage points) count
as a tie, and the tie goes to the fewest parameters, then the shortest window (lightweight goal).
Comparing window 1 with longer windows answers whether time context helps at all.
The Mezina & Nurmi 2025 reference model is not tuned: it is rebuilt with the settings of the paper.
The official test files and the TEST blocks are not touched here.
"""
import itertools
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from ids.common import Stage, show
from ids.context import Data
from ids.dl import Rows, build, fit, n_parameters
from ids.windows import PoolWindows, capped_per_class, ends_per_class


def main():
    st = Stage(16, 'dl_tune', ['Hyperparameters of the proposed model and how they are tuned',
                               'Does time context (several consecutive flows) help?'])
    s, cfg = st.settings, st.settings['dl']
    d = Data(st, need_features=False)
    pw = PoolWindows(st, d)
    seed, task, main_split = s['split_seeds'][0], cfg['tune_task'], s['main_split']
    y, names = d.labels(pw.y, task)
    tr = pw.rows(main_split, seed, 'train')
    va = capped_per_class(pw.rows(main_split, seed, 'validation'), y, cfg['validation_windows_per_class'], seed)
    rows = Rows(pw.X, pw.run_start)
    train_X = pw.X[pw.rows(main_split, seed, 'train', full_only=False)]
    keys = [k for k in cfg['proposed_grid'] if not k.startswith('_')]
    grid = [dict(zip(keys, v)) for v in itertools.product(*(cfg['proposed_grid'][k] for k in keys))]
    print(f'\n{task}: {len(tr):,} training windows, {len(va):,} validation windows, {len(grid)} settings '
          f'({cfg["samples_per_class_per_epoch"]:,} windows per class per epoch)', flush=True)

    records, histories = [], []
    for ci, config in enumerate(grid):
        model = build('proposed', len(d.features), len(names), {**config, 'dropout': cfg['dropout']})
        model.scaler.fit(train_X)
        print(f'\n  setting {ci + 1}/{len(grid)} {config}: {n_parameters(model):,} parameters', flush=True)
        t0 = time.perf_counter()
        hist, best_epoch = fit(model, rows, y, ends_per_class(tr, y, len(names)), cfg, seed, val=(va, y[va]), names=names)
        h = pd.DataFrame(hist).assign(config=ci, **config)
        histories.append(h)
        best = h[h.epoch == best_epoch].iloc[0]
        records.append({'config': ci, **config, 'parameters': n_parameters(model),
                        'validation_macro_f1': best.validation_macro_f1, 'validation_loss': best.validation_loss,
                        'train_loss': best.train_loss, 'best_epoch': best_epoch, 'epochs_run': len(h),
                        'seconds': time.perf_counter() - t0})
        print(f'  -> best validation macro-F1 {best.validation_macro_f1:.4f} at epoch {best_epoch}', flush=True)

    table = pd.DataFrame(records)
    st.save_csv(table, 'tuning_results.csv')
    st.save_csv(pd.concat(histories), 'tuning_history.csv')
    top = table.validation_macro_f1.max()
    near = table[table.validation_macro_f1 >= top - s['cv']['tie_tolerance']].sort_values(['parameters', 'window'])
    chosen = near.iloc[0]
    best = {**{k: int(chosen[k]) for k in keys},
            'dropout': cfg['dropout'], 'validation_macro_f1': float(chosen.validation_macro_f1),
            'parameters': int(chosen.parameters), 'tuned_on': task, 'tied_settings': len(near)}
    show(table.sort_values('validation_macro_f1', ascending=False), f'{task}: validation results, best first')
    print(f'\n{len(near)} setting(s) within {s["cv"]["tie_tolerance"]} of the best ({top:.4f}) -> chosen: {best}')
    st.save_json(best, 'best_proposed.json')

    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    for w, g in table.groupby('width'):
        axes[0].plot(g.window, g.validation_macro_f1, 'o-', label=f'width {w}')
    axes[0].set(xlabel='window (consecutive flows)', ylabel='validation macro-F1', title=f'{task}: effect of the window length',
                xscale='log', xticks=sorted(table.window.unique()))
    axes[0].set_xticklabels(sorted(table.window.unique()))
    axes[0].legend()
    axes[0].grid(alpha=0.3)
    for h in histories:
        axes[1].plot(h.epoch, h.validation_macro_f1, lw=1, label=f'w{h.window.iloc[0]} x{h.width.iloc[0]}')
    axes[1].set(xlabel='epoch', ylabel='validation macro-F1', title='Validation macro-F1 per epoch')
    axes[1].legend(fontsize=7, ncol=2)
    axes[1].grid(alpha=0.3)
    st.save_fig(fig, 'tuning.png')
    st.done(best)


if __name__ == '__main__':
    main()
