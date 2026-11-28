"""Read chain outputs stored either as CSV (what run_chain.py writes while a chain runs) or as
compacted parquet (analysis/review/compact_results.py, same rows and columns, lossless).
Pass either path (".csv" or ".parquet"); parquet is used when it exists.
"""
from pathlib import Path
import pandas as pd


def resolve(path):
    """Existing file for this chain (parquet preferred), or None."""
    p = Path(path)
    for cand in (p.with_suffix('.parquet'), p.with_suffix('.csv')):
        if cand.exists():
            return cand
    return None


def read_chain(path, columns=None):
    p = resolve(path)
    if p is None:
        raise FileNotFoundError(f'no .csv or .parquet for {path}')
    if p.suffix == '.parquet':
        return pd.read_parquet(p, columns=columns)
    return pd.read_csv(p, usecols=columns)


def completed_steps(path):
    """Number of logged steps (rows), without loading the data. 0 if missing."""
    p = resolve(path)
    if p is None:
        return 0
    if p.suffix == '.parquet':
        import pyarrow.parquet as pq
        return pq.ParquetFile(p).metadata.num_rows
    with open(p, 'r', encoding='utf-8') as f:
        return max(0, sum(1 for line in f if line.strip()) - 1)


def list_chains(root='analysis/results'):
    """One path per chain under root (parquet preferred over csv)."""
    seen = {}
    for p in sorted(Path(root).rglob('*')):
        if p.suffix in ('.csv', '.parquet') and p.is_file():
            key = p.with_suffix('')
            if key not in seen or p.suffix == '.parquet':
                seen[key] = p
    return sorted(seen.values())
