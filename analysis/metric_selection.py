"""Pick the 1% of neutral Congress maps that score best on each preservation metric, for each collection,
and report the change in expected Democratic seats under 7 elections, with a chain-bootstrap 95% interval.
usage (repo root): python analysis/metric_selection.py   -> data/derived/clean/metric_selection.csv
"""
import glob, numpy as np, pandas as pd
EL = ['PRE20', 'USS20', 'GOV18', 'SOS18', 'ATG18', 'PRE16', 'USS16']
# (column suffix, label, higher is better?)
METRICS = [('tcp', 'TCP (population-weighted)', True), ('tcp_eqcoi', 'TCP (every community equal)', True),
           ('cs', 'Split count', False), ('frag', 'Fragments', False), ('se', 'Shannon entropy', False),
           ('sre', 'Square-root entropy', False), ('effs', 'Effective splits', False)]
COLLS = ['src_resident', 'src_public_services', 'src_equity', 'src_economic', 'src_composite', 'src_economic_small', 'src_composite_small']


def load():
    dense = glob.glob('data/derived/replay_src_thin10/cog_c55_neutral_*.parquet')   # every 10th step, when present
    files = dense or glob.glob('data/derived/replay_src/cog_c55_neutral_*.parquet')
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    small = glob.glob('data/derived/replay_src_thin10_small/cog_c55_neutral_*.parquet')   # Basin-free collections (feasibility rule)
    if dense and small:
        sm = pd.concat([pd.read_parquet(f) for f in small], ignore_index=True)
        keep = ['chain_map', 'rep', 'idx'] + [c for c in sm if c.startswith(('src_composite_small__', 'src_economic_small__'))]
        df = df.merge(sm[keep], on=['chain_map', 'rep', 'idx'], how='left', validate='one_to_one')
    df = df[df.idx >= 10000].reset_index(drop=True)
    df['chain'] = df.chain_map + '_' + df.rep.astype(str)
    return df


def effect(d, col, hi):
    v = d[col]; q = v.quantile(0.99 if hi else 0.01)
    sel = d[v >= q] if hi else d[v <= q]
    return np.array([sel[f'dem_{e}'].mean() - d[f'dem_{e}'].mean() for e in EL]), len(sel) / len(d)


if __name__ == '__main__':
    df = load(); chains = df.chain.unique(); rng = np.random.default_rng(0)
    idx = {c: np.flatnonzero(df.chain.to_numpy() == c) for c in chains}
    combos = [(coll, m, lab, hi) for coll in COLLS for m, lab, hi in METRICS if f'{coll}__{m}' in df]
    est = {k[:2]: effect(df, f'{k[0]}__{k[1]}', k[3]) for k in combos}
    boots = {k[:2]: [] for k in combos}
    for b in range(200):                     # resample whole chains: within-chain plans are correlated
        d = df.iloc[np.concatenate([idx[c] for c in rng.choice(chains, len(chains))])]
        for coll, m, lab, hi in combos:
            boots[(coll, m)].append(effect(d, f'{coll}__{m}', hi)[0])
        if b % 50 == 0: print('bootstrap', b, flush=True)
    rows = []
    for coll, m, lab, hi in combos:
        (x, frac), bs = est[(coll, m)], np.array(boots[(coll, m)])
        lo, up = np.percentile(bs, [2.5, 97.5], axis=0)
        for e, xv, l, u in zip(EL, x, lo, up):
            rows.append(dict(collection=coll, metric=m, metric_label=lab, election=e, delta_seats=xv, ci_lo=l, ci_hi=u,
                             selected_frac=frac, n_plans=len(df)))
    out = pd.DataFrame(rows); out.to_csv('data/derived/clean/metric_selection.csv', index=False)
    t = out[out.collection == 'src_composite'].pivot(index='metric_label', columns='election', values='delta_seats')[EL]
    print(t.round(2).to_string())
