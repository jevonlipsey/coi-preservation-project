"""Download the project data from Hugging Face into data/ (same layout as the dataset).

usage (repo root):
  python scripts/get_data.py               # inputs + derived + talk videos (~0.9 GB): enough to rebuild every figure
  python scripts/get_data.py --chains      # + every chain log as parquet (~11 GB)
  python scripts/get_data.py --all         # + galleries too (~33 GB): needed to replay plans or make videos
  python scripts/get_data.py --include "gallery/tcp/src_resident/*"   # any subset, glob patterns

The dataset is private: run `hf auth login` first with an account that has access.
Re-running only downloads what changed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root, for the coi package
from coi import paths
from huggingface_hub import snapshot_download

args = sys.argv[1:]
if '--include' in args:
    patterns = args[args.index('--include') + 1:]
elif '--all' in args:
    patterns = None
else:
    patterns = ['inputs/*', 'derived/*', 'videos/*', '*.md']
    if '--chains' in args:
        patterns.append('chains/*')

path = snapshot_download(paths.HF_REPO, repo_type='dataset', local_dir=paths.DATA, allow_patterns=patterns)
print('data ready in', path)
