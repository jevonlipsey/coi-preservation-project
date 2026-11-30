# Meeting guide, Nov 29: the story, the real-world hooks, and how to read every figure

## 1. The story in two minutes

1. **Colorado's rule.** Colorado's independent commission must keep "communities of interest" together. The law never says which communities count, or how much each one matters.
2. **We measure it.** TCP is the chance that two members of a community end up in the same district (Fig 1, Fig 1b).
3. **We test it on 1.18 million random legal maps.** For each community list and weighting, we ask how the Democratic seat count changes when you keep the maps that preserve those communities best.
4. **Finding 1: the choices move seats.**
   - Which communities count: 0.83 seats.
   - How much each community counts: 0.28 seats (Slide 2, Fig 0).
5. **Finding 2: it decides close seats.** The swing district (CO-8 on the real map) sits within a point or two of 50%. The community choice pushes it across the line (Slide 1). This matters only when districts are close (Slide 4).
6. **Finding 3: no metric is neutral, and most hide their weights.**
   - Once the weights are fixed, formulas give similar answers when you pick from random maps.
   - They differ when a mapmaker optimizes (Slide 3).
   - TCP's advantage is that its weights are written down and mean something.
7. **So what.** The 2031 commission should state which communities and weights it uses, report results under alternatives, and set weights from public testimony, which it already collects.

## 2. Real-world hooks (verify any number before putting it on a slide)

**CO-8 is the swing district.** It didn't exist in 2020: Colorado gained an 8th seat after the 2020 census, and the commission drew it in 2021. Your second map is the old 7-district map. When we say "2020 presidential vote" we mean votes cast in 2020, regrouped into the new 2021 districts.

| Year | CO-8 result (same lines every year) |
|---|---|
| 2022 | Democrat Yadira Caraveo won by under a point |
| 2024 | Republican Gabe Evans won 49.0% to 48.2% |
| 2026 | Democrat Manny Rutinel won by about 15 points |

**How did a 52% Democratic district (by the 2020 presidential vote) elect a Republican in 2024?**
- **A House race isn't a presidential race.** Candidates, incumbency, turnout and ticket-splitting all differ.
- **2024 was a better year for Republicans than 2020,** especially among Hispanic voters, and CO-8 has a large Hispanic population.
- **52.4% in a presidential year is a toss-up seat in a midterm** or a different national environment.

**What this does and doesn't mean.** The commission didn't make CO-8 Republican; the same lines went D, R, D. It drew a coin-flip district, and the national mood decides it. Our finding is that COI choices move a district like this by 1–2 points, which is exactly the margin it's decided by. That's the talking point: *in a seat decided by under a point, the definition of "community" can decide who represents 700,000 people.*

**The 2026 redistricting fight in Colorado:**
- **Democrats** tried a ballot measure to pause the commission and redraw the map as 7–1. The Colorado Supreme Court blocked it in June on the single-subject rule.
- **Republicans** put up Amendment 86 to require commission and court sign-off on any mid-decade redraw. It failed in November: about 47% yes, and it needed 55%.
- **Result:** the 2021 commission map stands, and the next redraw is 2031.

**National:** Democrats flipped about 48 House seats in November 2026. That was a wave year, and in a wave, close districts stop being close.

## 3. How to read every figure

**Two ideas explain almost everything.**
1. **"Change in expected Democratic seats":** each map gives Democrats some number of the 8 seats. Average that number over a group of maps, then subtract the average over all 1.18 million legal maps (4.69). One number per group: positive means more Democratic seats than a typical legal map, negative means fewer.
2. **The two ways a commission could use a score:**
   - *Choosing from random maps* ("best 1%"): out of 1.18 million random legal maps, keep the 11,840 that score best, and average their seats. Nobody steers anything.
   - *Drawing toward a higher score* (pressure chains): a map-drawing process that keeps changes that raise the score, and keeps other changes 37.5% of the time. It's a mild tilt, not an all-out optimizer.

**Your questions, figure by figure:**

- **Slide 1 (swing district):**
  - Each dot is the average vote share of the swing district (the 4th most Republican of 8) in one group of maps. Labels are next to each row, in the dot's color.
  - The economic-layer maps push it to 49.5%, under the line. That's the seat flipping.
- **Slide 2 (seats by communities and weights):**
  - Now a clean two-by-two: two collections × two weightings, all TCP.
  - Weighting matters a lot for resident submissions (+0.41 vs +0.13) and barely for the economic layers (−0.42 vs −0.40).
  - The Denver Basin result (−0.20 without it) is its own slide, Fig 12.
- **Slide 3 (formula, two ways):**
  - *Why does choosing from random maps give a bigger swing than optimizing?* Because the best 1% are extreme: their TCP averages 0.96. Our pressure chains only nudge: their maps average 0.93, about the 80th percentile of random maps. A stronger optimizer would likely move seats more.
  - *Is it one map?* No. Each bar is an average over thousands of maps, minus the all-maps average.
  - Final (chains finished Nov 29): when optimizing, switching weights moves +0.24 → +0.10, and switching formula moves +0.10 → −0.06. Both steps are about the same size.
- **Slide 4 (close elections):**
  - Each election has two purple bars: the seat swing between resident-submission maps and economic-layer maps, with the Basin (dark) and without it (light).
  - The row label says how many districts sit within 2 points of 50% on a typical map.
  - The swing is big only when about one district is near 50%.
- **Fig 0 (selection effect of each choice):** all three rows use TCP picked from random maps.
  - Row 1 changes the community list.
  - Row 2 changes the weights (population vs equal).
  - Row 3 changes only the formula, with equal weights for both: TCP vs split count.
- **Fig 1 and Fig 1b (metrics):**
  - Fig 1 is the table version; Fig 1b is the curve plot from your summer deck. Every metric is flipped onto the same scale, where 1 means kept whole.
  - At a 90/10 nibble: TCP 0.82, effective splits 0.78, square-root entropy 0.74, Shannon entropy 0.53, split count 0.
  - So TCP is the *most forgiving* of small nibbles, which equal population often forces. It's stricter than square-root entropy only for even splits: at 50/50, TCP is 0.50 and square-root entropy 0.59.
  - The summer slide's "TCP is less forgiving" is true only near even splits.
- **Fig 4 (TCP pressure by collection):** the whiskers are 95% intervals for the average, not min/max or quartiles. They show how precisely we know each average from finite chains.
- **Fig 6 vs Fig 9 (seven elections):** same layout, different method.
  - Fig 6: drawing toward a higher score (pressure chains).
  - Fig 9: choosing from random maps (best 1%).
- **Fig 8 (three weightings):**
  - Yes, this tells you *where the weighting decision matters*. Where population and equal weights disagree a lot (resident submissions, public-service districts, all layers combined), the outcome depends on how you weight, so those are the collections where testimony-based weights would matter most.
  - Where they agree (equity, economic), weighting doesn't change anything.
  - It doesn't tell you what the right weights are.
- **Fig 10 (enacted plan percentile):**
  - The dashed 50% line is correct. Each bar is the share of random legal maps the real map beats, and a median random map beats 50% by definition.
  - Beating 80% means the real map keeps those communities together better than 4 in 5 random maps.
- **Figs 13 and 13b (metric × election):**
  - Each cell: the average seats of the 1% of random maps that score best on that metric, minus the all-maps average. It's choosing, not optimizing.
  - Plus means the best-preserving maps under that metric favor Democrats; minus means they favor Republicans.
  - It isn't the average score itself, because the question is what picking maps by this score does to the seat count.

## 4. Reusing the summer deck

| Summer slide | Keep / change |
|---|---|
| 1 Title | Keep |
| 2 Redistricting | Keep |
| 3 Community of interest | Keep |
| 4 Goals | Update: "show how the definition of communities and their weights changes outcomes; propose TCP as a transparent metric" |
| 5–6 Measuring preservation, TCP as a metric | Keep (they're good) |
| 7 Metric behavior curves | Replace with Fig 1b (same idea, all metrics on one scale, includes split count and effective splits) |
| 8 Scaling up (weights) | Keep; it's the center of the story now: the weights W are the lever |
| 9 Why Colorado | Keep; add the 2026 fight (court ruling, Amendment 86) |
| 10–11 Collections | Replace with Slide 0 (five collections, one source each); say why: four of the eight ranked maps almost identically |
| 12 Ensemble analysis | Keep; fill the empty box with a frame from `lever_communities.mp4` |
| 13 TCP across chambers | Drop (House and Senate were too noisy; appendix) |
| 14 Comparing partisan data | Replace with Fig 14 or Slide 2 (new numbers, two-party rule) |
| 15 TCP vs Shannon | Optional; Slide 3 tells the cleaner version |
| new | Slide 1 (CO-8 swing district) + the 2022/2024/2026 results |
| new | Slide 4 (close elections) |
| new | Fig 12 + `denver_basin.mp4` (communities too big to keep whole) |
| 16 Takeaways | Update (below) |

**Updated takeaways:**
- "Preserve communities" hides two decisions: which communities count, and how much each matters. Both move seats.
- The effect is largest in close races: one district near 50% decides the delegation.
- No metric is neutral, and most hide their weights. TCP makes them explicit.
- A rule for impossible communities: drop any community bigger than one district.
- Next: weights from Colorado's public testimony (NLP).

**Retire one summer takeaway:** "the more robust the collection, the harder to force an outcome." The data don't support it. The collection with 290 communities moved seats the most. What protects a collection from being exploited is small communities that almost any map keeps whole (equity), not the number of communities.

## 5. Careful phrasing

- Say **"partisan effect,"** not "bias." Every rule moves seats compared with random maps; the county rule alone moves about 0.5.
- Say **"choosing from random maps"** vs **"drawing toward a higher score."**
- Equal-weight optimizing numbers are final (Nov 29).

## 6. New this afternoon: which communities swing seats

- **Slide `slide_community_influence.png`:**
  - Each resident-submitted community is colored by the average Democratic seats of legal maps that keep it whole, minus maps that split it.
  - Blue means "keeping it whole helps Democrats statewide." It does **not** mean the community votes Democratic.
- **Colorado Springs (El Paso County) is the pivot:** about +0.2 seats on average, up to +0.39.
- **Denver has the most submissions (161 of 290) but almost no effect,** because it's so Democratic that no line inside it flips a seat.
- **The mechanism is packing (Slide `slide_springs_maps.png`; in the example the swing district isn't one El Paso is split into, so say "the map rearranges", not "El Paso tips the swing district").** Maps that keep the Springs communities whole keep Republican El Paso in one district (about 44% D). The swing district then sits at 51.3% D, giving 4.83 seats on average. Maps that split them spread El Paso over about two districts, and the swing district drops to 50.0% (4.47 seats).
  - Same mechanism as the Denver Basin, from the other side: preserving a big community packs its voters.
- **Location, not demographics.** The swing communities are mixed (43–60% D, about 15% Hispanic). A community's leverage comes from sitting where a district line has to fall.
- **Testimony caution:** most submissions came from where they matter least for seats. Weighting by testimony volume alone would mostly reward Denver.
- **Caveats:** a 2020-presidential effect, and an association across random legal maps, not proof that one community causes it.

**Toy slides for non-experts:**
- `slide_toy_metrics.png`: one community cut three ways, and what each metric reports.
- `slide_toy_weights.png`: which of two plans preserves communities better depends on the weights.

**Use these two instead of `slide_springs_maps.png`:**
- `slide_co8_real.png`: the real 2021 map with the 2022 and 2024 House results. Same lines; the Democrats' statewide House vote was almost the same (55.2% vs 54.3%); CO-8 flipped by under a point both times (D +0.7, then R +0.8), so the delegation went 5–3 to 4–4. 2026: D +15.
- `slide_springs_simple.png`: maps that keep the Colorado Springs communities together average 4.83 Democratic seats; maps that split them, 4.47.

