"""Where is the swing district, and how does Colorado Springs reach it?
For neutral Congress plans: whether El Paso's resident communities are kept whole, which counties the swing district
(4th most Republican of 8) draws its people from, whether it contains part of El Paso, and how often each precinct
lands in the swing district (for maps that keep the Springs whole vs. split it).

usage (repo root): python analysis/springs_where.py [THIN] [n_chains] [n_workers]
writes data/derived/clean/springs_where.csv (one row per plan) and data/derived/springs_swing_freq.npz
"""
import sys, os, gzip, json, glob
import numpy as np, pandas as pd
from scipy import sparse
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from springs_mechanism import static

THIN = int(sys.argv[1]) if len(sys.argv) > 1 else 250
NCH = int(sys.argv[2]) if len(sys.argv) > 2 else 8
NW = int(sys.argv[3]) if len(sys.argv) > 3 else 8
K, BURN = 8, 10000
COUNTIES = {'041': 'El Paso', '031': 'Denver', '005': 'Arapahoe', '001': 'Adams', '059': 'Jefferson', '035': 'Douglas',
            '101': 'Pueblo', '123': 'Weld', '013': 'Boulder', '069': 'Larimer', '014': 'Broomfield'}


def work(gdir):
    n, pop, d, r, ep, A = static()
    g = json.load(open('data/inputs/coi-graphs/co_cog_src_resident.json'))['nodes']
    cty = np.array([COUNTIES.get(nd['COUNTYFP20'], 'other') for nd in g])
    names = sorted(set(cty))
    ci = np.array([names.index(c) for c in cty])
    b = json.load(open(os.path.join(gdir, 'base_assignment.json'))); a = np.empty(n, np.int16)
    for k, v in b.items(): a[int(k)] = int(v)
    rows, inswing = [], []
    with gzip.open(os.path.join(gdir, 'diffs.jsonl.gz'), 'rt') as f:
        for step, line in enumerate(f, start=1):
            if len(line) > 3:
                for dd, nodes in json.loads(line).items(): a[nodes] = int(dd)
            if step % THIN or step < BURN: continue
            D = sparse.csr_matrix((np.ones(n), (np.arange(n), a)), shape=(n, K))
            whole = (((A.T @ D).toarray() > 1e-9).sum(1) == 1).mean()
            dv, rv = np.bincount(a, d, K), np.bincount(a, r, K); sh = dv / (dv + rv)
            order = np.argsort(sh); sw = order[3]
            m = a == sw; sp = pop[m].sum()
            comp = np.bincount(ci[m], pop[m], len(names)) / sp
            epp = np.bincount(a[ep], pop[ep], K)
            row = dict(chain=os.path.basename(gdir), step=step, springs_whole=whole, seats=int((sh > 0.5).sum()),
                       swing_dshare=sh[sw], swing_has_elpaso=bool(epp[sw] > 0.01 * epp.sum()),
                       elpaso_share_in_swing=epp[sw] / epp.sum(), ep_in_main=epp.max() / epp.sum(),
                       ep_main_dshare=sh[epp.argmax()])
            row.update({f'swing_from_{c}': v for c, v in zip(names, comp)})
            rows.append(row); inswing.append(np.packbits(m))
    print('done', os.path.basename(gdir), len(rows), flush=True)
    return rows, inswing


if __name__ == '__main__':
    gdirs = sorted(glob.glob('data/gallery/neutral/*/cog/county_55_coi_0/*_750000_v*'))[:NCH]
    with Pool(NW) as p:
        res = p.map(work, gdirs)
    df = pd.DataFrame([r for rs, _ in res for r in rs])
    bits = np.stack([b for _, bs in res for b in bs])
    n = static()[0]
    mem = np.unpackbits(bits, axis=1)[:, :n].astype(bool)
    df['q'] = pd.qcut(df.springs_whole.rank(method='first'), 4, labels=['least whole', 'q2', 'q3', 'most whole'])
    lo, hi = (df.q == 'least whole').values, (df.q == 'most whole').values
    np.savez_compressed('data/derived/springs_swing_freq.npz', split=mem[lo].mean(0), whole=mem[hi].mean(0),
                        n_split=lo.sum(), n_whole=hi.sum())
    df.to_csv('data/derived/clean/springs_where.csv', index=False)
    pd.set_option('display.width', 250)
    cols = ['springs_whole', 'seats', 'swing_dshare', 'swing_has_elpaso', 'elpaso_share_in_swing', 'ep_in_main', 'ep_main_dshare']
    print(df.groupby('q', observed=True)[cols].mean().round(3).to_string())
    print(df.groupby('q', observed=True).seats.apply(lambda s: (s >= 5).mean()).round(3).to_string())
    print(df.groupby('q', observed=True)[[c for c in df if c.startswith('swing_from_')]].mean().round(3).T.to_string())
