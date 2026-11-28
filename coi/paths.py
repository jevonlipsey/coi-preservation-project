"""Every on-disk location the project uses. Import from here instead of hardcoding paths.

data/ is not in git. Fill it with `python scripts/get_data.py` (downloads the Hugging Face dataset);
its layout matches the dataset exactly.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
INPUTS = DATA / 'inputs'
COI_GRAPHS = INPUTS / 'coi-graphs'        # co_<level>_<collection>.json (GerryChain graphs with COI_POPS)
COI_MAPS = INPUTS / 'coi-maps'            # <collection>.geojson
VTDS = INPUTS / 'census_vtds'             # co.shp: 2020 VTDs with votes
ENACTED = {'cog': INPUTS / 'enacted_congress_2021', 'ss': INPUTS / 'enacted_senate_2021', 'sh': INPUTS / 'enacted_house_2021'}
CHAINS = DATA / 'chains'                  # <objective>/<collection>/<level>/county_<s>_coi_<c>/<chain>.{csv,parquet}
GALLERY = DATA / 'gallery'                # same tree, one folder per chain: base_assignment.json + diffs.jsonl.gz
DERIVED = DATA / 'derived'                # replay, clean dataset, chain summaries
CLEAN = DERIVED / 'clean'
LOGS = DATA / 'logs'
WEIGHTS = ROOT / 'coi' / 'weights'
FIGURES = ROOT / 'figures'
VIDEOS = ROOT / 'videos'

HF_REPO = 'jevonlipsey/coi-preservation-data'


def graph_path(level, collection, state='co'):
    return COI_GRAPHS / f'{state}_{level}_{collection}.json'
