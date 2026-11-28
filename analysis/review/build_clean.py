"""Build the analysis-ready Congress dataset from the replay files. Raw chain outputs are never modified.

in : analysis/review/data/replay_src/cog_c55_*.parquet  (+ cog_enacted.parquet), data/clean/chains.csv (audit)
out: analysis/review/data/clean/congress_plans.parquet   one row per sampled plan (see DATA.md)
     analysis/review/data/clean/congress_plans_sample.csv  first 200 rows, for eyeballing
usage (repo root): python analysis/review/build_clean.py
"""
import glob, os
import numpy as np, pandas as pd

SRC = 'analysis/review/data/replay_src'
OUT = 'analysis/review/data/clean'
BURNIN = 10_000
COLL = {'src_resident': 'resident', 'src_public_services': 'public_services', 'src_equity': 'equity',
        'src_economic': 'economic', 'src_composite': 'composite',
        'src_economic_small': 'economic_feasible', 'src_composite_small': 'composite_feasible'}
METRIC = {'tcp': 'tcp', 'tcp_eqcoi': 'tcp_equal_weights', 'tcp_eqcat': 'tcp_equal_category_weights',
          'tcp_norm': 'tcp_normalized', 'tcp_small': 'tcp_feasible', 'cs': 'split_count', 'frag': 'fragments',
          'se': 'shannon_entropy', 'sre': 'sqrt_entropy', 'effs': 'effective_splits'}
DESIGN = {'neutral': 'neutral', 'tcp': 'tcp_pressure', 'cs': 'splitcount_pressure'}
ELECTIONS = ['PRE20', 'USS20', 'GOV18', 'SOS18', 'ATG18', 'PRE16', 'USS16']


def rename(df):
    ren = {'county_splits': 'county_splits', 'popdev': 'max_pop_dev', 'dem_PRE20tot': 'dem_seats_PRE20_dtotal_rule'}
    ren.update({f'dem_{e}': f'dem_seats_{e}' for e in ELECTIONS})
    ren.update({f'r{i}': f'dem_share_PRE20_sorted_{i}' for i in range(1, 9)})
    for c in df.columns:
        if '__' in c:
            m, k = c.split('__'); ren[c] = f'{COLL[m]}__{METRIC[k]}'
    return df.rename(columns=ren)


def main():
    man = pd.read_csv(f'{OUT}/chains.csv')
    man = man[(man.chamber == 'cog') & (man.county_surcharge == 0.55) & (man.steps_planned == 750_000)]
    key = {(r.objective, r.collection, r.rep): r.chain_id for r in man.itertuples()}
    parts = []
    for f in sorted(glob.glob(f'{SRC}/cog_c55_*.parquet')):
        d = pd.read_parquet(f)
        o, cm, rep = d.objective.iloc[0], d.chain_map.iloc[0], int(d.rep.iloc[0])
        d = d.drop(columns=['objective', 'chain_map', 'rep'])
        d.insert(0, 'chain_id', key[(o, cm, rep)])
        d.insert(1, 'design', DESIGN[o])
        d.insert(2, 'target_collection', COLL.get(cm) if o != 'neutral' else None)
        d.insert(3, 'seed_rep', rep)
        d = d.rename(columns={'idx': 'step'})
        d.insert(5, 'in_burnin', d.step < BURNIN)
        parts.append(d)
    en = pd.read_parquet(f'{SRC}/cog_enacted.parquet').rename(columns={'idx': 'step'})
    en = en.drop(columns=[c for c in ['objective', 'chain_map', 'rep'] if c in en])
    en.insert(0, 'chain_id', 'enacted_2021'); en.insert(1, 'design', 'enacted'); en.insert(2, 'target_collection', None)
    en.insert(3, 'seed_rep', 0); en.insert(5, 'in_burnin', False)
    df = rename(pd.concat(parts + [en], ignore_index=True))
    for c in df.columns:
        if c.startswith('dem_seats') or c == 'county_splits' or c.endswith('__split_count') or c.endswith('__fragments'):
            df[c] = df[c].round().astype('int16')
        elif df[c].dtype == 'float64':
            df[c] = df[c].astype('float32')
    df['design'] = df.design.astype('category'); df['target_collection'] = df.target_collection.astype('category')
    df.insert(0, 'plan_id', df.chain_id + ':' + df.step.astype(str))
    assert df.plan_id.is_unique and not df.drop(columns=['target_collection']).isna().any().any()
    df.to_parquet(f'{OUT}/congress_plans.parquet', index=False)
    df.head(200).to_csv(f'{OUT}/congress_plans_sample.csv', index=False)
    print(df.groupby(['design', 'target_collection'], observed=True, dropna=False).size().to_string())
    print(df.shape, f"{os.path.getsize(f'{OUT}/congress_plans.parquet') / 1e6:.1f} MB")


if __name__ == '__main__':
    main()
