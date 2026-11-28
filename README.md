# Whose Community Counts?

Code for *Whose Community Counts? Quantifying Preservation in Colorado Redistricting* (Noe Del Toro, Jevon Lipsey, Emma Sandusky; MCURE, Colorado College).

We sample Colorado congressional plans with ReCom Markov chains (GerryChain). Some chains are neutral; others mildly prefer plans that preserve one collection of communities of interest (COIs). We then ask how much the definition of "preserve communities" changes partisan outcomes. The short answer is that three choices each move about a quarter to half a seat: **which communities** count, **which metric** scores preservation, and **how communities are weighted**.

## Setup

```bash
pip install -r requirements.txt
hf auth login                      # the dataset is private; ask Jevon for access
python scripts/get_data.py         # inputs + derived results (~0.9 GB) into data/
```

`scripts/get_data.py --chains` adds every chain log (~11 GB). `--all` adds the plan galleries too (~33 GB), which you need to replay plans or render videos. The data lives at [huggingface.co/datasets/jevonlipsey/coi-preservation-data](https://huggingface.co/datasets/jevonlipsey/coi-preservation-data), never in git.

## Layout

| Folder | What's in it |
|---|---|
| `coi/` | The package: `scoring.py` (TCP, split count, and other metrics), `acceptance.py` (chain acceptance rules), `chainio.py` (reads chain logs as CSV or parquet), `paths.py` (every data location), `plotting.py`, `weights/` |
| `scripts/` | Running chains: `run_chain.py` (one chain), `run_experiments.py` (a grid of chains; `run_jobs.slurm` for the cluster), `run_src_experiments.py` and `run_small_experiments.py` (the paper's pressure chains), `check_status.py`, `build_graphs.py` (VTD + COI graph JSONs), `get_data.py` |
| `analysis/` | The paper pipeline: `replay.py` (rebuild and re-score plans), `build_clean.py`, `audit_outputs.py`, `compact_results.py`, `make_figures.py`, `make_video.py`, `finish_src.sh` (runs everything after chains finish) |
| `notebooks/` | Exploratory notebooks (outputs cleared). Some read files that only ever existed on one laptop (`csvs/`, `data/different_cois/`) |
| `nlp/` | Scraping and categorizing the 2021 public comments |
| `figures/` | Current paper and poster figures (PNG + PDF) |
| `paper/`, `poster/` | Revised paper sections (LaTeX, for Overleaf) and the poster text |
| `docs/` | `DATA.md` (every column and data quirk), `HANDOFF.md` (project status), `REVIEW.md`, `TEAM_UPDATE.md` |
| `data/` | Not in git. Same layout as the Hugging Face dataset: `inputs/`, `chains/`, `gallery/`, `derived/` |

## Common tasks

Run everything from the repo root.

```bash
python scripts/run_chain.py --help                     # one chain
python scripts/check_status.py                         # progress of every chain on this machine
zsh analysis/finish_src.sh tcp cs                      # replay + figures + clean dataset
python analysis/make_figures.py three_levers           # one figure (keys: see FIGS at the bottom of make_figures.py)
```

Start with `data/derived/clean/congress_plans.parquet`: one row per sampled Congress plan, with seats under 7 elections and 10 preservation metrics for each of the 5 collections. `docs/DATA.md` documents every column.

Missouri, Ohio and the toy model from earlier in the project are archived outside this repo, in `mcure/coi-preservation-archive/`.
