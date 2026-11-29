"""How competitive is each election on neutral Congress maps? Replays the 16 neutral chains (county surcharge 0.55)
every THIN steps and records every district's two-party D share under all 7 elections.
usage (repo root): python analysis/competitiveness.py [THIN] [n_workers]   -> data/derived/clean/competitiveness.parquet
"""
import sys, os, gzip, json, glob
import numpy as np, pandas as pd
from multiprocessing import Pool

THIN = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
NW = int(sys.argv[2]) if len(sys.argv) > 2 else 8
K, BURN = 8, 10000
EL = ['PRE20', 'USS20', 'GOV18', 'SOS18', 'ATG18', 'PRE16', 'USS16']


def votes():
    g = json.load(open('data/inputs/coi-graphs/co_cog_all_maps.json'))
    return {e: (np.array([n[f'{e}D'] for n in g['nodes']], float), np.array([n[f'{e}R'] for n in g['nodes']], float)) for e in EL}


def work(gdir):
    V = votes()
    base = json.load(open(os.path.join(gdir, 'base_assignment.json')))
    a = np.empty(len(base), np.int16)
    for k, v in base.items():
        a[int(k)] = int(v)
    rows = []
    with gzip.open(os.path.join(gdir, 'diffs.jsonl.gz'), 'rt') as f:
        for step, line in enumerate(f, start=1):
            if len(line) > 3:
                for d, nodes in json.loads(line).items():
                    a[nodes] = int(d)
            if step % THIN == 0 and step >= BURN:
                for e, (dv, rv) in V.items():
                    dd, rr = np.bincount(a, dv, K), np.bincount(a, rv, K)
                    sh = np.sort(dd / (dd + rr))
                    rows.append(dict(chain=gdir.split('/')[-1], idx=step, election=e, **{f's{i + 1}': sh[i] for i in range(K)}))
    print('done', gdir.split('/')[-1], flush=True)
    return rows


if __name__ == '__main__':
    gdirs = sorted(glob.glob('data/gallery/neutral/*/cog/county_55_coi_0/*_750000_v*'))
    with Pool(NW) as p:
        out = pd.DataFrame([r for rs in p.map(work, gdirs) for r in rs])
    s = out[[f's{i}' for i in range(1, 9)]].to_numpy()
    out['n_within_2pts'] = (np.abs(s - 0.5) < 0.02).sum(1)
    out['closest_pts'] = np.abs(s - 0.5).min(1) * 100
    out['dem_seats'] = (s > 0.5).sum(1)
    out.to_parquet('data/derived/clean/competitiveness.parquet', index=False)
    print(out.groupby('election')[['n_within_2pts', 'closest_pts', 'dem_seats']].mean().round(2).to_string())
