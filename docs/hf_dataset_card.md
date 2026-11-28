---
license: cc-by-4.0
pretty_name: "Whose Community Counts? Colorado COI preservation ensembles"
tags:
- redistricting
- markov-chain-monte-carlo
- gerrychain
- communities-of-interest
---

# Colorado community-of-interest preservation ensembles

Data for *Whose Community Counts? Quantifying Preservation in Colorado Redistricting*: Noe Del Toro, Jevon Lipsey, Emma Sandusky (MCURE, Colorado College).

ReCom Markov chains (GerryChain) of Colorado congressional, state senate, and state house plans. They are neutral or tilted toward preserving one community-of-interest (COI) collection, and each runs 750,000 steps. Code: github.com/jevonlipsey/coi-preservation-project (`python scripts/get_data.py` downloads this dataset into the repo's `data/`).

## Get the data

```bash
pip install -U huggingface_hub
# everything (~33 GB)
hf download jevonlipsey/coi-preservation-data --repo-type dataset --local-dir data
# just what the paper's figures need (~0.6 GB)
hf download jevonlipsey/coi-preservation-data --repo-type dataset --local-dir data --include "derived/*" "inputs/*"
```

## Layout

| Folder | Size | Contents |
|---|---|---|
| `derived/clean/congress_plans.parquet` | 66 MB | **Start here.** One row per sampled Congress plan (county preservation on), plus the enacted 2021 plan. Seats under 7 elections, and 10 preservation metrics for 5 COI collections. |
| `derived/clean/chains.csv` | small | One row per chain: settings, completeness, and data-quality flags. |
| `derived/replay_src/`, `derived/replay/` | 0.5 GB | Every 100th plan of each chain, re-scored (the source of the clean table). |
| `chains/` | 12 GB | Every step of every chain (lossless parquet; identical to the original CSV logs). |
| `gallery/` | 19 GB | The start plan plus every accepted change, so any step's plan can be rebuilt. |
| `inputs/` | 0.3 GB | 2020 VTDs, COI polygons, graph JSONs, enacted 2021 plans, public comments. |
| `videos/` | 20 MB | Talk videos: two chains side by side, with district maps and running average seats (22 s each). |

See `DATA.md` for every column and for known quirks in the raw logs.
