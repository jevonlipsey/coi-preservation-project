"""Cross-map analysis on replayed plans. usage: python analyze_replay.py REPLAY_DIR LEVEL COUNTY"""
import sys, glob, numpy as np, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
D, LVL, C = sys.argv[1], sys.argv[2], int(sys.argv[3])
MAPS = ['all_maps', 'community', 'economy', 'government_based', 'mixed_fillers', 'people_based', 'representable', 'superclean']
EL = ['PRE20', 'PRE20tot', 'USS20', 'PRE16', 'USS16', 'GOV18', 'ATG18', 'SOS18']
df = pd.concat([pd.read_parquet(f) for f in glob.glob(f'{D}/{LVL}_c{C}_*.parquet')], ignore_index=True)
df = df[df.idx >= 10000]  # drop burn-in
import os
en = pd.read_parquet(f'{D}/{LVL}_enacted.parquet') if (C == 55 and os.path.exists(f'{D}/{LVL}_enacted.parquet')) else None
neu = df[df.objective == 'neutral']
print(f'{LVL} county {C}: plans', len(df), ' neutral plans', len(neu), ' max popdev', round(df.popdev.max(), 4))
print('\n[A] Common NEUTRAL ensemble (all 16 neutral chains pooled). Mean dem seats overall vs. among top-10%/top-1% plans by each map\'s TCP:')
base = {e: neu[f'dem_{e}'].mean() for e in EL}
rows = []
for m in MAPS:
    for metric, sign in [('tcp', 1), ('tcp_norm', 1), ('cs', -1), ('se', -1)]:
        v = sign * neu[f'{m}__{metric}']
        for q in (0.9, 0.99):
            sel = neu[v >= v.quantile(q)]
            r = dict(map=m, metric=metric, top=f'{int(round((1-q)*100))}%', n=len(sel))
            for e in EL: r[e] = sel[f'dem_{e}'].mean() - base[e]
            rows.append(r)
A = pd.DataFrame(rows)
print('baseline seats:', {k: round(v, 3) for k, v in base.items()})
print(A[A.metric == 'tcp'].round(3).to_string(index=False))
print('\n  same, other metrics, top 10% only, PRE20 two-party / PRE20 total-vote / USS20:')
print(A[(A.metric != 'tcp') & (A.top == '10%')].pivot(index='map', columns='metric', values='PRE20').round(3).to_string())
A.to_csv(f'{D}/../{LVL}_c{C}_selection_effects.csv', index=False)

print('\n[B] Neutral ensemble: Spearman correlation between maps\' TCP scores (do the COI collections agree?)')
print(neu[[f'{m}__tcp' for m in MAPS]].rank().corr().rename(index=lambda s: s.split('__')[0], columns=lambda s: s.split('__')[0][:8]).round(2).to_string())

print('\n[C] Neutral ensemble: Spearman among metrics for each map (oriented so + = agree on "better preserved")')
for m in ['representable', 'superclean', 'economy', 'all_maps']:
    X = pd.DataFrame({'TCP': neu[f'{m}__tcp'], 'TCPnorm': neu[f'{m}__tcp_norm'], '-EffS': -neu[f'{m}__effs'], '-SE': -neu[f'{m}__se'],
                      '-SRE': -neu[f'{m}__sre'], '-CS': -neu[f'{m}__cs'], '-frag': -neu[f'{m}__frag'], '-countysplit': -neu.county_splits})
    print('  --', m); print(X.rank().corr().round(2).to_string())

print('\n[D] Optimized chains: seat shift vs pooled neutral under every election (robustness of the partisan lever)')
rows = []
for (obj, cm), g in df[df.objective != 'neutral'].groupby(['objective', 'chain_map']):
    r = dict(objective=obj, chain_map=cm)
    for e in EL: r[e] = g[f'dem_{e}'].mean() - base[e]
    r['own_tcp_gain'] = g[f'{cm}__tcp'].mean() - neu[f'{cm}__tcp'].mean()
    r['own_tcpnorm_gain'] = g[f'{cm}__tcp_norm'].mean() - neu[f'{cm}__tcp_norm'].mean()
    rows.append(r)
print(pd.DataFrame(rows).round(3).to_string(index=False))

print('\n[E] Cross-effects: optimizing map X (rows) changes TCP of map Y (cols) by (opt - neutral):')
M = pd.DataFrame({cm: {m[:8]: g[f'{m}__tcp'].mean() - neu[f'{m}__tcp'].mean() for m in MAPS}
                  for cm, g in df[df.objective == 'tcp'].groupby('chain_map')}).T
print(M.round(4).to_string())

if en is not None:
    print('\n[F] Enacted 2021 plan: percentile within pooled neutral ensemble (higher pct = more preserving than neutral)')
    rows = []
    for m in MAPS:
        r = dict(map=m)
        for metric, sign in [('tcp', 1), ('tcp_norm', 1), ('cs', -1), ('se', -1), ('effs', -1)]:
            r[metric] = (sign * neu[f'{m}__{metric}'] < sign * en[f'{m}__{metric}'].iloc[0]).mean() * 100
        rows.append(r)
    print(pd.DataFrame(rows).round(1).to_string(index=False))
    print('county splits pct (fewer=better):', round((neu.county_splits > en.county_splits.iloc[0]).mean() * 100, 1), ' enacted county splits', en.county_splits.iloc[0])
    for e in EL:
        print(f'  {e}: enacted seats {en[f"dem_{e}"].iloc[0]:.0f}; neutral P(seats >= enacted) = {(neu[f"dem_{e}"] >= en[f"dem_{e}"].iloc[0]).mean():.3f}, mean {base[e]:.2f}')
