"""One object that gives later stages everything stages 2-4 produced.

    d = Data(stage)
    X, y, names = d.part(d.main, 42, 'train', task='attack_type', feature_set='all')
    Xo, yo, names = d.official_test(task='binary', feature_set='all')
"""
import numpy as np

from .common import read_json
from .data import load_prepared, task_labels


class Data:
    def __init__(self, stage, need_features=True):
        self.stage, self.cfg, self.settings = stage, stage.data_cfg, stage.settings
        self.meta, self.train_all, self.test = load_prepared(stage)
        self.features, self.classes = self.meta['features'], self.meta['classes']
        with np.load(stage.needs(3, 'split') / 'splits.npz') as a:
            self.split_arrays = {k: a[k] for k in a.files}
        pool = self.split_arrays['pool_index']
        self.pool = pool
        self.X = self.train_all['X'][pool]
        self.y = self.train_all['y'][pool]
        self.hash = self.train_all['hash'][pool]
        self.block = self.split_arrays['pool_block']                 # block id of every pool row
        self.unique_block = self.split_arrays['unique_block']        # block id of every unique train row (-1 = gap)
        self.main = self.settings['main_split']
        self.feature_sets = {'all': list(self.features)}
        if need_features:
            self.feature_sets.update(read_json(stage.needs(4, 'features') / 'feature_sets.json'))
        # optional: a fixed random subset of the official test (only for quick test runs)
        limit = self.settings.get('debug', {}).get('official_test_rows')
        if limit and limit < len(self.test['y']):
            keep = np.sort(np.random.default_rng(0).choice(len(self.test['y']), limit, replace=False))
            self.test = {k: v[keep] for k, v in self.test.items()}

    # -- helpers -----------------------------------------------------------
    def cols(self, feature_set):
        names = self.feature_sets[feature_set]
        return np.array([self.features.index(f) for f in names])

    def labels(self, y_attack, task):
        return task_labels(y_attack, task, self.classes, self.cfg)

    def positions(self, split, seed, part):
        return self.split_arrays[f'{split}__seed{seed}__{part}']

    def part(self, split, seed, part, task, feature_set='all'):
        pos = self.positions(split, seed, part)
        y, names = self.labels(self.y[pos], task)
        return self.X[pos][:, self.cols(feature_set)], y, names

    def official_test(self, task, feature_set='all', unseen_only=False):
        """Official TEST rows (cached per feature set, so many models can share one copy)."""
        if not hasattr(self, '_official'):
            self._official = {}
        key = (feature_set, unseen_only)
        if key not in self._official:
            mask = ~self.test['seen_in_train'] if unseen_only else slice(None)
            self._official[key] = self.test['X'][mask][:, self.cols(feature_set)]
        mask = ~self.test['seen_in_train'] if unseen_only else slice(None)
        y, names = self.labels(self.test['y'][mask], task)
        return self._official[key], y, names
