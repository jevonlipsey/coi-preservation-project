"""Poster figures: seat distributions (share of maps by Democratic seats won), all legal maps vs. maps that keep
one collection together, with mean lines. Two versions: TCP-optimized chains, and the best 1% of neutral maps.
usage (repo root): python analysis/make_poster_figs.py   -> figures/poster/
"""
import sys
import numpy as np, pandas as pd, matplotlib.pyplot as plt
sys.path.insert(0, 'analysis')
import figstyle
from figstyle import setup, INK, INK2

setup()
OUT = figstyle.OUT / 'poster'; OUT.mkdir(parents=True, exist_ok=True)
NEU = '#c4c4c4'
COLLS = [('resident', 'Resident submissions', '#00b894'), ('economic', 'Economic layers', '#6a4ce2'),
         ('composite', 'All layers combined', '#4a4a4a')]
SEATS = np.arange(3, 8)

import glob
d = pd.read_parquet('data/derived/clean/congress_plans.parquet')
d = d[~d.in_burnin]   # TCP-optimized chains
# all legal maps: the dense neutral sample (every 10th step of 16 chains, 1.18M maps), same as the paper's headline numbers
cols = ['idx', 'dem_PRE20'] + [f'src_{k}__tcp' for k, _, _ in COLLS]
neu = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(glob.glob('data/derived/replay_src_thin10/cog_c55_neutral_*.parquet'))])
neu = neu[neu.idx >= 10000].rename(columns={'dem_PRE20': 'dem_seats_PRE20', **{f'src_{k}__tcp': f'{k}__tcp' for k, _, _ in COLLS}})


def dist(s):
    return s.value_counts(normalize=True).reindex(SEATS, fill_value=0).values * 100


def groups(kind):
    out = []
    for key, label, col in COLLS:
        if kind == 'pressure':
            g = d[(d.design == 'tcp_pressure') & (d.target_collection == key)].dem_seats_PRE20
            name = 'TCP-optimized maps'
        else:
            v = neu[f'{key}__tcp']
            g = neu[v >= v.quantile(0.99)].dem_seats_PRE20
            name = 'Best 1% of legal maps'
        out.append((label, col, g, name))
    return out


def panel(ax, label, col, g, name, big=False):
    w = 0.38
    n0, n1 = dist(neu.dem_seats_PRE20), dist(g)
    ax.bar(SEATS - w / 2, n0, w * 0.95, color=NEU)
    ax.bar(SEATS + w / 2, n1, w * 0.95, color=col)
    ax.axvline(neu.dem_seats_PRE20.mean(), color='#7a7a7a', lw=2, ls=(0, (4, 3)), zorder=4)
    ax.axvline(g.mean(), color=INK, lw=2.4, zorder=4)
    ax.set_xticks(SEATS); ax.set_xlim(3.4, 6.6); ax.set_ylim(0, 80); ax.set_yticks([0, 20, 40, 60, 80])
    sep = ':  ' if big else '\n'
    ax.set_title(f'{label}{sep}average {neu.dem_seats_PRE20.mean():.2f} \u2192 {g.mean():.2f} Democratic seats', fontsize=19 if big else 17, color=INK, pad=8, linespacing=1.3)
    ax.grid(axis='y', color='#e6e6e6', lw=1); ax.set_axisbelow(True)
    for sp in ('top', 'right'): ax.spines[sp].set_visible(False)


def make(kind, layout):
    gs = groups(kind)
    if layout == 'stacked':
        fig, axes = plt.subplots(3, 1, figsize=(7.5, 13))
        fig.subplots_adjust(left=0.13, right=0.97, top=0.85, bottom=0.07, hspace=0.42)
    else:
        fig, axes = plt.subplots(1, 3, figsize=(18, 6.2), sharey=True)
        fig.subplots_adjust(left=0.06, right=0.99, top=0.7, bottom=0.14, wspace=0.08)
    for ax, (label, col, g, name) in zip(axes, gs):
        panel(ax, label, col, g, name, big=layout == 'stacked')
    if layout == 'stacked':
        for ax in axes: ax.set_ylabel('Share of maps (%)', fontsize=14, color=INK2)
        axes[-1].set_xlabel('Democratic seats won (of 8)', fontsize=15, color=INK2)
    else:
        axes[0].set_ylabel('Share of maps (%)', fontsize=14, color=INK2)
        for ax in axes: ax.set_xlabel('Democratic seats won (of 8)', fontsize=14, color=INK2)
    what = 'maps drawn to keep that collection together (TCP-optimized)' if kind == 'pressure' else 'the 1% of legal maps that keep that collection together best'
    fig.suptitle('Democratic seats won', fontsize=24 if layout == 'stacked' else 22, color=INK, y=0.975)
    fig.text(0.5, 0.935 if layout == 'stacked' else 0.87,
             f'Gray: all 1.2 million legal maps.  Color: {what}.\nDashed and solid lines: average seats. Colorado congressional maps, 2020 presidential vote.' if layout == 'stacked'
             else f'Gray: all 1.2 million legal maps.  Color: {what}.  Lines: average seats.  Colorado congressional maps, 2020 presidential vote.',
             ha='center', va='top', fontsize=12 if layout == 'stacked' else 14, color=INK2, linespacing=1.35)
    name = f'poster_seats_{kind}_{layout}'
    fig.savefig(OUT / f'{name}.png', dpi=300); fig.savefig(OUT / f'{name}.pdf', metadata={'CreationDate': None})
    plt.close(fig); print('saved', OUT / f'{name}.png')


for kind in ('pressure', 'best1'):
    for layout in ('stacked', 'wide'):
        make(kind, layout)
