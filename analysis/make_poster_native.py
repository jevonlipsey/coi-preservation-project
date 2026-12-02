"""Poster-native figures for the 48 x 36 in JMM poster: each figure is drawn at the size it occupies on the poster
(about 10.5 in wide, one column), with text sized to be read from a few feet away (22-30 pt).
usage (repo root): python analysis/make_poster_native.py [names...]   -> figures/poster/native_*.png|pdf
"""
import sys, json, glob
import numpy as np, pandas as pd, matplotlib.pyplot as plt
sys.path.insert(0, 'analysis')
import make_slides as S          # reuses data helpers, colors, toy-drawing helpers
from figstyle import INK, INK2, REP, DEM, NEUTRAL, ENACTED

plt.rcParams.update({'font.size': 22, 'xtick.labelsize': 21, 'ytick.labelsize': 21, 'axes.linewidth': 1.4})
OUT = S.figstyle.OUT / 'poster'; OUT.mkdir(parents=True, exist_ok=True)
W = 10.5


def save(fig, name):
    fig.savefig(OUT / f'native_{name}.png', dpi=220); fig.savefig(OUT / f'native_{name}.pdf', metadata={'CreationDate': None})
    plt.close(fig); print('saved', OUT / f'native_{name}.png')


def collections():
    import geopandas as gpd
    counties = gpd.read_parquet('data/derived/co_counties.parquet'); crs = counties.crs; state = counties.dissolve()
    fig, axes = plt.subplots(2, 3, figsize=(W, 6.9))
    fig.subplots_adjust(left=0.005, right=0.995, top=0.9, bottom=0.07, wspace=0.04, hspace=0.42)
    for ax, (m, name) in zip(axes.flat, S.COLLS):
        g = gpd.read_file(f'data/inputs/coi-maps/{m}.geojson').to_crs(crs)
        n = len({c for nd in json.load(open(f'data/inputs/coi-graphs/co_cog_{m}.json'))['nodes'] for c in (nd.get('COI_POPS') or {})})
        counties.boundary.plot(ax=ax, color='#e6e6e6', linewidth=0.3)
        state.boundary.plot(ax=ax, color='#8f8f8f', linewidth=0.9)
        cols = g['category'].map(lambda c: S.LAYER_COL.get(c, ('', '#999'))[1])
        gg = g.assign(c=cols).sort_values('Shape__Are', ascending=False)
        gg.plot(ax=ax, color=gg.c, alpha=0.55, edgecolor='white', linewidth=0.2)
        short = {'Public-service districts': 'Public services'}.get(name, name)
        ax.text(0.5, 1.03, short, transform=ax.transAxes, ha='center', va='bottom', fontsize=23, color=INK)
        sub = f'{n} communities' if m != 'src_composite' else f'{n} (all four + federal lands)'
        ax.text(0.5, -0.02, sub, transform=ax.transAxes, ha='center', va='top', fontsize=19, color=INK2)
        ax.set_axis_off(); ax.set_aspect('equal')
    ax = axes.flat[5]; ax.set_axis_off()
    seen = []
    for lab, col in S.LAYER_COL.values():
        if lab not in [s_[0] for s_ in seen]: seen.append((lab, col))
    for k, (lab, col) in enumerate(seen):
        ax.add_patch(plt.Rectangle((0.04, 0.84 - k * 0.2), 0.13, 0.12, color=col, alpha=0.65, transform=ax.transAxes, clip_on=False))
        ax.text(0.22, 0.9 - k * 0.2, lab, transform=ax.transAxes, fontsize=19, color=INK, va='center')
    save(fig, 'collections')


def toy_weights():
    from matplotlib.patches import Circle
    fig = plt.figure(figsize=(W, 5.6))
    big = (3.0, 5.0, 2.6); small = [(7.6, 8.0, 0.95), (7.6, 5.0, 0.95), (7.6, 2.0, 0.95)]
    for i, (lab, xl, note) in enumerate([('Plan A', 7.6, 'big one whole,\nsmall ones cut'), ('Plan B', 3.0, 'big one cut,\nsmall ones whole')]):
        ax = fig.add_axes([0.005 + i * 0.3, 0.2, 0.28, 0.66])
        S._state(ax, '')
        ax.set_title(lab, fontsize=27, color=INK, pad=6)
        ax.add_patch(plt.Rectangle((0, 0), xl, 10, facecolor='#f0f0f0', edgecolor='none'))
        ax.add_patch(plt.Rectangle((0, 0), 10, 10, facecolor='none', edgecolor=INK, linewidth=2.5))
        ax.add_patch(Circle(big[:2], big[2], facecolor='#00b894', alpha=0.45, edgecolor='#00896e', linewidth=2))
        ax.text(big[0] if xl > big[0] else big[0] - 1.42, big[1], '600k', ha='center', va='center', fontsize=21, color=INK)
        for c in small:
            ax.add_patch(Circle(c[:2], c[2], facecolor='#f2a600', alpha=0.55, edgecolor='#b87e00', linewidth=2))
        ax.plot([xl, xl], [0, 10], color=INK, lw=4)
        ax.text(0.5, -0.05, note, transform=ax.transAxes, ha='center', va='top', fontsize=19, color=INK2, linespacing=1.2)
    rows = [('Split count', '3', '1', 'B'), ('TCP, weighted\nby population', '0.90', '0.60', 'A'), ('TCP, equal\nweights', '0.62', '0.88', 'B')]
    x0, xa, xb = 0.625, 0.86, 0.96
    fig.text(xa, 0.86, 'A', fontsize=24, color=INK, ha='center'); fig.text(xb, 0.86, 'B', fontsize=24, color=INK, ha='center')
    for k, (rl, va, vb, win) in enumerate(rows):
        yy = 0.69 - k * 0.24
        fig.text(x0, yy, rl, fontsize=20, color=INK, va='center', linespacing=1.15)
        for xx, v, who in [(xa, va, 'A'), (xb, vb, 'B')]:
            fig.text(xx, yy, v, fontsize=23, ha='center', va='center', color=INK if who == win else INK2,
                     fontweight='bold' if who == win else 'normal',
                     bbox=dict(facecolor='#fde7d9' if who == win else 'none', edgecolor='none', pad=4))
    save(fig, 'toy_weights')


def seats():
    cols = ['idx', 'dem_PRE20'] + [f'src_{k}__tcp' for k in ('resident', 'economic', 'composite')]
    neu = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob('data/derived/replay_src_thin10/cog_c55_neutral_*.parquet'))])
    neu = neu[neu.idx >= 10000]
    seats_ = np.arange(4, 7)
    def dist(s): return s.value_counts(normalize=True).reindex(seats_, fill_value=0).values * 100
    groups = [('resident', 'Resident submissions', '#00b894'), ('economic', 'Economic layers', '#6a4ce2'), ('composite', 'All layers combined', '#4a4a4a')]
    fig, axes = plt.subplots(3, 1, figsize=(W, 12.6))
    fig.subplots_adjust(left=0.14, right=0.97, top=0.865, bottom=0.075, hspace=0.62)
    fig.text(0.5, 0.985, 'Gray: all 1.2 million legal maps.  Color: the 1% that best\nkeep that list together.  Lines: average Democratic seats.',
             ha='center', va='top', fontsize=19, color=INK2, linespacing=1.3)
    m0 = neu.dem_PRE20.mean()
    for ax, (k, lab, col) in zip(axes, groups):
        v = neu[f'src_{k}__tcp']; g = neu[v >= v.quantile(0.99)].dem_PRE20
        w = 0.38
        ax.bar(seats_ - w / 2, dist(neu.dem_PRE20), w * 0.95, color='#c4c4c4')
        ax.bar(seats_ + w / 2, dist(g), w * 0.95, color=col)
        ax.axvline(m0, color='#6f6f6f', lw=2.4, ls=(0, (4, 3)), zorder=4); ax.axvline(g.mean(), color=INK, lw=2.8, zorder=4)
        ax.set_title(f'{lab}:  {m0:.2f} → {g.mean():.2f}', fontsize=25, color=INK, pad=10)
        ax.set_xticks(seats_); ax.set_xticklabels([f'{s} D seats' for s in seats_], fontsize=21)
        ax.set_xlim(3.5, 6.5); ax.set_ylim(0, 80); ax.set_yticks([0, 40, 80]); ax.set_yticklabels(['0', '40%', '80%'])
        ax.grid(axis='y', color='#e6e6e6', lw=1); ax.set_axisbelow(True)
        for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
    axes[1].set_ylabel('Share of maps', fontsize=22, color=INK2)
    save(fig, 'seats')


def swing():
    neu, _ = S.neutral()
    pts = [('All legal maps', neu.r4.mean(), NEUTRAL), ('Best 1%: resident', S.top(neu, 'src_resident__tcp').r4.mean(), S.COL['src_resident']),
           ('Best 1%: economic', S.top(neu, 'src_economic__tcp').r4.mean(), S.COL['src_economic']), ('Real 2021 map', S.enacted_cd8(), ENACTED)]
    fig, ax = plt.subplots(figsize=(W, 5.0))
    fig.subplots_adjust(left=0.33, right=0.97, top=0.84, bottom=0.15)
    fig.text(0.5, 0.975, 'Democratic vote share in the swing district', fontsize=25, color=INK, ha='center', va='top')
    ax.axvspan(47.5, 50, color=REP, alpha=0.08); ax.axvspan(50, 53.5, color=DEM, alpha=0.08); ax.axvline(50, color=INK, lw=2)
    ax.text(48.75, 4.45, 'Republican wins', ha='center', fontsize=21, color=REP)
    ax.text(51.75, 4.45, 'Democrat wins', ha='center', fontsize=21, color=DEM)
    for i, (lab, v, col) in enumerate(pts):
        y = 3.5 - i
        ax.scatter(100 * v, y, s=520, color=col, zorder=3, edgecolor='white', linewidth=2)
        ax.text(100 * v, y + 0.32, f'{100 * v:.1f}%', fontsize=22, color=INK, ha='center')
        ax.text(47.35, y, lab, fontsize=21, color=INK if col in (NEUTRAL, ENACTED) else col, ha='right', va='center')
    ax.set_xlim(47.5, 53.5); ax.set_ylim(0.2, 4.9)
    ax.set_xticks([48, 50, 52]); ax.set_xticklabels(['48%', '50%', '52%'])
    ax.set_yticks([]); ax.spines['left'].set_visible(False)
    for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
    save(fig, 'swing')


def curves():
    x = np.linspace(1e-6, 1 - 1e-6, 801)
    tcp = x ** 2 + (1 - x) ** 2
    cur = [('TCP', tcp, '#f47230', '-', 0.82), ('Square-root\nentropy', 2 - (np.sqrt(x) + np.sqrt(1 - x)), '#5b3fb8', '-', 0.74),
           ('Shannon entropy', 1 + x * np.log2(x) + (1 - x) * np.log2(1 - x), '#2a6ac2', '-', 0.53)]
    fig, ax = plt.subplots(figsize=(W, 6.3))
    fig.subplots_adjust(left=0.13, right=0.97, top=0.87, bottom=0.18)
    fig.text(0.5, 0.985, 'Score of one community split in two', fontsize=25, color=INK, ha='center', va='top')
    for lab, yv, col, ls, _ in cur:
        ax.plot(x, yv, color=col, lw=3.4, ls=ls)
    ax.plot([0.004, 0.996], [0, 0], color=INK, lw=3, ls=':')
    ax.scatter([0, 1], [1, 1], color=INK, s=70, zorder=5)
    ax.axvline(0.1, color='#bdbdbd', lw=1.4, ls='--'); ax.axvline(0.5, color='#bdbdbd', lw=1.4, ls='--')
    ax.text(0.11, 1.04, '90/10 split', fontsize=19, color=INK2); ax.text(0.51, 1.04, '50/50 split', fontsize=19, color=INK2)
    lab_pos = {'TCP': (0.4, 0.4), 'Square-root\nentropy': (0.69, 0.76), 'Shannon entropy': (0.5, 0.13)}
    for lab, yv, col, ls, _ in cur:
        ax.text(*lab_pos[lab], lab, fontsize=21, color=col, ha='center', va='center', linespacing=1.1)
    ax.text(0.66, -0.12, 'split count (any split = 0)', fontsize=19, color=INK, ha='center', va='center')
    ax.set_xlim(0, 1); ax.set_ylim(-0.2, 1.12); ax.set_yticks([0, 0.5, 1])
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(['0', '', '0.5', '', '1'])
    ax.set_xlabel('share of the community in one district', fontsize=21, color=INK2)
    ax.set_ylabel('score (1 = whole)', fontsize=21, color=INK2)
    for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
    save(fig, 'curves')


ENS_STEP = 57908   # a ReCom step in neutral chain v1 where two large districts visibly trade territory
ENS_SNAPS = (20000, 35000, 45000, ENS_STEP - 1, ENS_STEP)


def _ensemble_plans():
    """Plans at a few steps of neutral chain v1 (cached): thumbnails, and the before/after of one ReCom step."""
    import gzip
    from pathlib import Path
    cache = Path('data/derived/poster_ensemble_plans.npz')
    if cache.exists():
        z = np.load(cache); return {int(k): z[k] for k in z.files}
    G = 'data/gallery/neutral/community/cog/county_55_coi_0/colorado_cog_community_neutral_test_weights_750000_v1'
    base = json.load(open(f'{G}/base_assignment.json'))
    a = np.zeros(max(int(k) for k in base) + 1, np.int16)
    for k, val in base.items(): a[int(k)] = val
    out = {}
    with gzip.open(f'{G}/diffs.jsonl.gz', 'rt') as f:
        for i, line in enumerate(f, start=1):
            for k, val in json.loads(line).items(): a[np.atleast_1d(val)] = int(k)
            if i in ENS_SNAPS: out[i] = a.copy()
            if i >= max(ENS_SNAPS): break
    np.savez(cache, **{str(k): v for k, v in out.items()}); return out


def ensemble():
    import geopandas as gpd
    from matplotlib.patches import FancyArrowPatch
    v = gpd.read_file('data/inputs/census_vtds/co.shp')[['geometry']]
    plans = _ensemble_plans()

    def districts(plan):
        g = v.assign(dist=plan[:len(v)]).dissolve('dist').reset_index()
        g['geometry'] = g.geometry.simplify(400); return g

    before, after = plans[ENS_STEP - 1], plans[ENS_STEP]
    pair = sorted(set(np.unique(before[before != after])) | set(np.unique(after[before != after])))
    PAIR_COL = {pair[0]: '#f2c14e', pair[1]: '#7f9cc0'}
    BASE = '#ebe7e0'
    fig = plt.figure(figsize=(W, 5.7))

    def draw(ax, plan, hi=None, shades=False):
        g = districts(plan)
        if shades:
            pal = ['#cfc8bc', '#ece8e2', '#b9b1a3', '#e0dad1', '#c4bdb0', '#f3f1ed', '#ada597', '#d9d3c9']
            g['c'] = [pal[d % 8] for d in g.dist]
        else:
            g['c'] = [PAIR_COL.get(d, BASE) if hi else BASE for d in g.dist]
        g.plot(ax=ax, color=g.c, edgecolor='white', linewidth=1.6 if not shades else 1.0)
        ax.set_axis_off(); ax.set_aspect('equal')

    # step 1: one ReCom move
    fig.text(0.005, 0.975, '1  Change the map one step at a time', fontsize=24, color=INK, va='top')
    axb = fig.add_axes([0.0, 0.475, 0.29, 0.355]); draw(axb, before, hi=True)
    axa = fig.add_axes([0.36, 0.475, 0.29, 0.355]); draw(axa, after, hi=True)
    axb.set_title('before', fontsize=20, color=INK2, pad=2); axa.set_title('after', fontsize=20, color=INK2, pad=2)
    fig.patches.append(FancyArrowPatch((0.29, 0.65), (0.36, 0.65), transform=fig.transFigure, arrowstyle='-|>', mutation_scale=28, lw=2.5, color=INK))
    fig.text(0.325, 0.465, 'merge two neighboring districts,\nthen split them a new way', fontsize=19, color=INK2, ha='center', va='top', linespacing=1.15)

    # step 2: repeat -> a deck of different maps
    fig.text(0.70, 0.975, '2  Repeat', fontsize=24, color=INK, va='top')
    for k, s in enumerate((20000, 35000, 45000)):
        ax = fig.add_axes([0.69 + 0.03 * k, 0.575 - 0.045 * k, 0.24, 0.255])
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, facecolor='white', edgecolor='#9a9a9a', lw=1.2, zorder=-1, clip_on=False))
        draw(ax, plans[s], shades=True); ax.set_zorder(k)
    fig.text(0.84, 0.465, '1.2 million legal maps', fontsize=20, color=INK, ha='center', va='top')

    # step 3: score every map, keep the best 1%
    fig.text(0.005, 0.335, '3  Score every map; keep the best 1%', fontsize=24, color=INK, va='top')
    cols = ['idx', 'src_resident__tcp']
    neu = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob('data/derived/replay_src_thin10/cog_c55_neutral_*.parquet'))])
    t = neu[neu.idx >= 10000].src_resident__tcp.values; cut = np.quantile(t, 0.99)
    ax = fig.add_axes([0.02, 0.1, 0.6, 0.15])
    bins = np.linspace(np.quantile(t, 0.02), t.max(), 46); h, e = np.histogram(t, bins)
    mid = (e[:-1] + e[1:]) / 2
    ax.bar(mid, h, width=(e[1] - e[0]) * 0.92, color=np.where(mid >= cut, '#00b894', '#c4c4c4'))
    ax.axvspan(cut, e[-1], color='#00b894', alpha=0.16, lw=0)
    ax.axvline(cut, color=INK, lw=1.8, ls=(0, (4, 3)))
    ax.text(cut, h.max() * 1.05, 'best 1%', fontsize=19, color=INK, ha='left', va='bottom')
    ax.set_yticks([]); ax.set_xticks([])
    for sp in ('top', 'right', 'left'): ax.spines[sp].set_visible(False)
    ax.set_xlabel('TCP score for one community list  (higher = kept together)', fontsize=19, color=INK2, labelpad=6)
    fig.text(0.81, 0.19, 'Count the\nDemocratic seats\nin the best 1%\n(Results →)', fontsize=21, color=INK, ha='center', va='center', linespacing=1.2)
    fig.patches.append(FancyArrowPatch((0.645, 0.19), (0.70, 0.19), transform=fig.transFigure, arrowstyle='-|>', mutation_scale=28, lw=2.5, color=INK))
    save(fig, 'ensemble')


def _blob(cx=5.0, cy=3.6, r=2.3, seed=3):
    """An irregular, community-like shape: a smooth random wobble around a circle."""
    from shapely.geometry import Polygon
    rng = np.random.default_rng(seed); t = np.linspace(0, 2 * np.pi, 240, endpoint=False)
    rad = r * (1 + sum(rng.uniform(0.05, 0.12) * np.sin(k * t + rng.uniform(0, 2 * np.pi)) for k in (2, 3, 4, 6, 9)))
    return Polygon(np.c_[cx + 1.25 * rad * np.cos(t), cy + rad * np.sin(t)])


def _cut_at(poly, frac):
    """x position of a vertical line leaving `frac` of the polygon's area to its left."""
    from shapely.geometry import box
    x0, y0, x1, y1 = poly.bounds; lo, hi = x0, x1
    for _ in range(60):
        m = (lo + hi) / 2
        if poly.intersection(box(x0 - 1, y0 - 1, m, y1 + 1)).area / poly.area < frac: lo = m
        else: hi = m
    return (lo + hi) / 2


def quantify():
    """Counter vs disorder metrics on one community split two ways (even vs sliver)."""
    from shapely.geometry import box
    blob = _blob()
    fig = plt.figure(figsize=(W, 4.6))
    splits = [('Even split', 0.5), ('Sliver split', 0.95)]
    for i, (lab, f) in enumerate(splits):
        ax = fig.add_axes([0.005 + i * 0.255, 0.15, 0.24, 0.64])
        ax.add_patch(plt.Rectangle((0, 0), 10, 7.2, facecolor='white', edgecolor=INK, linewidth=2.5))
        xc = _cut_at(blob, f)
        ax.add_patch(plt.Rectangle((0, 0), xc, 7.2, facecolor='#f0f0f0', edgecolor='none', zorder=0))
        for side, (a, b) in enumerate([(-1, xc), (xc, 11)]):
            part = blob.intersection(box(a, -1, b, 9))
            for g in getattr(part, 'geoms', [part]):
                xs, ys = g.exterior.xy
                ax.fill(xs, ys, color='#00b894', alpha=0.45 if side == 0 else 0.3, ec='#00896e', lw=2, zorder=2)
        ax.plot([xc, xc], [0, 7.2], color=INK, lw=4, zorder=3)
        L = blob.intersection(box(-1, -1, xc, 9)).representative_point(); R = blob.intersection(box(xc, -1, 11, 9)).representative_point()
        ax.text(L.x if f == 0.5 else L.x - 0.3, 3.6, f'{100 * f:.0f}%', ha='center', va='center', fontsize=22, color=INK, zorder=4)
        ax.text((xc + 10) / 2 if f > 0.9 else R.x, 1.0 if f > 0.9 else 3.6, f'{100 * (1 - f):.0f}%', ha='center', va='center', fontsize=22, color=INK, zorder=4)
        ax.set_xlim(-0.2, 10.2); ax.set_ylim(-0.2, 7.4); ax.set_aspect('equal'); ax.set_axis_off()
        ax.set_title(lab, fontsize=25, color=INK, pad=6)
    tcp = lambda x: x ** 2 + (1 - x) ** 2
    se = lambda x: -(x * np.log2(x) + (1 - x) * np.log2(1 - x))
    sre = lambda x: np.sqrt(x) + np.sqrt(1 - x)
    rows = [('Counter metrics', None, None), ('Split count', '1', '1'), ('Fragments', '2', '2'),
            ('Disorder metrics', None, None), ('TCP', f'{tcp(.5):.2f}', f'{tcp(.95):.2f}'),
            ('Shannon entropy', f'{se(.5):.2f}', f'{se(.95):.2f}'), ('Square-root entropy', f'{sre(.5):.2f}', f'{sre(.95):.2f}')]
    x0, xa, xb = 0.53, 0.835, 0.945
    fig.text(xa, 0.9, 'Even', fontsize=21, color=INK, ha='center'); fig.text(xb, 0.9, 'Sliver', fontsize=21, color=INK, ha='center')
    y = 0.8
    for k, (rl, va, vb) in enumerate(rows):
        if va is None:
            y -= 0.02 if k else 0
            fig.text(x0, y, rl, fontsize=20, color=INK2, style='italic', va='center'); y -= 0.105; continue
        same = va == vb
        fig.text(x0 + 0.015, y, rl, fontsize=21, color=INK, va='center')
        for xx, v in ((xa, va), (xb, vb)):
            fig.text(xx, y, v, fontsize=22, ha='center', va='center', color=INK2 if same else INK,
                     bbox=dict(facecolor='#fde7d9' if not same else 'none', edgecolor='none', pad=3))
        y -= 0.105
    fig.text(0.5, 0.045, 'Counter metrics score both splits the same; disorder metrics tell them apart.', fontsize=20, color=INK2, ha='center', va='center')
    save(fig, 'quantify')


ALL = {'collections': collections, 'toy_weights': toy_weights, 'seats': seats, 'swing': swing, 'curves': curves, 'ensemble': ensemble, 'quantify': quantify}
if __name__ == '__main__':
    for k in (sys.argv[1:] or ALL):
        ALL[k]()
