# Where the COI paper is headed (Nov 27)

Hi Emma and Noe, here's a quick update on the new runs and how I think we should frame the paper. Four figures are attached.

## Update, Nov 28: two choices, not three

A closer look changed one piece of the framing below.
- Split count implicitly weights every community equally, and TCP weights by population. So "TCP vs split count" was mostly comparing two weightings, not two formulas.
- With the weights held fixed, TCP, split count, entropy and fragment counts pick maps within 0.07 seats of each other.
- So the real choices are **which communities count (0.83 seats)** and **how much each one counts (0.28)**. The case for TCP gets simpler: it's the metric that states its weights.
- Numbers are now from 1.18 million maps (every 10th step) instead of 120,000. Nothing moved by more than 0.015 seats.
- New figures: `fig0_what_moves_seats`, `fig13_metric_heatmap`, `fig14_seat_odds`, `fig15_pivotal_district`, `fig16_competitiveness`.

## What we found

**1. Each of three choices moves seats on its own** (Figure: *Three choices, each moves seats*)

"Preserve communities of interest" sounds like one rule, but applying it takes three choices. Each one alone shifts Colorado's expected congressional seats:

- **Which communities count?** Preserving resident-submitted communities instead of the oil & gas layers swings **0.85 seats**.
- **How do you measure "preserved"?** Same communities, but scored by TCP instead of by counting splits: **0.34 seats**.
- **How much does each community count?** Same communities and metric, but weighted by population instead of equally: **0.31 seats**.

All of this comes from picking the most "community-preserving" maps out of 120,000 legal ones. Nobody has to draw a gerrymander.

**2. The metric is a real lever, not a technicality** (Figure: *The metric changes the answer too*)

We let the computer actively prefer maps that preserve the resident-submitted communities, once by TCP and once by split count. Both cut the number of split communities by the same amount (58 → 45). TCP moved +0.24 seats toward Democrats. Split count moved −0.06 toward Republicans. Split count leaned slightly Republican for every collection we tried.

**3. The Denver Basin problem, and a fair fix** (Figures: *One community can dominate the score* and the Front Range map)

One "community" in the economic layers, the Denver Basin oil & gas region, holds 4.4 million people, about six districts' worth. It drives 91% of that collection's score. Dropping it because it "isn't a real community" would be exactly the cherry-picking our paper warns about. So we're applying one rule to every collection: **drop any community bigger than one congressional district, because no legal map can keep it whole.** The rule removes exactly one community, the Basin. Chains with the rule applied are running now and will finish Saturday. On the neutral maps, the economic effect halves but stays Republican, so the Basin inflates the effect but doesn't create it.

## How the paper's story changes

- **Before:** mapmakers can cherry-pick communities, and we propose TCP as a simpler metric.
- **Now:** the COI criterion hides three choices, each one partisan. We still propose TCP, but for **transparency, not neutrality**:
  - its score has a plain meaning: the chance two people in the same community end up in the same district;
  - it doesn't penalize the small edge trims that equal population requires;
  - its community weights are written down, so they can be argued over and changed later, for example using public testimony.

  Split count quietly counts a neighborhood of 2,000 the same as 4 million people.
- **Honest caveat we'll state ourselves:** split count is *less* sensitive to which communities you choose, but it tilts Republican every time. No metric is neutral, so commissions should report several.

## Next

- The last chains finish Saturday morning, then the figures and numbers are final.
- The poster draft goes out by Nov 30.
- Paper sections are drafted, and we'll merge them into Overleaf before Jan 4.
