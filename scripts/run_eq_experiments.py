"""Pressure chains on equal-weight TCP (every community counts the same), to pair with the population-weighted
TCP pressure chains (simple_37_5) and the neutral-selection weighting result. Same settings and layout as
run_src_experiments.py (Congress, county surcharge 0.55, 750k steps); objective folder 'tcp_eq'.
Seeds: 10000*rep + 100*collection_index + 7 (collection indices as in run_src_experiments.py).
usage (repo root): python scripts/run_eq_experiments.py [n_workers]
"""
import sys, time
from multiprocessing import Pool
sys.path.insert(0, 'scripts')
from run_src_experiments import run, COLLECTIONS

TARGETS = ['src_resident', 'src_public_services', 'src_economic', 'src_composite']
jobs = [dict(obj='tcp_eq', accept='simple_eq_37_5', coi=c, rep=rep, seed=10_000 * rep + 100 * COLLECTIONS.index(c) + 7)
        for rep in (1, 2) for c in TARGETS]

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    print(f"[{time.strftime('%H:%M')}] launching {len(jobs)} chains on {n} workers", flush=True)
    with Pool(n) as pool:
        rcs = pool.map(run, jobs, chunksize=1)
    print(f"[{time.strftime('%H:%M')}] ALL DONE  ok={rcs.count(0)} failed={len(rcs) - rcs.count(0)}", flush=True)
