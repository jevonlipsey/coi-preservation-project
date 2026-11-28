import sys as _sys, os as _os; _sys.path.insert(0, _os.getcwd())  # repo root, for common.chainio
"""Single pass over every 750k-step chain CSV. Writes per-chain summary + thinned traces."""
import sys, re, glob, json, os
import numpy as np, pandas as pd
import pyarrow.csv as pc
from multiprocessing import Pool
from scipy.stats import spearmanr
from common.chainio import read_chain, list_chains

ROOT = sys.argv[1]
OUT = sys.argv[2]
METRICS = ['unweighted_tcp_score', 'weighted_tcp_score', 'communities_split', 'community_fragments',
           'effective_splits', 'sr_entropy', 'shannon_entropy', 'even_splits', 'cut_edges',
           'county_split_count', 'county_fragments']
# direction such that larger = "better preservation"
SIGN = {'unweighted_tcp_score': 1, 'weighted_tcp_score': 1, 'communities_split': -1, 'community_fragments': -1,
        'effective_splits': -1, 'sr_entropy': -1, 'shannon_entropy': -1, 'even_splits': -1, 'cut_edges': -1,
        'county_split_count': -1, 'county_fragments': -1}
THIN = 250


def batch_se(x, nb=50):
    n = len(x) // nb * nb
    b = x[:n].reshape(nb, -1).mean(axis=1)
    se = b.std(ddof=1) / np.sqrt(nb)
    var = x.var()
    ess = var / se**2 if se > 0 else np.nan
    return se, ess


def parse(path):
    p = path.replace('\\', '/')
    obj, coi, lvl, sur = p.split('/')[-5:-1]
    rep = re.search(r'_v(\d+)\.(csv|parquet)', p).group(1)
    return dict(objective=obj, coi_map=coi, level=lvl, county=int(re.search(r'county_(\d+)', sur).group(1)), rep=int(rep))


def work(path):
    meta = parse(path)
    df = read_chain(path)
    k = len([c for c in df.columns if c.endswith('_dem_share')])
    meta['k'] = k
    meta['n'] = len(df)
    meta['accept_rate'] = float(df['accepted'].mean())
    dw = df['dem_wins'].to_numpy(float)
    meta['dem_mean'] = dw.mean()
    se, ess = batch_se(dw)
    meta['dem_se'] = se; meta['dem_ess'] = ess
    h = len(dw) // 2
    meta['dem_mean_h1'] = dw[:h].mean(); meta['dem_mean_h2'] = dw[h:].mean()
    meta['dem_mean_burn10'] = dw[len(dw)//10:].mean()
    meta['seat_dist'] = json.dumps({int(a): float(b) for a, b in pd.Series(dw).value_counts(normalize=True).sort_index().items()})
    for m in METRICS:
        x = df[m].to_numpy(float)
        meta[f'{m}_mean'] = x.mean(); meta[f'{m}_sd'] = x.std()
        s, e = batch_se(x); meta[f'{m}_ess'] = e
    shares = np.sort(df[[c for c in df.columns if c.endswith('_dem_share')]].to_numpy(), axis=1)
    meta['median_share_mean'] = float(np.median(shares, axis=1).mean())
    # mean-median & efficiency-gap-ish proxy: mean dem share - median
    meta['mean_minus_median'] = float((shares.mean(axis=1) - np.median(shares, axis=1)).mean())
    # competitiveness: districts within 45-55
    meta['competitive_mean'] = float(((shares > 0.45) & (shares < 0.55)).sum(axis=1).mean())

    # thin for correlation work (autocorrelated anyway)
    th = df.iloc[::50]
    sp = {}
    for m in METRICS:
        r = spearmanr(th[m] * SIGN[m], th['dem_wins']).statistic
        sp[m] = float(r)
    meta['spearman_vs_demwins'] = json.dumps(sp)
    cm = th[METRICS].rank().corr().round(4)
    meta['metric_spearman'] = cm.to_json()
    # conditional seat outcomes: top q of each metric (better preservation) within this chain
    cond = {}
    for m in METRICS:
        v = th[m] * SIGN[m]
        for q in (0.9, 0.99):
            thr = v.quantile(q)
            sel = th.loc[v >= thr, 'dem_wins']
            cond[f'{m}@{q}'] = [float(sel.mean()), int(len(sel))]
    meta['cond_top'] = json.dumps(cond)

    tr = df.iloc[::THIN][['step', 'dem_wins'] + METRICS].copy()
    for i in range(k):
        tr[f'r{i+1}'] = shares[::THIN, i]
    for kk, vv in parse(path).items():
        tr[kk] = vv
    tr.to_parquet(os.path.join(OUT, 'traces', os.path.basename(path).replace('.csv', '.parquet')))
    return meta


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'traces'), exist_ok=True)
    files = [str(p) for p in list_chains(ROOT) if '_750000_v' in p.name]
    # cog first (fast), then ss, sh
    files.sort(key=lambda f: {'cog': 0, 'ss': 1, 'sh': 2}[f.replace('\\', '/').split('/')[-3]])
    print(len(files), 'files', flush=True)
    rows = []
    with Pool(4) as pool:
        for i, r in enumerate(pool.imap_unordered(work, files)):
            rows.append(r)
            if i % 10 == 0:
                print(i, r['objective'], r['coi_map'], r['level'], r['county'], r['rep'], flush=True)
                pd.DataFrame(rows).to_parquet(os.path.join(OUT, 'chain_summary.parquet'))
    pd.DataFrame(rows).to_parquet(os.path.join(OUT, 'chain_summary.parquet'))
    print('done', flush=True)
