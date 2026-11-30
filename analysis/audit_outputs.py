import sys as _sys, os as _os; _sys.path.insert(0, _os.getcwd())  # repo root, for common.chainio
"""Read-only audit of every chain output under data/chains (+ matching gallery).
Writes data/derived/clean/chains.csv: one row per chain with parsed metadata, status, and data-quality flags.
Nothing in results/ or gallery/ is modified.
usage (repo root): python analysis/audit_outputs.py [n_workers]
"""
import sys, re, glob, os, json
import numpy as np, pandas as pd
import pyarrow.csv as pc
from multiprocessing import Pool
from coi.chainio import read_chain, list_chains

OUT = 'data/derived/clean'
os.makedirs(OUT, exist_ok=True)
K = {'cog': 8, 'ss': 35, 'sh': 65}
ACCEPT = {'neutral': 'neutral', 'simple_37_5': 'tcp_pressure', 'simple_cs_37_5': 'splitcount_pressure', 'simple_eq_37_5': 'tcp_equal_weights_pressure'}


def parse(path):
    obj, coll, lvl, sur = path.split('/')[-5:-1]
    name = os.path.splitext(os.path.basename(path))[0]
    m = re.match(rf'colorado_{lvl}_{re.escape(coll)}_(.+)_(\w+?)_(\d+)_v(\d+)$', name)
    rule, weights, steps, rep = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
    if rule.endswith('_test'):                     # "simple_37_5_test" + "weights"
        rule, weights = rule[:-5], 'test_' + weights
    cs = re.match(r'county_(\d+)_coi_(\d+)', sur)
    return dict(chain_id=name, objective=obj, collection=coll, chamber=lvl, k=K[lvl],
                county_surcharge=int(cs.group(1)) / 100, coi_surcharge=int(cs.group(2)) / 100,
                accept_rule=rule, design=ACCEPT.get(rule, rule), weights_file=weights, steps_planned=steps, rep=rep,
                csv=path, gallery=os.path.splitext(path.replace('data/chains', 'data/gallery', 1))[0])


def work(path):
    r = parse(path)
    r['csv_gb'] = os.path.getsize(path) / 1e9
    g = r['gallery']
    r['gallery_base'] = os.path.exists(f'{g}/base_assignment.json')
    r['gallery_diffs_mb'] = os.path.getsize(f'{g}/diffs.jsonl.gz') / 1e6 if os.path.exists(f'{g}/diffs.jsonl.gz') else 0.0
    try:
        df = read_chain(path)
    except Exception as e:
        r['status'] = f'unreadable: {e}'[:120]; return r
    n = len(df); r['rows'] = n
    r['status'] = 'complete' if n >= r['steps_planned'] else f'partial ({n / r["steps_planned"]:.0%})'
    st = df['step'].to_numpy()
    r['step_gaps'] = int((np.diff(st) != 1).sum()); r['step_start'] = int(st[0]) if n else -1
    r['has_dem_wins_2p'] = 'dem_wins_2p' in df
    shares = [c for c in df if c.startswith('dist_') and c.endswith('_dem_share')]
    r['n_share_cols'] = len(shares); r['share_cols_ok'] = len(shares) == r['k']
    nan = df.isna().sum(); r['nan_cells'] = int(nan.sum())
    r['nan_cols'] = ';'.join(f'{c}:{v}' for c, v in nan[nan > 0].items())
    bad = []
    for c in ['weighted_tcp_score', 'unweighted_tcp_score']:
        if ((df[c] < -1e-9) | (df[c] > 1 + 1e-9)).any(): bad.append(c)
    if ((df['dem_wins'] < 0) | (df['dem_wins'] > r['k'])).any(): bad.append('dem_wins')
    if not df['accepted'].isin([0, 1]).all(): bad.append('accepted')
    if shares and ((df[shares] < 0) | (df[shares] > 1)).any().any(): bad.append('dem_share')
    r['range_violations'] = ';'.join(bad)
    r['weighted_eq_unweighted'] = bool(np.allclose(df['weighted_tcp_score'], df['unweighted_tcp_score'], equal_nan=True))
    r['accept_rate'] = float(df['accepted'].mean())
    r['dem_wins_mean'] = float(df['dem_wins'].mean())
    r['dem_wins_2p_mean'] = float(df['dem_wins_2p'].mean()) if 'dem_wins_2p' in df else np.nan
    r['county_splits_mean'] = float(df['county_split_count'].mean())
    print('ok', r['chain_id'], r['status'], flush=True)
    return r


if __name__ == '__main__':
    files = [str(p) for p in list_chains('data/chains') if len(p.parts) == 7]
    print(len(files), 'csv files', flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p:
        rows = p.map(work, files, chunksize=1)
    m = pd.DataFrame(rows)
    m.to_csv(f'{OUT}/chains.csv', index=False)
    print(m.status.value_counts().to_string())
    print('flags:', dict(step_gaps=int((m.step_gaps > 0).sum()), nan=int((m.nan_cells > 0).sum()),
                         range=int((m.range_violations != '').sum()), no_gallery=int((~m.gallery_base).sum()),
                         share_cols=int((~m.share_cols_ok).sum())))
