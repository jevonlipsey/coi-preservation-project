import sys as _sys, os as _os; _sys.path.insert(0, _os.getcwd())  # repo root, for common.chainio
"""Replay gallery diffs -> thinned assignment arrays, then score every plan on every COI map + several elections.
usage: python replay.py OUTDIR LEVEL COUNTY THIN
"""
import sys, os, gzip, json, glob, re
import numpy as np, pandas as pd
from scipy import sparse
from multiprocessing import Pool

OUT, LEVEL, COUNTY, THIN = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
K = {'cog': 8, 'ss': 35, 'sh': 65}[LEVEL]
MAPS = ['all_maps', 'community', 'economy', 'government_based', 'mixed_fillers', 'people_based', 'representable', 'superclean']
if os.environ.get('MAPS'):
    MAPS = os.environ['MAPS'].split(',')
ELECTIONS = ['PRE20', 'USS20', 'PRE16', 'USS16', 'GOV18', 'ATG18', 'SOS18']
GRAPH_DIR = 'co/data/coi-graphs'


def load_static():
    g = json.load(open(f'{GRAPH_DIR}/co_{LEVEL}_all_maps.json'))
    nodes = g['nodes']
    n = len(nodes)
    pop = np.array([nd['TOTPOP'] for nd in nodes], float)
    votes = {e: (np.array([nd[f'{e}D'] for nd in nodes], float),
                 np.array([nd[f'{e}R'] for nd in nodes], float)) for e in ELECTIONS}
    pre20o = np.array([nd['PRE20O'] for nd in nodes], float)
    county = np.unique(np.array([int(nd['COUNTYFP20']) for nd in nodes]), return_inverse=True)[1]
    enacted = np.array([int(nd['district_2021']) - 1 for nd in nodes])
    A, cats = {}, {}
    for m in MAPS:
        gm = json.load(open(f'{GRAPH_DIR}/co_{LEVEL}_{m}.json'))
        ids = {}
        r, c, v = [], [], []
        catlist = {}
        for i, nd in enumerate(gm['nodes']):
            for cid, d in (nd.get('COI_POPS') or {}).items():
                j = ids.setdefault(cid, len(ids))
                r.append(i); c.append(j); v.append(d['pop'])
                catlist[j] = str(d.get('category', 'coi'))
        A[m] = sparse.csr_matrix((v, (r, c)), shape=(n, len(ids)))
        cats[m] = np.array([catlist[j] for j in range(len(ids))])
    return dict(n=n, pop=pop, votes=votes, pre20o=pre20o, county=county, enacted=enacted, A=A, cats=cats)


def replay(gdir):
    base = json.load(open(os.path.join(gdir, 'base_assignment.json')))
    a = np.empty(len(base), np.int16)
    for k, v in base.items():
        a[int(k)] = int(v)
    keep = [a.copy()]
    with gzip.open(os.path.join(gdir, 'diffs.jsonl.gz'), 'rt') as f:
        for step, line in enumerate(f, start=1):
            if len(line) > 3:
                for d, nodes in json.loads(line).items():
                    a[nodes] = int(d)
            if step % THIN == 0:
                keep.append(a.copy())
    return np.stack(keep)


def score(S, plans, tag):
    """plans: (T, n) int assignments. returns DataFrame of metrics per plan."""
    T = plans.shape[0]
    out = {'idx': np.arange(T) * THIN}
    # one-hot per plan is too big; build per-plan sparse indicator
    rows = np.arange(S['n'])
    per = {m: {k: np.empty(T) for k in ['tcp', 'tcp_eqcoi', 'tcp_eqcat', 'tcp_norm', 'tcp_small', 'cs', 'frag', 'se', 'sre', 'effs']} for m in MAPS}
    distpop_dev = np.empty(T)
    dem = {e: np.empty(T) for e in ELECTIONS}
    dem_tot = np.empty(T)
    shares_pre20 = np.empty((T, K))
    csplit = np.empty(T)
    # static per-map quantities
    stat = {}
    for m in MAPS:
        P = np.asarray(S['A'][m].sum(axis=0)).ravel()
        dpop = S['pop'].sum() / K
        full = np.floor(P / dpop)
        rem = P - full * dpop
        hmax = np.minimum(1.0, (full * dpop**2 + rem**2) / np.maximum(P, 1e-9)**2)
        stat[m] = dict(P=P, w=P / P.sum(), hmax=hmax, small=P <= dpop)
    for t in range(T):
        a = plans[t]
        D = sparse.csr_matrix((np.ones(S['n']), (rows, a)), shape=(S['n'], K))
        dp = D.T @ S['pop']
        distpop_dev[t] = np.abs(dp / dp.mean() - 1).max()
        for e in ELECTIONS:
            dv, rv = S['votes'][e]
            dd, rr = D.T @ dv, D.T @ rv
            sh = dd / (dd + rr)
            dem[e][t] = (sh > 0.5).sum()
            if e == 'PRE20':
                shares_pre20[t] = np.sort(sh)
                oo = D.T @ S['pre20o']
                dem_tot[t] = (dd / (dd + rr + oo) > 0.5).sum()
        # county splits
        pairs = np.unique(S['county'].astype(np.int64) * K + a)
        csplit[t] = (np.bincount(pairs // K) > 1).sum()
        for m in MAPS:
            st = stat[m]
            M = (S['A'][m].T @ D).toarray()  # nCOI x K
            P = st['P'][:, None]
            x = np.where(P > 0, M / np.maximum(P, 1e-12), 0)
            hhi = (x**2).sum(axis=1)
            nz = x > 1e-12
            per[m]['tcp'][t] = (st['w'] * hhi).sum()
            per[m]['tcp_eqcoi'][t] = hhi.mean()
            cats = S['cats'][m]
            uc = np.unique(cats)
            if len(uc) > 1:  # reproduce code's "unweighted" = equal per category, pop-weighted within
                per[m]['tcp_eqcat'][t] = np.mean([(st['P'][cats == c] * hhi[cats == c]).sum() / st['P'][cats == c].sum() for c in uc])
            else:
                per[m]['tcp_eqcat'][t] = per[m]['tcp'][t]
            per[m]['tcp_norm'][t] = (st['w'] * hhi / st['hmax']).sum()
            sm = st['small']
            per[m]['tcp_small'][t] = (st['P'][sm] * hhi[sm]).sum() / st['P'][sm].sum()
            per[m]['cs'][t] = (nz.sum(axis=1) > 1).sum()
            per[m]['frag'][t] = nz.sum()
            with np.errstate(divide='ignore', invalid='ignore'):
                per[m]['se'][t] = np.where(nz, -x * np.log2(np.where(nz, x, 1)), 0).sum()
            per[m]['sre'][t] = np.sqrt(x).sum()
            per[m]['effs'][t] = (st['w'] * (1 / hhi - 1)).sum()
    out['county_splits'] = csplit
    out['popdev'] = distpop_dev
    out['dem_PRE20tot'] = dem_tot
    for e in ELECTIONS:
        out[f'dem_{e}'] = dem[e]
    for i in range(K):
        out[f'r{i+1}'] = shares_pre20[:, i]
    for m in MAPS:
        for k, v in per[m].items():
            out[f'{m}__{k}'] = v
    df = pd.DataFrame(out)
    for kk, vv in tag.items():
        df[kk] = vv
    return df


S = None


def init():
    global S
    S = load_static()


def job(gdir):
    p = gdir.replace('\\', '/')
    obj, coi = p.split('/')[-5], p.split('/')[-4]
    rep = int(re.search(r'_v(\d+)$', p).group(1))
    plans = replay(gdir)
    df = score(S, plans, dict(objective=obj, chain_map=coi, rep=rep))
    df.to_parquet(os.path.join(OUT, f'{LEVEL}_c{COUNTY}_{obj}_{coi}_v{rep}.parquet'))
    return gdir, len(df)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    gdirs = sorted(glob.glob(f"analysis/gallery/{os.environ.get('OBJ', '*')}/{os.environ.get('CHAINMAP', '*')}/{LEVEL}/county_{COUNTY}_coi_0/*_750000_v*"))
    def _complete(g):  # skip chains that are still running (their diff stream is not finalized)
        from common.chainio import completed_steps   # csv or compacted parquet
        return completed_steps(g.replace('analysis/gallery', 'analysis/results', 1) + '.csv') >= 750000
    gdirs = [g for g in gdirs if _complete(g)]
    gdirs = [g for g in gdirs if not os.path.exists(os.path.join(OUT, f"{LEVEL}_c{COUNTY}_{g.split('/')[-5]}_{g.split('/')[-4]}_v{re.search(r'_v(\d+)$', g).group(1)}.parquet"))]
    print(len(gdirs), 'chains to replay', flush=True)
    # enacted plan scored once
    init()
    if LEVEL in ('cog',):
        en = score(S, S['enacted'][None, :], dict(objective='enacted', chain_map='enacted', rep=0))
        en.to_parquet(os.path.join(OUT, f'{LEVEL}_enacted.parquet'))
    with Pool(int(os.environ.get('NPROC', 4)), initializer=init) as pool:
        for g, n in pool.imap_unordered(job, gdirs):
            print('done', g, n, flush=True)
