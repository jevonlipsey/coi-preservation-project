# Poster content: "Whose Community Counts?"

Text for a 4×3 poster: bullets only, one figure per point. All figures are in `figures/` (PNG for Canva, PDF for print). Every number is from Colorado congressional maps with county preservation on, scored with 2020 presidential votes unless noted.

---

## Title strip
**Whose Community Counts? How the choice of "community" tilts Colorado's maps**
Noe Del Toro · Jevon Lipsey · Emma Sandusky — MCURE, Colorado College

## 1. Communities of interest (intro)
- **COI:** a group with shared interests (economic, cultural, civic) that a map should keep together
- **Colorado law:** the independent commissions must preserve "whole communities of interest … as much as is reasonably possible" (CO Const. art. V §44.3)
- **The problem:** the law never says *which* communities, or *how* to measure "preserved"
- **Our question:** can those two choices change who wins?

## 2. Measuring preservation: TCP → *Figure 1*
- **Total Community Preservation (TCP)** = the chance that two random members of a community are placed in the same district
- 1 = community kept whole; 0.5 = split evenly in two
- Forgives small "nibbles" needed for equal population, and punishes splitting a community down the middle
- Statewide TCP = population-weighted average over all communities
- Compared with Shannon entropy, square-root entropy, and split count (Becker & Gold 2022)

**Caption, Fig. 1:** *How four preservation metrics score the same community split five ways. TCP is the probability two members share a district. Darker cells mean the metric rates the split as worse.*

## 3. Data & method
- 3,215 precincts with 2020 census population and 2016–2020 statewide election returns
- 5 COI collections, each from **one kind of source** (from the public map at redistricting.colorado.gov):

  | Collection | What's in it | COIs |
  |---|---|---|
  | **Resident submissions** | cleaned Representable.org maps drawn by residents | 290 |
  | **Public-service districts** | library and parks & recreation districts | 108 |
  | **Equity layers** | disproportionately impacted communities, tribal lands | 102 |
  | **Economic layers** | oil & gas regions, ski areas | 73 |
  | **All layers combined** | everything above + federal lands | 583 |

- **ReCom Markov chains** (GerryChain), ±5% population, county preservation on (matches the enacted plan's 9 county splits)
- **Neutral:** 16 chains ignore COIs → 1.18 million sampled legal maps (every 10th step of 12 million); independent chains agree to ±0.01 seats
- **COI pressure:** 9 new chains, 750,000 steps each, that prefer maps raising one collection's TCP; 2 seeds per collection

## 4. What the collections really contain → *Figures 2, 3*
- TCP weights each community by population, so one huge community can control a collection's score
- The Economic layers' largest "community" is the **Denver Basin** oil & gas region: 4.4M people, 77% of Colorado
- Preserving it means packing the Front Range together
- **Our rule:** drop any community bigger than one district, since no legal map can keep it whole. Applied to every collection, it removes only the Basin. The Economic effect halves but stays Republican

**Caption, Fig. 2:** *Share of each collection's TCP score controlled by its single largest community. In the Economic layers, one polygon carries 91% of the score.*
**Caption, Fig. 3:** *Precincts inside the Denver Basin oil-and-gas polygon, the largest community in the Economic layers.*

## 5. Results
**Headline: two choices move seats; the formula barely does** → *Figure 0* (`fig0_what_moves_seats`; make this the biggest figure on the poster)
- Which communities count? **0.83-seat** swing
- How much does each community count (population vs equal)? **0.28**
- Which formula (split count, entropy, TCP, ...), same weights? **0.07**
- All from picking the most "preserving" 1% of 1.18 million legal maps. No gerrymander drawn
- What looks like a choice of metric is mostly a hidden choice of weights → *Figure 13*

**Caption, Fig. 0:** *Change in expected Democratic seats among the 1% of neutral legal maps that best preserve communities, when one choice changes at a time (2020 presidential vote).*

**It decides the likely delegation** → *Figures 14, 15*
- On a typical legal map the swing district sits at **50.8%** Democratic, under a point from flipping
- Preserving resident submissions moves it to 51.9%: a 5–3 delegation in 89% of maps. Preserving economic layers moves it to 49.5%: 4–4 in 74%
- So "+0.4 seats" means: the most likely outcome changes from 4–4 to 5–3

**Close elections are where it matters** → *Figure 16*
- The choices swing up to 0.83 seats when a district sits near 50% (2020 President), and near 0 in lopsided races
- Closeness is needed but not enough: 2018 Governor was almost as close, but the community choice moved its swing district only 0.5 points

**Community choice moves seats** → *Figure 4*
- Same rules, mild pressure toward a different community list:
  - Resident submissions: **+0.24 expected D seats**
  - Public-service districts: +0.12
  - Equity layers: −0.04
  - Economic layers: **−0.22**
- Neutral baseline: 4.69 of 8 seats. Two independent seeds agree to within 0.03 seats

**Cherry-picking needs no algorithm** → *Figure 5*
- Out of 1.18 million neutral legal maps, take the 1% that best preserve one collection:
  - Resident submissions: 6D–2R doubles (10% → 21%), avg **+0.41 seats**
  - Economic layers: 4D–4R becomes the outcome 74% of the time, avg **−0.42 seats**
- A 0.83-seat swing from the same pool of legal maps

**The commission's map** → *Figures 7, 10*
- The 2021 enacted plan keeps resident-submitted communities together better than 80% of neutral maps
- It looks typical of maps drawn under COI pressure (beats 36% of them), consistent with the commission's mandate
- It does **not** favor the Equity (28th percentile) or Economic (44th) layers: the commission's choices match the resident submissions

**Split count vs TCP is really equal vs population weights** → *Figures 11, 13*
- Same resident-submitted communities, two definitions of "preserved":
  - raise TCP: **+0.24** D seats
  - reduce split count: **−0.06** D seats
- Split count counts every community equally; TCP weights by population. Hold the weights fixed and the formulas agree within 0.07 seats
- Equal-weight metrics lean Republican for **every** collection (−0.04 to −0.09 under pressure), and in 6 of 7 elections for the combined layers

**Robustness** → *Figure 6*
- The size of the shift depends on which election scores the maps
- Direction holds across all 7 races for Public-service districts (toward D) and Equity layers (toward R); Economic layers lean R in 6 of 7

**Weights are the real lever inside the metric** → *Figure 8*
- Weight every community equally instead of by population: the resident-submission effect falls from +0.41 to +0.13
- Drop the giant Denver Basin polygon → *Figure 12*: the Economic-layers effect halves, both when picking the top 1% of neutral maps (−0.42 → −0.20) and under pressure (−0.22 → −0.10). Preservation of every other community is unchanged

**Captions:**
- **Fig. 4:** *Change in expected Democratic seats (of 8) when maps are drawn with mild pressure to preserve each COI collection, relative to neutral maps. Average of two independent chains; bars = 95% Monte Carlo intervals.*
- **Fig. 5:** *Seat outcomes among all neutral maps vs. the 1% of those maps that best preserve the resident-submitted or economic communities.*
- **Fig. 6:** *Seat change from Fig. 4, re-scored under seven statewide elections. Blue = more Democratic seats, red = more Republican.*
- **Fig. 7:** *Resident-submission TCP for neutral maps (gray) and COI-pressure maps (orange). Black line = enacted 2021 congressional plan.*
- **Fig. 11:** *Change in expected Democratic seats under pressure to raise TCP (filled) or reduce split count (hollow), for the same collection.*
- **Fig. 12:** *Change in expected Democratic seats when preserving all communities (hollow) vs. only those small enough to fit in one district (filled). Removes only the Denver Basin.*
- **Fig. 8:** *Seat change among the 1% best-preserving neutral maps when the same communities are weighted three ways.*
- **Fig. 10:** *How often the enacted plan beats a neutral map on each collection's TCP. Above 50% = it keeps those communities together more than a typical legal map.*
- **Fig. 13:** *Seat change among the 1% of neutral maps that best preserve all layers combined, by each metric and election. Rows grouped by how the metric weights communities.*
- **Fig. 14:** *Share of maps by Democratic seats won, among all legal maps and among the 1% that best preserve each collection.*
- **Fig. 15:** *Democratic share in the swing district (4th most Republican of 8). Above 50% = a 5th Democratic seat.*
- **Fig. 16:** *Seat swing from each choice against how many districts sit within 2 points of 50%, across seven elections.*
- *(Optional / appendix)* **Fig. 9:** *Fig. 5's cherry-picking effect, re-scored under seven elections.*

## 6. Takeaways
- "Preserve communities of interest" hides **two choices that move seats**: which communities count, and how much each one counts. The formula matters far less
- Most metrics hide their weighting. **No metric is neutral**; we propose TCP for **transparency**: it's a plain probability, and its weights are a stated number instead of an implied one
- The choices matter most in close elections, which are the ones that decide seats
- For scale: the community choice moves seats more than switching Colorado's county-preservation rule on or off
- **Recommendations:**
  - publish the COI data and the weights used
  - report results under several community definitions and weightings
  - drop, by a stated rule, communities no legal map can keep whole
  - report results under several elections, especially close ones
- **Future work:**
  - choose community weights in a principled way, e.g. from public testimony (NLP)
  - commuting-flow communities
  - Senate & House

---

## 5-minute talk track (each presenter should be able to give it alone)
0. **(Framing line to open with)** "'Preserve communities' sounds like one rule. It hides two choices, which communities and how much each counts, and each one moves seats."
1. **(30 s) Problem.** Colorado's commissions must preserve communities of interest. Nobody says which communities, or how to measure it.
2. **(60 s) Metric.** TCP is the chance two neighbors in a community end up in the same district. Point at Fig. 1: a 5% nibble barely matters, a 50/50 split does. Split count treats the nibble as a full split.
3. **(45 s) Method.** We generated hundreds of thousands of legal maps with a random walk (ReCom). Neutral maps ignore communities. Pressure maps prefer one collection. Five collections, each from one kind of source.
4. **(60 s) Main result.** Fig. 4: same rules, different community list, a swing of almost half a seat. Fig. 5: just *choosing* the most-preserving map from a neutral set swings it by 0.83 seats. Fig. 11: even with the same communities, scoring them by split count instead of TCP flips the sign, because split count weights every community equally.
5. **(45 s) Why.** Fig. 2 + 3: the "oil and gas community" is basically the whole Front Range, so preserving it packs Democrats. Resident submissions are many small urban neighborhoods. Fig. 8: even how you *weight* communities changes the answer.
6. **(30 s) Enacted map + caveat.** The real commission map scores like a COI-pressure map for resident submissions, not for the other layers (Figs. 7, 10). The effect size depends on the election (Fig. 6).
7. **(10 s) Takeaway.** Community preservation is a choice, and it should be made in public.

**Likely questions:**
- *So is TCP better than split count?* Not more neutral; no metric is. Once the weights are the same, the formulas pick nearly the same maps. The difference is that split count hides its weighting (every community equal) and TCP states it. That's TCP's advantage: its assumptions are visible.
- *Why not just drop the Denver Basin?* Dropping it by hand would be cherry-picking. We drop any community bigger than one district, a rule applied to every collection; it happens to remove only the Basin.
- *Is TCP new?* It is the Herfindahl/Simpson index applied to communities. The contribution is the probability interpretation and testing it as a redistricting criterion.
- *Why county preservation on?* Colorado law requires it, and it matches the enacted plan's county splits. With it off, the effects mostly vanish (appendix).
- *Is the pressure chain a real distribution?* No. It is a tilted random walk. That is why Fig. 5 uses only neutral maps.
- *Why is Resident submissions big only in 2020 President?* Seat counts only move when a district crosses 50%. Under 2020 President the competitive districts sit near that line; under other races they don't, so the same map changes move fewer seats. Public-service and Equity hold their direction in every race.
- *Why does split count lean R?* Both rules keep about 13 more communities whole than neutral maps. Split count does slightly better on the small ones, and TCP concentrates on a few big ones: the largest, in El Paso County, is split in 12% of TCP plans vs 23% of split-count plans. Those communities are politically mixed, so the seat gap is probably about how keeping Colorado Springs whole shapes the neighboring districts, not about the communities' own lean. That's still a hypothesis.
- *Why do the Equity layers barely move?* Neutral maps already keep them 99% together (TCP 0.992); there is little left to preserve.
- *State House?* Inconclusive with our chain lengths; Senate direction flips across elections (appendix).
