"""Side-by-side chain videos for talks: watch two Markov chains explore maps, and their seat counts drift apart.

Each panel: Colorado precincts shaded by their district's 2020 two-party Democratic share, with district lines.
Bottom: running average of Democratic seats for each chain vs. the neutral baseline (one axis, seats).

usage (repo root):
  python analysis/make_video.py OUT.mp4 "TITLE" "SUBTITLE" "LABEL1=GALLERY_DIR1" "LABEL2=GALLERY_DIR2" [--frames 450 --fps 30]
"""
import sys, json, gzip, os, argparse, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
sys.path.insert(0, 'analysis'); sys.path.insert(0, os.getcwd())
import figstyle as fs
from coi.chainio import read_chain

DEN = (452_000, 4_352_000, 548_000, 4_448_000)   # Denver-metro inset box, EPSG:32613
BASELINE = 4.69   # neutral ensemble mean (Congress, county 0.55, PRE20 two-party)
LINE_COLORS = os.environ.get('VIDEO_COLORS', f'{fs.PRESSURE},#5b3fb8').split(',')   # one color per chain; set VIDEO_COLORS to match the collections
SHARE_CMAP = LinearSegmentedColormap.from_list('dr', ['#c8343a', '#f2b6b4', '#f4f4f4', '#aecdf2', '#2266c4'])


def polys(geom):
    out = []
    for g in (geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]):
        out.append(np.asarray(g.simplify(150).exterior.coords)[:, :2])
    return out


def load_static():
    v = gpd.read_file('data/inputs/census_vtds/co.shp')
    g = json.load(open('data/inputs/coi-graphs/co_cog_src_resident.json'))
    d = np.array([n['PRE20D'] for n in g['nodes']], float); r = np.array([n['PRE20R'] for n in g['nodes']], float)
    verts, owner = [], []
    for i, geom in enumerate(v.geometry):
        for p in polys(geom):
            verts.append(p); owner.append(i)
    # shared boundary segment for every adjacent pair, drawn when the pair is split between districts
    segs, pairs = [], []
    geom = v.geometry

    def lines_of(x):
        if x.is_empty: return []
        if x.geom_type == 'LineString': return [x]
        if x.geom_type == 'MultiLineString': return list(x.geoms)
        if x.geom_type == 'GeometryCollection': return [l for gg in x.geoms for l in lines_of(gg)]
        return []
    from shapely.ops import linemerge
    for i, nbrs in enumerate(g['adjacency']):
        for e in nbrs:
            j = e['id']
            if j <= i: continue
            ls = lines_of(geom.iloc[i].boundary.intersection(geom.iloc[j].boundary))
            if not ls: continue
            merged = linemerge(ls) if len(ls) > 1 else ls[0]
            for ln in lines_of(merged):
                c = np.asarray(ln.simplify(60).coords)
                if len(c) >= 2:
                    segs.append(c[:, :2]); pairs.append((i, j))
    outline = polys(v.geometry.union_all() if hasattr(v.geometry, 'union_all') else v.unary_union)
    return dict(n=len(v), verts=verts, owner=np.array(owner), segs=segs, pairs=np.array(pairs), d=d, r=r,
                outline=outline, bounds=v.total_bounds)


def plans_at(gdir, steps, n):
    base = json.load(open(f'{gdir}/base_assignment.json'))
    a = np.zeros(n, np.int16)
    for k, val in base.items(): a[int(k)] = val
    want = set(steps); out = {}
    if 0 in want: out[0] = a.copy()
    with gzip.open(f'{gdir}/diffs.jsonl.gz', 'rt') as f:
        for i, line in enumerate(f, start=1):
            if i > max(steps): break
            dd = json.loads(line)
            for k, val in dd.items():
                if isinstance(val, list): a[val] = int(k)
                else: a[int(k)] = val
            if i in want: out[i] = a.copy()
    return out


def load_static_cached():
    import pickle
    cache = Path('data/derived/video_static.pkl')
    if cache.exists():
        return pickle.load(open(cache, 'rb'))
    S = load_static(); pickle.dump(S, open(cache, 'wb')); return S


def repel(ys, gap):
    """Nudge label y-positions apart so no two are closer than gap (order preserved)."""
    order = np.argsort(ys); out = np.array(ys, float)
    for _ in range(50):
        moved = False
        for a_, b_ in zip(order[:-1], order[1:]):
            d = out[b_] - out[a_]
            if d < gap:
                push = (gap - d) / 2; out[a_] -= push; out[b_] += push; moved = True
        if not moved: break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('title'); ap.add_argument('subtitle'); ap.add_argument('chains', nargs='+')
    ap.add_argument('--frames', type=int, default=450); ap.add_argument('--fps', type=int, default=20)
    ap.add_argument('--steps', type=int, default=750_000)
    ap.add_argument('--preview', type=int, default=None, help='render one still at this step and exit')
    a = ap.parse_args()
    chains = [c.split('=', 1) for c in a.chains]
    fs.setup()
    S = load_static_cached()
    steps = np.linspace(0, a.steps - 1, a.frames).astype(int) if a.preview is None else np.array([a.preview])
    print('replaying', flush=True)
    P = [plans_at(gd, list(steps), S['n']) for _, gd in chains]
    traces = []
    for _, gd in chains:
        t = read_chain(gd.replace('data/gallery', 'data/chains', 1) + '.csv', columns=['step', 'dem_wins_2p'])
        seats = t.dem_wins_2p.to_numpy(float)
        traces.append(np.cumsum(seats) / np.arange(1, len(seats) + 1))

    from matplotlib.patches import Rectangle
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.text(0.5, 0.955, a.title, ha='center', va='top', fontsize=30, fontweight='bold', color=fs.INK)
    fig.text(0.5, 0.898, a.subtitle, ha='center', va='top', fontsize=17, color=fs.INK2)
    x0, y0, x1, y1 = S['bounds']
    cols, lcs, seat_txt, avg_txt = [], [], [], []
    for k, (lab, _) in enumerate(chains):
        cx = 0.04 + k * 0.49                                   # card left edge; card width 0.43
        fig.text(cx + 0.215, 0.835, lab, ha='center', va='bottom', fontsize=21, fontweight='bold', color=fs.INK)
        fig.add_artist(plt.Line2D([cx + 0.215 - 0.05, cx + 0.215 + 0.05], [0.826, 0.826], color=LINE_COLORS[k], lw=6,
                                  solid_capstyle='round', transform=fig.transFigure))
        ax = fig.add_axes([cx, 0.43, 0.25, 0.37]); ax.set_axis_off()
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal', anchor='C')
        zx = fig.add_axes([cx + 0.27, 0.455, 0.16, 0.32]); zx.set_xticks([]); zx.set_yticks([])
        for sp in zx.spines.values(): sp.set_visible(True); sp.set_color('#8a8a8a'); sp.set_linewidth(1.2)
        zx.set_xlim(DEN[0], DEN[2]); zx.set_ylim(DEN[1], DEN[3]); zx.set_aspect('equal', anchor='C')
        zx.set_title('Denver metro (zoom)', fontsize=13, color=fs.INK2, pad=6)
        ax.add_patch(Rectangle((DEN[0], DEN[1]), DEN[2] - DEN[0], DEN[3] - DEN[1], fill=False, ec='#8a8a8a', lw=1.4, zorder=5))
        pcs, lcs_k = [], []
        for target, lw in ((ax, 1.6), (zx, 2.2)):
            pc = PolyCollection(S['verts'], linewidths=0, antialiased=False); target.add_collection(pc); pcs.append(pc)
            lc = LineCollection([], colors=fs.INK, linewidths=lw); target.add_collection(lc); lcs_k.append(lc)
            target.add_collection(LineCollection(S['outline'], colors=fs.INK, linewidths=1.0))
        cols.append(pcs); lcs.append(lcs_k)
        # stat tiles
        for j, (cap, store) in enumerate((('Democratic seats, this map', seat_txt), ('Average so far', avg_txt))):
            tx_ = cx + 0.105 + j * 0.22
            store.append(fig.text(tx_, 0.435, '', ha='center', va='top', fontsize=30, fontweight='bold', color=fs.INK))
            fig.text(tx_, 0.382, cap, ha='center', va='top', fontsize=13, color=fs.INK2)
    fig.add_artist(plt.Line2D([0.5, 0.5], [0.36, 0.86], color='#e3e3e3', lw=1.5, transform=fig.transFigure))

    # color key (one, shared)
    cax = fig.add_axes([0.41, 0.285, 0.18, 0.016])
    fig.colorbar(plt.cm.ScalarMappable(Normalize(0.3, 0.7), SHARE_CMAP), cax=cax, orientation='horizontal', ticks=[])
    cax.set_frame_on(False)
    fig.text(0.403, 0.293, 'more Republican', ha='right', va='center', fontsize=13, color=fs.REP, fontweight='bold')
    fig.text(0.597, 0.293, 'more Democratic', ha='left', va='center', fontsize=13, color=fs.DEM, fontweight='bold')
    fig.text(0.5, 0.31, 'District shading: 2020 presidential vote', ha='center', va='bottom', fontsize=12, color=fs.INK2)

    # running average seats
    tx = fig.add_axes([0.09, 0.07, 0.75, 0.15])
    tx.axhline(BASELINE, color=fs.NEUTRAL, lw=2, ls=(0, (4, 3)), zorder=1)
    lines = [tx.plot([], [], color=LINE_COLORS[k], lw=2.8, zorder=3)[0] for k in range(len(chains))]
    dots = [tx.plot([], [], 'o', color=LINE_COLORS[k], ms=9, mec='white', mew=1.5, zorder=4)[0] for k in range(len(chains))]
    allrun = np.concatenate([r[20_000:] for r in traces])
    lo, hi = min(allrun.min(), BASELINE) - 0.12, max(allrun.max(), BASELINE) + 0.12
    tx.set_xlim(0, a.steps); tx.set_ylim(lo, hi)
    tx.set_ylabel('Average D seats', fontsize=13)
    tx.set_xticks(np.arange(0, a.steps + 1, 150_000)); tx.set_xticklabels([f'{s // 1000}k' for s in range(0, a.steps + 1, 150_000)])
    tx.set_xlabel('Markov chain step', color=fs.INK2, fontsize=12)
    step_txt = tx.text(0.0, 1.06, '', transform=tx.transAxes, ha='left', va='bottom', fontsize=13, color=fs.INK2)
    tx.text(1.0, 1.06, 'running average of Democratic seats', transform=tx.transAxes, ha='right', va='bottom', fontsize=13, color=fs.INK2)
    # right-hand label column: one label per chain + neutral, repelled so they never overlap
    gap = (hi - lo) * 0.2
    lab_chain = [tx.text(a.steps * 1.02, 0, '', ha='left', va='center', fontsize=14, fontweight='bold', color=fs.INK, clip_on=False)
                 for _ in chains]
    lab_sw = [tx.plot([], [], 'o', color=LINE_COLORS[k], ms=9, clip_on=False, zorder=5)[0] for k in range(len(chains))]
    lab_neu = tx.text(a.steps * 1.045, BASELINE, f'{BASELINE:.2f}  neutral maps', ha='left', va='center', fontsize=13, color=fs.INK2, clip_on=False)
    neu_sw = tx.plot([], [], color=fs.NEUTRAL, lw=2.5, ls=(0, (2, 1.5)), clip_on=False)[0]
    sn = Normalize(0.3, 0.7)

    tmp = Path(tempfile.mkdtemp())
    for fi, st in enumerate(steps):
        vals = []
        for k in range(len(chains)):
            asg = P[k][st]
            dd = np.bincount(asg, S['d'], minlength=8); rr = np.bincount(asg, S['r'], minlength=8)
            share = dd / (dd + rr)
            fc = SHARE_CMAP(sn(share[asg[S['owner']]]))
            cut = [sg for sg, (i, j) in zip(S['segs'], S['pairs']) if asg[i] != asg[j]]
            for pc, lc in zip(cols[k], lcs[k]):
                pc.set_facecolor(fc); lc.set_segments(cut)
            run = traces[k]
            seat_txt[k].set_text(f'{int((share > 0.5).sum())} of 8')
            avg_txt[k].set_text(f'{run[st]:.2f}')
            stride = max(1, st // 2000)
            lines[k].set_data(np.arange(0, st + 1, stride), run[:st + 1:stride])
            dots[k].set_data([st], [run[st]])
            vals.append(run[st])
        ys = repel(vals + [BASELINE], gap)
        for k in range(len(chains)):
            lab_chain[k].set_position((a.steps * 1.045, ys[k])); lab_chain[k].set_text(f'{vals[k]:.2f}')
            lab_sw[k].set_data([a.steps * 1.025], [ys[k]])
        lab_neu.set_position((a.steps * 1.045, ys[-1])); neu_sw.set_data([a.steps * 1.012, a.steps * 1.035], [ys[-1], ys[-1]])
        step_txt.set_text(f'Step {int(round(st, -3)):,} of {a.steps:,}')
        out = tmp / f'f{fi:05d}.png'
        fig.savefig(out, dpi=100, facecolor='white')
        if fi % 50 == 0: print('frame', fi, flush=True)
    if a.preview is not None:
        shutil.copy(tmp / 'f00000.png', a.out); shutil.rmtree(tmp); print('saved', a.out); return
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', str(tmp / 'f%05d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', a.out], check=True)
    shutil.copy(tmp / f'f{len(steps) - 1:05d}.png', Path(a.out).with_suffix('.png'))   # last frame as a still
    shutil.rmtree(tmp)
    print('saved', a.out)


if __name__ == '__main__':
    main()
