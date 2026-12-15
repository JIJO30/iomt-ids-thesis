"""STAGE 6 - TRAIN THE FINAL MODELS AND DRAW LOSS vs BOOSTING ROUNDS.

For each task (binary, 6-class category, 19-class attack type) it trains XGBoost with the
hyperparameters chosen by cross-validation in stage 5, in four set-ups:
    70_15_15 + all features            (main model)
    70_15_15 + correlation_reduced     (effect of feature reduction)
    70_20_10 + all features            (effect of the split)
    two_way  + all features            (2-way protocol: trained on 85%, rounds taken from CV)

Loss function: log loss (binary) / multi-class log loss (6 and 19 classes), i.e. cross-entropy.
It is computed on TRAIN and VALIDATION after every boosting round. Training stops when the
validation loss has not improved for `early_stopping_rounds` rounds; only the best rounds are kept.
A widening gap between the two curves would indicate overfitting.

Class weighting (settings.class_weighting.main_model = balanced): every class has the same total
weight, so each class is equally represented without discarding or copying rows. The weights apply to
the TRAINING rows only. The plotted losses and early stopping use the ordinary (unweighted) log loss:
a weighted validation loss is dominated by a few hundred heavily weighted rare-class rows, becomes noisy
and stopped training far too early in run_02 (about 130 instead of about 390 rounds for 19 classes).
The split comparison is repeated for every seed in settings.split_seeds.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from ids.common import Stage, read_json, show
from ids.context import Data
from ids.metrics import loss_figure
from ids.models import best_rounds, main_weights, trimmed_booster, xgb_model


def plan(settings):
    tasks = [t for t in settings['tasks'] if not t.startswith('_')]
    runs = []
    for i, seed in enumerate(settings['split_seeds']):
        for task in tasks:
            runs += [(task, '70_15_15', seed, 'all'), (task, '70_20_10', seed, 'all'), (task, 'two_way', seed, 'all')]
            if i == 0:                                     # feature-set comparison on the first seed
                runs.append((task, '70_15_15', seed, 'correlation_reduced'))
    return runs


def main():
    st = Stage(6, 'train', ['Generate graphs between classification losses and number of rounds', 'Loss function',
                            'Change the data split and compare the result (models for each split)'])
    s = st.settings
    d = Data(st)
    best = read_json(st.needs(5, 'tune_cv') / 'best_params.json')
    rows = []
    for task, split, seed, fs in plan(s):
        model_id = f'{task}__{split}__seed{seed}__{fs}'
        params = {k: best[task][k] for k in s['xgboost_grid']}
        Xtr, ytr, names = d.part(split, seed, 'train', task, fs)
        if split == 'two_way':
            m = xgb_model(s, {**params, 'n_estimators': best[task]['cv_rounds_median']}, len(names), early_stopping=False)
            sets, val_rows = [(Xtr, ytr)], 0
        else:
            Xv, yv, _ = d.part(split, seed, 'validation', task, fs)
            m = xgb_model(s, params, len(names))
            sets, val_rows = [(Xtr, ytr), (Xv, yv)], len(yv)
        print(f'\nTraining {model_id}: {len(ytr):,} train rows, {val_rows:,} validation rows, {len(names)} classes, '
              f'class weighting = {s["class_weighting"]["main_model"]} ...', flush=True)
        t0 = time.perf_counter()
        m.fit(Xtr, ytr, sample_weight=main_weights(s, ytr), eval_set=sets, verbose=False)
        secs = time.perf_counter() - t0
        rounds = best_rounds(m)
        metric = 'logloss' if len(names) == 2 else 'mlogloss'
        hist = m.evals_result()

        folder = f'models/{model_id}'
        booster = trimmed_booster(m)
        booster.save_model(str(st.path(f'{folder}/model.ubj')))
        size = st.path(f'{folder}/model.ubj').stat().st_size
        loss = pd.DataFrame({'round': range(1, len(hist['validation_0'][metric]) + 1),
                             'train_loss': hist['validation_0'][metric]})
        if 'validation_1' in hist:
            loss['validation_loss'] = hist['validation_1'][metric]
        st.save_csv(loss, f'{folder}/loss_by_round.csv')
        st.save_fig(loss_figure(hist, metric, f'{task} | {split} | {fs}', rounds), f'{folder}/loss_curve.png')
        meta = {'model_id': model_id, 'task': task, 'split': split, 'seed': seed, 'feature_set': fs,
                'features': d.feature_sets[fs], 'class_names': names, 'params': params,
                'loss_function': metric, 'rounds_kept': rounds,
                'trees': rounds * (1 if len(names) == 2 else len(names)), 'model_bytes': size,
                'fit_seconds': round(secs, 2), 'train_rows': len(ytr), 'validation_rows': val_rows,
                'final_train_loss': float(loss.train_loss.iloc[rounds - 1]),
                'final_validation_loss': float(loss.validation_loss.iloc[rounds - 1]) if 'validation_loss' in loss else None}
        st.save_json(meta, f'{folder}/meta.json')
        rows.append({k: v for k, v in meta.items() if k not in ('features', 'class_names', 'params')})
        print(f'  kept {rounds} rounds ({meta["trees"]} trees), {size / 1024:.0f} KB, {secs:.1f}s, '
              f'train loss {meta["final_train_loss"]:.4f}, validation loss {meta["final_validation_loss"]}', flush=True)

    table = pd.DataFrame(rows)
    st.save_csv(table, 'models.csv')
    show(table.drop(columns=['seed']), 'Trained models')

    import matplotlib.pyplot as plt
    for task in table.task.unique():
        fig, ax = plt.subplots(figsize=(7, 4))
        for r in table[(table.task == task) & (table.split != 'two_way') & (table.seed == table.seed.iloc[0])].itertuples():
            loss = pd.read_csv(st.path(f'models/{r.model_id}/loss_by_round.csv'))
            ax.plot(loss['round'], loss.validation_loss, label=f'{r.split} {r.feature_set} (validation)')
        ax.set(xlabel='Boosting round', ylabel='validation loss', yscale='log', title=f'{task}: validation loss by split / feature set')
        ax.legend(fontsize=7)
        ax.grid(alpha=0.3)
        st.save_fig(fig, f'loss_comparison_{task}.png')
    st.done({'models': len(table)})


if __name__ == '__main__':
    main()
