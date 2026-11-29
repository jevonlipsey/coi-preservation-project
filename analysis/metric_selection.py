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
COLLS = ['src_resident', 'src_public_services', 'src_equity', 'src_economic', 'src_composite']


def load():
    df = pd.concat([pd.read_parquet(f) for f in glob.glob('data/derived/replay_src/cog_c55_neutral_*.parquet')], ignore_index=True)
    df = df[df.idx >= 10000].reset_index(drop=True)
    df['chain'] = df.chain_map + '_' + df.rep.astype(str)
    return df


def effect(d, col, hi):
    v = d[col]; q = v.quantile(0.99 if hi else 0.01)
    sel = d[v >= q] if hi else d[v <= q]
    return np.array([sel[f'dem_{e}'].mean() - d[f'dem_{e}'].mean() for e in EL]), len(sel) / len(d)


if __name__ == '__main__':
    df = load(); chains = df.chain.unique(); rng = np.random.default_rng(0)
    groups = {c: g for c, g in df.groupby('chain')}
    rows = []
    for coll in COLLS:
        for m, lab, hi in METRICS:
            est, frac = effect(df, f'{coll}__{m}', hi)
            boots = []
            for _ in range(200):
                d = pd.concat([groups[c] for c in rng.choice(chains, len(chains))], ignore_index=True)
                boots.append(effect(d, f'{coll}__{m}', hi)[0])
            lo, up = np.percentile(boots, [2.5, 97.5], axis=0)
            for e, x, l, u in zip(EL, est, lo, up):
                rows.append(dict(collection=coll, metric=m, metric_label=lab, election=e, delta_seats=x, ci_lo=l, ci_hi=u, selected_frac=frac))
        print('done', coll, flush=True)
    out = pd.DataFrame(rows); out.to_csv('data/derived/clean/metric_selection.csv', index=False)
    t = out[out.collection == 'src_composite'].pivot(index='metric_label', columns='election', values='delta_seats')[EL]
    print(t.round(2).to_string())
