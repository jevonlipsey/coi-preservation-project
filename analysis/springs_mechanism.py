"""Why does keeping Colorado Springs' resident communities whole help Democrats statewide?
Replays a few neutral Congress chains; for each sampled plan records the share of El Paso resident communities kept
whole, how El Paso's population is spread over districts, the D share of El Paso's main district, and D seats.
Saves two example plans (high vs low Springs preservation) for the side-by-side figure.
usage (repo root): python analysis/springs_mechanism.py [THIN] [n_chains]
"""
import sys, os, gzip, json, glob
import numpy as np, pandas as pd
from scipy import sparse
from multiprocessing import Pool

THIN = int(sys.argv[1]) if len(sys.argv) > 1 else 500
NCH = int(sys.argv[2]) if len(sys.argv) > 2 else 6
K, BURN = 8, 10000


def static():
    g = json.load(open('data/inputs/coi-graphs/co_cog_src_resident.json'))['nodes']
    n = len(g); pop = np.array([nd['TOTPOP'] for nd in g], float)
    d = np.array([nd['PRE20D'] for nd in g], float); r = np.array([nd['PRE20R'] for nd in g], float)
    ep = np.array([nd['COUNTYFP20'] == '041' for nd in g])
    infl = pd.read_csv('data/derived/clean/community_influence.csv')
    keep = set(infl[(infl.collection == 'src_resident') & (infl.main_county.astype(str).str.zfill(3) == '041')].coi_id)
    idx, rr, cc, vv = {}, [], [], []
    for i, nd in enumerate(g):
        for cid, dd in (nd.get('COI_POPS') or {}).items():
            if cid in keep and dd['pop'] > 0:
                j = idx.setdefault(cid, len(idx)); rr.append(i); cc.append(j); vv.append(dd['pop'])
    A = sparse.csr_matrix((vv, (rr, cc)), shape=(n, len(idx)))
    return n, pop, d, r, ep, A


def work(gdir):
    n, pop, d, r, ep, A = static()
    b = json.load(open(os.path.join(gdir, 'base_assignment.json'))); a = np.empty(n, np.int16)
    for k, v in b.items(): a[int(k)] = int(v)
    rows, plans = [], []
    with gzip.open(os.path.join(gdir, 'diffs.jsonl.gz'), 'rt') as f:
        for step, line in enumerate(f, start=1):
            if len(line) > 3:
                for dd, nodes in json.loads(line).items(): a[nodes] = int(dd)
            if step % THIN or step < BURN: continue
            D = sparse.csr_matrix((np.ones(n), (np.arange(n), a)), shape=(n, K))
            whole = (((A.T @ D).toarray() > 1e-9).sum(1) == 1).mean()
            dv, rv = np.bincount(a, d, K), np.bincount(a, r, K); sh = dv / (dv + rv)
            epp = np.bincount(a[ep], pop[ep], K); main = epp.argmax()
            rows.append(dict(chain=os.path.basename(gdir), step=step, springs_whole=whole, seats=int((sh > 0.5).sum()),
                             ep_districts=int((epp / epp.sum() > 0.05).sum()), ep_in_main=epp.max() / epp.sum(),
                             ep_main_dshare=sh[main], swing_dshare=np.sort(sh)[3]))
            plans.append(a.copy())
    print('done', os.path.basename(gdir), len(rows), flush=True)
    return rows, plans


if __name__ == '__main__':
    gdirs = sorted(glob.glob('data/gallery/neutral/*/cog/county_55_coi_0/*_750000_v*'))[:NCH]
    with Pool(2) as p:
        res = p.map(work, gdirs)
    df = pd.DataFrame([r for rs, _ in res for r in rs]); allplans = [p_ for _, ps in res for p_ in ps]
    df['q'] = pd.qcut(df.springs_whole.rank(method='first'), 4, labels=['least whole', 'q2', 'q3', 'most whole'])
    print(df.groupby('q', observed=True)[['springs_whole', 'seats', 'ep_districts', 'ep_in_main', 'ep_main_dshare', 'swing_dshare']].mean().round(3).to_string())
    hi = df[(df.q == 'most whole') & (df.seats == 5)].ep_in_main.idxmax(); lo = df[(df.q == 'least whole') & (df.seats == 4)].ep_in_main.idxmin()
    np.save('data/derived/springs_example_plans.npy', np.stack([allplans[hi], allplans[lo]]))
    df.loc[[hi, lo]].to_csv('data/derived/springs_example_plans.csv'); df.to_csv('data/derived/clean/springs_mechanism.csv', index=False)
    print(df.loc[[hi, lo]].round(3).to_string())
