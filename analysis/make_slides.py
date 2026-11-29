"""Simple one-point figures for talks (16:9, large text). Paper figures stay in make_figures.py.
usage (repo root): python analysis/make_slides.py [keys...]   -> figures/slides/
"""
import sys, json
import numpy as np, pandas as pd, matplotlib.pyplot as plt
sys.path.insert(0, 'analysis')
import figstyle
from figstyle import *
import make_figures as MF

setup()
plt.rcParams.update({'font.size': 18, 'xtick.labelsize': 16, 'ytick.labelsize': 18})
OUT = figstyle.OUT / 'slides'; OUT.mkdir(parents=True, exist_ok=True)
COL = {'src_resident': '#00b894', 'src_public_services': '#f2a600', 'src_equity': '#ee7fac', 'src_economic': '#6a4ce2',
       'src_composite': '#555555'}
LIGHT = {'src_resident': '#8fdcc9', 'src_economic': '#b3a6ee'}
EL = {'PRE20': '2020 President', 'USS20': '2020 Senate', 'GOV18': '2018 Governor', 'SOS18': '2018 Sec. of State',
      'ATG18': '2018 Atty General', 'PRE16': '2016 President', 'USS16': '2016 Senate'}


def neutral():
    df, en = MF.replay()
    return df[df.objective == 'neutral'], en


def top(neu, col, low=False):
    v = neu[col]; q = v.quantile(0.01 if low else 0.99)
    return neu[v <= q] if low else neu[v >= q]


def title(fig, t, sub=None):
    fig.text(0.5, 0.95, t, ha='center', va='top', fontsize=26, color=INK)
    if sub: fig.text(0.5, 0.865, sub, ha='center', va='top', fontsize=17, color=INK2)


def save(fig, name):
    fig.savefig(OUT / f'{name}.png'); fig.savefig(OUT / f'{name}.pdf', metadata={'CreationDate': None}); plt.close(fig)
    print('saved', OUT / f'{name}.png')


def enacted_cd8():
    g = json.load(open('data/inputs/coi-graphs/co_cog_src_resident.json'))
    m = [n for n in g['nodes'] if int(n['district_2021']) == 8]
    d, r = sum(n['PRE20D'] for n in m), sum(n['PRE20R'] for n in m)
    return d / (d + r)


# 1. the swing district sits within a point or two of 50%
def swing_district():
    neu, _ = neutral()
    pts = [('All legal maps (average)', neu.r4.mean(), NEUTRAL),
           ('Best 1% for resident submissions', top(neu, 'src_resident__tcp').r4.mean(), COL['src_resident']),
           ('Best 1% for economic layers', top(neu, 'src_economic__tcp').r4.mean(), COL['src_economic']),
           ('The actual 2021 map (CO-8)', enacted_cd8(), ENACTED)]
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.3, right=0.95, top=0.72, bottom=0.2)
    title(fig, 'Democratic vote share in the swing district',
          'The 4th most Republican of 8 districts (CO-8 on the real map), 2020 presidential vote')
    ax.axvspan(47.5, 50, color=REP, alpha=0.07); ax.axvspan(50, 53.5, color=DEM, alpha=0.07)
    ax.axvline(50, color=INK, lw=2)
    ax.text(48.75, 4.55, 'Republican wins the seat', ha='center', fontsize=17, color=REP)
    ax.text(51.75, 4.55, 'Democrat wins the seat', ha='center', fontsize=17, color=DEM)
    for i, (lab, v, col) in enumerate(pts):
        y = 3.6 - i
        ax.plot([47.5, 53.5], [y, y], color='#ececec', lw=1, zorder=1)
        ax.scatter(100 * v, y, s=420, color=col, zorder=3, edgecolor='white', linewidth=2)
        ax.text(100 * v, y + 0.27, f'{100 * v:.1f}%', fontsize=18, color=INK, ha='center')
        ax.text(47.4, y, lab, fontsize=16, color=col if col != NEUTRAL else INK2, ha='right', va='center')
    ax.set_xlim(47.5, 53.5); ax.set_ylim(0.2, 4.9)
    ax.set_xticks(range(48, 54)); ax.set_xticklabels([f'{v}%' for v in range(48, 54)])
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    fig.text(0.5, 0.075, '"Best 1%": the 1% of 1.18 million legal maps that keep that collection\'s communities together best (TCP).', ha='center', fontsize=15, color=INK2)
    fig.text(0.5, 0.035, 'In 2024 the real CO-8 race was decided by 0.8 points (49.0% to 48.2%).', ha='center', fontsize=15, color=INK2)
    save(fig, 'slide1_swing_district')


# 2. deciding how much each community counts moves seats (a collection is a 0/1 weighting)
def importance():
    neu, _ = neutral(); base = neu.dem_PRE20.mean()
    eff = lambda col: top(neu, col).dem_PRE20.mean() - base
    bars = [('Resident submissions', 'TCP, population weights (big communities count more)', eff('src_resident__tcp'), COL['src_resident']),
            ('Resident submissions', 'TCP, equal weights (every community counts the same)', eff('src_resident__tcp_eqcoi'), LIGHT['src_resident']),
            ('Economic layers', 'TCP, population weights', eff('src_economic__tcp'), COL['src_economic']),
            ('Economic layers', 'TCP, equal weights', eff('src_economic__tcp_eqcoi'), LIGHT['src_economic'])]
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.38, right=0.92, top=0.74, bottom=0.16)
    title(fig, 'Change in expected Democratic seats', 'Best 1% of 1.18 million legal maps at keeping each set of communities together (TCP), 2020 presidential vote')
    y = np.arange(len(bars))[::-1]
    ax.axvline(0, color=INK2, lw=1.5)
    for yi, (lab, sub, v, col) in zip(y, bars):
        ax.barh(yi, v, height=0.6, color=col)
        ax.text(v + (0.015 if v > 0 else -0.015), yi, f'{v:+.2f}', va='center', ha='left' if v > 0 else 'right', fontsize=20, color=INK)
        ax.text(-0.02, yi + 0.1, lab, transform=ax.get_yaxis_transform(), ha='right', va='bottom', fontsize=18, color=INK)
        ax.text(-0.02, yi - 0.05, sub, transform=ax.get_yaxis_transform(), ha='right', va='top', fontsize=14.5, color=INK2)
    ax.set_yticks([]); ax.set_xlim(-0.55, 0.55); ax.spines['left'].set_visible(False)
    ax.set_xlabel('Democratic seats, relative to all legal maps (4.69 of 8)', fontsize=16, color=INK2)
    ax.text(-0.54, 3.55, '◀ more Republican', color=REP, fontsize=15); ax.text(0.54, 3.55, 'more Democratic ▶', color=DEM, fontsize=15, ha='right')
    fig.text(0.65, 0.035, 'Dropping the Denver Basin from the economic layers moves them to −0.20 (separate slide).', ha='center', fontsize=13.5, color=INK2)
    save(fig, 'slide2_importance')


# 3. weights and formula, under both ways of measuring
def pressure_effect(obj, rule, coll, base):
    """Mean D seats (2020 Pres, two-party) of a pressure chain pair relative to neutral. Uses the replay when the
    chains have been replayed; otherwise reads the chain logs directly (marks the result provisional)."""
    df, _ = MF.replay()
    g = df[(df.objective == obj) & (df.chain_map == coll)]
    if len(g):
        return g.groupby('rep').dem_PRE20.mean().mean() - base, False
    import glob
    vals = []
    for f in sorted(glob.glob(f'data/chains/{obj}/{coll}/cog/county_55_coi_0/*{rule}_test_weights_750000_v*.csv')):
        d = pd.read_csv(f, usecols=['step', 'dem_wins_2p']); vals.append(d[d.step >= 10000].dem_wins_2p.mean() - base)
    return float(np.mean(vals)), True


def formula():
    neu, _ = neutral(); base = neu.dem_PRE20.mean()
    sel = pd.read_csv('data/derived/clean/metric_selection.csv')
    sel = sel[(sel.collection == 'src_resident') & (sel.election == 'PRE20')].set_index('metric').delta_seats
    p_tcp, _ = pressure_effect('tcp', 'simple_37_5', 'src_resident', base)
    p_eq, prov = pressure_effect('tcp_eq', 'simple_eq_37_5', 'src_resident', base)
    p_cs, _ = pressure_effect('cs', 'simple_cs_37_5', 'src_resident', base)
    groups = [('Choosing from random maps\nbest 1% of 1.18M legal maps\n(their TCP averages 0.96, the very top)', [sel['tcp'], sel['tcp_eqcoi'], sel['cs']]),
              ('Drawing toward a higher score\na chain that steers the map\n(its TCP averages 0.93; typical map: 0.89)', [p_tcp, p_eq, p_cs])]
    labs = ['TCP, population weights', 'TCP, equal weights', 'Split count (equal weights)']
    cols = ['#f47230', '#f9c4a6', 'white']
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.74, bottom=0.27)
    title(fig, 'Change in expected Democratic seats, resident submissions', 'Three ways to score preservation, under two ways a commission could use the score (2020 presidential vote)')
    w = 0.26
    for gi, (gl, vals) in enumerate(groups):
        for k, (v, c) in enumerate(zip(vals, cols)):
            x = gi + (k - 1) * w
            ax.bar(x, v, width=w * 0.92, color=c, edgecolor='#f47230', linewidth=2)
            ax.text(x, v + (0.012 if v >= 0 else -0.012), f'{v:+.2f}', ha='center', va='bottom' if v >= 0 else 'top', fontsize=18, color=INK)
    ax.axhline(0, color=INK2, lw=1.2)
    ax.set_xticks(range(len(groups))); ax.set_xticklabels([g for g, _ in groups], fontsize=15.5); ax.tick_params(axis='x', length=0)
    ax.set_ylim(-0.12, 0.5); ax.set_yticks([0, 0.2, 0.4]); ax.set_ylabel('Democratic seats vs. all legal maps', fontsize=16, color=INK2)
    ax.spines['bottom'].set_visible(False)
    fig.legend([plt.Rectangle((0, 0), 1, 1, facecolor=c, edgecolor='#f47230', linewidth=2) for c in cols], labs,
               loc='lower center', ncol=3, fontsize=15, bbox_to_anchor=(0.52, 0.02))
    if prov:
        fig.text(0.97, 0.77, 'Light bar on the right is provisional: those chains are half finished.', ha='right', fontsize=13, color=INK2)
    save(fig, 'slide3_formula')


# 4. the choice matters in close elections
def close_elections():
    neu, _ = neutral()
    comp = pd.read_parquet('data/derived/clean/competitiveness.parquet').groupby('election').n_within_2pts.mean()
    grp = {'res': top(neu, 'src_resident__tcp'), 'eco': top(neu, 'src_economic__tcp'), 'eco2': top(neu, 'src_economic__tcp_small')}
    d = {k: {e: g[f'dem_{e}'].mean() - neu[f'dem_{e}'].mean() for e in EL} for k, g in grp.items()}
    order = sorted(EL, key=lambda e: comp[e])
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.33, right=0.86, top=0.74, bottom=0.17)
    title(fig, 'Change in expected Democratic seats, by election',
          'Best 1% of legal maps for each collection, relative to all legal maps; elections ordered by how close they are')
    y = np.arange(len(order))
    ax.axvline(0, color=INK2, lw=1.2)
    for yi, e in zip(y, order):
        r, c, c2 = d['res'][e], d['eco'][e], d['eco2'][e]
        ax.plot([c, r], [yi, yi], color='#d9d9d9', lw=7, solid_capstyle='round', zorder=1)
        ax.scatter(c2, yi, s=170, facecolor='white', edgecolor=COL['src_economic'], linewidth=2.2, zorder=3)
        ax.scatter(c, yi, s=220, color=COL['src_economic'], zorder=4)
        ax.scatter(r, yi, s=220, color=COL['src_resident'], zorder=4)
        ax.text(1.02, yi, f'{r - c:.2f}', transform=ax.get_yaxis_transform(), va='center', fontsize=17, color=INK)
        ax.text(-0.02, yi + 0.13, EL[e], transform=ax.get_yaxis_transform(), ha='right', va='center', fontsize=17, color=INK)
        ax.text(-0.02, yi - 0.24, f'{comp[e]:.1f} districts within 2 points of 50%', transform=ax.get_yaxis_transform(),
                ha='right', va='center', fontsize=13, color=INK2)
    ax.text(1.02, len(order) - 0.45, 'gap\n(seats)', transform=ax.get_yaxis_transform(), va='bottom', fontsize=13, color=INK2)
    ax.set_yticks([]); ax.set_xlim(-0.5, 0.5); ax.spines['left'].set_visible(False)
    ax.set_xlabel('Democratic seats, relative to all legal maps', fontsize=15, color=INK2)
    ax.text(-0.49, len(order) - 0.45, '◀ more Republican', color=REP, fontsize=14); ax.text(0.49, len(order) - 0.45, 'more Democratic ▶', color=DEM, fontsize=14, ha='right')
    fig.legend([plt.Line2D([], [], ls='', marker='o', ms=13, color=COL['src_resident']), plt.Line2D([], [], ls='', marker='o', ms=13, color=COL['src_economic']),
                plt.Line2D([], [], ls='', marker='o', ms=12, mfc='white', mec=COL['src_economic'], mew=2)],
               ['Resident submissions', 'Economic layers', 'Economic layers without the Denver Basin'], loc='lower center', ncol=3,
               fontsize=14, bbox_to_anchor=(0.55, 0.01))
    save(fig, 'slide4_close_elections')


# 0. what each collection is, on the map
LAYER_COL = {'cleaned representable': ('Resident submissions', '#00b894'), 'libraries': ('Libraries & parks', '#f2a600'),
             'parks and rec': ('Libraries & parks', '#f2a600'), 'disproportionately_impacted_community': ('Impacted & tribal', '#ee7fac'),
             'native': ('Impacted & tribal', '#ee7fac'), 'ski areas': ('Oil & gas, ski areas', '#6a4ce2'),
             'oil and gas': ('Oil & gas, ski areas', '#6a4ce2'), 'federal lands': ('Federal lands', '#8f8f8f')}
COLLS = [('src_resident', 'Resident submissions'), ('src_public_services', 'Public-service districts'), ('src_equity', 'Equity layers'),
         ('src_economic', 'Economic layers'), ('src_composite', 'All layers combined')]


def collection_maps():
    import geopandas as gpd
    from pathlib import Path
    cache = Path('data/derived/co_counties.parquet')
    if cache.exists():
        counties = gpd.read_parquet(cache)
    else:
        v = gpd.read_file('data/inputs/census_vtds/co.shp')
        counties = v[['COUNTYFP20', 'geometry']].dissolve('COUNTYFP20').reset_index(); counties.to_parquet(cache)
    crs = counties.crs; state = counties.dissolve()
    fig, axes = plt.subplots(2, 3, figsize=(16, 10.4))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.83, bottom=0.07, wspace=0.03, hspace=0.36)
    fig.text(0.5, 0.97, 'The five community collections', ha='center', va='top', fontsize=26, color=INK)
    fig.text(0.5, 0.915, 'Each collection comes from one kind of source; the fifth combines them all', ha='center', va='top', fontsize=17, color=INK2)
    for ax, (m, name) in zip(axes.flat, COLLS):
        g = gpd.read_file(f'data/inputs/coi-maps/{m}.geojson').to_crs(crs)
        gj = json.load(open(f'data/inputs/coi-graphs/co_cog_{m}.json'))
        P = {}
        for nd in gj['nodes']:
            for c, dd in (nd.get('COI_POPS') or {}).items():
                P[c] = P.get(c, 0) + dd['pop']
        p = np.array(sorted(P.values())); big = p.max() / p.sum()
        counties.boundary.plot(ax=ax, color='#e2e2e2', linewidth=0.4)
        state.boundary.plot(ax=ax, color='#9c9c9c', linewidth=0.8)
        if m == 'src_composite':   # the union of the four panels above plus federal lands: draw only what is new
            name = 'All layers combined'
            g = g[g['category'] == 'federal lands']
        cols = g['category'].map(lambda c: LAYER_COL.get(c, ('', '#999'))[1])
        g.assign(c=cols).sort_values('Shape__Are', ascending=False).plot(ax=ax, color=g.assign(c=cols).sort_values('Shape__Are', ascending=False).c,
                                                                         alpha=0.45, edgecolor='white', linewidth=0.25)
        ax.set_title(name, fontsize=19, color=INK, pad=4)
        if m == 'src_composite':
            ax.text(0.5, 0.5, 'the four collections\n+ federal lands (gray)', transform=ax.transAxes, ha='center', va='center',
                    fontsize=17, color=INK, bbox=dict(facecolor='white', edgecolor='none', alpha=0.85, pad=6))
        ax.text(0.5, -0.03, f'{len(p)} communities · median {np.median(p):,.0f} people\nlargest community: {big:.0%} of the collection\'s population',
                transform=ax.transAxes, ha='center', va='top', fontsize=13, color=INK2)
        ax.set_axis_off(); ax.set_aspect('equal')
    ax = axes.flat[5]; ax.set_axis_off()
    seen = []
    for lab, col in LAYER_COL.values():
        if lab not in [s_[0] for s_ in seen]: seen.append((lab, col))
    for k, (lab, col) in enumerate(seen):
        ax.add_patch(plt.Rectangle((0.08, 0.78 - k * 0.13), 0.09, 0.08, color=col, alpha=0.6, transform=ax.transAxes))
        ax.text(0.22, 0.82 - k * 0.13, lab, transform=ax.transAxes, fontsize=16, color=INK, va='center')
    ax.text(0.08, 0.02, 'Darker areas: overlapping communities.\nThe large eastern region in the economic layers\nis the Denver Basin oil & gas polygon (4.4M people).',
            transform=ax.transAxes, fontsize=12.5, color=INK2, va='bottom')
    save(fig, 'slide0_collections')
    import shutil; shutil.copy(OUT / 'slide0_collections.png', figstyle.OUT / 'fig17_collection_maps.png')
    shutil.copy(OUT / 'slide0_collections.pdf', figstyle.OUT / 'fig17_collection_maps.pdf')


SLIDES = {'collections': collection_maps, 'swing': swing_district, 'importance': importance, 'formula': formula, 'close': close_elections}
if __name__ == '__main__':
    for k in (sys.argv[1:] or SLIDES):
        SLIDES[k]()
