"""Robustness: TCP-pressure chains with every community larger than one congressional district removed.
Rule (applied to every collection): a community with more people than one district (~721k) cannot be kept whole
by any legal map, so "preserve it" is infeasible. In the 5 source-based collections this removes exactly one
community, the Denver Basin oil & gas polygon (4.42M), from src_economic and src_composite.
Graphs: co/data/coi-graphs/co_cog_{src_economic,src_composite}_small.json (built by stripping that COI from COI_POPS).
Same settings and output layout as run_src_experiments.py. Seeds use collection index 5, 6.
usage (repo root): python analysis/review/run_small_experiments.py [n_workers]
"""
import sys, time
from multiprocessing import Pool
sys.path.insert(0, 'analysis/review')
from run_src_experiments import run

COLLECTIONS = {'src_economic_small': 5, 'src_composite_small': 6}
jobs = [dict(obj='tcp', accept='simple_37_5', coi=c, rep=rep, seed=10_000 * rep + 100 * ci)
        for rep in (1, 2) for c, ci in COLLECTIONS.items()]

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    print(f"[{time.strftime('%H:%M')}] launching {len(jobs)} chains on {n} workers", flush=True)
    with Pool(n) as pool:
        rcs = pool.map(run, jobs, chunksize=1)
    print(f"[{time.strftime('%H:%M')}] ALL DONE  ok={rcs.count(0)} failed={len(rcs) - rcs.count(0)}", flush=True)
