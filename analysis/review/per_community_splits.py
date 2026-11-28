"""Which resident-submitted communities does each pressure rule keep whole?
Per community: share of plans that split it, and its within-district probability (HHI),
under neutral, TCP-pressure, and split-count-pressure Congress chains (county surcharge 0.55).
Tests the paper's mechanism claim: split count favors many small communities, TCP the large ones.

usage (repo root): python analysis/review/per_community_splits.py [THIN] [n_workers]
writes analysis/review/data/clean/per_community_resident.csv
"""
import sys, os, gzip, json, glob
import numpy as np, pandas as pd
from scipy import sparse
from multiprocessing import Pool

THIN = int(sys.argv[1]) if len(sys.argv) > 1 else 250
NW = int(sys.argv[2]) if len(sys.argv) > 2 else 5
K, BURN = 8, 10000
G = 'analysis/gallery/{obj}/{m}/cog/county_55_coi_0/*_750000_v*'
CHAINS = {'tcp': sorted(glob.glob(G.format(obj='tcp', m='src_resident'))),
          'cs': sorted(glob.glob(G.format(obj='cs', m='src_resident'))),
          'neutral': sorted(glob.glob(G.format(obj='neutral', m='*')))}


def coi_matrix():
    g = json.load(open('co/data/coi-graphs/co_cog_src_resident.json'))
    ids, r, c, v = {}, [], [], []
    for i, nd in enumerate(g['nodes']):
        for cid, d in (nd.get('COI_POPS') or {}).items():
            j = ids.setdefault(cid, len(ids)); r.append(i); c.append(j); v.append(d['pop'])
    A = sparse.csr_matrix((v, (r, c)), shape=(len(g['nodes']), len(ids)))
    return A, list(ids)


def work(job):
    design, gdir = job
    A, _ = coi_matrix(); n = A.shape[0]; P = np.asarray(A.sum(axis=0)).ravel()
    base = json.load(open(os.path.join(gdir, 'base_assignment.json')))
    a = np.empty(n, np.int16)
    for k, v in base.items():
        a[int(k)] = int(v)
    split = np.zeros(A.shape[1]); hhi = np.zeros(A.shape[1]); T = 0
    rows = np.arange(n)
    with gzip.open(os.path.join(gdir, 'diffs.jsonl.gz'), 'rt') as f:
        for step, line in enumerate(f, start=1):
            if len(line) > 3:
                for d, nodes in json.loads(line).items():
                    a[nodes] = int(d)
            if step % THIN == 0 and step >= BURN:
                D = sparse.csr_matrix((np.ones(n), (rows, a)), shape=(n, K))
                x = (A.T @ D).toarray() / np.maximum(P, 1e-12)[:, None]
                split += ((x > 1e-12).sum(axis=1) > 1); hhi += (x ** 2).sum(axis=1); T += 1
    print('done', design, os.path.basename(gdir), T, flush=True)
    return design, split, hhi, T


if __name__ == '__main__':
    jobs = [(d, g) for d, gs in CHAINS.items() for g in gs]
    with Pool(NW) as p:
        res = p.map(work, jobs, chunksize=1)
    A, ids = coi_matrix(); P = np.asarray(A.sum(axis=0)).ravel()
    out = pd.DataFrame({'coi_id': ids, 'pop': P})
    for d in CHAINS:
        rs = [r for r in res if r[0] == d]
        T = sum(r[3] for r in rs)
        out[f'split_{d}'] = sum(r[1] for r in rs) / T
        out[f'hhi_{d}'] = sum(r[2] for r in rs) / T
        out[f'plans_{d}'] = T
    os.makedirs('analysis/review/data/clean', exist_ok=True)
    out.to_csv('analysis/review/data/clean/per_community_resident.csv', index=False)
    dpop = 5773714 / K
    out['size'] = pd.cut(out['pop'], [0, 25e3, 100e3, 300e3, dpop, 1e9],
                         labels=['<25k', '25-100k', '100-300k', '300k-1 district', '>1 district'])
    for d in ('tcp', 'cs'):
        out[f'kept_whole_gain_{d}'] = out['split_neutral'] - out[f'split_{d}']
        out[f'tcp_gain_{d}'] = out[f'hhi_{d}'] - out['hhi_neutral']
        out[f'wtcp_gain_{d}'] = out[f'tcp_gain_{d}'] * out['pop'] / out['pop'].sum()
    summ = out.groupby('size', observed=True).agg(n=('coi_id', 'size'), pop=('pop', 'sum'),
                                                  split_neutral=('split_neutral', 'mean'),
                                                  whole_gain_tcp=('kept_whole_gain_tcp', 'sum'),
                                                  whole_gain_cs=('kept_whole_gain_cs', 'sum'),
                                                  wtcp_gain_tcp=('wtcp_gain_tcp', 'sum'),
                                                  wtcp_gain_cs=('wtcp_gain_cs', 'sum'))
    print(summ.round(4).to_string())
    print('columns whole_gain_*: drop in expected number of split communities (positive = more kept whole)')
    print('columns wtcp_gain_*: contribution to the change in population-weighted TCP')
