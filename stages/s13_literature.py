"""STAGE 12 - PER-CLASS COMPARISON WITH OTHER PAPERS, EXACT SAME ATTACK CLASS ONLY.

Reads literature/paper_per_class_results.csv (you fill it from the papers; see HOW_TO_FILL.txt).
A paper row is compared only when its dataset is this dataset AND its label is EXACTLY one of our
labels for that task (e.g. 'Recon-VulScan' is never compared with a paper's 'Recon' family).
Our side: the main model on the official test, and every balancing strategy from stage 9.
Differences are in percentage points (ours minus paper).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from ids.common import ROOT, Stage, show
from ids.data import category_names

METRICS = ['precision', 'recall', 'f1', 'accuracy']


def main():
    st = Stage(13, 'literature', ['Check which papers use the same dataset to predict attack types',
                                  'Compare per-class results with other papers on the same dataset, '
                                  'only for the exact same class of attack',
                                  'Papers doing attack-type classification that also test on other datasets'])
    s, cfg = st.settings, st.data_cfg
    plist = pd.read_csv(ROOT / 'literature' / 'papers.csv')
    st.save_csv(plist, 'papers_on_this_dataset.csv')
    show(plist[['paper', 'year', 'cic_iomt_tasks', 'other_datasets', 'other_dataset_protocol', 'per_class_values_in_this_project']],
         'Papers that classify CICIoMT2024 attack types (and which other datasets they test)', max_rows=50)
    src = ROOT / 'literature' / 'paper_per_class_results.csv'
    papers = pd.read_csv(src)
    seed = s['split_seeds'][0]
    ev = st.needs(7, 'evaluate')
    ours = []
    for task in [t for t in s['tasks'] if not t.startswith('_')]:
        pc = pd.read_csv(ev / f'{task}__{s["main_split"]}__seed{seed}__all' / 'official_test_per_class.csv')
        pc = pc.rename(columns={'accuracy_one_vs_rest': 'accuracy'})
        pc['task'], pc['ours'] = task, f'main model ({st.settings["class_weighting"]["main_model"]} class weights)'
        ours.append(pc)
    bal = st.run_dir / '10_balance' / 'per_class_by_strategy.csv'
    if bal.exists():
        b = pd.read_csv(bal)
        b = b[b.partition == 'official_test'].rename(columns={'accuracy_one_vs_rest': 'accuracy'})
        b['ours'] = 'balance: ' + b.strategy
        ours.append(b)
    ours = pd.concat(ours, ignore_index=True)[['task', 'ours', 'label', 'support'] + METRICS]
    st.save_csv(ours, 'our_per_class_official_test.csv')

    if not len(papers):
        print(f'\n{src.name} is empty. Add the per-class rows of each paper (see literature/HOW_TO_FILL.txt) '
              'and run this stage again. Our per-class table is saved for you to compare by hand meanwhile.')
        st.done({'paper_rows': 0})
        return

    valid = {'attack_type': set(cfg['categories']), 'category': set(category_names(cfg)), 'binary': {'Benign', 'Attack'}}
    ok = papers.apply(lambda r: r['task'] in valid and r['label'] in valid[r['task']]
                      and str(r['dataset']).replace(' ', '').lower() == 'ciciomt2024', axis=1)
    if (~ok).any():
        show(papers[~ok], 'Rejected rows (dataset is not CICIoMT2024, or label is not an exact label of this task)')
    cmp = papers[ok].merge(ours, on=['task', 'label'], how='left', suffixes=('_paper', '_ours'))
    for m in METRICS:
        cmp[f'{m}_difference_pp'] = 100 * (cmp[f'{m}_ours'] - cmp[f'{m}_paper'])
    st.save_csv(cmp, 'exact_class_comparison.csv')
    show(cmp[['paper', 'task', 'label', 'paper_label', 'ours', 'precision_paper', 'precision_ours', 'recall_paper', 'recall_ours',
              'f1_paper', 'f1_ours', 'f1_difference_pp']], 'Exact-class comparison (official test)', max_rows=200)
    print('Remember: papers may evaluate differently (other split, sampling, sequences). '
          'Read evaluation_notes before calling a difference better or worse.')
    st.done({'paper_rows': int(ok.sum())})


if __name__ == '__main__':
    main()
