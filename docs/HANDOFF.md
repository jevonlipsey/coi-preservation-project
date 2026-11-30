# Handoff: COI paper rerun (written Nov 26, 2026; last updated Nov 28, ~5 am MST)

## ▶ Current status (Nov 28 morning): read this first

**All chains are finished** (20 src pressure chains + 4 feasibility-rule chains, all OK). Every post-run step has run: replay, figures, clean dataset, parquet compaction (318 chains, 184.9 → 12.3 GB, all verified), and the paper `\todo`s are filled. Final numbers (Congress, county surcharge 0.55, PRE20, Δ D seats vs neutral 4.69):

| Collection | TCP pressure | Split-count pressure |
|---|---|---|
| Resident submissions | +0.24 ± 0.02 | −0.06 ± 0.02 |
| Public-service districts | +0.12 ± 0.03 | −0.08 ± 0.02 |
| Equity layers | −0.04 ± 0.02 | −0.05 ± 0.02 |
| Economic layers | −0.22 ± 0.03 | −0.04 ± 0.03 |
| All layers combined | +0.08 ± 0.02 | −0.09 ± 0.02 |

**Framing (revised with Jevon, Nov 28):** "preserve COIs" hides **two** choices that move seats (Fig 0, `fig0_what_moves_seats`; neutral top-1% selection, 2020 President):
- **which communities:** 0.83-seat swing;
- **which weights:** population vs equal, 0.28;
- **the formula barely matters when choosing from random maps, but matters about as much as weights under pressure** (eq-TCP chains, Nov 29: resident +0.24 pop / +0.10 eq / −0.06 split count): with weights fixed, TCP, entropies, split count and fragments agree within 0.07 seats. "TCP vs split count" (0.32) is mostly pop vs equal weights. Economic is the exception (Basin).
- Effects are largest in close elections (Figs 15, 16). Neutral numbers now use `data/derived/replay_src_thin10` (1.18M plans; every 10th step); results moved by ≤0.015 vs thin-100.

These come from neutral top-1% selection (Fig 0). TCP is pitched for **transparency, not neutrality**. Paper text: `paper/revised_sections.tex`. Team note: `TEAM_UPDATE.md`.

**Feasibility rule (agreed):** drop any community with more people than one district (~721k). In the 5 src collections it removes only the Denver Basin (4.42M). Results (Fig 12, `fig12_feasibility_rule`; paper §"Communities too large to preserve"):
- Economic: selection −0.42 → −0.20; pressure −0.22 → −0.10 (seeds −0.09, −0.12).
- Composite: selection +0.40 → +0.42; pressure +0.08 → +0.15.
- Feasible-community TCP rises by the same amount either way, so dropping the Basin costs nothing in preservation of the other communities.
- Chains: `tcp/src_{economic,composite}_small` (graphs `data/inputs/coi-graphs/co_cog_src_*_small.json`, driver `run_small_experiments.py`).

**Mechanism check (Nov 28):** `per_community_splits.py` → `data/clean/per_community_resident.csv`.
- Both rules keep about 13.5 more resident communities whole than neutral maps.
- Split count does slightly better on the small ones (<25k people).
- TCP concentrates on a few large El Paso County communities: the largest (435k people) is split in 12% of TCP plans, 23% of CS plans and 40% of neutral plans.
- Those communities are 45–50% D, so the seat gap is not the communities' own lean. The working hypothesis (untested) is that keeping Colorado Springs whole reshapes the neighboring districts.
- The paper and POSTER Q&A say this.

**Split-count caveat:** the R lean holds in all 7 elections for 4 of the 5 collections. For Economic it is ≈0 in several races (PRE16 +0.001).

**Videos:** `videos/lever_metric.mp4`, `videos/lever_communities.mp4`, `videos/denver_basin.mp4` (22 s each, `make_video.py`, `make_videos.sh`).

**Data:**
- Clean layer and audit: see `DATA.md`.
- Hugging Face (private): `jevonlipsey/coi-preservation-data`. First upload Nov 27; re-staged with the new chains Nov 28 (`stage_hf.py ../coi-hf-staging --upload jevonlipsey/coi-preservation-data`, incremental).
- eSSD mirror: `/Volumes/pinklyfe/coi-preservation-archive/analysis/` (re-synced Nov 28).
- The internal CSVs (185 GB) are still on disk; moving or deleting them is waiting on Jevon's OK.

**Repo:** restructured and history-rewritten Nov 28 (see below). Teammates must re-clone.

### Repo cleanup + data hosting (agreed with Jevon, Nov 27; restructure done Nov 28)

Decisions:
- **Git:** rewrite history in place (same GitHub URL) with `git filter-repo`, then force-push. Emma and Noe must re-clone afterwards and must not push from old clones.
- **Data:** Hugging Face dataset, private to start.
- **Keep:** exploratory notebooks (`notebooks/`, outputs cleared, including Noe's `diff_cois`, `co_scoring` and `multi_hist` from `origin/Noe`) and the public-comment/NLP scripts (`nlp/`).
- **Archive only:** Missouri, Ohio, `toy/`. They are now in `mcure/coi-preservation-archive/legacy_states/`.

Done:
- **Archive** (Nov 27) in `mcure/coi-preservation-archive/`:
  - `coi-preservation-project.git`: a full `--mirror` with every branch;
  - `worktree_2026-11-27/`: every non-data file.
- **eSSD mirror** of chains, gallery and traces: `/Volumes/pinklyfe/coi-preservation-archive/analysis/` (re-synced Nov 28 after the last chains).
- **Hugging Face** (private): https://huggingface.co/datasets/jevonlipsey/coi-preservation-data, 1,197 files, 33.6 GB, all 318 chains. Re-stage with `python analysis/stage_hf.py ../coi-hf-staging --upload jevonlipsey/coi-preservation-data`; it hard-links, then uploads only what changed.
  - To share: create a free HF org, transfer the dataset into it, then add Emma and Noe. Personal private repos can't have collaborators.
  - The card says CC-BY-4.0; confirm with Emma before making it public.
- **Restructure** (Nov 28): see `README.md` for the layout.
  - `common/` → `coi/` (+ `coi/paths.py`, the one place that knows where data lives).
  - Run scripts → `scripts/`. `init_data.py` → `build_graphs.py`, CO only, with every collection. The SLURM worker logic from main `af9751e` is in `run_experiments.py`, plus `run_jobs.slurm`.
  - The paper pipeline is in `analysis/`, older July scripts in `analysis/legacy/` and `scripts/legacy/`. Docs are in `docs/`.
  - `data/` is gitignored and mirrors the HF layout: `inputs/`, `chains/`, `gallery/`, `derived/`, `logs/`. `scripts/get_data.py` downloads it.
  - Tested end to end from a different working directory:
    - a 60-step chain;
    - replay of one chain (identical to the saved replay);
    - `build_clean` (identical parquet);
    - every figure (PNGs byte-identical; PDFs no longer embed a timestamp);
    - a video preview;
    - `check_status`, `compact_results`, audit, `stage_hf`;
    - `finish_src.sh` run from `/tmp`.

**History rewrite: done Nov 28 (force-pushed with Jevon's OK).**
- `git filter-repo` dropped every data path, `*.mp4`/`*.csv`/`*.parquet`/`*.jsonl*`, and blobs over 5 MB.
  - About 10 commits per branch that touched only those files went away. All authors are kept.
- Size: 1.17 GiB → 52 MiB locally; a fresh clone is 58 MB.
- GitHub now has only `main` and `jev`, both on the restructure commit. `Noe` and `Emma` were deleted; their work is in the restructure.
- Full original history: `mcure/coi-preservation-archive/coi-preservation-project.git`. The rewrite workspace is `mcure/coi-rewrite.git` (safe to delete).
- Emma and Noe must **re-clone** (`git clone git@github.com:jevonlipsey/coi-preservation-project.git`) and must not push from old clones, which would bring the old history back.
- The repo is public. GitHub may keep the old objects reachable through the 2 old merged PRs until GitHub Support purges them.

### Earlier today
- **~5:30 pm:** 18/20 chains done. Fig 11 (metric lever): split-count pressure gives −0.05 to −0.09 for every collection (Resident −0.06 vs +0.24 under TCP).
- **Morning:** wave 1 (9 TCP chains) done; POSTER.md switched to src collections. TCP pressure (Δ D seats, 95% CI):

  | Collection | Δ D seats |
  |---|---|
  | Resident | +0.24±0.02 |
  | Public | +0.12±0.03 |
  | Equity | −0.04±0.02 |
  | Economic | −0.22±0.03 |
  | Composite | +0.08±0.02 |

  The seeds agree within 0.03. The enacted plan is at the 36th percentile of resident TCP-pressure maps and the 53rd of split-count-pressure maps.

For Jevon, or any agent picking this up cold. Read this first, then `REVIEW.md` (the full analysis) and `POSTER.md` (poster text).

**Deadlines:** poster draft to advisors **Nov 30**; good paper draft **Jan 4**.

---

## 1. How the src chains were run (all finished Nov 28)

- 20 pressure chains: 5 source-based collections × {TCP `simple_37_5`, split count `simple_cs_37_5`} × 2 seeds. Congress, county surcharge 0.55, 750k steps, about 14 h each.
  - Driver: `scripts/run_src_experiments.py`.
  - Seed = 10000·rep + 100·collection_index + objective_index.
- 4 feasibility-rule chains: `scripts/run_small_experiments.py` (`src_economic_small`, `src_composite_small`, TCP, 2 seeds).
- Outputs: `data/chains/{tcp,cs}/src_*/cog/county_55_coi_0/` and `data/gallery/...`. Logs: `data/logs/`.
- `run_chain.py` skips finished chains (CSV or parquet) and resumes partial ones from the gallery diffs.
- **Known slowdown:** macOS `BTLEServer` can spin at 90% CPU (an OS bug). `sudo killall BTLEServer` fixes it.

## 2. After new chains finish

```bash
zsh analysis/finish_src.sh tcp cs        # replay -> figures -> clean dataset (works from any directory)
python analysis/compact_results.py 2     # lossless parquet next to each finished CSV
python analysis/audit_outputs.py 4       # data/derived/clean/chains.csv
zsh analysis/make_videos.sh              # talk videos
```

## 3. The new COI collections (replace the draft's 8)

Each collection uses one source only, built from layers in `data/inputs/coi-maps/all_maps.geojson`. Graphs are in `data/inputs/coi-graphs/co_cog_src_*.json` (Congress only).

| code name | poster name | contents | COIs | largest COI's share of TCP |
|---|---|---|---|---|
| `src_resident` | Resident submissions | 290 cleaned Representable submissions (= old SuperClean) | 290 | 7% |
| `src_public_services` | Public-service districts | libraries + parks & rec | 108 | 17% |
| `src_equity` | Equity layers | disproportionately impacted + 2 tribal lands | 102 | 7% |
| `src_economic` | Economic layers | oil & gas + ski areas | 73 | **91%** (Denver Basin, 4.4M people, 60% D) |
| `src_composite` | All layers combined | everything + federal lands | 583 | 29% |

The old People-Based, Mixed Fillers, Community, and Government-Based collections behaved like near-duplicates of SuperClean (Spearman 0.9–1.0). They go to the appendix.

## 4. Results already final (neutral ensemble, no chains needed)

118,400 neutral plans: 16 existing neutral chains, burn-in 10k, thinned every 100 steps. Congress, county 0.55, 2020 President, two-party seat rule. Baseline: **4.69 D seats**.

| Top 1% of neutral maps by… | TCP | split count | equal-weight TCP | enacted plan TCP pct |
|---|---|---|---|---|
| Resident submissions | +0.42 | +0.09 | +0.11 | 80 |
| Public-service districts | +0.29 | 0.00 | +0.01 | 60 |
| Equity layers | −0.05 | −0.05 | −0.05 | **28** |
| Economic layers | −0.43 | −0.20 | −0.40 | 44 |
| All layers combined | +0.38 | −0.01 | +0.01 | 77 |

**Three levers:**
- *community choice*: about ±0.4 seats;
- *metric choice*: TCP vs split count;
- *weighting*: population vs equal.

**Direction holds across all 7 elections** for Economic (R), Equity (R), and Public-service (D). Resident submissions are large only under 2020 President.

**Old-collection pressure chains** (draft, already analyzed): Resident +0.25, Submissions+libraries +0.19, All layers +0.06, Economic −0.23. Split-count pressure is −0.04 to −0.11 for every collection.

## 5. Decisions made with Jevon (don't re-litigate)

- **Main setting:** Congress, county preservation on (0.55). Colorado law requires it, and it reproduces the enacted plan's 9 county splits. County 0 is an appendix sensitivity check, where the effects mostly vanish.
- **State House:** appendix as inconclusive (chains not mixed). **Senate:** appendix; its direction flips across elections.
- **Calibration is an explicit, tested assumption:** "the CIRC was mandated to preserve COIs, so the enacted plan should look like a COI-pressure map." Supported: Resident TCP is at the 80th percentile among neutral maps and the 36th among pressure maps. Caveat: split-count pressure fits equally well.
- **Seat rule:** two-party share. The draft's 4.39 came from the D/total-vote rule; new chains log both (`dem_wins`, `dem_wins_2p`).
- **NLP / testimony weights are future work only.** Fig 8 (weights matter) is the evidence for proposing it.
- **Figures:** short centered titles, details in captions, one color meaning per figure (blue/red = party direction, gray = neutral, orange = COI pressure, black = enacted).

## 6. Code changes made (all additive; old results reproduce)

- `scripts/run_chain.py`:
  - `--seed` (verified: the same seed gives an identical CSV);
  - logs `dem_wins_2p`;
  - refuses to rerun a chain that was compacted to parquet, so it never deletes the gallery.
- `coi/scoring.py`:
  - `partisan_data_2p`, `count_dem_wins_2p`;
  - zero-population VTDs are skipped when building `coi_district_pops` (they made phantom splits).
- `coi/chainio.py`: reads chain logs as CSV or parquet (`read_chain`, `completed_steps`, `list_chains`).
- `analysis/replay.py`: env vars `MAPS`, `OBJ`, `CHAINMAP`; skips unfinished chains.

## 7. File map

See `README.md` for the repo layout and `docs/DATA.md` for every data file and column. Paper pipeline (`analysis/`):

| file | purpose |
|---|---|
| `make_figures.py`, `figstyle.py` | All figures into `figures/`. Default `SET=src` (the paper); `SET=orig` writes the draft-collection figures to `figures/archive/draft_collections/` |
| `finish_src.sh` | Post-run pipeline (section 2) |
| `replay.py`, `analyze_replay.py` | Rebuild plans from gallery diffs; re-score on any COI map and election |
| `build_clean.py`, `audit_outputs.py`, `compact_results.py` | Clean dataset, chain manifest, parquet compaction |
| `per_community_splits.py` | Which communities each pressure rule keeps whole (mechanism check) |
| `scan_chains.py`, `summarize_chains.py` | Diagnostics over the original 288 chains (ESS, drift, seat shifts) |
| `score_enacted.py` | The enacted 2021 plans on every map and chamber |
| `make_video.py`, `make_videos.sh` | Talk videos (`videos/`, not in git; also on HF) |
| `stage_hf.py` | Hard-link `data/` into a staging folder and upload to Hugging Face |

## 8. Remaining to-dos, in priority order

1. Send the poster draft (Nov 30). The figures are final (`figures/`). New: Fig 12, the feasibility rule.
2. Emma and Noe re-clone (old clones must not push).
3. Paste `paper/revised_sections.tex` into Overleaf (no `\todo`s left; upload `figures/*.pdf` to Images/). Fix the remaining draft errors in REVIEW.md §2:
   - Figure 3/4 counts;
   - Eq. 3.4 sign, EffS range;
   - "Enter Caption", "[source here]", "What are they?";
   - citation fixes (Guth–Nieh–Weighill; DeFord venue; Kruse year).
4. Share the HF dataset with Emma and Noe through an org (see above).
5. Optional for the paper:
   - tempered (Metropolis) pressure chains for a dose-response curve (`proportional_50/100/200` already exist in `coi/acceptance.py`);
   - mixing figure from the new seeded chains;
   - block-level population allocation as a robustness check.
