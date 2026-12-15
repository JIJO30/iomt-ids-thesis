"""Shared helpers: settings, run folders, printing and saving.

Every stage creates a Stage object. It makes the output folder
runs/<run_name>/<NN_stage_name>/, prints which professor comments the stage
answers, and records every file it writes.
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]          # the iomt_ids folder
CONFIG = ROOT / 'config'

pd.set_option('display.width', 200)
pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', lambda v: f'{v:.4f}')


def _jsonable(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return None if np.isnan(o) else float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(f'Cannot save {type(o)} as JSON')


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, default=_jsonable) + '\n', encoding='utf-8')


def load_settings():
    """config/settings.json, or the file named by the environment variable IOMT_SETTINGS
    (used for quick test runs without touching the real settings)."""
    import os
    return read_json(os.environ.get('IOMT_SETTINGS') or CONFIG / 'settings.json')


def task_list(settings):
    return [t for t in settings['tasks'] if not t.startswith('_')]


def split_names(settings):
    return [k for k in settings['splits'] if not k.startswith('_')]


def load_dataset_config(key):
    cfg = read_json(CONFIG / 'datasets' / f'{key}.json')
    cfg['key'] = key
    p = Path(cfg['path'])
    cfg['path'] = str(p if p.is_absolute() else (ROOT / p).resolve())
    return cfg


def banner(text, char='='):
    line = char * max(60, len(text) + 4)
    print(f'\n{line}\n  {text}\n{line}', flush=True)


def show(df, title=None, max_rows=60):
    """Print a table so you can read results directly in the terminal."""
    if title:
        print(f'\n--- {title} ---')
    with pd.option_context('display.max_rows', max_rows):
        print(df.to_string() if len(df) <= max_rows else df.head(max_rows).to_string() + f'\n... ({len(df)} rows total)')
    print(flush=True)


class Stage:
    """One pipeline stage with its own output folder."""

    def __init__(self, number, name, comments=(), run_name=None):
        self.settings = load_settings()
        self.data_cfg = load_dataset_config(self.settings['dataset'])
        self.run_dir = ROOT / 'runs' / (run_name or self.settings['run_name'])
        self.dir = self.run_dir / f'{number:02d}_{name}'
        self.dir.mkdir(parents=True, exist_ok=True)
        self.number, self.name = number, name
        self.files, self.t0 = [], time.perf_counter()
        banner(f'STAGE {number}: {name.replace("_", " ").upper()}')
        if comments:
            print('Professor comments answered in this stage:')
            for c in comments:
                print('  -', c)
        print('Output folder:', self.dir, flush=True)

    # ---- locating results of earlier stages -------------------------------
    def needs(self, number, name):
        folder = self.run_dir / f'{number:02d}_{name}'
        if not (folder / 'stage_done.json').exists():
            raise SystemExit(f'\nStage {number} ({name}) has not finished for this run. Run it first.')
        return folder

    # ---- saving -----------------------------------------------------------
    def path(self, filename):
        p = self.dir / filename
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    def save_csv(self, df, filename, index=False):
        df.to_csv(self.path(filename), index=index)
        self.files.append(filename)

    def save_json(self, obj, filename):
        write_json(self.path(filename), obj)
        self.files.append(filename)

    def save_fig(self, fig, filename):
        import matplotlib.pyplot as plt
        fig.savefig(self.path(filename), dpi=140, bbox_inches='tight')
        plt.close(fig)
        self.files.append(filename)

    def done(self, summary=None):
        seconds = time.perf_counter() - self.t0
        write_json(self.dir / 'stage_done.json',
                   {'stage': self.number, 'name': self.name, 'seconds': round(seconds, 1),
                    'finished': time.strftime('%Y-%m-%d %H:%M:%S'), 'summary': summary or {}})
        print(f'\nFiles written in {self.dir}:')
        for f in self.files:
            print('  ', f)
        print(f'\nStage {self.number} finished in {seconds / 60:.1f} min.', flush=True)
