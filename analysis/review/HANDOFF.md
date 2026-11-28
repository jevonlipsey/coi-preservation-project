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

**Framing (agreed with Jevon, Nov 27):** "preserve COIs" hides three choices, and each one alone moves seats:
- **which communities:** 0.85-seat swing;
- **which metric:** TCP vs split count, 0.34;
- **which weights:** population vs equal, 0.31.

These come from neutral top-1% selection (Fig 0). TCP is pitched for **transparency, not neutrality**. Paper text: `paper/revised_sections.tex`. Team note: `TEAM_UPDATE.md`.

**Feasibility rule (agreed):** drop any community with more people than one district (~721k). In the 5 src collections it removes only the Denver Basin (4.42M). Results (Fig 12, `fig12_feasibility_rule`; paper §"Communities too large to preserve"):
- Economic: selection −0.43 → −0.20; pressure −0.22 → −0.10 (seeds −0.09, −0.12).
- Composite: selection +0.38 → +0.39; pressure +0.08 → +0.15.
- Feasible-community TCP rises by the same amount either way, so dropping the Basin costs nothing in preservation of the other communities.
- Chains: `tcp/src_{economic,composite}_small` (graphs `co/data/coi-graphs/co_cog_src_*_small.json`, driver `run_small_experiments.py`).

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

**Next:** the repo restructure + history rewrite below (force-push only after Jevon's explicit OK).

### Repo cleanup + data hosting (agreed with Jevon, Nov 27 evening)

Decisions:
- **Git:** rewrite history in place (same GitHub URL) with `git filter-repo`, then force-push. Emma and Noe must re-clone afterwards and must not push from old clones.
- **Data:** Hugging Face dataset (private to start).
- **Keep:** the exploratory notebooks (moved to `notebooks/`, outputs cleared, including Noe's `diff_cois.ipynb` and Noe's newer `co_scoring`/`multi_hist`) and the public-comments/NLP scripts.
- **Archive only:** Missouri (`mo/`), Ohio (`oh/`), `toy/`.

Done (Nov 27, ~7 pm):
- Archive in `mcure/coi-preservation-archive/`:
  - `coi-preservation-project.git`: full `--mirror` with every local and remote branch (main, jev, Noe, Emma, fix);
  - `worktree_2026-11-27/`: every non-data file, including uncommitted changes.
- Big data → `/Volumes/pinklyfe/coi-preservation-archive/analysis/` (results CSV + parquet, gallery, traces). The rsync log is `analysis/review/logs/essd_copy.txt`. **Rerun the same rsync after the last chains finish.**

To do, **after the 6 running chains finish (~10 am Nov 28)**: moving `analysis/results` while they write would break them.
1. Post-run steps first:
   - `finish_src.sh tcp cs`;
   - `compact_results.py 2`;
   - `make_videos.sh` (adds `denver_basin.mp4`);
   - fill the paper `\todo`s.
2. **Restructure** (flatten `co/`; one path module `coi/paths.py` replaces the hardcoded `co/data/...`, `analysis/results`, `analysis/gallery`):
   ```
   coi/          package (was common/: scoring, acceptance, chainio, plotting, paths)
   scripts/      build_graphs (was init_data, CO only), run_chain, run_experiments (+ SLURM worker logic from main af9751e),
                 run_src/small_experiments, check_status, get_data / upload_data (HF)
   analysis/     replay, build_clean, audit, compact, scan/summarize, score_enacted, make_figures, figstyle, make_video(s), finish_src
   data/         gitignored except small files; filled by scripts/get_data.py
                 inputs/ (vtds, coi-maps, coi-graphs, enacted plans, public comments), chains/, gallery/, derived/
   notebooks/    exploratory notebooks, outputs cleared
   nlp/          public-comment scraping + categorizing
   paper/  poster/  figures/  videos/  docs/ (DATA, HANDOFF, REVIEW, TEAM_UPDATE)
   ```
   Test end to end:
   - a 60-step chain;
   - replay of one chain;
   - `build_clean`;
   - figures;
   - a video preview.
3. **History rewrite** on the working repo, after committing the restructure:
   - `git filter-repo --invert-paths` on analysis/gallery, analysis/results, mo, oh, data, co/csvs, co/data/*, *.mp4, *.csv, *.parquet;
   - `--strip-blobs-bigger-than 5M` (old notebook outputs);
   - re-add `origin`.

   History analysis: 5.5 GB unpacked / 0.97 GB packed, mostly galleries, results, MO/OH data, and notebook outputs (`co_scoring` alone is 938 MB across versions). **Show Jevon the result, then force-push only after his OK.**
4. **HF upload, started Nov 27 ~7:30 pm:**
   - **Private** dataset: https://huggingface.co/datasets/jevonlipsey/coi-preservation-data (logged in as jevonlipsey).
   - Staged as hard links in `mcure/coi-hf-staging/` by `analysis/review/stage_hf.py` (no extra disk space); dataset card is `hf_dataset_card.md`. 33 GB: 312 finished chains as parquet + gallery, inputs, derived. Log: `logs/hf_upload.txt`.
   - **After the last 6 chains finish:** compact, rerun `stage_hf.py ../coi-hf-staging`, then run the same `upload_large_folder` again (incremental).
   - To share: create a free HF org, move the dataset into it (Settings → Rename/transfer), then add Emma and Noe. Personal private repos can't have collaborators.
   - The card says CC-BY-4.0; confirm with Emma before making it public.
   - Original plan for this step:
   - Jevon creates the account/org and runs `hf auth login` (Claude never handles tokens).
   - Then `hf upload-large-folder` of `data/` (~32 GB: chains parquet 12 GB, gallery 19 GB, inputs 0.3 GB, derived 0.6 GB) plus a dataset card.
   - Raw CSVs are NOT uploaded (the parquet is identical).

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

## 1. What's running right now

20 new Markov chains, started 15:59 Nov 26 under `caffeinate`, 9 at a time:

- **Driver:** `analysis/review/run_src_experiments.py` (log: `analysis/review/logs_driver.txt`)
- **Per-chain logs:** `analysis/review/logs/<chain>.log` (tqdm progress)
- **What:** 5 new COI collections × {TCP pressure `simple_37_5`, split-count pressure `simple_cs_37_5`} × 2 seeds. Congress, county surcharge 0.55, 750k steps.
- **Seeds:** seed = 10000·rep + 100·collection_index + objective_index, so every chain is reproducible.
- **Speed:** about 14.5 steps/s per chain, so one chain takes about 14 h.
  - Wave 1 = 9 TCP chains, done about **5–9 am Nov 27**.
  - Then Composite TCP seed 2 and the 10 split-count chains. Everything done about **Sat Nov 28, early morning**.
- **Outputs** use the existing layout: `analysis/results/{tcp,cs}/src_*/cog/county_55_coi_0/*.csv` and `analysis/gallery/...`. Nothing old was overwritten.

**Check status:**
```bash
cat analysis/review/logs_driver.txt          # one line per finished chain: OK/FAIL + hours
for f in analysis/review/logs/*.log; do tr '\r' '\n' < $f | grep it/s | tail -1; done
```

**If the Mac rebooted or the driver died:** re-run the same command. `run_chain.py` skips finished CSVs and resumes partial ones from the gallery diffs.
```bash
nohup caffeinate -i python analysis/review/run_src_experiments.py 9 > analysis/review/logs_driver.txt 2>&1 &
```

**Known slowdown:** macOS `BTLEServer` can spin at 90% CPU (an OS bug). `sudo killall BTLEServer` fixes it; it was killed at 16:50 Nov 26.

## 2. When chains finish

```bash
analysis/review/finish_src.sh tcp        # after wave 1 (only finished chains are replayed)
analysis/review/finish_src.sh tcp cs     # after everything
```
This script:
1. replays the new pressure chains from their diffs;
2. re-scores every plan on the 5 new collections × 7 elections;
3. rebuilds all new-collection figures into `analysis/review/figures/src/`.

Then:
- Fill the `\todo{}` in `analysis/review/paper/revised_sections.tex` (§ "Pressure chains") from `figures/src/fig4_seat_shift_congress` and the replay data.
- Rerun `SET=src python analysis/review/make_figures.py enacted`. Fig 7 currently uses the old SuperClean pressure chain, which is the same collection with an unseeded chain.
- Optionally run `analyze_replay.py`. It hard-codes the old map names, so set its `MAPS` list to the `src_*` names first.

## 3. The new COI collections (replace the draft's 8)

Each collection uses one source only, built from layers in `co/data/coi-maps/all_maps.geojson`. Graphs are in `co/data/coi-graphs/co_cog_src_*.json` (Congress only).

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

- `run_chain.py`: `--seed` (verified: same seed gives an identical CSV); logs `dem_wins_2p`.
- `common/scoring.py`: `partisan_data_2p`, `count_dem_wins_2p`; zero-pop VTDs skipped in the initial `coi_district_pops` build (they made phantom splits).
- `analysis/review/replay.py`: env vars `MAPS`, `OBJ`, `CHAINMAP`; skips unfinished chains.
- Nothing is committed to git yet. Branch `jev`. `analysis/review/data/replay*/` is git-ignored (large).

## 7. File map (`analysis/review/`)

| file | purpose |
|---|---|
| `REVIEW.md` | Full audit: what the data show, every paper error, code bugs, metric theory (Hill numbers) |
| `POSTER.md` | Poster bullets, captions, 5-min talk track, Q&A. Uses the old 4 collections; switch to `src` after wave 1 |
| `paper/revised_sections.tex` | Drop-in LaTeX: abstract, metrics (theorem + weighted proposition + Hill family), data/methods, results, discussion, limitations. One `\todo` |
| `make_figures.py`, `figstyle.py` | All figures. `SET=src` for new collections (writes to `figures/src/`); default = old collections (writes to `figures/`) |
| `finish_src.sh` | Post-run pipeline (section 2) |
| `run_src_experiments.py` | Chain driver (section 1) |
| `scan_chains.py`, `summarize_chains.py` | Diagnostics over all 288 original chains (ESS, drift, seat shifts) |
| `replay.py`, `analyze_replay.py` | Rebuild plans from gallery diffs; re-score on any COI map / election |
| `score_enacted.py` | Enacted 2021 plans on every map and chamber |
| `data/` | Summaries (`chain_summary.*`, `*_selection_effects.csv`, `*.out`) and replay parquet files |

## 8. Remaining to-dos, in priority order

1. ~~After wave 1: finish_src.sh tcp, check figures, switch POSTER.md~~ **done Nov 27**.
2. Send the poster draft (Nov 30).
3. After wave 2: run `finish_src.sh tcp cs`; fill the paper TODO; add the split-count pressure comparison.
4. Paste `revised_sections.tex` into Overleaf. Fix the remaining draft errors listed in REVIEW.md §2:
   - Figure 3/4 counts;
   - Eq. 3.4 sign, EffS range;
   - "Enter Caption", "[source here]", "What are they?";
   - citation fixes (Guth–Nieh–Weighill; DeFord venue; Kruse year).
5. Optional for the paper:
   - tempered (Metropolis) pressure chains for a dose-response curve (`proportional_50/100/200` already exist in `common/acceptance.py`);
   - mixing figure from the new seeded chains;
   - block-level population allocation as a robustness check.
