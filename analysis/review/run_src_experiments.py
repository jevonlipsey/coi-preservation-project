"""Pressure chains for the source-based COI collections (paper rerun, Nov 2026).
Congress, county surcharge 0.55, 750k steps, 2 seeded replicates per (collection, objective).
Neutral chains are NOT rerun: neutral ReCom doesn't depend on the COI map, so the existing 16 neutral
chains are re-scored against the new collections with analysis/review/replay.py.
Outputs follow the existing layout: analysis/results/{tcp|cs}/<collection>/cog/county_55_coi_0/...
Resumable: run_chain.py skips finished CSVs and resumes partial ones from the gallery diffs.
usage (repo root): python analysis/review/run_src_experiments.py [n_workers]
"""
import sys, json, subprocess, time
from pathlib import Path
from multiprocessing import Pool

COLLECTIONS = ['src_resident', 'src_public_services', 'src_equity', 'src_economic', 'src_composite']
OBJECTIVES = [('tcp', 'simple_37_5'), ('cs', 'simple_cs_37_5')]   # tcp first: wave 1
STEPS = 750_000
SURCHARGE = {"COUNTYFP20": 0.55}
LOGS = Path('analysis/review/logs'); LOGS.mkdir(parents=True, exist_ok=True)

jobs = []
for oi, (obj, accept) in enumerate(OBJECTIVES):
    for rep in (1, 2):
        for ci, coi in enumerate(COLLECTIONS):
            jobs.append(dict(obj=obj, accept=accept, coi=coi, rep=rep, seed=10_000 * rep + 100 * ci + oi))


def run(job):
    name = f"colorado_cog_{job['coi']}_{job['accept']}_test_weights_{STEPS}_v{job['rep']}"
    res = Path('analysis/results') / job['obj'] / job['coi'] / 'cog' / 'county_55_coi_0'
    gal = Path('analysis/gallery') / job['obj'] / job['coi'] / 'cog' / 'county_55_coi_0' / name
    res.mkdir(parents=True, exist_ok=True); gal.mkdir(parents=True, exist_ok=True)
    cmd = ['python', 'run_chain.py', '--state', 'co', '--dist_level', 'cog', '--accept_strategy', job['accept'],
           '--weights_file', 'test_weights', '--steps', str(STEPS), '--desired_tcp', '0.85',
           '--csv_filename', str(res / f'{name}.csv'), '--gallery_dir', str(gal),
           '--region_surcharge', json.dumps(SURCHARGE), '--coi_map', job['coi'], '--seed', str(job['seed'])]
    t0 = time.time()
    with open(LOGS / f'{name}.log', 'w') as log:
        rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode
    print(f"[{time.strftime('%H:%M')}] {'OK ' if rc == 0 else 'FAIL'} {name}  ({(time.time() - t0) / 3600:.1f} h)", flush=True)
    return rc


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    print(f"[{time.strftime('%H:%M')}] launching {len(jobs)} chains on {n} workers", flush=True)
    with Pool(n) as pool:
        rcs = pool.map(run, jobs, chunksize=1)
    print(f"[{time.strftime('%H:%M')}] ALL DONE  ok={rcs.count(0)} failed={len(rcs) - rcs.count(0)}", flush=True)
