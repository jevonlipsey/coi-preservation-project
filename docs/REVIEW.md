# COI Preservation Project: Full Analysis Pass (Nov 2026)

What the 167 GB of chain output shows, what in the draft paper is wrong or unsupported, where the code has bugs, and a plan for finishing the paper. Every number below was recomputed from the raw CSVs and gallery diffs. Scripts are in this folder, outputs in `data/`, figures in `figures/`.

---

## 0. Summary

1. **The core claim holds, but only in a narrower form than the paper states.** For Congress with county preservation on (surcharge 0.55), putting TCP pressure on different COI collections moves expected Democratic seats from about −0.17 (Economy) to +0.25 (Representable). The neutral noise floor is ±0.01 seats, so the shift is real.
2. **The effect is fragile.**
   - It shrinks to about ±0.05 seats and partly reverses sign with county preservation off.
   - It is mostly noise for the State House.
   - Under the six other statewide elections in the data (USS20, PRE16, USS16, GOV18, ATG18, SOS18), most of it disappears. Only Economy, which is always R, and split-count optimization, which is always R, hold their direction in every election.
   - The paper must report this or a referee will find it.
3. **The paper's explanation for the Economy result is factually wrong.** About 88% of "Economy" TCP weight is one oil-and-gas polygon. That polygon is the Denver Basin: 4.42M people, 77% of the state, covering Denver, Arapahoe, El Paso, Adams, Jefferson, Douglas, Larimer, Weld, and Boulder, and voting 59.8% D. Optimizing it **packs the Front Range**. It does not preserve "rural and industrial regions." This makes a better story for the thesis, but the text has to change.
4. **The "8 distinct collections" behave like about 3 objectives.** SuperClean, People-Based, and Mixed Fillers each get about 95% of their TCP weight from the same 290 Representable polygons, and their TCP rankings correlate at 1.00. All Maps, Government-Based, and Community also correlate at 1.00. Economy is *negatively* correlated with all of them.
5. **TCP is not a new metric, and that's fine.** Per community it is the Herfindahl/Simpson index, and TCP = 1/(1 + Effective Splits) exactly. All the metrics in the paper are Hill numbers of order q (§4). That family is the right frame for the "comparison to other metrics" section and gives a defensible statement of what TCP is good at.
6. **The 2021 enacted congressional plan preserves communities better than 76–91% of neutral plans** for every collection except Economy, with Representable at the 90th percentile. This is a positive finding the paper doesn't have yet.
7. **Several factual and methodological errors in the draft:**
   - Chains are 750k steps, not 250k.
   - The KDE "calibration" is circular and contradicts §5.4.
   - The residual figure comes from an optimized chain and is a linear fit, not "logistic."
   - Several sentences describe data that doesn't exist (watersheds, school cooperatives, Eastern Plains agriculture).
   - Full list in §2.

---

## Framing decisions (Nov 26, with Jevon)
- **County preservation on (surcharge 0.55) is the primary setting**, because Colorado law requires it. County 0 is an appendix sensitivity check, where the COI effect mostly vanishes.
- **State House → appendix as inconclusive** (or drop it). Senate is a short supplement.
- **Calibration, restated as a testable assumption.** The CIRC is mandated to preserve COIs, so the enacted plan should look like a map drawn under mild COI pressure. The data agree:
  - Representable TCP of the enacted plan sits at the **91st percentile of neutral maps** but the **47th percentile of TCP-pressure maps**.
  - Plans resembling the enacted map (TCP ±0.005, county splits ±1) are 2.2× more common under TCP pressure (9.5% vs 4.3%).
  - Caveat: split-count pressure fits equally well (9.1%). This shows the commission preserved communities, not that it used TCP specifically. Write the assumption out explicitly in Methods.
- **Seat rule:** figures use the standard two-party share (neutral = 4.69 seats). The paper's 4.39 came from the D/total-vote rule.

## 1. What the data show

### 1.1 Inventory
- 288 main chains: 8 COI maps × 3 chambers × {neutral, TCP-pressure `simple_37_5`, split-count-pressure `simple_cs_37_5`} × county surcharge {0, 0.55} × 2 replicates. **750,000 steps each.**
- There are also 6 leftover 250k files in `tcp/*/cog/county_55` (people_based, representable, superclean). `master_df.parquet` averages them into the cog/c55 numbers, so Table 1 mixes chain lengths.
- Acceptance rate: neutral 1.00 (minus failed recom splits), TCP chains 0.47–0.60, CS chains 0.39–0.55.
- Effective sample size for dem_wins (batch means, 50 batches):

  | Chamber | neutral | TCP | CS |
  |---|---|---|---|
  | Congress | ~4800 | ~2800 | ~2300 |
  | Senate | ~2300 | ~900 | ~850 |
  | House | ~1000 | ~530 | ~450 |

- Half-to-half drift in mean dem seats is ≤0.10 for Congress and up to 0.70 for the House TCP/CS chains. **The House chains have not converged well enough to resolve effects of ±0.2 seats.**

### 1.2 Seat shifts, with uncertainty (poster version: `figures/fig4_seat_shift_congress.png`)
The neutral chain doesn't depend on the COI map, so the 16 neutral chains per setting are independent replicates. That makes them a free noise floor.

**Congress, county 0.55.** Pooled neutral = 4.391; sd across 8 independent neutral pairs = 0.008.

| Collection | TCP-pressure Δ | z | Split-count-pressure Δ |
|---|---|---|---|
| Representable | +0.248 | 22.8 | −0.078 |
| SuperClean | +0.164 | 13.2 | −0.072 |
| Mixed Fillers | +0.140 | 11.5 | −0.104 |
| People-Based | +0.132 | 10.6 | −0.105 |
| Community | +0.113 | 7.7 | −0.122 |
| Government-Based | +0.066 | 3.2 | −0.119 |
| All Maps | +0.042 | 2.9 | −0.117 |
| Economy | **−0.172** | −15.8 | −0.084 |

The other settings:
- **Congress, county 0.** Pooled neutral 4.870. The effects are ±0.06, and SuperClean, People-Based, and Mixed Fillers flip to *negative*. The COI effect interacts with county preservation.
- **County surcharge by itself** moves neutral Congress from 4.87 to 4.39 seats (−0.48). That is larger than any COI choice, and the paper doesn't mention it.
- **Senate.** Only Representable (+0.27, z≈4.9) and SuperClean (+0.18, z≈4.0) clear the noise at c55. At c0 most collections are +0.1 to +0.25.
- **House.** Inconclusive. Replicate gaps reach 0.39 seats.

### 1.3 The effect depends on which election you use (`figures/fig6_election_robustness.png`)
I replayed 355k congressional plans (c55, every 100th step, all 48 chains) from the gallery diffs and recounted seats under every statewide election in the graph:

| TCP-pressure on… | PRE20 | USS20 | PRE16 | USS16 | GOV18 | ATG18 | SOS18 |
|---|---|---|---|---|---|---|---|
| Representable | +0.33 | +0.07 | +0.01 | +0.02 | +0.05 | +0.03 | +0.04 |
| SuperClean | +0.25 | +0.01 | −0.03 | −0.01 | +0.03 | −0.03 | +0.00 |
| Community | +0.19 | +0.00 | −0.00 | −0.00 | +0.00 | +0.01 | −0.01 |
| All Maps | +0.06 | −0.05 | −0.02 | −0.03 | −0.05 | −0.02 | −0.05 |
| Economy | −0.23 | −0.09 | −0.01 | −0.03 | −0.09 | −0.03 | −0.06 |
| *Split-count (any map)* | −0.04 to −0.11 | −0.06 to −0.10 | −0.01 to −0.03 | −0.01 to −0.04 | −0.04 to −0.11 | −0.01 to −0.04 | −0.03 to −0.08 |

(Two-party rule. PRE20 seat numbers differ slightly from §1.2, which uses the chain's D/total-vote rule.)

Seat counts move only when a district near 50% sits where the COI pressure redraws lines, so a one-election seat count overstates the effect. What survives: **Economy is negative in every race, split-count pressure is negative in every race, and Representable is positive in all 7 races, but small (+0.01 to +0.07) outside PRE20.**

### 1.4 Cherry-picking without an optimizer (cleanest version of the thesis)
Within the *neutral* congressional ensemble (c55, 118k plans pooled), keep the top 10% or top 1% of plans by one collection's TCP and look at seats (PRE20, two-party; baseline 4.69):

| Collection | top 10% | top 1% |
|---|---|---|
| Representable | +0.35 | +0.52 |
| Community | +0.21 | +0.44 |
| SuperClean / People / Mixed | +0.22 | +0.42 |
| All Maps / Government | +0.18 | +0.38 |
| Economy | **−0.36** | **−0.44** |

This is the exact scenario the abstract describes: a commission picks the "most community-preserving" legal plan, where "community" is whatever dataset it chose. No acceptance-function design choices are involved, so it is much harder to attack than the `simple_37_5` chains. The same selection by split count instead of TCP gives much smaller shifts (+0.06 to −0.13), so **the choice of metric is a second lever**.

### 1.5 Do the collections agree? (Spearman of TCP across neutral plans)
- All Maps ≡ Government-Based ≡ Community (ρ = 1.00). The oil/gas blob sits at its TCP ceiling and adds no variance, so these three rank plans by Representable + libraries.
- SuperClean ≡ People-Based ≡ Mixed Fillers (ρ = 1.00), and ρ ≈ 0.90–0.92 with the group above and with Representable.
- **Economy vs. everything: ρ = −0.21 to −0.40.** Pushing on Economy lowers every other collection's TCP, and pushing on any other collection slightly lowers Economy's (cross-effect table in `data/analyze_replay_cog_c55.out`, section E).

The honest version of the "8 collections" claim: there are three substantively different community definitions in this data, and one of them conflicts with the other two.

### 1.6 What dominates TCP in each collection (population weighting)
| Collection | COIs | Σ COI pop / state pop | weight held by top COI | notes |
|---|---|---|---|---|
| Economy | 173 | 0.88 | **87.5%** (Denver Basin, 4.42M) | 94% oil & gas |
| All Maps | 583 | 2.64 | 29% (same blob) | 40% Representable, 31% oil/gas, 20% libraries |
| Government-Based | 412 | 2.58 | 30% (same blob) | **41% Representable**: not really "government" |
| Community | 561 | 1.81 | 6% | 59% Representable, 30% libraries |
| People-Based | 392 | 1.10 | 7% | **96.5% Representable** |
| Mixed Fillers | 461 | 1.12 | 7% | **95% SuperClean**, no oil & gas despite Fig. 4 |
| SuperClean | 290 | 1.06 | 7% | |
| Representable (raw) | 339 | 1.49 | 8.7% | two polygons >700k people, near-statewide submissions |

A COI with population P larger than a district d can never score better than about d/P, so big COIs both dominate the weight and are stuck near their ceiling. Economy's neutral TCP is 0.250 and its "optimized" TCP is 0.253.

### 1.7 The enacted 2021 plan
Percentile of the enacted congressional plan within the pooled neutral c55 ensemble (higher = more preserving):

| Collection | TCP | split count | Shannon |
|---|---|---|---|
| Representable | 90.6 | 86.6 | 90.5 |
| SuperClean / People / Mixed | 80 | 87–88 | 87–89 |
| Community / All / Government | 76–77 | 76–77 | 80–82 |
| Economy | 42.5 | 24.0 | 18.0 |

- County splits: enacted 9, neutral c55 median ≈ 9.9 (57th percentile), so the 0.55 surcharge reproduces the enacted plan's county behavior well. That is the defensible reason to use it.
- Seats: the enacted plan gives 5 D seats under PRE20. Neutral P(≥5) is 0.59 under the two-party rule, 0.35 under the D/total rule, and 0.09–0.22 under USS16, SOS18, USS20, and GOV18. The enacted plan is on the D-favorable side across several elections but is not an extreme outlier. Report it, don't overclaim it.
- State Senate and House: at the VTD level the enacted plans have **13.2% and 9.2% population deviation**, because real legislative lines split precincts. Comparisons to ±5% ensembles at those levels need a caveat or block-level data.

---

## 2. Problems in the draft (most severe first)

**Methodology / claims**
1. **Calibration is circular and contradicts the results section.**
   - §5.1 picks the acceptance function so the enacted plan sits at the ensemble's peak and calls that the "legal baseline." That assumes the conclusion: the enacted plan is typical.
   - The selected configuration (`simple_37_5` + county) is exactly what §5.4 calls "TCP optimized," while §5.4's baseline is the neutral chain. One configuration can't be both.
   - The KDE table also picks county 60, but every main run uses 0.55.
   - Fix: neutral + county 0.55 is the baseline, justified because it matches enacted county splits (§1.7). `simple_37_5` is "mild TCP pressure." Drop the KDE density table or move it to an appendix as a sensitivity check.
2. **`simple_37_5` is not an ensemble of any distribution.** "Accept if better, else accept with p = 0.375" is a heuristic tilt, not Metropolis–Hastings. It only moves TCP by about 1 neutral sd. Call these "tilted" or "pressure" chains and lead with the §1.4 selection analysis, which needs no such assumption. If there's compute for more runs, a tempered target (accept with min(1, e^{βΔTCP})) at two or three values of β gives a clean dose-response curve. `proportional_50/100/200` in `acceptance.py` already implements this.
3. **Single election.** All partisan results use PRE20 only, and they don't replicate across the other six races (§1.3). This needs to be in the paper.
4. **Economy mechanism is wrong** (§0.3). The Eastern Plains agriculture, watershed, ski-valley, and school-cooperative text describes nothing that is in the data.
5. **"Relative hierarchy invariant across chambers" is false.** At Congress c55, Representable has the *lowest* TCP of the Representable family (0.918 vs 0.931–0.936). At Senate and House it has the highest.
6. **"Composite aggregation restores balance"** only reflects that All Maps' variance is dominated by Representable + libraries while the oil/gas blob cancels out the partisan pull (§1.5). That is cancellation, not a property of aggregation. Soften it or show it with a designed composite.
7. **Table 1:** 750k not 250k; mixes in 250k files; People-Based and Mixed Fillers look "identical" because both are about 95% Representable; no uncertainty. Replace with §1.2's table (± SE) or the forest plot.
8. **"Binary split optimization suppresses representation … disincentivize compact districts"**: the CS effect is real and robust in direction, but the mechanism is untested. Either test it (cut edges / Polsby–Popper in CS vs TCP chains are logged) or state it as a hypothesis.
9. **Residual analysis (§5.3):**
   - The figure comes from the TCP-pressure All Maps chain, not a neutral ensemble.
   - It is a linear regression, not "logistic."
   - The "nibble < 5%" and "50/50" descriptions aren't backed by numbers. `check_maps.ipynb` cell 19 can print the split breakdown for each highlighted plan; put those percentages in the text.
10. **"4.39 closely mirrors Colorado's 4/4 delegation"**: the 2021 plan elected 5D–3R in 2022 and 4D–4R in 2024. Under PRE20 the enacted plan gives 5, and 4.39 comes from the D/(D+R+O) > 0.5 rule.
11. **Figure 3/4 counts don't match the data**: Ski Areas has 61 polygons not 5, Economy 173 not 117, Community 564 not 508, Government 415 not 139, Mixed 465 not 321. Government and Mixed also contain different layers than the figure says.
12. **Representable's TCP objective is different from every other map's.** It is the only graph with category labels (23 NLP categories), so its `unweighted_tcp_score` is an equal-per-category average, not Eq. 4.2. Either relabel it or rebuild that graph with `category="coi"`.

**Math / exposition**
- Abstract: TCP is the probability that two members of the same community share a district, not "the conditional probability of an individual being in a particular district given their community membership."
- Eq. 3.4: SRE has a spurious minus sign. Eq. 3.6: Effective Splits ranges over [0, k−1], not [0, 1]. Eq. 3.5 is missing a parenthesis.
- §4.2: x = |C∩D|/|C| is written as a district share, but the text describes the VTD-overlap area fraction. These are two different quantities.
- Theorem 4.1 is correct (sampling with replacement). It is the Simpson (1949) index, so cite that. The population-weighted statewide TCP has an equally clean reading: pick a random resident-membership, then a random fellow member; TCP is the probability they share a district. Add that, since it justifies the weighting.
- "Shannon entropy would give 0.53" for a 90/10 split: that is 1 − H. Say so.
- Fig. 6 caption is "Enter Caption." The Introduction ends with "What are they?" Acknowledgments sit inside the Introduction. "[source here]" is still in §4.1. Mixing figure is a placeholder.
- Related work: "Duchin, Guth, Nieh, and Weighill (2021)" is cited to Duchin & Walch, *Political Geometry*. The entropy work is Guth, Nieh & Weighill, "Three applications of entropy to gerrymandering." Kruse et al. is "2023" in the text but 2024 in the bib. DeFord et al. needs its venue (*Harvard Data Science Review*, 2021).
- Remove Gemini-style filler ("cementing", "un-cracks progressive enclaves", "safe harbor") and any sentence not tied to a number.

---

## 3. Code issues

| Severity | Where | Issue |
|---|---|---|
| Medium | `coi/scoring.py` (then `common/scoring.py:202`) `count_dem_wins` | Uses D/(D+R+Other) > 0.5. Two-party is standard. Ensemble means differ by about 0.3 seats (4.39 vs 4.69). Pick one and state it. |
| Medium | `run_chain.py` | No RNG seed is ever set, so "seed 1/2" are just two unseeded runs. Not reproducible. Add `random.seed(run_id)` (gerrychain uses `random`). |
| Medium | `scripts/build_graphs.py` (then `init_data.py`) | Only builds 5 of 8 graphs. People-Based, SuperClean, and Representable came from an earlier, unrecorded version. Representable carries NLP categories, which changes its objective (§2.12). |
| Low | `scoring.coi_district_pops` | The initial build keeps zero-pop entries (3 zero-pop VTDs carry COIs), so `communities_split` / `community_fragments` count phantom splits until those VTDs move. Filter `pop > 0` in the initial build. |
| Low | `scripts/build_graphs.py` (then `init_data.py`) | Population is allocated by area (VTD pop × area fraction), with no block-level dasymetric step. Fine to state as a limitation. |
| Low | `run_chain.py` | ε = 5% population tolerance for Congress is standard for ensembles, but should be stated. The enacted plan is at 0.5%. |
| Low | `build_cache.py` | Neutral runs get `objective='unknown'`, and the 250k leftovers get averaged in. |
| OK | | Checked and fine: VTD `NAME20` is unique (no COI dict collisions); no COI-ID collisions in any map; node order, population, and votes are identical across all 24 graphs; the `accepted` column is correct; replayed plans reproduce logged TCP, Shannon, SRE, and EffS to ~1e-15. |

---

## 4. How to argue TCP against the other metrics

For one community with district shares x_j, every metric in the paper is a function of the **Hill number** D_q = (Σ x_j^q)^{1/(1−q)}, the "effective number of pieces":

| q | D_q | paper's metric |
|---|---|---|
| 0 | number of pieces | community fragments; "split" = 1[D_0 > 1] |
| 1/2 | (Σ√x_j)² | square-root entropy = √D_{1/2} |
| 1 | 2^H | Shannon entropy H = log₂ D_1 |
| 2 | 1/Σx_j² | **TCP = 1/D_2; Effective Splits = D_2 − 1** |
| ∞ | 1/max x_j | "core retention" |

(for a poster-friendly version of this comparison see `figures/fig1_metrics_explainer.png`)

- **The order q sets the stance on nibbles.** q = 0 counts a 1% nibble as a full split, and higher q forgives it. TCP is the q = 2 member. It has a probability interpretation (pairwise co-districting), it is bounded in [1/k, 1], and it is the population-weighted average of something interpretable. Those are the honest selling points; "simpler" is not.
- **Per community, TCP and Effective Splits carry identical information.** They differ only in how they aggregate: an average of HHI vs an average of 1/HHI − 1. Empirically they correlate at 0.93–0.99 (§1.5 data, section C). Say this directly, so a referee doesn't say it for you.
- Empirically the metrics form two clusters: {TCP, EffS} and {Shannon, SRE, split count, fragments}, with ρ ≈ 0.8–0.9 between clusters and ≈ 0.1–0.2 against county splits. **Which cluster you optimize changes the partisan outcome** (§1.4: TCP selection moves 0.2–0.5 seats, split-count selection 0.0–0.1). That is a concrete instance of Becker & Gold's gameability argument, and it makes the paper's second contribution.
- **Known weakness to address:** a population-weighted mean is dominated by large communities, and communities larger than a district have a ceiling of about d/P. Fix options:
  - normalized TCP, HHI_i / HHI_max(P_i) (implemented in `replay.py` as `tcp_norm`);
  - TCP over sub-district-size communities only (`tcp_small`);
  - capping weights.

---

## 5. Plan to finish the paper

**A. Reframe (no new compute):**
1. Thesis: *the choice of community dataset and the choice of preservation metric are both partisan levers, and their size depends on the election and the chamber.* Keep it scoped to Congress plus a Senate supplement, and present the House as inconclusive.
2. Baseline = neutral + county 0.55, justified by enacted county splits. Main evidence = the §1.4 selection effect in the neutral ensemble. Supporting evidence = tilted chains (§1.2 forest plot).
3. Report multiple elections (§1.3). Add continuous measures: S-curve / ranked-district vote-share shifts (already in the CSVs as `dist_*_dem_share`, which are sorted per plan) and mean–median.
4. Collapse the 8 collections into 3 families (Representable-type, Representable + libraries, Economy = Front Range basin) and show the conflict correlation (§1.5).
5. Rewrite §4.3–4.6 around the Hill family (§4 above).
6. Add the enacted-plan percentiles (§1.7).

**B. Small new compute (hours, local):**
- Replay county-0 congressional chains with the same script: `python analysis/replay.py data/derived/replay cog 0 100`. That gives the county × COI interaction across elections.
- Run the Senate replay (`ss 55`). Each Senate plan costs more to score, so use THIN=250.
- Score each S-curve rank shift under every election. `replay.py` currently stores ranked shares for PRE20 only, so extending it is a one-line loop.

**C. If there's appetite for more runs:**
- Tempered chains π ∝ exp(β·TCP) at 3 values of β for Representable vs Economy → dose-response.
- Rebuild Representable with `category="coi"`, so every map uses the same objective.
- Seeded reruns for reproducibility.
- House chains need several million steps, or drop the House.
- Normalized-TCP pressure on Economy, to check whether the Economy effect is about the blob ceiling.

---

## 6. Files

| File | What it does |
|---|---|
| `scan_chains.py` | One pass over all 288 750k CSVs → `data/chain_summary.parquet` (means, batch-means SE, ESS, drift, seat distributions, within-chain Spearman, top-q conditional seats) |
| `summarize_chains.py` | Rebuilt Table 1 with uncertainty → `data/summarize_chains.out` |
| `replay.py` | Rebuilds plans from `gallery/*/diffs.jsonl.gz`, re-scores every plan on **all 8 COI maps** × 9 metrics (incl. normalized TCP) × 7 elections → `data/replay/` (git-ignored, ~250 MB) |
| `analyze_replay.py` | Selection effects, cross-map correlations, metric correlations, election robustness, enacted percentiles → `data/analyze_replay_cog_c55.out` |
| `score_enacted.py` | Enacted 2021 plans on every map and chamber → `data/enacted_all_levels.parquet` |
| `make_figures.py` + `figstyle.py` | The 7 poster/paper figures in `figures/` (PNG + PDF): `python analysis/make_figures.py [metrics composition basin headline cherry elections enacted]` |
| `POSTER.md` | Poster bullets, figure captions, 5-minute talk track, likely questions |

Reproduce: `python analysis/scan_chains.py data/chains <out>`, then `python analysis/replay.py <out>/replay cog 55 100` (about 15 min on 8 cores), then the analyze and fig scripts.
