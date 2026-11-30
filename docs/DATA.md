# Data guide

Read this before touching `data/chains/` or `data/gallery/`. **Use the clean layer for anything new.** The raw chain outputs are kept exactly as written, so old notebooks still run.

## Layers

| Layer | Where | Size | What it is |
|---|---|---|---|
| Raw chain logs | `data/chains/{neutral,tcp,cs}/<collection>/<chamber>/county_<s>_coi_0/*.{csv,parquet}` | 184 GB csv / **12 GB parquet** | One row per ReCom step (750k per chain). `run_chain.py` writes CSV while a chain runs; `compact_results.py` writes a lossless parquet copy once it finishes. Never edit. **Read through `coi/chainio.py`** (`read_chain`, `completed_steps`, `list_chains`), which uses parquet when present. |
| Raw plans | `data/gallery/.../<chain>/base_assignment.json` + `diffs.jsonl.gz` | 20 GB | The start plan plus every accepted change, so any step's plan can be rebuilt. |
| Replay | `data/derived/replay_src/*.parquet` | 0.1 GB | Every 100th plan rebuilt from the gallery and re-scored on all 5 collections × 10 metrics × 7 elections (`replay.py`). |
| **Clean: chain manifest** | `data/derived/clean/chains.csv` | small | One row per chain (318): parsed metadata, completeness, and data-quality flags (`audit_outputs.py`). |
| **Clean: Congress plans** | `data/derived/clean/congress_plans.parquet` | 66 MB | One row per sampled Congress plan (county surcharge 0.55), plus the enacted plan. Built by `build_clean.py`. **This is the dataset behind the paper.** |
| Clean: metric selection | `data/derived/clean/metric_selection.csv` | small | Seat change among the 1% of neutral maps that score best on each of 7 metrics, for each collection and election, with a chain-bootstrap 95% interval (`metric_selection.py`). Fig 13. |
| Clean: competitiveness | `data/derived/clean/competitiveness.parquet` | small | Every district's sorted two-party D share under 7 elections, for every 1000th neutral Congress plan (`competitiveness.py`). Fig 16. |
| Clean: community influence | `data/derived/clean/community_influence.csv` | small | Every community in every collection: share of neutral Congress plans that keep it whole, and average D seats when whole minus when split, under 7 elections (between-chain SE), with population, race/ethnicity and 2020 vote (`community_influence.py`, every 20th step). Associations across random maps, not causal effects. |
| Clean: per-community splits | `data/derived/clean/per_community_resident.csv` | small | One row per resident-submitted community (290): population, and the share of plans that split it and its within-district probability under neutral, TCP-pressure, and split-count pressure Congress chains (every 250th step after burn-in). Built by `per_community_splits.py`. |

## Audit result (Nov 28, 2026)

All 318 chains (every chain, all finished) passed every check:
- no missing or out-of-order steps;
- no NaNs;
- TCP within [0, 1]; seat counts within [0, k]; `accepted` ∈ {0, 1}; vote shares within [0, 1];
- the right number of district columns;
- gallery present;
- no two chains identical.

The 6 partial chains are the runs in progress on Nov 27. Rerun `python analysis/audit_outputs.py 2` (about 1 h) after new chains finish.

## `congress_plans.parquet` columns

| Column | Meaning |
|---|---|
| `plan_id` | `chain_id:step`, unique |
| `chain_id` | raw chain name (matches the CSV/gallery filename and `chains.csv`); `enacted_2021` for the enacted plan |
| `design` | `neutral`, `tcp_pressure` (accept if the target's TCP rises, else with p = 0.375), `splitcount_pressure` (same rule on split count), `enacted` |
| `target_collection` | the collection a pressure chain optimizes; empty for neutral/enacted |
| `seed_rep` | 1 or 2 (independent chains of the same design) |
| `step`, `in_burnin` | ReCom step; `in_burnin` = step < 10,000. **Paper results drop burn-in rows.** |
| `county_splits` | number of counties split |
| `max_pop_dev` | largest district deviation from ideal population (fraction; ≤ 0.05) |
| `dem_seats_<ELECTION>` | districts with D > 50% of the **two-party** vote. Elections: PRE20 (primary), USS20, GOV18, SOS18, ATG18, PRE16, USS16 |
| `dem_seats_PRE20_dtotal_rule` | the draft paper's old rule (D / all votes > 50%); kept only to reconcile 4.39 vs 4.69 |
| `dem_share_PRE20_sorted_1..8` | district D two-party shares, sorted lowest to highest |
| `<collection>__<metric>` | preservation of one collection under one metric (below) |

Collections: `resident`, `public_services`, `equity`, `economic`, `composite`. A pressure chain run with the feasibility rule has target `economic_feasible` or `composite_feasible`; it is scored on the full collections, so use `economic__tcp_feasible` for its rule-applied score.

| Metric | Meaning | Better is |
|---|---|---|
| `tcp` | Total Community Preservation, population-weighted | higher |
| `tcp_equal_weights` | TCP with every community weighted equally | higher |
| `tcp_equal_category_weights` | TCP with each topic category weighted equally (population-weighted within a category). Equals `tcp` for the 5 src collections, which have a single category | higher |
| `tcp_normalized` | each community's TCP divided by its best attainable value | higher |
| `tcp_feasible` | TCP after dropping communities larger than one district | higher |
| `split_count` | number of communities touched by more than one district | lower |
| `fragments` | total community pieces | lower |
| `shannon_entropy` | sum over communities of −Σ x log₂ x (not population-weighted) | lower |
| `sqrt_entropy` | sum over communities of Σ √x (not population-weighted) | lower |
| `effective_splits` | population-weighted mean of (1 / community TCP − 1) | lower |

## Known quirks in the raw data (left as is)

Changing these would break the old notebooks and the paths in 300 files, so they are documented instead of fixed.

1. **Filenames** like `colorado_cog_superclean_simple_37_5_test_weights_750000_v1`: `simple_37_5` is the acceptance rule, `test_weights` is the topic-weight file (`coi/weights/test_weights.json`), and `v1` is the replicate. `chains.csv` parses all of these into columns.
2. **`weighted_tcp_score` = `unweighted_tcp_score`** in every chain except the `representable` collection. Both columns are TCP; they differ only in how topic *categories* are weighted. "Unweighted" weights every category equally, and "weighted" uses the topic weights in `test_weights.json` (e.g., Poverty 2.0, Culture 1.2). Within a category, communities are population-weighted. Only `representable` has topic labels; every other collection is one category (`coi`), so the two columns coincide.
3. **`dem_wins`** in the raw CSVs uses the old D/total-vote rule. Only chains run from Nov 26 on also log `dem_wins_2p`. The replay and clean layers recompute the two-party rule for every plan.
4. **Neutral chains are filed under 8 collection folders**, but neutral ReCom never reads the COI map. They are just 16 independent neutral chains per (chamber, county setting). Their raw TCP columns score the folder's collection.
5. **Six 250k-step chains** (`*_250000_v*`, cog county 0.55: superclean, representable, people_based) are early pilot runs and are not used in the paper.
6. **Storage (compacted Nov 27):** all 318 chains have a parquet copy next to the CSV (zstd, 184.9 GB → 12.3 GB). Each copy was verified identical to the CSV with `pyarrow` `Table.equals`. pandas' default CSV parser differs from both by ≤3e-15 relative; with `float_precision='round_trip'` it matches exactly. Log: `data/clean/compaction_log.csv`. Every reader now accepts either format:
   - `run_chain.py`, `run_experiments.py` (via `run_chain`), `check_status.py`;
   - `analysis/build_cache.py`, `analysis/check_maps.ipynb` (cell 9);
   - `analysis/{replay,scan_chains,audit_outputs}.py`.

   `run_chain.py` now **refuses to start a chain fresh when a compacted parquet exists**. Without that guard, a rerun of a chain whose CSV was removed would delete its gallery. To free the 184 GB, move the verified CSVs to the external drive: `python analysis/compact_results.py --move-csv /Volumes/pinklyfe/coi-csv-archive`. CSVs tracked by git are never moved.
7. **`.gitignore` whitelists `data/chains/**`**, so the parquet files show as untracked. Don't `git add -A` 12 GB.
