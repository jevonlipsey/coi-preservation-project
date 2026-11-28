"""Stage the team dataset for Hugging Face as hard links (no extra disk space), then upload.

Layout on the hub (mirrors the planned repo data/ folder):
  inputs/   coi-maps, coi-graphs, census_vtds, co_2020, enacted plans, public comments
  chains/   {neutral,tcp,cs}/<collection>/<chamber>/county_<s>_coi_0/<chain>.parquet   (finished chains only)
  gallery/  same tree, one folder per chain: base_assignment.json + diffs.jsonl.gz
  derived/  replay files, clean dataset, chain summaries
Raw CSVs are not uploaded (each parquet is verified identical; see derived/clean/compaction_log.csv).

usage (repo root):  python analysis/stage_hf.py STAGE_DIR [--upload REPO_ID]
"""
import os, sys, shutil
from pathlib import Path
import pandas as pd

SRC_INPUTS = {'coi-maps': 'data/inputs/coi-maps', 'coi-graphs': 'data/inputs/coi-graphs', 'census_vtds': 'data/inputs/census_vtds',
              'co_2020': 'data/inputs/co_2020', 'public-comments': 'data/inputs/public-comments',
              'enacted_congress_2021': 'data/inputs/enacted_congress_2021',
              'enacted_senate_2021': 'data/inputs/enacted_senate_2021',
              'enacted_house_2021': 'data/inputs/enacted_house_2021'}
DERIVED = ['data/derived/replay_src', 'data/derived/replay', 'data/derived/clean',
           'data/derived/chain_summary.parquet', 'data/derived/chain_summary.csv',
           'data/derived/enacted_all_levels.parquet']


def link(src, dst):
    src, dst = Path(src), Path(dst)
    if src.is_dir():
        for f in src.rglob('*'):
            if f.is_file() and f.name != '.DS_Store':
                link(f, dst / f.relative_to(src))
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if os.path.samefile(src, dst): return
        dst.unlink()
    os.link(src, dst)


def stage(out):
    out = Path(out)
    for name, src in SRC_INPUTS.items():
        link(src, out / 'inputs' / name)
    log = pd.read_csv('data/derived/clean/compaction_log.csv')
    done = log[log.status == 'verified']
    for pq in done.parquet:
        rel = Path(pq).relative_to('data/chains')
        link(pq, out / 'chains' / rel)
        g = Path('data/gallery') / rel.with_suffix('')
        link(g, out / 'gallery' / rel.with_suffix(''))
    for d in DERIVED:
        if os.path.exists(d):
            link(d, out / 'derived' / Path(d).name)
    for v in Path('videos').glob('*.mp4'):   # talk videos (not the archive/ subfolder)
        link(v, out / 'videos' / v.name)
    shutil.copy('docs/DATA.md', out / 'DATA.md')
    card = Path('docs/hf_dataset_card.md')
    shutil.copy(card, out / 'README.md')
    n = sum(1 for _ in out.rglob('*') if _.is_file())
    size = sum(f.stat().st_size for f in out.rglob('*') if f.is_file())
    print(f'staged {n} files, {size / 1e9:.1f} GB in {out} ({len(done)} finished chains)')


if __name__ == '__main__':
    stage(sys.argv[1])
    if '--upload' in sys.argv:
        from huggingface_hub import HfApi
        repo = sys.argv[sys.argv.index('--upload') + 1]
        api = HfApi()
        api.create_repo(repo, repo_type='dataset', private=True, exist_ok=True)
        api.upload_large_folder(repo_id=repo, repo_type='dataset', folder_path=sys.argv[1], num_workers=4)
        print('upload done:', f'https://huggingface.co/datasets/{repo}')
