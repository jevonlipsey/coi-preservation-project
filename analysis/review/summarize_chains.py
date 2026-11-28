"""Table 1 rebuilt from all 750k-step chains, with Monte Carlo uncertainty. input: chain_summary.parquet (scan_chains.py)."""
import sys, json, numpy as np, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
s = pd.read_parquet(sys.argv[1])
s['obj'] = s.objective.map({'neutral': 'neu', 'tcp': 'tcp', 'cs': 'cs'})
print('chains', len(s), ' steps', s.n.unique(), '\naccept rate by objective:\n', s.groupby('obj').accept_rate.describe()[['mean', 'min', 'max']])
print('\nESS of dem_wins (batch means, 50 batches) by level/objective:\n', s.groupby(['level', 'obj']).dem_ess.median().unstack().round(0))
# per-config: mean of 2 replicas, MC se combining within-chain batch se and between-replica gap
g = s.groupby(['level', 'county', 'coi_map', 'obj'])
cfg = g.agg(dem=('dem_mean', 'mean'), se_within=('dem_se', lambda x: np.sqrt((x**2).sum()) / len(x)),
            rep_gap=('dem_mean', lambda x: x.max() - x.min()), tcp=('unweighted_tcp_score_mean', 'mean')).reset_index()
cfg['se'] = np.sqrt(cfg.se_within**2 + (cfg.rep_gap / 2)**2 / 2)  # conservative
for lvl in ['cog', 'ss', 'sh']:
    for c in [55, 0]:
        sub = cfg[(cfg.level == lvl) & (cfg.county == c)]
        p = sub.pivot(index='coi_map', columns='obj', values='dem')
        e = sub.pivot(index='coi_map', columns='obj', values='se')
        neu_pool = p['neu'].mean()  # neutral chain doesn't depend on COI map -> pool all 16
        neu_sd_across = p['neu'].std()
        out = pd.DataFrame({'neutral': p.neu, 'tcp_opt': p.tcp, 'cs_opt': p.cs,
                            'tcp-neu(pooled)': p.tcp - neu_pool, 'z_tcp': (p.tcp - neu_pool) / np.sqrt(e.tcp**2 + neu_sd_across**2),
                            'cs-neu': p.cs - neu_pool, 'rep_gap_tcp': sub[sub.obj == 'tcp'].set_index('coi_map').rep_gap})
        print(f'\n===== {lvl}  county {c}: pooled neutral = {neu_pool:.3f} (sd across 8 independent neutral pairs {neu_sd_across:.3f})')
        print(out.round(3).to_string())
# drift: first vs second half
s['half_drift'] = s.dem_mean_h2 - s.dem_mean_h1
print('\nmax |half-to-half drift| in dem_wins by level/obj:\n', s.groupby(['level', 'obj']).half_drift.apply(lambda x: x.abs().max()).unstack().round(3))
# neutral: spearman of each metric (oriented: higher=better preservation) with dem wins
neu = s[s.obj == 'neu']
rows = []
for _, r in neu.iterrows():
    d = json.loads(r.spearman_vs_demwins); d.update(level=r.level, county=r.county, coi_map=r.coi_map); rows.append(d)
sp = pd.DataFrame(rows).groupby(['level', 'county', 'coi_map']).mean()
print('\nNEUTRAL ensembles: Spearman(preservation metric, dem seats), avg of 2 reps:')
print(sp[['unweighted_tcp_score', 'communities_split', 'shannon_entropy', 'sr_entropy', 'effective_splits', 'even_splits', 'county_split_count', 'cut_edges']].round(2).to_string())
# conditional: top 10% / top 1% preserving plans in neutral ensemble
rows = []
for _, r in neu.iterrows():
    d = json.loads(r.cond_top)
    rows.append(dict(level=r.level, county=r.county, coi_map=r.coi_map, base=r.dem_mean,
                     tcp10=d['unweighted_tcp_score@0.9'][0], tcp1=d['unweighted_tcp_score@0.99'][0],
                     cs10=d['communities_split@0.9'][0], cs1=d['communities_split@0.99'][0],
                     se10=d['shannon_entropy@0.9'][0], effs10=d['effective_splits@0.9'][0]))
ct = pd.DataFrame(rows).groupby(['level', 'county', 'coi_map']).mean()
print('\nNEUTRAL ensembles: mean dem seats among the top-10% / top-1% most-preserving plans (selection, no optimization):')
print(ct.round(2).to_string())
s.drop(columns=['metric_spearman']).to_csv(sys.argv[2], index=False)
