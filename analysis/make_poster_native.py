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
    fig, axes = plt.subplots(2, 3, figsize=(W, 6.6))
    fig.subplots_adjust(left=0.005, right=0.995, top=0.9, bottom=0.07, wspace=0.04, hspace=0.36)
    for ax, (m, name) in zip(axes.flat, S.COLLS):
        g = gpd.read_file(f'data/inputs/coi-maps/{m}.geojson').to_crs(crs)
        n = len({c for nd in json.load(open(f'data/inputs/coi-graphs/co_cog_{m}.json'))['nodes'] for c in (nd.get('COI_POPS') or {})})
        counties.boundary.plot(ax=ax, color='#e6e6e6', linewidth=0.3)
        state.boundary.plot(ax=ax, color='#8f8f8f', linewidth=0.9)
        cols = g['category'].map(lambda c: S.LAYER_COL.get(c, ('', '#999'))[1])
        gg = g.assign(c=cols).sort_values('Shape__Are', ascending=False)
        gg.plot(ax=ax, color=gg.c, alpha=0.55, edgecolor='white', linewidth=0.2)
        short = {'Public-service districts': 'Public services', 'All layers combined': 'All combined', 'Resident submissions': 'Resident-drawn'}.get(name, name)
        ax.set_title(short, fontsize=25, color=INK, pad=3)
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
        ax.text(big[0] - 1.45, big[1], '600k', ha='center', va='center', fontsize=21, color=INK)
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
    fig, ax = plt.subplots(figsize=(W, 5.8))
    fig.subplots_adjust(left=0.13, right=0.97, top=0.95, bottom=0.2)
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


ALL = {'collections': collections, 'toy_weights': toy_weights, 'seats': seats, 'swing': swing, 'curves': curves}
if __name__ == '__main__':
    for k in (sys.argv[1:] or ALL):
        ALL[k]()
