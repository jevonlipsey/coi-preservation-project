"""Compact finished chain CSVs under data/chains to lossless parquet (zstd), next to the CSV.

Each parquet is read back and compared with the CSV (pyarrow Table.equals) before it counts as verified.
Chains that are still running (fewer rows than planned steps) are skipped.
Every reader in the repo goes through common/chainio.py, which prefers parquet when it exists.

usage (repo root):
  python analysis/compact_results.py [n_workers]             # convert + verify only (default)
  python analysis/compact_results.py --move-csv /Volumes/X   # then move verified CSVs to X/<same relative path>
CSVs tracked by git are never moved. Log: data/derived/clean/compaction_log.csv
"""
import sys, os, re, shutil, subprocess
from pathlib import Path
from multiprocessing import Pool
import pyarrow.csv as pc, pyarrow.parquet as pq
import pandas as pd

LOG = Path('data/derived/clean/compaction_log.csv')


def planned(p):
    return int(re.search(r'_(\d+)_v\d+$', p.stem).group(1))


def convert(path):
    p = Path(path); out = p.with_suffix('.parquet')
    r = dict(csv=str(p), parquet=str(out), csv_bytes=p.stat().st_size)
    try:
        tb = pc.read_csv(p)
        r['rows'] = tb.num_rows
        if tb.num_rows < planned(p):
            r['status'] = 'skipped: running/partial'; return r
        if not out.exists():
            tmp = out.with_suffix('.parquet.tmp')
            pq.write_table(tb, tmp, compression='zstd')
            os.replace(tmp, out)
        r['verified'] = pq.read_table(out).equals(tb)
        r['parquet_bytes'] = out.stat().st_size
        r['status'] = 'verified' if r['verified'] else 'MISMATCH'
        if not r['verified']:
            out.unlink()
    except Exception as e:
        r['status'] = f'error: {e}'[:150]
    print(r['status'], p.name, flush=True)
    return r


def main():
    args = sys.argv[1:]
    move_to = None
    if '--move-csv' in args:
        i = args.index('--move-csv'); move_to = Path(args[i + 1]); del args[i:i + 2]
    n = int(args[0]) if args else 2
    files = sorted(str(p) for p in Path('data/chains').rglob('*.csv') if len(p.parts) == 7)
    if LOG.exists():  # skip CSVs already verified (unchanged size, parquet present)
        old = pd.read_csv(LOG); ok = old[old.status == 'verified']
        done = {c for c, b, q in zip(ok.csv, ok.csv_bytes, ok.parquet) if os.path.exists(c) and os.path.getsize(c) == b and os.path.exists(q)}
        files = [f for f in files if f not in done]
    print(len(files), 'CSVs to convert', flush=True)
    if not files:
        print('nothing to do: every chain already has a verified parquet'); return
    with Pool(n) as pool:
        rows = pool.map(convert, files, chunksize=1)
    log = pd.DataFrame(rows)
    if move_to is not None:
        tracked = set(subprocess.run(['git', 'ls-files', 'data/chains'], capture_output=True, text=True).stdout.split())
        moved = []
        for r in log.itertuples():
            if r.status != 'verified' or r.csv in tracked or not os.path.exists(r.csv):
                moved.append(False); continue
            dst = move_to / r.csv
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(r.csv, dst)
            ok = dst.stat().st_size == r.csv_bytes
            if ok:
                os.remove(r.csv)
            moved.append(ok)
            print('moved' if ok else 'COPY SIZE MISMATCH, kept', r.csv, flush=True)
        log['csv_moved_to'] = [str(move_to / c) if m else '' for c, m in zip(log.csv, moved)]
    if LOG.exists():
        old = pd.read_csv(LOG)
        log = pd.concat([old[~old.csv.isin(log.csv)], log], ignore_index=True)
    log.to_csv(LOG, index=False)
    print(log.status.value_counts().to_string())
    v = log[log.status == 'verified']
    print(f"verified {len(v)}: {v.csv_bytes.sum() / 1e9:.1f} GB csv -> {v.parquet_bytes.sum() / 1e9:.1f} GB parquet")


if __name__ == '__main__':
    main()
