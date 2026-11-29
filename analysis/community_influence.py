"""Which communities swing seats? For every community in every collection: across neutral Congress maps
(16 chains, county surcharge 0.55), the average Democratic seats of maps that keep it whole minus maps that split it,
under 7 elections, with a between-chain standard error. Plus who lives there (population, race/ethnicity, 2020 vote).

usage (repo root): python analysis/community_influence.py [THIN] [n_workers]
writes data/derived/clean/community_influence.csv
"""
import sys, os, gzip, json, glob
import numpy as np, pandas as pd
from scipy import sparse
from multiprocessing import Pool

THIN = int(sys.argv[1]) if len(sys.argv) > 1 else 20
NW = int(sys.argv[2]) if len(sys.argv) > 2 else 2
K, BURN = 8, 10000
EL = ['PRE20', 'USS20', 'GOV18', 'SOS18', 'ATG18', 'PRE16', 'USS16']
COLLS = ['src_resident', 'src_public_services', 'src_equity', 'src_economic', 'src_composite']


def load_static():
    base = json.load(open('data/inputs/coi-graphs/co_cog_all_maps.json'))['nodes']
    n = len(base)
    votes = {e: (np.array([nd[f'{e}D'] for nd in base], float), np.array([nd[f'{e}R'] for nd in base], float)) for e in EL}
    A, ids = {}, {}
    for m in COLLS:
        g = json.load(open(f'data/inputs/coi-graphs/co_cog_{m}.json'))['nodes']
        idx, r, c, v = {}, [], [], []
        for i, nd in enumerate(g):
            for cid, d in (nd.get('COI_POPS') or {}).items():
                if d['pop'] <= 0: continue
                j = idx.setdefault(cid, len(idx)); r.append(i); c.append(j); v.append(d['pop'])
        A[m] = sparse.csr_matrix((v, (r, c)), shape=(n, len(idx))); ids[m] = list(idx)
    return n, votes, A, ids


def work(gdir):
    n, votes, A, ids = load_static()
    b = json.load(open(os.path.join(gdir, 'base_assignment.json')))
    a = np.empty(n, np.int16)
    for k, v in b.items():
        a[int(k)] = int(v)
    acc = {m: dict(nw=np.zeros(A[m].shape[1]), sw={e: np.zeros(A[m].shape[1]) for e in EL}) for m in COLLS}
    tot = {e: 0.0 for e in EL}; T = 0; rows = np.arange(n)
    with gzip.open(os.path.join(gdir, 'diffs.jsonl.gz'), 'rt') as f:
        for step, line in enumerate(f, start=1):
            if len(line) > 3:
                for d, nodes in json.loads(line).items():
                    a[nodes] = int(d)
            if step % THIN or step < BURN:
                continue
            seats = {}
            for e, (dv, rv) in votes.items():
                dd, rr = np.bincount(a, dv, K), np.bincount(a, rv, K)
                seats[e] = float((dd / (dd + rr) > 0.5).sum()); tot[e] += seats[e]
            D = sparse.csr_matrix((np.ones(n), (rows, a)), shape=(n, K))
            for m in COLLS:
                whole = ((A[m].T @ D).toarray() > 1e-9).sum(axis=1) == 1
                acc[m]['nw'] += whole
                for e in EL:
                    acc[m]['sw'][e] += whole * seats[e]
            T += 1
    print('done', os.path.basename(gdir), T, flush=True)
    return dict(T=T, tot=tot, acc=acc)


def demographics(m):
    g = json.load(open(f'data/inputs/coi-graphs/co_cog_{m}.json'))['nodes']
    out = {}
    for nd in g:
        tp = max(nd['TOTPOP'], 1)
        for cid, d in (nd.get('COI_POPS') or {}).items():
            if d['pop'] <= 0: continue
            f = d['pop'] / tp; o = out.setdefault(cid, dict(pop=0, hisp=0, black=0, white=0, d=0, r=0, county={}))
            o['pop'] += d['pop']; o['hisp'] += f * nd.get('HISP', 0); o['black'] += f * nd.get('NH_BLACK', 0)
            o['white'] += f * nd.get('NH_WHITE', 0); o['d'] += f * nd['PRE20D']; o['r'] += f * nd['PRE20R']
            o['county'][nd['COUNTYFP20']] = o['county'].get(nd['COUNTYFP20'], 0) + d['pop']
    return out


if __name__ == '__main__':
    gdirs = sorted(glob.glob('data/gallery/neutral/*/cog/county_55_coi_0/*_750000_v*'))
    with Pool(NW) as p:
        res = p.map(work, gdirs)
    _, _, A, ids = load_static()
    rows = []
    for m in COLLS:
        demo = demographics(m)
        for j, cid in enumerate(ids[m]):
            per_chain = []
            for r in res:
                nw = r['acc'][m]['nw'][j]; ns = r['T'] - nw
                if nw >= 20 and ns >= 20:
                    per_chain.append([r['acc'][m]['sw'][e][j] / nw - (r['tot'][e] - r['acc'][m]['sw'][e][j]) / ns for e in EL])
            NW_ = sum(r['acc'][m]['nw'][j] for r in res); TT = sum(r['T'] for r in res)
            sw = {e: sum(r['acc'][m]['sw'][e][j] for r in res) for e in EL}; tt = {e: sum(r['tot'][e] for r in res) for e in EL}
            row = dict(collection=m, coi_id=cid, whole_rate=NW_ / TT, n_chains=len(per_chain))
            for k, e in enumerate(EL):
                row[f'delta_{e}'] = (sw[e] / NW_ - (tt[e] - sw[e]) / (TT - NW_)) if 0 < NW_ < TT else np.nan
                row[f'se_{e}'] = np.std([pc[k] for pc in per_chain], ddof=1) / np.sqrt(len(per_chain)) if len(per_chain) > 2 else np.nan
            d = demo[cid]; P = d['pop']
            row.update(pop=P, dem_share_2020=d['d'] / max(d['d'] + d['r'], 1), hispanic=d['hisp'] / P, black=d['black'] / P,
                       white_nh=d['white'] / P, main_county=max(d['county'], key=d['county'].get))
            rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv('data/derived/clean/community_influence.csv', index=False)
    ok = out[(out.whole_rate > 0.02) & (out.whole_rate < 0.98)].copy()
    ok['z'] = ok.delta_PRE20 / ok.se_PRE20
    pd.set_option('display.width', 250)
    for m in COLLS:
        t = ok[ok.collection == m].reindex(ok[ok.collection == m].delta_PRE20.abs().sort_values(ascending=False).index).head(8)
        print(m); print(t[['coi_id', 'pop', 'whole_rate', 'delta_PRE20', 'se_PRE20', 'dem_share_2020', 'hispanic', 'black', 'main_county']].round(3).to_string(index=False))
