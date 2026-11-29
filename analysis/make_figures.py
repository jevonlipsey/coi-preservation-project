"""Poster/paper figures. Run from repo root: python analysis/make_figures.py [fig keys...]
All partisan numbers: Colorado congressional maps (8 seats), county preservation on (surcharge 0.55),
2020 presidential votes, a seat is Democratic when the district's two-party D share > 50%.
"""
import sys, glob, json
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
sys.path.insert(0, 'analysis')
from figstyle import *

setup()
import os, figstyle
SET = os.environ.get('SET', 'src')   # 'src' = source-based collections (the paper); 'orig' = the draft's 8
REPLAY = 'data/derived/replay' if SET == 'orig' else 'data/derived/replay_src'
if SET == 'src':
    ORDER = ['src_resident', 'src_public_services', 'src_equity', 'src_economic', 'src_composite']
    NAMES.update({'src_resident': 'Resident submissions', 'src_public_services': 'Public-service districts',
                  'src_equity': 'Equity layers', 'src_economic': 'Economic layers', 'src_composite': 'All layers combined'})
    LAYER = {'Resident submissions': '#00b894', 'Libraries & parks': '#f2a600', 'Impacted & tribal': '#ee7fac',
             'Oil & gas': '#6a4ce2', 'Ski & federal lands': '#cfcfcf'}
if SET == 'orig':  # the draft's 8 collections; superseded by SET=src (figures/)
    figstyle.OUT = figstyle.OUT / 'archive' / 'draft_collections'; figstyle.OUT.mkdir(parents=True, exist_ok=True)
_cache = {}
COLL_COL = {'src_resident': '#00b894', 'src_public_services': '#f2a600', 'src_equity': '#ee7fac', 'src_economic': '#6a4ce2', 'src_composite': '#555555'}


DENSE = 'data/derived/replay_src_thin10'   # neutral chains replayed every 10th step (10x denser); used when present


def replay():
    if 'df' not in _cache:
        files = glob.glob(f'{REPLAY}/cog_c55_*.parquet')
        if SET == 'src' and os.environ.get('DENSE', '1') == '1' and glob.glob(f'{DENSE}/cog_c55_neutral_*.parquet'):
            files = [f for f in files if '_neutral_' not in f] + glob.glob(f'{DENSE}/cog_c55_neutral_*.parquet')
        df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
        _cache['df'] = df[df.idx >= 10000]  # first 10k steps dropped as burn-in
        _cache['en'] = pd.read_parquet(f'{REPLAY}/cog_enacted.parquet')
    return _cache['df'], _cache['en']


def batch_se(x, nb=40):
    x = np.asarray(x, float); n = len(x) // nb * nb
    b = x[:n].reshape(nb, -1).mean(1)
    return b.std(ddof=1) / np.sqrt(nb)


def chain_mean_se(g, col):
    ms, ses = [], []
    for _, c in g.groupby(['chain_map', 'rep']):
        c = c.sort_values('idx'); ms.append(c[col].mean()); ses.append(batch_se(c[col]))
    ms, ses = np.array(ms), np.array(ses)
    return ms.mean(), np.sqrt((ses**2).sum()) / len(ms)


def ylabels(ax, keys, y):
    ax.set_yticks(y); ax.set_yticklabels([NAMES[k] for k in keys])
    ax.tick_params(axis='y', length=0)


# ---------------------------------------------------------------- 1
def fig_metrics():
    cases = [('Kept whole', [1.0]), ('Small nibble  95/5', [.95, .05]), ('Lopsided  75/25', [.75, .25]),
             ('Even split  50/50', [.5, .5]), ('Three-way  34/33/33', [.34, .33, .33])]
    def metrics(x):
        x = np.array(x)
        return {'TCP': (x**2).sum(), 'Shannon\nentropy': abs(-(x * np.log2(x)).sum()),
                'Square-root\nentropy': np.sqrt(x).sum(), 'Counted\nas split?': float(len(x) > 1)}
    worst, best = metrics([1/3] * 3), metrics([1.0])
    cols = list(best)
    fig = plt.figure(figsize=(12, 6))
    header(fig, 'Preservation metrics for one split community', 'Four ways to score the same community split')
    ax = fig.add_axes([0.04, 0.03, 0.92, 0.75]); ax.axis('off')
    X0, DX = 5.0, 1.75
    ax.set_xlim(-0.1, X0 + DX * (len(cols) - 1) + 0.85); ax.set_ylim(len(cases) - 0.45, -1.0)
    shades = ['#4a4a4a', '#9c9c9c', '#d4d4d4']
    ax.text(0, -0.62, 'How the community is divided among districts', fontsize=11, color=INK2, va='center')
    for j, c in enumerate(cols):
        ax.text(X0 + j * DX, -0.62, c, ha='center', va='center', fontsize=12, color=INK, fontweight='bold' if c == 'TCP' else 'normal')
    cmap = plt.get_cmap('Oranges')
    for i, (lab, x) in enumerate(cases):
        ax.text(0, i, lab, va='center', fontsize=12, color=INK)
        left = 2.45
        for k, v in enumerate(x):
            ax.add_patch(Rectangle((left, i - 0.27), 1.75 * v, 0.54, color=shades[k], lw=0)); left += 1.75 * v
        m = metrics(x)
        for j, c in enumerate(cols):
            dmg = (best[c] - m[c]) / (best[c] - worst[c]) if c == 'TCP' else (m[c] - best[c]) / (worst[c] - best[c])
            cx = X0 + j * DX
            ax.add_patch(Rectangle((cx - 0.75, i - 0.36), 1.5, 0.72, color=cmap(0.07 + 0.75 * dmg), lw=0))
            txt = ('yes' if m[c] else 'no') if c.startswith('Counted') else f'{m[c]:.2f}'
            ax.text(cx, i, txt, ha='center', va='center', fontsize=13, color=INK if dmg < 0.65 else 'white',
                    fontweight='bold' if c == 'TCP' else 'normal')
    ax.add_patch(Rectangle((X0 - 0.82, -0.9), 1.64, len(cases) + 0.32, fill=False, ec=INK, lw=1.5))
    save(fig, 'fig1_metrics_explainer')


# ---------------------------------------------------------------- 2
def fig_composition():
    import geopandas as gpd
    def cid(row):
        for col in ["entry_ID", "cluster", "GEOID", "OBJECTID", "id", "NAME"]:
            v = row.get(col)
            if not pd.isna(v) and str(v).strip() not in ("None", "nan", ""): return str(v).strip()
        return f"coi_{row.name}"
    other = 'Other layers' if SET == 'orig' else 'Ski & federal lands'
    layer_of = lambda c: ('Resident submissions' if ('represent' in c or 'superclean' in c or c == '-') else
                          'Libraries & parks' if c in ('libraries', 'parks and rec') else
                          'Oil & gas' if c == 'oil and gas' else
                          'Impacted & tribal' if (SET == 'src' and c in ('disproportionately_impacted_community', 'native')) else other)
    rows = {}
    for m in ORDER:
        gj = json.load(open(f'data/inputs/coi-graphs/co_cog_{m}.json'))
        pops = {}
        for nd in gj['nodes']:
            for k, d in (nd.get('COI_POPS') or {}).items(): pops[k] = pops.get(k, 0) + d['pop']
        g = gpd.read_file(f"data/inputs/coi-maps/{m}.geojson")
        g['cid'] = g.apply(cid, axis=1)
        cat = dict(zip(g.cid, g['category'] if 'category' in g else ['-'] * len(g)))
        s = pd.Series(pops)
        lay = pd.Series({k: layer_of(str(cat.get(k, '-'))) for k in s.index})
        rows[m] = (s.groupby(lay).sum() / s.sum(), len(s))
    fig, ax = plt.subplots(figsize=(12, 5.4 + 0.5 * (len(ORDER) - 4)))
    fig.subplots_adjust(left=0.27, right=0.9, top=0.78, bottom=0.2)
    header(fig, 'Composition of each COI collection', "Share of each collection's TCP score, by data source")
    y = np.arange(len(ORDER))[::-1]
    for yi, m in zip(y, ORDER):
        shares, n = rows[m]; left = 0
        for L, col in LAYER.items():
            w = shares.get(L, 0)
            if w <= 0: continue
            ax.barh(yi, w, left=left, color=col, height=0.62, edgecolor='white', linewidth=2)
            if w > 0.1:
                ax.text(left + w / 2, yi, f'{w:.0%}', ha='center', va='center', fontsize=12, color='white' if L == 'Oil & gas' else INK)
            elif w > 0.04:
                ax.text(left + w / 2, yi, f'{w:.0%}', ha='center', va='center', fontsize=9, color='white' if L == 'Oil & gas' else INK)
            left += w
        ax.text(1.015, yi, f'{n} COIs', va='center', fontsize=11, color=INK2)
    ylabels(ax, ORDER, y)
    ax.set_xlim(0, 1); ax.set_xticks([0, .25, .5, .75, 1]); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:.0%}'))
    ax.spines['left'].set_visible(False)
    ax.legend([Rectangle((0, 0), 1, 1, color=c) for c in LAYER.values()], LAYER.keys(), ncol=len(LAYER),
              loc='upper center', bbox_to_anchor=(0.5, -0.12))
    save(fig, 'fig2_collection_composition')


# ---------------------------------------------------------------- 3
def fig_basin_map():
    import geopandas as gpd
    from shapely.geometry import Point
    v = gpd.read_file('data/inputs/census_vtds/co.shp')
    gj = json.load(open('data/inputs/coi-graphs/co_cog_economy.json'))
    share = np.array([(nd.get('COI_POPS') or {}).get('coi_1', {}).get('pop', 0) / max(nd['TOTPOP'], 1) for nd in gj['nodes']])
    v['inside'] = share > 0.5
    pop_in = sum((nd.get('COI_POPS') or {}).get('coi_1', {}).get('pop', 0) for nd in gj['nodes'])
    tot = sum(nd['TOTPOP'] for nd in gj['nodes'])
    fig = plt.figure(figsize=(10, 7.6))
    header(fig, 'The Denver Basin community in the economic layers',
           f'One polygon in the Economic layers: {pop_in/1e6:.1f}M people ({pop_in/tot:.0%} of Colorado), 60% Democratic')
    ax = fig.add_axes([0.06, 0.08, 0.88, 0.76])
    v[~v.inside].plot(ax=ax, color='#f1f1f1', linewidth=0)
    v[v.inside].plot(ax=ax, color=LAYER['Oil & gas'], alpha=0.85, linewidth=0)
    v.dissolve('COUNTYFP20').boundary.plot(ax=ax, color='white', linewidth=0.6)
    v.dissolve().boundary.plot(ax=ax, color='#999999', linewidth=0.8)
    cities = {'Fort Collins': (-105.08, 40.59), 'Greeley': (-104.71, 40.42), 'Boulder': (-105.27, 40.01), 'Denver': (-104.99, 39.74),
              'Colorado Springs': (-104.82, 38.83), 'Pueblo': (-104.61, 38.25), 'Grand Junction': (-108.55, 39.06)}
    pts = gpd.GeoSeries([Point(xy) for xy in cities.values()], crs=4326).to_crs(v.crs)
    for name, p in zip(cities, pts):
        ax.plot(p.x, p.y, 'o', ms=6, color=INK, mec='white', mew=1.2)
        ax.annotate(name, (p.x, p.y), xytext=(7, 4), textcoords='offset points', fontsize=12, color=INK,
                    path_effects=[pe.withStroke(linewidth=3.5, foreground='white')])
    ax.set_axis_off(); ax.set_aspect('equal')
    fig.legend([Rectangle((0, 0), 1, 1, color=LAYER['Oil & gas'])], ['precincts inside the oil & gas polygon'],
               loc='lower center', bbox_to_anchor=(0.5, 0.01))
    save(fig, 'fig3_front_range_basin')


# ---------------------------------------------------------------- 4
def fig_headline():
    df, _ = replay()
    neu = df[df.objective == 'neutral']
    nm, nse = chain_mean_se(neu, 'dem_PRE20')
    fig, ax = plt.subplots(figsize=(12, 5.4))
    fig.subplots_adjust(left=0.27, right=0.9, top=0.78, bottom=0.16)
    header(fig, 'Seat change under TCP pressure, by collection', 'Change in expected Democratic seats (of 8) vs. neutral maps. Whiskers: 95% interval for the average')
    y = np.arange(len(ORDER))[::-1]
    ax.axvline(0, color=NEUTRAL, lw=1.5, zorder=1)
    for yi, m in zip(y, ORDER):
        mm, se = chain_mean_se(df[(df.objective == 'tcp') & (df.chain_map == m)], 'dem_PRE20')
        d, ci = mm - nm, 1.96 * np.hypot(se, nse)
        col = DEM if d > 0 else REP
        ax.barh(yi, d, height=0.5, color=col, alpha=0.9, zorder=2)
        ax.errorbar(d, yi, xerr=ci, fmt='none', ecolor=INK, elinewidth=1.4, capsize=4, zorder=3)
        ax.text(d + np.sign(d) * (ci + 0.015), yi, f'{d:+.2f}', va='center', ha='left' if d > 0 else 'right',
                fontsize=13, fontweight='bold', color=INK)
    ylabels(ax, ORDER, y)
    ax.set_xlim(-0.4, 0.4); ax.spines['left'].set_visible(False)
    ax.set_xlabel(f'0 = neutral maps ({nm:.2f} Democratic seats on average)', color=INK2)
    ax.text(-0.39, y[0] + 0.62, '◀ more Republican', color=REP, fontsize=12, fontweight='bold')
    ax.text(0.39, y[0] + 0.62, 'more Democratic ▶', color=DEM, fontsize=12, fontweight='bold', ha='right')
    ax.set_ylim(-0.6, len(ORDER) - 0.2)
    save(fig, 'fig4_seat_shift_congress')


# ---------------------------------------------------------------- 5
def fig_cherry():
    df, _ = replay()
    neu = df[df.objective == 'neutral']
    groups = [('All neutral maps', neu, NEUTRAL)]
    pair = [('superclean', 'economy')] if SET == 'orig' else [('src_resident', 'src_economic')]
    for m, col in zip(pair[0], [LAYER['Resident submissions'], LAYER['Oil & gas']]):
        v = neu[f'{m}__tcp']; groups.append((f'Best 1% for {NAMES[m]}', neu[v >= v.quantile(0.99)], col))
    seats = np.arange(4, 7); w = 0.27
    fig, ax = plt.subplots(figsize=(11, 7))
    fig.subplots_adjust(left=0.1, right=0.9, top=0.62, bottom=0.1)
    header(fig, 'Seat distribution among the most-preserving neutral plans', f'All {len(neu):,} neutral plans vs. the 1% that best preserve one collection (TCP)')
    for k, (lab, g, col) in enumerate(groups):
        p = g.dem_PRE20.value_counts(normalize=True).reindex(seats, fill_value=0)
        ax.bar(seats + (k - 1) * w, p.values, width=w - 0.03, color=col, label=f'{lab} (avg {g.dem_PRE20.mean():.2f} D)')
        for s_, pv in zip(seats, p.values):
            ax.text(s_ + (k - 1) * w, pv + 0.012, f'{pv:.0%}', ha='center', fontsize=11, color=INK)
    ax.set_xticks(seats); ax.set_xticklabels([f'{s} D – {8 - s} R' for s in seats], fontsize=13, color=INK)
    ax.tick_params(axis='x', length=0)
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=1, fontsize=12)
    save(fig, 'fig5_cherry_pick')


# ---------------------------------------------------------------- 6
def fig_elections():
    df, _ = replay()
    neu = df[df.objective == 'neutral']
    EL = [('PRE20', '2020\nPresident'), ('USS20', '2020\nSenate'), ('GOV18', '2018\nGovernor'), ('SOS18', '2018\nSec. State'),
          ('ATG18', '2018\nAtty Gen.'), ('PRE16', '2016\nPresident'), ('USS16', '2016\nSenate')]
    rows = [(NAMES[m], df[(df.objective == 'tcp') & (df.chain_map == m)]) for m in ORDER]
    if (df.objective == 'cs').any():   # split-count chains finish in wave 2
        rows.append(('Split-count pressure (avg)', df[df.objective == 'cs']))
    M = np.array([[g[f'dem_{e}'].mean() - neu[f'dem_{e}'].mean() for e, _ in EL] for _, g in rows])
    fig = plt.figure(figsize=(12, 6.2 if len(rows) > len(ORDER) else 5.6))
    header(fig, 'Seat change under TCP pressure, by election', 'Pressure chains toward each collection, scored under seven statewide elections')
    ax = fig.add_axes([0.27, 0.2, 0.63, 0.55])
    lim = 0.3
    ax.imshow(M, cmap='RdBu', vmin=-lim, vmax=lim, aspect='auto')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f'{M[i, j]:+.2f}', ha='center', va='center', fontsize=12, color='white' if abs(M[i, j]) > 0.18 else INK)
    ax.set_xticks(range(len(EL))); ax.set_xticklabels([l for _, l in EL], fontsize=11)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r for r, _ in rows])
    ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
    if len(rows) > len(ORDER): ax.axhline(len(ORDER) - 0.5, color='white', lw=5)
    ax.axvline(0.5, color='white', lw=5)
    ax.xaxis.tick_top()
    fig.text(0.585, 0.12, '◀ more Republican seats', color=REP, fontsize=12, fontweight='bold', ha='right')
    fig.text(0.615, 0.12, 'more Democratic seats ▶', color=DEM, fontsize=12, fontweight='bold', ha='left')
    save(fig, 'fig6_election_robustness')


# ---------------------------------------------------------------- 7
def fig_enacted():
    df, en = replay()
    m = 'superclean' if SET == 'orig' else 'src_resident'; col = f'{m}__tcp'
    neu = df[df.objective == 'neutral'][col]
    tcp = df[(df.objective == 'tcp') & (df.chain_map == m)][col]
    e = en[col].iloc[0]
    fig, ax = plt.subplots(figsize=(11, 6))
    fig.subplots_adjust(left=0.08, right=0.92, top=0.76, bottom=0.2)
    header(fig, 'Resident-submission TCP of simulated and enacted plans', 'Resident-submission TCP of every simulated congressional map')
    bins = np.linspace(0.76, 0.975, 70)
    ax.hist(neu.clip(lower=0.76), bins=bins, density=True, color=NEUTRAL, alpha=0.55, histtype='stepfilled')
    ax.hist(tcp.clip(lower=0.76), bins=bins, density=True, color=PRESSURE, alpha=0.55, histtype='stepfilled')
    ax.hist(neu.clip(lower=0.76), bins=bins, density=True, color='#7a7a7a', histtype='step', lw=1.5)
    ax.hist(tcp.clip(lower=0.76), bins=bins, density=True, color='#c4541c', histtype='step', lw=1.5)
    top = ax.get_ylim()[1]
    ax.plot([e, e], [0, top * 0.98], color=ENACTED, lw=2.5)
    ax.text(e, top * 1.0, 'Enacted 2021 plan', ha='center', va='bottom', fontsize=12, fontweight='bold', color=INK)
    pn, pt = (neu < e).mean(), (tcp < e).mean()
    ax.text(0.77, top * 0.86, f'Neutral maps:\nthe enacted plan beats {pn:.0%}', fontsize=12, color='#555555', va='top')
    ax.text(0.77, top * 0.56, f'COI-pressure maps:\nthe enacted plan beats {pt:.0%}', fontsize=12, color='#c4541c', va='top')
    ax.set_ylim(0, top * 1.08)
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    ax.set_xlim(0.76, 0.975)
    ax.set_xlabel('TCP for resident-submitted communities   (higher = kept together)')
    fig.legend([Rectangle((0, 0), 1, 1, color=NEUTRAL, alpha=.6), Rectangle((0, 0), 1, 1, color=PRESSURE, alpha=.6),
                Line2D([], [], color=ENACTED, lw=2.5)],
               ['Neutral maps (no COI pressure)', 'Maps under mild COI pressure', 'Enacted plan'],
               loc='lower center', ncol=3, bbox_to_anchor=(0.5, 0.01))
    save(fig, 'fig7_enacted_plan')


# ---------------------------------------------------------------- 8
def fig_weights():
    df, _ = replay()
    neu = df[df.objective == 'neutral']; base = neu.dem_PRE20.mean()
    W = [('tcp', 'Population weights', '#f47230'),
         ('tcp_eqcoi', 'Every community equal', '#f9c4a6'),
         ('tcp_small', 'Drop communities bigger than a district', 'white')]
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.subplots_adjust(left=0.27, right=0.9, top=0.72, bottom=0.14)
    header(fig, 'Selection effect under three community weightings', 'Change in Democratic seats among the 1% of neutral maps that best preserve each collection')
    y = np.arange(len(ORDER))[::-1] * 1.0; h = 0.26
    ax.axvline(0, color=NEUTRAL, lw=1.5)
    for k, (key, lab, col) in enumerate(W):
        for yi, m in zip(y, ORDER):
            v = neu[f'{m}__{key}']; d = neu[v >= v.quantile(0.99)].dem_PRE20.mean() - base
            yy = yi + (1 - k) * h
            ax.barh(yy, d, height=h - 0.04, color=col, edgecolor='#f47230', lw=1.2, label=lab if yi == y[0] else None)
            ax.text(d + (0.012 if d >= 0 else -0.012), yy, f'{d:+.2f}', va='center', ha='left' if d >= 0 else 'right', fontsize=10.5, color=INK)
    ylabels(ax, ORDER, y)
    ax.set_xlim(-0.6, 0.6); ax.spines['left'].set_visible(False)
    ax.set_xlabel('◀ more Republican          Δ Democratic seats          more Democratic ▶', color=INK2)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=11)
    save(fig, 'fig8_weights_matter')


def fig_selection_elections():
    df, _ = replay()
    neu = df[df.objective == 'neutral']
    EL = [('PRE20', '2020\nPresident'), ('USS20', '2020\nSenate'), ('GOV18', '2018\nGovernor'), ('SOS18', '2018\nSec. State'),
          ('ATG18', '2018\nAtty Gen.'), ('PRE16', '2016\nPresident'), ('USS16', '2016\nSenate')]
    M = []
    for m in ORDER:
        v = neu[f'{m}__tcp']; sel = neu[v >= v.quantile(0.99)]
        M.append([sel[f'dem_{e}'].mean() - neu[f'dem_{e}'].mean() for e, _ in EL])
    M = np.array(M)
    fig = plt.figure(figsize=(12, 3.2 + 0.6 * len(ORDER)))
    header(fig, 'Seat change among the best 1% of neutral plans, by election', 'Change in Democratic seats among the 1% of neutral maps that best preserve each collection')
    ax = fig.add_axes([0.27, 0.16, 0.63, 0.56])
    ax.imshow(M, cmap='RdBu', vmin=-0.45, vmax=0.45, aspect='auto')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f'{M[i, j]:+.2f}', ha='center', va='center', fontsize=12, color='white' if abs(M[i, j]) > 0.27 else INK)
    ax.set_xticks(range(len(EL))); ax.set_xticklabels([l for _, l in EL], fontsize=11)
    ylabels(ax, ORDER, range(len(ORDER)))
    [sp.set_visible(False) for sp in ax.spines.values()]; ax.tick_params(length=0); ax.xaxis.tick_top()
    fig.text(0.585, 0.06, '◀ more Republican seats', color=REP, fontsize=12, fontweight='bold', ha='right')
    fig.text(0.615, 0.06, 'more Democratic seats ▶', color=DEM, fontsize=12, fontweight='bold', ha='left')
    save(fig, 'fig9_selection_by_election')


def fig_enacted_percentiles():
    df, en = replay()
    neu = df[df.objective == 'neutral']
    pct = [100 * (neu[f'{m}__tcp'] < en[f'{m}__tcp'].iloc[0]).mean() for m in ORDER]
    fig, ax = plt.subplots(figsize=(12, 3.4 + 0.55 * len(ORDER)))
    fig.subplots_adjust(left=0.27, right=0.9, top=0.72, bottom=0.17)
    header(fig, 'Enacted-plan TCP percentile, by collection', 'Percent of neutral maps the 2021 enacted plan beats on each collection\'s TCP')
    y = np.arange(len(ORDER))[::-1]
    ax.axvline(50, color=NEUTRAL, lw=1.5, ls='--')
    for yi, m, p in zip(y, ORDER, pct):
        ax.barh(yi, p, height=0.55, color=COLL_COL.get(m, ENACTED), alpha=1 if p >= 50 else 0.45)
        ax.text(p + 1.2, yi, f'{p:.0f}%', va='center', fontsize=13, fontweight='bold', color=INK, zorder=5,
                bbox=dict(facecolor='white', edgecolor='none', pad=1.5))
    ylabels(ax, ORDER, y); ax.set_xlim(0, 100); ax.spines['left'].set_visible(False)
    ax.text(50.8, y[0] + 0.5, 'median legal map (beats 50% by definition)', fontsize=10.5, color=INK2)
    ax.set_xlabel('◀ splits these communities more than usual          keeps them together more than usual ▶', color=INK2)
    save(fig, 'fig10_enacted_by_collection')


def fig_concentration():
    vals = []
    for m in ORDER:
        gj = json.load(open(f'data/inputs/coi-graphs/co_cog_{m}.json')); P = {}
        for nd in gj['nodes']:
            for k, d in (nd.get('COI_POPS') or {}).items(): P[k] = P.get(k, 0) + d['pop']
        s_ = pd.Series(P); vals.append((s_.max() / s_.sum(), len(s_)))
    fig, ax = plt.subplots(figsize=(12, 3.4 + 0.55 * len(ORDER)))
    fig.subplots_adjust(left=0.27, right=0.9, top=0.72, bottom=0.16)
    header(fig, 'Weight of the largest community in each collection', "Share of each collection's TCP controlled by its single largest community")
    y = np.arange(len(ORDER))[::-1]
    for yi, m, (v, n) in zip(y, ORDER, vals):
        ax.barh(yi, v, height=0.55, color=LAYER['Oil & gas'] if v > 0.5 else '#9c9c9c')
        ax.text(v + 0.012, yi, f'{v:.0%}', va='center', fontsize=13, fontweight='bold', color=INK)
        ax.text(1.02, yi, f'{n} COIs', va='center', fontsize=11, color=INK2, transform=ax.get_yaxis_transform())
    ylabels(ax, ORDER, y); ax.set_xlim(0, 1); ax.spines['left'].set_visible(False)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:.0%}'))
    ax.set_xlabel('TCP weights each community by population, so one huge polygon can control a collection', color=INK2)
    save(fig, 'fig2_weight_concentration')


# ---------------------------------------------------------------- 11
def fig_metric_lever():
    """Pressure chains on the same communities under three rules: population-weighted TCP, equal-weight TCP, split count."""
    df, _ = replay()
    neu = df[df.objective == 'neutral']
    nm, nse = chain_mean_se(neu, 'dem_PRE20')
    rules = [('tcp', 'TCP, population weights', dict(color=PRESSURE, edgecolor=PRESSURE)),
             ('tcp_eq', 'TCP, equal weights', dict(color='#f9c4a6', edgecolor=PRESSURE)),
             ('cs', 'Split count (equal weights)', dict(color='white', edgecolor=PRESSURE))]
    rules = [r for r in rules if (df.objective == r[0]).any()]
    fig, ax = plt.subplots(figsize=(12, 5.8))
    fig.subplots_adjust(left=0.22, right=0.62, top=0.74, bottom=0.2)
    header(fig, 'Seat change under three pressure rules', 'Change in expected Democratic seats relative to neutral plans, 2020 presidential vote. Whiskers: 95% interval')
    y = np.arange(len(ORDER))[::-1]
    ax.axvline(0, color=NEUTRAL, lw=1.5, zorder=1)
    from matplotlib.transforms import blended_transform_factory
    tc = blended_transform_factory(ax.transAxes, ax.transData)
    short = {'tcp': 'TCP\n(population)', 'tcp_eq': 'TCP\n(equal)', 'cs': 'Split count\n(equal)'}
    xcol = {r[0]: 1.1 + 0.19 * k for k, r in enumerate(rules)}
    for obj, lab, st in rules:
        ax.text(xcol[obj], len(ORDER) - 0.45, short[obj], ha='center', va='bottom', fontsize=11, color=INK2, transform=tc, clip_on=False)
    for yi, m in zip(y, ORDER):
        d = {}
        for obj, _, _ in rules:
            g = df[(df.objective == obj) & (df.chain_map == m)]
            if len(g):
                mm, se = chain_mean_se(g, 'dem_PRE20'); d[obj] = (mm - nm, 1.96 * np.hypot(se, nse))
        if len(d) > 1:
            vs = [v for v, _ in d.values()]
            ax.plot([min(vs), max(vs)], [yi, yi], color='#d8d8d8', lw=3, zorder=1, solid_capstyle='round')
        for obj, lab, st in rules:
            if obj not in d:
                ax.text(xcol[obj], yi, '—', ha='center', va='center', fontsize=12, color=INK2, transform=tc, clip_on=False); continue
            v, ci = d[obj]
            ax.errorbar(v, yi, xerr=ci, fmt='none', ecolor=INK2, elinewidth=1.1, capsize=3, zorder=2)
            ax.scatter(v, yi, s=140, zorder=3, linewidth=2, **st)
            ax.text(xcol[obj], yi, f'{v:+.2f}', ha='center', va='center', fontsize=12, color=INK, transform=tc, clip_on=False)
    ylabels(ax, ORDER, y)
    ax.set_xlim(-0.4, 0.4); ax.spines['left'].set_visible(False)
    ax.set_xlabel(f'0 = neutral plans ({nm:.2f} Democratic seats on average)', color=INK2)
    ax.text(-0.39, y[0] + 0.62, '◀ more Republican', color=REP, fontsize=12)
    ax.text(0.39, y[0] + 0.62, 'more Democratic ▶', color=DEM, fontsize=12, ha='right')
    ax.set_ylim(-0.6, len(ORDER) - 0.2)
    fig.legend([Line2D([], [], ls='', marker='o', ms=11, mfc=st['color'], mec=st['edgecolor'], mew=2) for _, _, st in rules],
               [lab for _, lab, _ in rules], loc='lower center', ncol=len(rules), bbox_to_anchor=(0.45, 0.01))
    save(fig, 'fig11_metric_lever')


# ---------------------------------------------------------------- 0 (summary for talks)
def fig_three_levers():
    df, _ = replay()
    neu = df[df.objective == 'neutral']; base = neu.dem_PRE20.mean()

    def top(col, low=False):
        v = neu[col]; q = v.quantile(0.01 if low else 0.99)
        return neu[v <= q if low else v >= q].dem_PRE20.mean() - base
    res, eco = 'src_resident', 'src_economic'
    rows = [('Which communities count?', 'Same metric (TCP), different community lists',
             [(top(f'{eco}__tcp'), 'Economic layers'), (top(f'{res}__tcp'), 'Resident submissions')]),
            ('How is "preserved" measured?', 'Same resident-submitted communities, two metrics',
             [(top(f'{res}__cs', low=True), 'Fewest communities split'), (top(f'{res}__tcp'), 'Highest TCP')]),
            ('How much does each community count?', 'Same communities and metric, two weightings',
             [(top(f'{res}__tcp_eqcoi'), 'Every community equal'), (top(f'{res}__tcp'), 'Weighted by population')])]
    fig, ax = plt.subplots(figsize=(12, 6.4))
    fig.subplots_adjust(left=0.37, right=0.87, top=0.75, bottom=0.17)
    from matplotlib.transforms import blended_transform_factory
    tl = blended_transform_factory(fig.transFigure, ax.transData)
    header(fig, 'Three choices, each moves seats', 'Top 1% of 120,000 legal maps at "preserving communities": change in expected D seats (2020 presidential vote)')
    y = np.array([2.0, 1.0, 0.0]); ax.axvline(0, color=NEUTRAL, lw=1.5, zorder=1)
    for yi, (name, sub, pts) in zip(y, rows):
        (a, la), (b, lb) = pts
        ax.plot([a, b], [yi, yi], color='#d8d8d8', lw=6, solid_capstyle='round', zorder=1)
        for v, lab, side in [(a, la, -1), (b, lb, 1)]:
            ax.scatter(v, yi, s=190, color=DEM if v > 0 else REP, zorder=3, edgecolor='white', linewidth=2)
            ax.text(v, yi + 0.2, f'{v:+.2f}', ha='center', va='bottom', fontsize=12.5, fontweight='bold', color=INK)
            ax.text(v + 0.03 if side < 0 else v, yi - 0.2, lab, ha='right' if side < 0 else 'center', va='top', fontsize=10.5, color=INK2,
                    bbox=dict(facecolor='white', edgecolor='none', pad=1), zorder=4)
        ax.text(0.585, yi, f'{abs(b - a):.2f}\nseats', ha='left', va='center', fontsize=14, fontweight='bold', color=INK)
        ax.text(0.03, yi + 0.1, name, transform=tl, ha='left', va='center', fontsize=13, fontweight='bold', color=INK)
        ax.text(0.03, yi - 0.17, sub, transform=tl, ha='left', va='center', fontsize=10.5, color=INK2)
    ax.text(0.585, 2.62, 'Swing', ha='left', fontsize=11, color=INK2, fontweight='bold')
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    ax.set_xlim(-0.55, 0.55); ax.set_ylim(-0.6, 2.75)
    ax.set_xlabel(f'0 = all legal maps ({base:.2f} of 8 seats Democratic)', color=INK2)
    ax.text(-0.54, 2.62, '◀ more Republican', color=REP, fontsize=12, fontweight='bold')
    ax.text(0.54, 2.62, 'more Democratic ▶', color=DEM, fontsize=12, fontweight='bold', ha='right')
    save(fig, 'fig0_three_levers')


# ---------------------------------------------------------------- 0b what actually moves seats (replaces three_levers)
def fig_choices():
    df, _ = replay()
    neu = df[df.objective == 'neutral']; base = neu.dem_PRE20.mean()

    def top(col, low=False):
        v = neu[col]; q = v.quantile(0.01 if low else 0.99)
        return neu[v <= q if low else v >= q].dem_PRE20.mean() - base
    res, eco = 'src_resident', 'src_economic'
    eq = {'Split count': top(f'{res}__cs', True), 'Fragments': top(f'{res}__frag', True),
          'Shannon entropy': top(f'{res}__se', True), 'Sq.-root entropy': top(f'{res}__sre', True),
          'TCP': top(f'{res}__tcp_eqcoi')}
    lo_k, hi_k = min(eq, key=eq.get), max(eq, key=eq.get)
    rows = [('Which communities count?', 'Same metric and weights, two community lists',
             [(top(f'{eco}__tcp'), 'Economic layers'), (top(f'{res}__tcp'), 'Resident submissions')]),
            ('How much does each community count?', 'Same communities and metric, two weightings',
             [(top(f'{res}__tcp_eqcoi'), 'Every community equal'), (top(f'{res}__tcp'), 'Weighted by population')]),
            ('Which formula?', 'Same communities, both equal weights (larger under optimization)',
             [(eq['Split count'], 'Split count'), (eq['TCP'], 'TCP, equal weights')])]
    fig, ax = plt.subplots(figsize=(12, 6.4))
    fig.subplots_adjust(left=0.37, right=0.87, top=0.75, bottom=0.17)
    from matplotlib.transforms import blended_transform_factory
    tl = blended_transform_factory(fig.transFigure, ax.transData)
    header(fig, 'Selection effect of each choice', f'Best 1% of {len(neu):,} legal maps at "preserving communities": change in expected D seats (2020 presidential vote)')
    y = np.array([2.0, 1.0, 0.0]); ax.axvline(0, color=NEUTRAL, lw=1.5, zorder=1)
    for k, (yi, (name, sub, pts)) in enumerate(zip(y, rows)):
        (a, la), (b, lb) = pts
        ax.plot([a, b], [yi, yi], color='#d8d8d8', lw=6, solid_capstyle='round', zorder=1)
        close = abs(b - a) < 0.12
        for v, lab, side in [(a, la, -1), (b, lb, 1)]:
            ax.scatter(v, yi, s=190, color=DEM if v > 0 else REP, zorder=3, edgecolor='white', linewidth=2)
            if close:   # labels side by side would collide: put them left and right of the pair
                ax.text(v + side * 0.03, yi, f'{lab}  {v:+.2f}' if side > 0 else f'{v:+.2f}  {lab}', ha='left' if side > 0 else 'right',
                        va='center', fontsize=10.5, color=INK2, bbox=dict(facecolor='white', edgecolor='none', pad=1), zorder=4)
                continue
            ax.text(v, yi + 0.2, f'{v:+.2f}', ha='center', va='bottom', fontsize=12.5, fontweight='bold', color=INK)
            ax.text(v + 0.03 if side < 0 else v, yi - 0.2, lab, ha='right' if side < 0 else 'center', va='top', fontsize=10.5, color=INK2,
                    bbox=dict(facecolor='white', edgecolor='none', pad=1), zorder=4)
        ax.text(0.585, yi, f'{abs(b - a):.2f}\nseats', ha='left', va='center', fontsize=14, fontweight='bold', color=INK if k < 2 else INK2)
        ax.text(0.03, yi + 0.1, name, transform=tl, ha='left', va='center', fontsize=13, fontweight='bold', color=INK if k < 2 else INK2)
        ax.text(0.03, yi - 0.17, sub, transform=tl, ha='left', va='center', fontsize=10.5, color=INK2)
    ax.text(0.585, 2.62, 'Swing', ha='left', fontsize=11, color=INK2, fontweight='bold')
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    ax.set_xlim(-0.55, 0.55); ax.set_ylim(-0.6, 2.75)
    ax.set_xlabel(f'0 = all legal maps ({base:.2f} of 8 seats Democratic)', color=INK2)
    ax.text(-0.54, 2.62, '◀ more Republican', color=REP, fontsize=12, fontweight='bold')
    ax.text(0.54, 2.62, 'more Democratic ▶', color=DEM, fontsize=12, fontweight='bold', ha='right')
    save(fig, 'fig0_what_moves_seats')


# ---------------------------------------------------------------- 16 close elections make the choices matter
def fig_competitiveness():
    df, _ = replay()
    neu = df[df.objective == 'neutral']
    comp = pd.read_parquet('data/derived/clean/competitiveness.parquet')   # analysis/competitiveness.py
    EL = {'PRE20': '2020 President', 'USS20': '2020 Senate', 'GOV18': '2018 Governor', 'SOS18': '2018 Sec. State',
          'ATG18': '2018 Atty Gen.', 'PRE16': '2016 President', 'USS16': '2016 Senate'}

    def sel(col, e, low=False):
        v = neu[col]; q = v.quantile(0.01 if low else 0.99)
        return (neu[v <= q] if low else neu[v >= q])[f'dem_{e}'].mean()
    res, eco = 'src_resident', 'src_economic'
    levers = [('Which communities', lambda e: abs(sel(f'{res}__tcp', e) - sel(f'{eco}__tcp', e)), '#f47230', 'o'),
              ('Which metric', lambda e: abs(sel(f'{res}__tcp', e) - sel(f'{res}__cs', e, True)), '#5b3fb8', 's'),
              ('Which weights', lambda e: abs(sel(f'{res}__tcp', e) - sel(f'{res}__tcp_eqcoi', e)), '#0f9d8a', 'D')]
    x = comp.groupby('election').n_within_2pts.mean()
    fig, ax = plt.subplots(figsize=(12, 6.2))
    fig.subplots_adjust(left=0.1, right=0.78, top=0.76, bottom=0.14)
    header(fig, 'Seat swing and election competitiveness',
           'Seat swing from each choice (best 1% of neutral maps), across seven statewide elections')
    for name, f, col, mk in levers:
        ys = [f(e) for e in EL]
        ax.scatter([x[e] for e in EL], ys, s=150 if name == 'Which communities' else 90, marker=mk, color=col,
                   edgecolor='white', linewidth=1.5, zorder=3, label=name)
        if name == 'Which communities':
            off = {'PRE20': (-0.03, 0, 'right', 'center'), 'GOV18': (0, 0.035, 'center', 'bottom'),
                   'USS20': (0.025, 0, 'left', 'center'), 'SOS18': (0.025, -0.01, 'left', 'center'),
                   'USS16': (0, 0.04, 'center', 'bottom'), 'PRE16': (0, 0.04, 'center', 'bottom'),
                   'ATG18': (0.02, -0.045, 'left', 'center')}
            for e, yv in zip(EL, ys):
                dx, dy, ha, va = off[e]
                ax.text(x[e] + dx, yv + dy, EL[e], fontsize=10.5, color=INK2, ha=ha, va=va)
    ax.set_xlabel('Competitiveness: districts within 2 points of 50% on a typical legal map', color=INK2)
    ax.set_ylabel('Seat swing between the two options', color=INK2)
    ax.set_xlim(0.15, 1.15); ax.set_ylim(-0.08, 0.95)
    ax.grid(axis='y', color='#ececec', lw=1); ax.set_axisbelow(True)
    ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1.0), frameon=False, title='The choice', title_fontsize=11.5, alignment='left')
    ax.text(1.01, 0.42, 'Closeness is needed but not\nenough. 2018 Governor was\nalmost as close as 2020, but\nthe community choice moved\nits swing district by only\n0.5 points (2.6 in 2020).',
            transform=ax.transAxes, fontsize=10.5, color=INK2, va='top')
    save(fig, 'fig16_competitiveness')


# ---------------------------------------------------------------- 15 one district decides it
def fig_pivotal():
    df, _ = replay()
    neu = df[df.objective == 'neutral']

    def top(col):
        v = neu[col]; return neu[v >= v.quantile(0.99)]
    groups = [('All legal maps', neu, NEUTRAL), ('Best 1% at preserving resident submissions', top('src_resident__tcp'), '#f47230'),
              ('Best 1% at preserving economic layers', top('src_economic__tcp'), '#5b3fb8')]
    fig, axes = plt.subplots(3, 1, figsize=(12, 6.6), sharex=True)
    fig.subplots_adjust(left=0.08, right=0.8, top=0.76, bottom=0.12, hspace=0.42)
    header(fig, 'Vote share in the pivotal district',
           'D share in the swing district (the 4th most Republican of 8), 2020 presidential vote. Above 50% = a 5th D seat')
    bins = np.arange(44, 58.01, 0.25)
    for ax, (lab, g, col) in zip(axes, groups):
        x = 100 * g.r4
        ax.hist(x, bins=bins, color=col, alpha=0.85 if col != NEUTRAL else 0.7, edgecolor='white', linewidth=0.6)
        ax.axvline(50, color=INK, lw=1.6)
        ax.axvline(x.mean(), color=INK2, lw=1.2, ls='--')
        ax.set_yticks([]); [ax.spines[k].set_visible(False) for k in ('left', 'top', 'right')]
        ax.set_title(lab, loc='left', fontsize=12.5, fontweight='bold', color=INK, pad=4)
        ax.text(1.01, 0.62, f'{(x > 50).mean():.0%}', transform=ax.transAxes, fontsize=20, fontweight='bold', color=INK, va='center')
        ax.text(1.01, 0.3, f'of maps give a 5th\nD seat (avg {x.mean():.1f}%)', transform=ax.transAxes, fontsize=10.5, color=INK2, va='center')
    axes[0].text(49.9, axes[0].get_ylim()[1] * 1.12, '◀ R holds it', ha='right', fontsize=11.5, color=REP, fontweight='bold')
    axes[0].text(50.1, axes[0].get_ylim()[1] * 1.12, 'D wins it ▶', ha='left', fontsize=11.5, color=DEM, fontweight='bold')
    axes[-1].set_xticks(range(44, 59, 2)); axes[-1].set_xticklabels([f'{v}%' for v in range(44, 59, 2)])
    axes[-1].set_xlabel('Democratic share of the two-party vote in the swing district (dashed = average)', color=INK2)
    save(fig, 'fig15_pivotal_district')


# ---------------------------------------------------------------- 14 what a fraction of a seat means
def fig_seat_odds():
    df, _ = replay()
    neu = df[df.objective == 'neutral']

    def top(col):
        v = neu[col]; return neu[v >= v.quantile(0.99)]
    groups = [('All legal maps', neu), ('Best 1% at preserving\nresident submissions', top('src_resident__tcp')),
              ('Best 1% at preserving\neconomic layers', top('src_economic__tcp'))]
    cats = [('4 or fewer', lambda x: x <= 4, '#e8a59c'), ('5', lambda x: x == 5, '#8db8e8'), ('6 or more', lambda x: x >= 6, '#2a6ac2')]
    fig, ax = plt.subplots(figsize=(12, 4.8))
    fig.subplots_adjust(left=0.25, right=0.87, top=0.7, bottom=0.2)
    header(fig, 'Distribution of Democratic seats', 'Share of maps by Democratic seats won (of 8), 2020 presidential vote')
    y = np.arange(len(groups))[::-1]
    for yi, (lab, g) in zip(y, groups):
        left = 0
        for name, f, col in cats:
            w = 100 * f(g.dem_PRE20).mean()
            ax.barh(yi, w, left=left, height=0.62, color=col, edgecolor='white', linewidth=2)
            if w >= 6:
                ax.text(left + w / 2, yi, f'{w:.0f}%', ha='center', va='center', fontsize=13, fontweight='bold',
                        color='white' if col == '#2a6ac2' else INK)
            left += w
        ax.text(101, yi, f'avg {g.dem_PRE20.mean():.2f}', va='center', fontsize=11.5, color=INK2)
    ax.set_yticks(y); ax.set_yticklabels([l for l, _ in groups], fontsize=12); ax.tick_params(axis='y', length=0)
    ax.set_xlim(0, 100); ax.set_xticks([]); [ax.spines[k].set_visible(False) for k in ('left', 'bottom')]
    fig.legend([Rectangle((0, 0), 1, 1, color=c) for _, _, c in cats], [f'{n} D seats' for n, _, _ in cats],
               loc='lower center', ncol=3, bbox_to_anchor=(0.6, 0.02))
    save(fig, 'fig14_seat_odds')


# ---------------------------------------------------------------- 13 every metric is a lever
def fig_metric_heatmap(coll='src_composite'):
    d = pd.read_csv('data/derived/clean/metric_selection.csv')      # analysis/metric_selection.py
    d = d[d.collection == coll]
    EL = [('PRE20', '2020\nPresident'), ('USS20', '2020\nSenate'), ('GOV18', '2018\nGovernor'), ('SOS18', '2018\nSec. State'),
          ('ATG18', '2018\nAtty Gen.'), ('PRE16', '2016\nPresident'), ('USS16', '2016\nSenate')]
    rows = [('tcp', 'TCP'), ('effs', 'Effective splits'), None,
            ('tcp_eqcoi', 'TCP (equal weights)'), ('cs', 'Split count'), ('frag', 'Fragments'),
            ('se', 'Shannon entropy'), ('sre', 'Square-root entropy')]
    M = np.full((len(rows), len(EL)), np.nan); SIG = np.zeros_like(M, bool)
    for i, r in enumerate(rows):
        if r is None: continue
        g = d[d.metric == r[0]].set_index('election')
        for j, (e, _) in enumerate(EL):
            M[i, j] = g.loc[e, 'delta_seats']; SIG[i, j] = g.loc[e, 'ci_lo'] > 0 or g.loc[e, 'ci_hi'] < 0
    fig = plt.figure(figsize=(12, 6.6))
    header(fig, 'Selection effect by preservation metric and election', f'Each cell: average D seats of the 1% of neutral plans scoring best on that metric ({NAMES[coll].lower()}), minus the average of all plans')
    ax = fig.add_axes([0.3, 0.13, 0.62, 0.62])
    cmap = plt.get_cmap('RdBu').copy(); cmap.set_bad('white')
    ax.imshow(np.ma.masked_invalid(M), cmap=cmap, vmin=-0.45, vmax=0.45, aspect='auto')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if np.isnan(M[i, j]): continue
            ax.text(j, i, f'{M[i, j]:+.2f}', ha='center', va='center', fontsize=12,
                    color=('white' if abs(M[i, j]) > 0.27 else INK) if SIG[i, j] else '#a8a8a8')
    ax.set_xticks(range(len(EL))); ax.set_xticklabels([l for _, l in EL], fontsize=11)
    ax.set_yticks([i for i, r in enumerate(rows) if r]); ax.set_yticklabels([r[1] for r in rows if r], fontsize=12)
    [sp.set_visible(False) for sp in ax.spines.values()]; ax.tick_params(length=0); ax.xaxis.tick_top()
    from matplotlib.transforms import blended_transform_factory
    tl = blended_transform_factory(fig.transFigure, ax.transData)
    ax.text(0.03, -0.5, 'Weighted by population', transform=tl, fontsize=12.5, fontweight='bold', color=INK, va='center')
    ax.text(0.03, 2.05, 'Every community counts equally', transform=tl, fontsize=12.5, fontweight='bold', color=INK, va='center')
    fig.text(0.61, 0.065, 'Gray numbers: 95% interval includes 0', color=INK2, fontsize=11, ha='center')
    fig.text(0.595, 0.025, '◀ more Republican seats', color=REP, fontsize=12, fontweight='bold', ha='right')
    fig.text(0.625, 0.025, 'more Democratic seats ▶', color=DEM, fontsize=12, fontweight='bold', ha='left')
    save(fig, 'fig13_metric_heatmap' if coll == 'src_composite' else f'fig13_metric_heatmap_{coll}')


# ---------------------------------------------------------------- 1b how each metric scores one community split in two
def fig_metric_curves():
    x = np.linspace(1e-6, 1 - 1e-6, 801)
    tcp = x**2 + (1 - x)**2
    curves = [('TCP', tcp, '#f47230', '-'), ('Effective splits', 2 - 1 / tcp, '#8c564b', '--'),
              ('Square-root entropy', 2 - (np.sqrt(x) + np.sqrt(1 - x)), '#5b3fb8', '-'),
              ('Shannon entropy', 1 + x * np.log2(x) + (1 - x) * np.log2(1 - x), '#2a6ac2', '-')]
    fig, ax = plt.subplots(figsize=(11, 6.2))
    fig.subplots_adjust(left=0.1, right=0.78, top=0.8, bottom=0.14)
    header(fig, 'Preservation score of one community split in two',
           'A community with share x in one district and 1 − x in the other; 1 = kept whole. All metrics rescaled to that convention.')
    for lab, yv, col, ls in curves:
        ax.plot(x, yv, color=col, lw=2.6, ls=ls)
        k = np.searchsorted(x, 0.1); ax.scatter(0.1, yv[k], color=col, s=40, zorder=4)
        ax.text(1.02, yv[np.searchsorted(x, 0.97)] if lab != 'Effective splits' else 0.87, '', transform=ax.transData)
    ax.plot([0, 0], [0, 1], color=INK, lw=0); ax.scatter([0, 1], [1, 1], color=INK, s=50, zorder=5)
    ax.plot([0.004, 0.996], [0, 0], color=INK, lw=2.6, ls=':')
    ax.axvline(0.1, color='#cccccc', lw=1, ls='--'); ax.text(0.105, 1.03, '90/10 split', fontsize=11, color=INK2)
    ax.axvline(0.5, color='#cccccc', lw=1, ls='--'); ax.text(0.505, 1.03, '50/50 split', fontsize=11, color=INK2)
    k = np.searchsorted(x, 0.1)
    vals = [(lab, yv[k], col) for lab, yv, col, _ in curves] + [('Split count', 0.0, INK)]
    for i, (lab, v, col) in enumerate(sorted(vals, key=lambda t: -t[1])):
        fig.text(0.8, 0.72 - i * 0.075, f'{lab}', fontsize=12.5, color=col, va='center')
        fig.text(0.97, 0.72 - i * 0.075, f'{v:.2f}', fontsize=12.5, color=INK, va='center', ha='right')
    fig.text(0.8, 0.79, 'Score at a 90/10 split', fontsize=12, color=INK2, va='center')
    fig.text(0.8, 0.72 - 5 * 0.075, 'Split count: whole = 1,\nany split = 0 (dotted)', fontsize=10.5, color=INK2, va='top')
    ax.set_xlim(0, 1); ax.set_ylim(-0.04, 1.08)
    ax.set_xlabel('x: share of the community in one district', color=INK2); ax.set_ylabel('Preservation score', color=INK2)
    save(fig, 'fig1b_metric_curves')


# ---------------------------------------------------------------- 13b metric heat map with vs without the Denver Basin
def fig_metric_heatmap_basin(pairs=(('src_composite', 'All layers combined'), ('src_composite_small', 'All layers combined, without the Denver Basin'))):
    d = pd.read_csv('data/derived/clean/metric_selection.csv')
    EL = [('PRE20', '2020\nPresident'), ('USS20', '2020\nSenate'), ('GOV18', '2018\nGovernor'), ('SOS18', '2018\nSec. State'),
          ('ATG18', '2018\nAtty Gen.'), ('PRE16', '2016\nPresident'), ('USS16', '2016\nSenate')]
    rows = [('tcp', 'TCP'), ('effs', 'Effective splits'), None, ('tcp_eqcoi', 'TCP (equal weights)'), ('cs', 'Split count'),
            ('frag', 'Fragments'), ('se', 'Shannon entropy'), ('sre', 'Square-root entropy')]
    fig = plt.figure(figsize=(12, 10.6))
    header(fig, 'Selection effect by metric, with and without the Denver Basin', 'Best-scoring 1% of neutral plans by each metric: change in expected Democratic seats', top=0.975, gap=0.035)
    cmap = plt.get_cmap('RdBu').copy(); cmap.set_bad('white')
    from matplotlib.transforms import blended_transform_factory
    for k, (coll, title) in enumerate(pairs):
        g0 = d[d.collection == coll]
        M = np.full((len(rows), len(EL)), np.nan); SIG = np.zeros_like(M, bool)
        for i, r in enumerate(rows):
            if r is None: continue
            g = g0[g0.metric == r[0]].set_index('election')
            for j, (e, _) in enumerate(EL):
                M[i, j] = g.loc[e, 'delta_seats']; SIG[i, j] = g.loc[e, 'ci_lo'] > 0 or g.loc[e, 'ci_hi'] < 0
        ax = fig.add_axes([0.3, 0.5 - k * 0.42, 0.62, 0.34])
        ax.imshow(np.ma.masked_invalid(M), cmap=cmap, vmin=-0.45, vmax=0.45, aspect='auto')
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                if np.isnan(M[i, j]): continue
                ax.text(j, i, f'{M[i, j]:+.2f}', ha='center', va='center', fontsize=11.5,
                        color=('white' if abs(M[i, j]) > 0.27 else INK) if SIG[i, j] else '#a8a8a8')
        ax.set_xticks(range(len(EL))); ax.set_xticklabels([l for _, l in EL] if k == 0 else [], fontsize=11)
        ax.set_yticks([i for i, r in enumerate(rows) if r]); ax.set_yticklabels([r[1] for r in rows if r], fontsize=11.5)
        [sp.set_visible(False) for sp in ax.spines.values()]; ax.tick_params(length=0); ax.xaxis.tick_top()
        tl = blended_transform_factory(fig.transFigure, ax.transData)
        ax.text(0.03, -0.8 if k == 0 else -0.9, title, transform=tl, fontsize=14, color=INK, va='center')
        ax.text(0.03, 2.0, 'Rows 1–2: population-weighted; rows 3–7: every community equal' if k == 0 else '', transform=tl, fontsize=10.5, color=INK2, va='center')
    fig.text(0.61, 0.045, 'Gray numbers: 95% interval includes 0', color=INK2, fontsize=11, ha='center')
    fig.text(0.595, 0.015, '◀ more Republican seats', color=REP, fontsize=12, fontweight='bold', ha='right')
    fig.text(0.625, 0.015, 'more Democratic seats ▶', color=DEM, fontsize=12, fontweight='bold', ha='left')
    save(fig, 'fig13b_metric_heatmap_basin')


# ---------------------------------------------------------------- 12 feasibility rule
def fig_feasible():
    df, _ = replay()
    neu = df[df.objective == 'neutral']; base = neu.dem_PRE20.mean(); nm, nse = chain_mean_se(neu, 'dem_PRE20')

    def top(col):
        v = neu[col]; return neu[v >= v.quantile(0.99)].dem_PRE20.mean() - base

    def press(m):
        g = df[(df.objective == 'tcp') & (df.chain_map == m)]
        mm, se = chain_mean_se(g, 'dem_PRE20'); return mm - nm, 1.96 * np.hypot(se, nse)
    groups = [('Economic layers', 'src_economic'), ('All layers combined', 'src_composite')]
    rows = []
    for gname, m in groups:
        rows.append((gname, 'Pick the top 1% of neutral maps', (top(f'{m}__tcp'), 0), (top(f'{m}__tcp_small'), 0)))
        rows.append((gname, 'Pressure chains (2 seeds)', press(m), press(m + '_small')))
    fig, ax = plt.subplots(figsize=(12, 5.8))
    fig.subplots_adjust(left=0.33, right=0.93, top=0.74, bottom=0.2)
    from matplotlib.transforms import blended_transform_factory
    tl = blended_transform_factory(fig.transFigure, ax.transData)
    header(fig, 'Effect of excluding communities larger than one district', 'No legal map can keep a community bigger than one district whole: change in expected D seats')
    y = np.array([3.5, 2.5, 1.1, 0.1]); ax.axvline(0, color=NEUTRAL, lw=1.5, zorder=1)
    for yi, (gname, sub, (a, ca), (b, cb)) in zip(y, rows):
        ax.annotate('', xy=(b, yi), xytext=(a, yi), arrowprops=dict(arrowstyle='-|>', color='#c8c8c8', lw=3, shrinkA=9, shrinkB=9, mutation_scale=18), zorder=1)
        same = abs(b - a) < 0.03
        for v, ci, filled in [(a, ca, False), (b, cb, True)]:
            if ci: ax.errorbar(v, yi, xerr=ci, fmt='none', ecolor=INK2, elinewidth=1.2, capsize=3, zorder=2)
            ax.scatter(v, yi, s=170, zorder=3 if filled else 2.5, color=PRESSURE if filled else 'white', edgecolor=PRESSURE, linewidth=2.2)
            if same and not filled: continue
            txt = f'{a:+.2f} → {b:+.2f}  (no change)' if same else f'{v:+.2f}'
            ax.text(v, yi + 0.2 if filled else yi - 0.2, txt, ha='center', va='bottom' if filled else 'top', fontsize=12,
                    fontweight='bold' if filled else 'normal', color=INK if filled else INK2,
                    bbox=dict(facecolor='white', edgecolor='none', pad=0.5), zorder=4)
        ax.text(0.03, yi, sub, transform=tl, ha='left', va='center', fontsize=11, color=INK2)
    for (gname, _), yg in zip(groups, [4.1, 1.7]):
        ax.text(0.03, yg, gname, transform=tl, ha='left', va='center', fontsize=13, fontweight='bold', color=INK)
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    ax.set_xlim(-0.55, 0.55); ax.set_ylim(-0.4, 4.45)
    ax.set_xlabel(f'0 = neutral maps ({base:.2f} of 8 seats Democratic)', color=INK2)
    ax.text(-0.54, 4.3, '◀ more Republican', color=REP, fontsize=12, fontweight='bold')
    ax.text(0.54, 4.3, 'more Democratic ▶', color=DEM, fontsize=12, fontweight='bold', ha='right')
    fig.legend([Line2D([], [], ls='', marker='o', ms=11, mfc='white', mec=PRESSURE, mew=2),
                Line2D([], [], ls='', marker='o', ms=11, color=PRESSURE, mec=PRESSURE)],
               ['Preserve all communities', 'Preserve only communities that fit in a district'], loc='lower center', ncol=2,
               bbox_to_anchor=(0.6, 0.01))
    save(fig, 'fig12_feasibility_rule')


FIGS = {'metric_curves': fig_metric_curves, 'metric_basin': fig_metric_heatmap_basin, 'choices': fig_choices, 'competitiveness': fig_competitiveness, 'pivotal': fig_pivotal, 'seat_odds': fig_seat_odds, 'metric_heatmap': fig_metric_heatmap, 'feasible': fig_feasible, 'three_levers': fig_three_levers, 'metric_lever': fig_metric_lever, 'concentration': fig_concentration, 'selection_elections': fig_selection_elections, 'enacted_pct': fig_enacted_percentiles, 'metrics': fig_metrics, 'composition': fig_composition, 'basin': fig_basin_map, 'headline': fig_headline,
        'cherry': fig_cherry, 'elections': fig_elections, 'enacted': fig_enacted, 'weights': fig_weights}
if __name__ == '__main__':
    for k in (sys.argv[1:] or FIGS):
        FIGS[k]()
