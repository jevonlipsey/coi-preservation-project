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


# toy examples: square state, circle communities
def _state(ax, title_):
    ax.add_patch(plt.Rectangle((0, 0), 10, 10, facecolor='white', edgecolor=INK, linewidth=2.5))
    ax.set_xlim(-0.3, 10.3); ax.set_ylim(-0.3, 10.3); ax.set_aspect('equal'); ax.set_axis_off()
    ax.set_title(title_, fontsize=19, color=INK, pad=8)


def _seg_offset(frac):
    """distance from a unit circle's centre to a chord cutting off `frac` of its area"""
    from scipy.optimize import brentq
    seg = lambda d: (np.arccos(d) - d * np.sqrt(1 - d * d)) / np.pi
    return brentq(lambda d: seg(d) - frac, 0, 1)


def toy_metrics():
    from matplotlib.patches import Circle
    fig, axes = plt.subplots(1, 3, figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.76, bottom=0.36, wspace=0.08)
    title(fig, 'What each metric sees when one community is split', 'One community (green) in a state with district lines (black)')
    R, cx, cy = 3.2, 5, 5
    cases = [('Small nibble (95/5)', [0.95, 0.05]), ('Cut in half (50/50)', [0.5, 0.5]), ('Cut in four (25/25/25/25)', [0.25] * 4)]
    for ax, (lab, x) in zip(axes, cases):
        _state(ax, lab)
        ax.add_patch(Circle((cx, cy), R, facecolor='#00b894', alpha=0.45, edgecolor='#00896e', linewidth=2))
        if len(x) == 2 and x[1] < 0.5:
            xl = cx + R * _seg_offset(x[1]); ax.plot([xl, xl], [0, 10], color=INK, lw=3)
        elif len(x) == 2:
            ax.plot([cx, cx], [0, 10], color=INK, lw=3)
        else:
            ax.plot([cx, cx], [0, 10], color=INK, lw=3); ax.plot([0, 10], [cy, cy], color=INK, lw=3)
        x = np.array(x); tcp = (x ** 2).sum(); sh = -(x * np.log2(x)).sum()
        rows = [('Split count', 'split' if len(x) > 1 else 'whole'), ('Fragments', f'{len(x)}'),
                ('Shannon entropy', f'{sh:.2f} bits'), ('TCP', f'{tcp:.2f}')]
        for k, (rl, rv) in enumerate(rows):
            yy = -0.12 - k * 0.11
            ax.text(0.08, yy, rl, transform=ax.transAxes, fontsize=16, color=INK2, va='center')
            ax.text(0.92, yy, rv, transform=ax.transAxes, fontsize=17, color=INK if rl != 'TCP' else '#c8541c', va='center', ha='right',
                    fontweight='bold' if rl == 'TCP' else 'normal')
        ax.text(0.5, -0.6, f'{tcp:.0%} chance two members share a district', transform=ax.transAxes, fontsize=14.5,
                color='#c8541c', ha='center', va='center')
    fig.text(0.5, 0.03, 'Split count sees no difference among the three. Fragments can\'t tell a nibble from a clean cut. Entropy and TCP grade the damage; TCP says it in plain language.',
             ha='center', fontsize=13.5, color=INK2)
    save(fig, 'slide_toy_metrics')


def toy_weights():
    from matplotlib.patches import Circle
    fig, axes = plt.subplots(1, 2, figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.03, right=0.6, top=0.8, bottom=0.08, wspace=0.08)
    title(fig, 'Which plan preserves communities better?', 'One large community (600,000 people) and three small ones (50,000 each); two districts')
    big = (3.0, 5.0, 2.6); small = [(7.6, 8.0, 0.95), (7.6, 5.0, 0.95), (7.6, 2.0, 0.95)]
    for ax, (lab, xl) in zip(axes, [('Plan A', 7.6), ('Plan B', 3.0)]):
        _state(ax, lab)
        ax.add_patch(plt.Rectangle((0, 0), xl, 10, facecolor='#f2f2f2', edgecolor='none'))
        ax.add_patch(plt.Rectangle((0, 0), 10, 10, facecolor='none', edgecolor=INK, linewidth=2.5))
        ax.add_patch(Circle(big[:2], big[2], facecolor='#00b894', alpha=0.45, edgecolor='#00896e', linewidth=2))
        ax.text(big[0] - 1.2, big[1], '600k', ha='center', va='center', fontsize=17, color=INK)
        for c in small:
            ax.add_patch(Circle(c[:2], c[2], facecolor='#f2a600', alpha=0.55, edgecolor='#b87e00', linewidth=2))
            ax.text(c[0] + 1.25, c[1], '50k', ha='left', va='center', fontsize=13, color=INK2)
        ax.plot([xl, xl], [0, 10], color=INK, lw=3.5)
        ax.text(0.5, -0.05, 'keeps the big one whole,\ncuts the three small ones in half' if lab == 'Plan A' else 'cuts the big one in half,\nkeeps the three small ones whole',
                transform=ax.transAxes, ha='center', va='top', fontsize=14, color=INK2)
    tcpA_pop = (600 * 1 + 150 * 0.5) / 750; tcpB_pop = (600 * 0.5 + 150 * 1) / 750
    tcpA_eq = (1 + 3 * 0.5) / 4; tcpB_eq = (0.5 + 3) / 4
    rows = [('Communities split', '3', '1', 'B'), ('TCP, population weights', f'{tcpA_pop:.2f}', f'{tcpB_pop:.2f}', 'A'),
            ('TCP, equal weights', f'{tcpA_eq:.2f}', f'{tcpB_eq:.2f}', 'B')]
    x0 = 0.63
    fig.text(x0 + 0.21, 0.72, 'Plan A', fontsize=17, color=INK, ha='center'); fig.text(x0 + 0.3, 0.72, 'Plan B', fontsize=17, color=INK, ha='center')
    for k, (rl, va, vb, win) in enumerate(rows):
        yy = 0.62 - k * 0.12
        fig.text(x0, yy, rl, fontsize=16, color=INK, va='center')
        for xx, v, who in [(x0 + 0.21, va, 'A'), (x0 + 0.3, vb, 'B')]:
            fig.text(xx, yy, v, fontsize=18, ha='center', va='center', color=INK if who == win else INK2,
                     fontweight='bold' if who == win else 'normal',
                     bbox=dict(facecolor='#fde7d9' if who == win else 'white', edgecolor='none', pad=5))
    fig.text(x0, 0.2, 'The answer depends on how much\neach community counts. Someone\nhas to choose, and TCP makes\nthat choice a stated number.', fontsize=15.5, color=INK, va='top')
    save(fig, 'slide_toy_weights')


# where keeping a resident community whole moves seats
def community_influence_map():
    import geopandas as gpd
    from matplotlib.colors import TwoSlopeNorm
    counties = gpd.read_parquet('data/derived/co_counties.parquet'); crs = counties.crs
    g = gpd.read_file('data/inputs/coi-maps/src_resident.geojson').to_crs(crs)
    d = pd.read_csv('data/derived/clean/community_influence.csv'); d = d[d.collection == 'src_resident']
    g = g.merge(d, left_on='entry_ID', right_on='coi_id')
    g['show'] = (g.whole_rate > 0.05) & (g.whole_rate < 0.95)
    g = g.sort_values('Shape__Are', ascending=False)
    norm = TwoSlopeNorm(vmin=-0.4, vcenter=0, vmax=0.4); cmap = plt.get_cmap('RdBu')
    fig = plt.figure(figsize=(13.33, 7.5))
    title(fig, 'Seat change when a resident-submitted community is kept whole',
          'Average D seats of legal maps that keep the community whole, minus maps that split it (2020 presidential vote)')
    zoom = (480000, 4250000, 560000, 4450000)   # Denver to Colorado Springs, EPSG:26913-like metres
    for k, (rect, bounds, lab) in enumerate([([0.02, 0.1, 0.5, 0.72], None, 'Colorado'), ([0.55, 0.07, 0.28, 0.66], 'front', 'Denver to Colorado Springs')]):
        ax = fig.add_axes(rect)
        counties.boundary.plot(ax=ax, color='#d9d9d9', linewidth=0.5)
        g[~g.show].plot(ax=ax, color='#e9e9e9', edgecolor='white', linewidth=0.2)
        g[g.show].plot(ax=ax, column='delta_PRE20', cmap=cmap, norm=norm, edgecolor='white', linewidth=0.25)
        if bounds:
            from shapely.geometry import Point
            cities = gpd.GeoSeries([Point(-104.99, 39.74), Point(-104.82, 38.83)], crs=4326).to_crs(crs)
            (dx, dy), (sx, sy) = [(p_.x, p_.y) for p_ in cities]
            ax.set_xlim(min(dx, sx) - 45000, max(dx, sx) + 45000); ax.set_ylim(sy - 30000, dy + 30000)
            for (x_, y_), nm in [((dx, dy), 'Denver'), ((sx, sy), 'Colorado Springs')]:
                ax.plot(x_, y_, 'o', ms=6, color=INK, mec='white', mew=1.2, zorder=5)
                ax.annotate(nm, (x_, y_), xytext=(8, -4), textcoords='offset points', fontsize=14, color=INK, zorder=6,
                            path_effects=[__import__('matplotlib.patheffects', fromlist=['x']).withStroke(linewidth=3, foreground='white')])
        ax.set_axis_off(); ax.set_aspect('equal'); ax.set_title(lab, fontsize=16, color=INK2)
    cax = fig.add_axes([0.87, 0.25, 0.018, 0.45])
    cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax); cb.outline.set_visible(False)
    cb.set_ticks([-0.4, -0.2, 0, 0.2, 0.4]); cb.ax.tick_params(labelsize=13)
    fig.text(0.865, 0.74, 'more Democratic\nwhen kept whole', fontsize=12.5, color=DEM, ha='left')
    fig.text(0.865, 0.2, 'more Republican\nwhen kept whole', fontsize=12.5, color=REP, ha='left', va='top')
    fig.text(0.5, 0.035, 'Gray: kept whole by almost every legal map (or almost none), so whole vs. split says little. Denver has the most submissions but little effect; Colorado Springs is the pivot.',
             ha='center', fontsize=12.5, color=INK2)
    save(fig, 'slide_community_influence')


# two real legal maps: Springs communities kept whole vs split
def springs_side_by_side():
    import geopandas as gpd
    from matplotlib.colors import TwoSlopeNorm
    import matplotlib.patheffects as pe_
    v = gpd.read_file('data/inputs/census_vtds/co.shp')
    nodes = json.load(open('data/inputs/coi-graphs/co_cog_src_resident.json'))['nodes']
    assert len(v) == len(nodes)
    plans = np.load('data/derived/springs_example_plans.npy')
    d = np.array([nd['PRE20D'] for nd in nodes], float); r = np.array([nd['PRE20R'] for nd in nodes], float)
    counties = gpd.read_parquet('data/derived/co_counties.parquet').to_crs(v.crs)
    elpaso = counties[counties.COUNTYFP20 == '041']
    norm = TwoSlopeNorm(vmin=0.3, vcenter=0.5, vmax=0.7)
    halo = [pe_.withStroke(linewidth=3.5, foreground='white')]
    fig, axes = plt.subplots(1, 2, figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.74, bottom=0.2, wspace=0.04)
    title(fig, 'Two legal maps of Colorado\'s 8 districts', 'Each district labeled with its Democratic share of the 2020 presidential vote')
    labs = ['Colorado Springs kept together', 'Colorado Springs split up']
    subs = ['El Paso County (dashed) sits inside one district', 'El Paso County (dashed) is divided among three districts']
    for ax, plan, l1, l2 in zip(axes, plans, labs, subs):
        g = v[['geometry']].copy(); g['dist'] = plan
        dd, rr = np.bincount(plan, d, 8), np.bincount(plan, r, 8); share = dd / (dd + rr)
        dis = g.dissolve('dist').reset_index(); dis['share'] = share[dis.dist]
        dis.plot(ax=ax, column='share', cmap='RdBu', norm=norm, edgecolor='white', linewidth=1.5)
        swing = np.argsort(share)[3]
        dis[dis.dist == swing].boundary.plot(ax=ax, color=INK, linewidth=3.2)
        elpaso.boundary.plot(ax=ax, color=INK, linewidth=2, linestyle='--')
        for _, row in dis.iterrows():
            if row.geometry.area < 4e9:   # Denver-area districts are too small to label legibly
                continue
            pt = row.geometry.representative_point()
            ax.text(pt.x, pt.y, f'{100 * row.share:.0f}%', ha='center', va='center', fontsize=15, color=INK, path_effects=halo)
        c = elpaso.geometry.iloc[0].centroid
        ax.annotate('El Paso\nCounty', (c.x, c.y), xytext=(c.x + 160000, c.y - 120000), fontsize=13, color=INK, ha='center',
                    arrowprops=dict(arrowstyle='-', color=INK, lw=1.2), path_effects=halo)
        ax.set_axis_off(); ax.set_aspect('equal'); ax.set_title(l1, fontsize=20, color=INK, pad=4)
        ax.text(0.5, -0.02, f'{l2}\nSwing district (thick outline): {100 * share[swing]:.1f}% Democratic\n{int((share > 0.5).sum())} of 8 districts lean Democratic',
                transform=ax.transAxes, ha='center', va='top', fontsize=15, color=INK)
    fig.text(0.5, 0.025, 'Left: Republican-leaning El Paso is concentrated in one district. Right: it is spread across three, the rest of the map shifts, and one fewer district leans Democratic.',
             ha='center', fontsize=13.5, color=INK2)
    save(fig, 'slide_springs_maps')


# the real CO-8, same lines every year
def co8_real():
    import geopandas as gpd
    import matplotlib.patheffects as pe_
    v = gpd.read_file('data/inputs/census_vtds/co.shp')
    nodes = json.load(open('data/inputs/coi-graphs/co_cog_src_resident.json'))['nodes']
    g = v[['geometry']].copy(); g['cd'] = [int(nd['district_2021']) for nd in nodes]
    dis = g.dissolve('cd').reset_index()
    years = [('2022', {1, 2, 6, 7, 8}, '5 Democrats, 3 Republicans', '55.2%', 'Caraveo (D) 48.4%  ·  Kirkmeyer (R) 47.7%'),
             ('2024', {1, 2, 6, 7}, '4 Democrats, 4 Republicans', '54.3%', 'Evans (R) 49.0%  ·  Caraveo (D) 48.2%')]
    fig = plt.figure(figsize=(13.33, 7.5))
    title(fig, 'Colorado\'s real congressional map: same lines, different outcome', 'U.S. House results on the 2021 commission map; CO-8 outlined')
    halo = [pe_.withStroke(linewidth=3, foreground='white')]
    for k, (yr, dem, seats, sv, co8) in enumerate(years):
        ax = fig.add_axes([0.02 + k * 0.33, 0.2, 0.3, 0.58])
        dis.assign(c=[DEM if c in dem else REP for c in dis.cd]).plot(ax=ax, color=dis.assign(c=[DEM if c in dem else REP for c in dis.cd]).c,
                                                                       alpha=0.75, edgecolor='white', linewidth=1.2)
        dis[dis.cd == 8].boundary.plot(ax=ax, color=INK, linewidth=3)
        pt = dis[dis.cd == 8].geometry.iloc[0].representative_point()
        ax.annotate('CO-8', (pt.x, pt.y), xytext=(pt.x + 170000, pt.y + 60000), fontsize=15, color=INK,
                    arrowprops=dict(arrowstyle='-', color=INK, lw=1.3), path_effects=halo)
        ax.set_axis_off(); ax.set_aspect('equal'); ax.set_title(yr, fontsize=24, color=INK, pad=4)
        ax.text(0.5, -0.04, f'{seats}\nDemocrats\' statewide House vote: {sv}\nCO-8: {co8}', transform=ax.transAxes, ha='center', va='top',
                fontsize=14, color=INK, linespacing=1.5)
    ax = fig.add_axes([0.72, 0.24, 0.25, 0.5])
    yrs = ['2022', '2024', '2026']; m = [0.7, -0.8, 15.0]
    ax.bar(yrs, m, color=[DEM if x > 0 else REP for x in m], width=0.6)
    for i_, x in enumerate(m):
        ax.text(i_, x + (0.6 if x > 0 else -0.6), f'{"D" if x > 0 else "R"} +{abs(x):.1f}', ha='center', va='bottom' if x > 0 else 'top', fontsize=16, color=INK)
    ax.axhline(0, color=INK2, lw=1.2); ax.set_ylim(-4, 18); ax.set_yticks([])
    ax.spines['left'].set_visible(False); ax.tick_params(axis='x', labelsize=16, length=0)
    ax.set_title('CO-8 winning margin (points)', fontsize=17, color=INK, pad=6)
    fig.text(0.5, 0.035, 'Statewide, Democrats won almost the same share both years. One district decided by under a point flipped the delegation from 5–3 to 4–4.',
             ha='center', fontsize=14, color=INK2)
    save(fig, 'slide_co8_real')


# the Colorado Springs mechanism, as two numbers
def springs_simple():
    df = pd.read_csv('data/derived/clean/springs_mechanism.csv')
    q = df.groupby('q', observed=True).agg(seats=('seats', 'mean'), swing=('swing_dshare', 'mean'), main=('ep_in_main', 'mean'))
    rows = [('Legal maps that split\nColorado Springs\' communities', q.loc['least whole'], REP), ('Legal maps that keep\nthem together', q.loc['most whole'], DEM)]
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.3, right=0.78, top=0.72, bottom=0.18)
    title(fig, 'Keeping Colorado Springs together, and what it does statewide', 'Neutral legal Congress maps, 2020 presidential vote')
    for yi, (lab, r_, col) in zip([1, 0], rows):
        ax.plot([4, r_.seats], [yi, yi], color='#e3e3e3', lw=3, zorder=1)
        ax.scatter(r_.seats, yi, s=520, color=col, zorder=3)
        ax.text(r_.seats + 0.05, yi, f'{r_.seats:.2f} Democratic seats', va='center', fontsize=20, color=INK)
        ax.text(-0.02, yi, lab, transform=ax.get_yaxis_transform(), ha='right', va='center', fontsize=17, color=INK)
        ax.text(r_.seats + 0.05, yi - 0.3, f'El Paso County: {100 * r_.main:.0f}% in one district  ·  swing district {100 * r_.swing:.1f}% D',
                va='center', fontsize=13.5, color=INK2)
    ax.set_xlim(4, 5.6); ax.set_ylim(-0.6, 1.6); ax.set_yticks([]); ax.set_xticks([4, 4.5, 5])
    ax.set_xlabel('Expected Democratic seats (of 8)', fontsize=15, color=INK2); ax.spines['left'].set_visible(False)
    fig.text(0.5, 0.05, 'Keeping the Springs whole keeps Republican-leaning El Paso in one district, which packs its voters.\nSplitting it spreads them across districts, and the statewide map leans one-third of a seat more Republican.',
             ha='center', fontsize=14, color=INK2, linespacing=1.4)
    save(fig, 'slide_springs_simple')


# where the swing district forms when the Springs are kept whole vs split (analysis/springs_where.py)
def springs_where():
    import geopandas as gpd
    import matplotlib.patheffects as pe_
    from matplotlib.colors import LinearSegmentedColormap
    v = gpd.read_file('data/inputs/census_vtds/co.shp')
    counties = gpd.read_parquet('data/derived/co_counties.parquet').to_crs(v.crs)
    fr = np.load('data/derived/springs_swing_freq.npz')
    df = pd.read_csv('data/derived/clean/springs_where.csv')
    q = df.groupby('q', observed=True).agg(swing=('swing_dshare', 'mean'), five=('seats', lambda s: (s >= 5).mean()))
    names = {'041': 'El Paso\n(Colorado Springs)', '123': 'Weld', '069': 'Larimer', '001': 'Adams', '031': 'Denver', '035': 'Douglas',
             '059': 'Jefferson', '005': 'Arapahoe', '101': 'Pueblo', '013': 'Boulder'}
    front = counties[counties.COUNTYFP20.isin(list(names) + ['014', '039', '119', '093', '047', '019'])]
    x0, y0, x1, y1 = front.total_bounds
    cmap = LinearSegmentedColormap.from_list('swing', ['#ffffff', '#f6d9b8', '#e39a52', '#b3561a', '#6e2f0b'])
    halo = [pe_.withStroke(linewidth=3, foreground='white')]
    fig, axes = plt.subplots(1, 2, figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.74, bottom=0.19, wspace=0.0)
    title(fig, 'Where the swing district forms', 'Darker areas are more often part of the swing district (the 4th most Republican of 8), across neutral legal maps')
    panels = [('Colorado Springs kept whole', 'whole', q.loc['most whole']), ('Colorado Springs split', 'split', q.loc['least whole'])]
    for ax, (lab, key, r_) in zip(axes, panels):
        g = v[['geometry']].copy(); g['f'] = fr[key]
        g.plot(ax=ax, column='f', cmap=cmap, vmin=0, vmax=0.6, linewidth=0)
        counties.boundary.plot(ax=ax, color='#9a9a9a', linewidth=0.6)
        counties[counties.COUNTYFP20 == '041'].boundary.plot(ax=ax, color=INK, linewidth=2.6)
        for _, row in counties[counties.COUNTYFP20.isin(names)].iterrows():
            pt = row.geometry.representative_point()
            if row.COUNTYFP20 in ('031', '014'): continue
            ax.text(pt.x, pt.y, names[row.COUNTYFP20], ha='center', va='center', fontsize=12.5 if row.COUNTYFP20 != '041' else 13.5,
                    color=INK, path_effects=halo, fontweight='bold' if row.COUNTYFP20 == '041' else 'normal')
        ax.set_xlim(x0 - 5000, x1 + 5000); ax.set_ylim(y0 - 5000, y1 + 5000)
        ax.set_axis_off(); ax.set_aspect('equal'); ax.set_title(lab, fontsize=20, color=INK, pad=6)
        ax.text(0.5, -0.03, f'Swing district: {100 * r_.swing:.1f}% Democratic\nDemocrats win 5 or more seats in {100 * r_.five:.0f}% of maps',
                transform=ax.transAxes, ha='center', va='top', fontsize=16, color=INK)
    fig.text(0.5, 0.035, 'El Paso County holds almost exactly one district\'s worth of people (730,000; a district is 722,000). Kept whole, it fills one district,\n'
             'and the swing district often reaches south into Douglas County. Split, its leftover piece joins a neighbor, the lines shift, and the swing district moves north.',
             ha='center', fontsize=13, color=INK2, linespacing=1.4)
    save(fig, 'slide_springs_where')


# two real example maps: Springs whole vs split, one color per district, toss-up district outlined
def springs_examples():
    import geopandas as gpd
    import matplotlib.patheffects as pe_
    v = gpd.read_file('data/inputs/census_vtds/co.shp')
    nodes = json.load(open('data/inputs/coi-graphs/co_cog_src_resident.json'))['nodes']
    d = np.array([n['PRE20D'] for n in nodes], float); r = np.array([n['PRE20R'] for n in nodes], float)
    plans = np.load('data/derived/springs_example_plans.npy')
    counties = gpd.read_parquet('data/derived/co_counties.parquet').to_crs(v.crs)
    front = counties[counties.COUNTYFP20.isin(['069', '123', '013', '014', '001', '031', '059', '005', '035', '041', '101', '039', '119'])]
    x0, y0, x1, y1 = front.total_bounds
    elpaso = counties[counties.COUNTYFP20 == '041']
    halo = [pe_.withStroke(linewidth=3.5, foreground='white')]
    pop = np.array([n['TOTPOP'] for n in nodes], float); ep = np.array([n['COUNTYFP20'] == '041' for n in nodes])
    REDS = ['#d9655b', '#e8988f', '#f2c4be']; GOLD = '#f2c14e'; GRAY = '#e6e2dc'
    fig, axes = plt.subplots(1, 2, figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.74, bottom=0.2, wspace=0.02)
    title(fig, 'Two legal maps of Colorado', 'Red: districts containing Colorado Springs.  Gold: the toss-up district (4th most Republican of 8).  2020 presidential vote.')
    heads = ['Map A: Colorado Springs kept whole', 'Map B: Colorado Springs split']
    for ax, plan, head in zip(axes, plans, heads):
        dd, rr = np.bincount(plan, d, 8), np.bincount(plan, r, 8); sh = dd / (dd + rr); sw = np.argsort(sh)[3]
        g = v[['geometry']].copy(); g['dist'] = plan
        dis = g.dissolve('dist').reset_index()
        eps = np.bincount(plan[ep], pop[ep], 8) / pop[ep].sum()
        order = [k for k in np.argsort(-eps) if eps[k] > 0.05]
        col = {k: REDS[min(i, 2)] for i, k in enumerate(order)}; col[sw] = GOLD
        dis['color'] = [col.get(i, GRAY) for i in dis.dist]
        dis.plot(ax=ax, color=dis.color, edgecolor='white', linewidth=2.2)
        counties.boundary.plot(ax=ax, color='#ffffff', linewidth=0.4, alpha=0.6)
        dis[dis.dist == sw].boundary.plot(ax=ax, color=INK, linewidth=3.4)
        elpaso.boundary.plot(ax=ax, color=INK, linewidth=1.6, linestyle=(0, (4, 2)))
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
        from shapely.geometry import box
        win = box(x0, y0, x1, y1)
        for _, row in dis.iterrows():
            part = row.geometry.intersection(win)
            if part.is_empty or part.area < 1.2e9: continue
            pt = part.representative_point()
            lab = f'{100 * sh[row.dist]:.0f}% D'
            if row.dist == sw: lab = f'Toss-up\n{100 * sh[row.dist]:.1f}% D'
            ax.text(pt.x, pt.y, lab, ha='center', va='center', fontsize=14 if row.dist == sw else 12.5, color=INK if (row.dist == sw or row.dist in col) else INK2,
                    fontweight='bold' if row.dist == sw else 'normal', path_effects=halo)
        c = elpaso.geometry.iloc[0].centroid
        ax.annotate('El Paso County\n(Colorado Springs)', (c.x + 25000, c.y - 20000), xytext=(x1 - 5000, c.y - 55000), ha='right', va='center',
                    fontsize=12, color=INK, arrowprops=dict(arrowstyle='-', color=INK, lw=1), path_effects=halo)
        ax.set_axis_off(); ax.set_aspect('equal'); ax.set_title(head, fontsize=19, color=INK, pad=26)
        nsplit = len(order)
        ax.text(0.5, 1.0, 'Colorado Springs in one district' if nsplit == 1 else f'Colorado Springs split among {nsplit} districts', transform=ax.transAxes, ha='center', va='bottom', fontsize=14, color=INK2)
        seats = int((sh > 0.5).sum())
        winner = 'Democrat' if sh[sw] > 0.5 else 'Republican'
        ax.text(0.5, -0.025, f'Toss-up district goes {winner}: {seats} Democratic seats', transform=ax.transAxes, ha='center', va='top', fontsize=16, color=INK)
    fig.text(0.5, 0.06, 'Across all 1.2 million legal maps: Democrats win 5 or more seats in 69% of maps that keep the Springs whole, and 40% of maps that split it.',
             ha='center', fontsize=14, color=INK2)
    save(fig, 'slide_springs_examples')


SLIDES = {'springs_examples': springs_examples, 'springs_where': springs_where, 'co8': co8_real, 'springs_simple': springs_simple, 'springs': springs_side_by_side, 'influence': community_influence_map, 'toy_metrics': toy_metrics, 'toy_weights': toy_weights, 'collections': collection_maps, 'swing': swing_district, 'importance': importance, 'formula': formula, 'close': close_elections}
if __name__ == '__main__':
    for k in (sys.argv[1:] or SLIDES):
        SLIDES[k]()
