"""STAGE 17 - TRAIN THE PROPOSED MODEL AND THE MEZINA & NURMI 2025 REFERENCE.

For every split seed (main split) and task:
  proposed CNN-GRU (settings chosen in stage 16), every task in settings.dl.tasks
  Mezina UNet++-LSTM (paper settings), the tasks of their paper (settings.dl.mezina_tasks)
Each model is trained twice, like the final XGBoost model of stage 14:
  1. on the TRAIN blocks, with early stopping on the VALIDATION blocks (validation macro-F1, patience
     settings.dl.early_stopping_patience; learning rate reduced on plateau). Gives the loss curves and the
     number of epochs.
  2. the FINAL model: refit on TRAIN + VALIDATION blocks for that number of epochs, replaying the same
     learning rates.
Every epoch draws settings.dl.samples_per_class_per_epoch windows per class (equal class representation).
Loss: cross-entropy (proposed), focal loss alpha 0.5, gamma 1.5 (Mezina, as in their paper).
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import torch

from ids.common import Stage, read_json, show
from ids.context import Data
from ids.dl import Rows, build, fit, model_bytes, n_parameters
from ids.windows import PoolWindows, capped_per_class, ends_per_class

NAMES = {'proposed': 'proposed CNN-GRU', 'mezina': 'Mezina UNet++-LSTM'}


def main():
    st = Stage(17, 'dl_train', ['Loss function; loss vs epochs (the deep-learning analogue of loss vs rounds)',
                                'Proposed model and the reproduced reference model, trained on the same blocks as XGBoost'])
    s, cfg = st.settings, st.settings['dl']
    d = Data(st, need_features=False)
    pw = PoolWindows(st, d)
    rows = Rows(pw.X, pw.run_start)
    best = read_json(st.needs(16, 'dl_tune') / 'best_proposed.json')
    pconf = {'window': best['window'], 'width': best['width'], 'dropout': best['dropout']}
    main_split = s['main_split']
    plan = [(seed, task, kind) for seed in s['split_seeds'] for task in cfg['tasks']
            for kind in ['proposed', 'mezina'] if kind == 'proposed' or task in cfg['mezina_tasks']]
    print(f'\nProposed model settings (stage 16): {pconf}; {len(plan)} model pairs to train', flush=True)

    records = []
    for seed, task, kind in plan:
        y, names = d.labels(pw.y, task)
        tr = pw.rows(main_split, seed, 'train')
        trv = pw.rows(main_split, seed, ['train', 'validation'])
        va = capped_per_class(pw.rows(main_split, seed, 'validation'), y, cfg['validation_windows_per_class'], seed)
        mid = f'{task}__seed{seed}__{kind}'
        print(f'\n===== {NAMES[kind]} | {task} | seed {seed}: {len(tr):,} training windows, {len(va):,} validation windows =====',
              flush=True)

        # 1. train only, early stopping
        m = build(kind, len(d.features), len(names), pconf)
        m.scaler.fit(pw.X[pw.rows(main_split, seed, 'train', full_only=False)])
        t0 = time.perf_counter()
        hist, best_epoch = fit(m, rows, y, ends_per_class(tr, y, len(names)), cfg, seed, val=(va, y[va]), names=names)
        secs_a = time.perf_counter() - t0
        hist = pd.DataFrame(hist)
        st.save_csv(hist, f'models/{mid}__history.csv')
        save(st, m, kind, names, d.features, f'models/{mid}__train_only.pt')
        b = hist[hist.epoch == best_epoch].iloc[0]

        # 2. final model: refit on train + validation for best_epoch epochs with the same learning rates
        print(f'  refit on train + validation: {len(trv):,} windows, {best_epoch} epochs', flush=True)
        m2 = build(kind, len(d.features), len(names), pconf)
        m2.scaler.fit(pw.X[pw.rows(main_split, seed, ['train', 'validation'], full_only=False)])
        t0 = time.perf_counter()
        hist2, _ = fit(m2, rows, y, ends_per_class(trv, y, len(names)), cfg, seed, epochs=best_epoch,
                       lr_by_epoch=hist.learning_rate.tolist())
        secs_b = time.perf_counter() - t0
        save(st, m2, kind, names, d.features, f'models/{mid}__train_validation.pt')
        records.append({'model_id': mid, 'task': task, 'seed': seed, 'model': NAMES[kind], 'kind': kind,
                        'window': m.window, 'parameters': n_parameters(m), 'model_bytes': model_bytes(m2),
                        'loss_function': 'focal (alpha 0.5, gamma 1.5)' if kind == 'mezina' else 'cross-entropy',
                        'best_epoch': best_epoch, 'epochs_run': len(hist), 'train_windows': len(tr),
                        'train_validation_windows': len(trv), 'validation_windows': len(va),
                        'best_validation_macro_f1': b.validation_macro_f1, 'best_validation_loss': b.validation_loss,
                        'train_loss_at_best': b.train_loss, 'final_refit_train_loss': hist2[-1]['train_loss'],
                        'seconds_per_epoch': hist.epoch_seconds.mean(), 'fit_seconds_train_only': secs_a,
                        'fit_seconds_refit': secs_b})
        print(f'  best validation macro-F1 {b.validation_macro_f1:.4f} at epoch {best_epoch}; '
              f'{n_parameters(m):,} parameters; {secs_a + secs_b:.0f}s', flush=True)
        del m, m2
        torch.cuda.empty_cache()

    table = pd.DataFrame(records)
    st.save_csv(table, 'models.csv')
    show(table[['model_id', 'parameters', 'best_epoch', 'best_validation_macro_f1', 'seconds_per_epoch']], 'Trained models')

    import matplotlib.pyplot as plt
    first = table[table.seed == s['split_seeds'][0]]
    fig, axes = plt.subplots(2, len(first), figsize=(4.2 * len(first), 7), squeeze=False)
    for i, r in enumerate(first.itertuples()):
        h = pd.read_csv(st.path(f'models/{r.model_id}__history.csv'))
        ax = axes[0, i]
        ax.plot(h.epoch, h.train_loss, label='train')
        ax.plot(h.epoch, h.validation_loss, label='validation')
        ax.axvline(r.best_epoch, color='gray', ls='--', lw=1)
        ax.set(title=f'{r.model}\n{r.task}', xlabel='epoch', ylabel=r.loss_function.split(' ')[0] + ' loss', yscale='log')
        ax.legend(fontsize=7)
        ax.grid(alpha=0.3)
        axes[1, i].plot(h.epoch, h.validation_macro_f1, color='tab:green')
        axes[1, i].axvline(r.best_epoch, color='gray', ls='--', lw=1)
        axes[1, i].set(xlabel='epoch', ylabel='validation macro-F1')
        axes[1, i].grid(alpha=0.3)
    st.save_fig(fig, 'loss_curves_first_seed.png')
    st.done({'models': len(table), 'proposed_settings': pconf})


def save(st, model, kind, names, features, filename):
    torch.save({'state_dict': model.state_dict(), 'kind': kind, 'config': model.config, 'n_features': len(features),
                'n_classes': len(names), 'class_names': names, 'features': list(features)}, st.path(filename))


if __name__ == '__main__':
    main()
