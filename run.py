"""Stage menu. Run one stage at a time and look at its output before the next one.

    python run.py            interactive menu
    python run.py 3          run stage 3 only
    python run.py 1-5        run stages 1 to 5 in order (stops at the first error)
    python run.py all        run every stage
    python run.py status     show which stages are finished

Each stage can also be run directly, e.g.  python stages/s05_tune_cv.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from ids.common import load_settings, read_json  # noqa: E402

STAGES = [
    (1, 'inspect', 's01_inspect', 'Look at the raw files, class sizes, feature quality'),
    (2, 'prepare', 's02_prepare', 'Load everything, remove duplicates, flag train/test overlap'),
    (3, 'split', 's03_split', 'Blocks of consecutive rows, pool, block / random 70/15/15, 70/20/10, 2-way'),
    (4, 'features', 's04_features', 'Remove only strongly correlated features (|r| >= 0.95); leakage set'),
    (5, 'tune_cv', 's05_tune_cv', 'Block-grouped stratified k-fold CV search (+ binary R-squared)'),
    (6, 'train', 's06_train', 'Final models + loss vs boosting-round curves + complexity'),
    (7, 'evaluate', 's07_evaluate', 'Confusion matrices, per-class metrics, MCC, AUC, split / feature effects'),
    (8, 'statistics', 's08_statistics', 'Confidence intervals, McNemar, ROC/PR, calibration, threshold, SHAP'),
    (9, 'sanity', 's09_sanity', '"Too good to be true?" checks'),
    (10, 'balance', 's10_balance', 'Balancing strategies: per-class precision / recall / accuracy'),
    (11, 'edge', 's11_edge', 'Model size, latency, threads / batch sizes, edge bundle'),
    (12, 'paper_reproduction', 's12_paper_reproduction', 'Repeat published protocols (Dadkhah 2024, Mezina 2025)'),
    (13, 'literature', 's13_literature', 'Exact-class comparison with papers'),
    (14, 'final_model', 's14_final_model', 'Refit on train + validation; tuned decision tree vs XGBoost, 3 seeds'),
    (15, 'windows', 's15_windows', 'Proposed model: windows of consecutive flows inside the same blocks'),
    (16, 'dl_tune', 's16_dl_tune', 'Tune the proposed CNN-GRU (window length, width) on validation'),
    (17, 'dl_train', 's17_dl_train', 'Train proposed + Mezina reference, 3 seeds, loss vs epochs'),
    (18, 'dl_evaluate', 's18_dl_evaluate', 'Proposed vs XGBoost (one flow / same window) vs reference'),
    (19, 'report', 's19_report', 'Write REPORT.md with everything'),
]


def status_line(run_dir, number, name):
    done = run_dir / f'{number:02d}_{name}' / 'stage_done.json'
    if done.exists():
        info = read_json(done)
        return f'[done {info["finished"]}, {info["seconds"] / 60:.1f} min]'
    return ''


def run_stage(number):
    _, name, module, _ = STAGES[number - 1]
    if number in load_settings().get('skip_stages', []):
        print(f'\nStage {number} ({name}) skipped: listed in settings.skip_stages')
        return 0
    code = subprocess.call([sys.executable, '-X', 'utf8', '-u', str(ROOT / 'stages' / f'{module}.py')], cwd=ROOT)
    if code != 0:
        print(f'\nStage {number} stopped with an error (exit code {code}). Read the message above.')
    return code


def parse(choice):
    choice = choice.strip().lower()
    if choice == 'all':
        return list(range(1, len(STAGES) + 1))
    if '-' in choice:
        a, b = map(int, choice.split('-'))
        return list(range(a, b + 1))
    return [int(choice)]


def show_menu(run_dir):
    print(f'\nRun folder: {run_dir}')
    skip = load_settings().get('skip_stages', [])
    for number, name, _, text in STAGES:
        state = '[skipped in settings]' if number in skip else status_line(run_dir, number, name)
        print(f'  {number:>2}  {name:<20} {text:<66} {state}')


def main():
    run_dir = ROOT / 'runs' / load_settings()['run_name']
    if len(sys.argv) > 1:
        if sys.argv[1] == 'status':
            show_menu(run_dir)
            return
        for n in parse(sys.argv[1]):
            if run_stage(n) != 0:
                sys.exit(1)
        return
    while True:
        show_menu(run_dir)
        choice = input('\nStage number, range (e.g. 1-4), "all", or q to quit: ').strip()
        if choice.lower() in ('q', 'quit', 'exit', ''):
            return
        try:
            stages = parse(choice)
        except ValueError:
            print('Not understood.')
            continue
        for n in stages:
            if run_stage(n) != 0:
                break
        input('\nLook at the output above, then press Enter for the menu ...')


if __name__ == '__main__':
    main()
