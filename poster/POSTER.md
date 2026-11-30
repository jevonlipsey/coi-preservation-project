# Poster revamp: "Whose Community Counts?"

The same story as `docs/TALK.md`, laid out over the current four Canva columns. **Rule: each column answers one question, shows one or two figures, and gets at most about 60 words of text.** (The previous, much longer version is in git history.)

| Column | Question it answers | Figures |
|---|---|---|
| 1 Introduction | What's the problem? | Goofy district (keep) |
| 2 TCP | How do we measure "kept together"? | 50/50 and 90/10 circles (keep), `slide_toy_weights.png` (new) |
| 3 Colorado Maps | What did we test? | `fig17_collection_maps.png` or `slide0_collections.png` (replaces the 14 small maps) |
| 4 Results | What happened? | `slide2_importance.png`, `slide_co8_real.png`, `slide_springs_simple.png` |

**Remove:**
- The old 250k-chain histograms (Representable / All Maps).
- The residual-analysis scatter.
- "Tested Maps" (the old 8 collections).
- The "EMMA COME BACK HERE" placeholder.

**Fix typos:** "Dicussion" → "Discussion", "beleive" → "believe", "recieve" → "receive".

---

## Column 1 — Introduction

**Gerrymandering doesn't need weird shapes anymore.**
- *(Goofy map caption, keep)* A Pennsylvania district drawn in 2011 and struck down in 2018.
- Today a computer can generate millions of normal-looking legal maps. To gain an advantage, a mapmaker only has to pick one and give a neutral-sounding reason.
- Colorado's commission must preserve **communities of interest** (COIs): groups with shared interests that a map should keep together.
- **But the law never says which communities count, or how much each matters.**

**Our question:** can that unstated choice change who wins?

## Column 2 — Total Community Preservation (TCP)

**TCP = the chance two members of a community end up in the same district.**
- *(Keep the 50/50 → 0.50 and 90/10 → 0.82 circles and the formula.)*
- A small trim barely lowers it; cutting a community in half does. Split count can't tell those apart.
- Statewide score = Σ W·TCP, where **W is how much each community counts.**

**The hidden choice is W.** *(Figure: `slide_toy_weights.png`)*
- Weight by population: Plan A wins. Weight each community equally: Plan B wins.
- Every metric makes this choice; most never state it.
- *(Optional, small: the metric-curve figure you already have.)*

## Column 3 — Colorado Maps → "What we tested"

*(Figure: `fig17_collection_maps.png`)*

**Five lists of communities, all from Colorado's 2021 redistricting site:**

| Collection | What's in it | Communities |
|---|---|---|
| Resident submissions | maps residents drew | 290 |
| Public-service districts | library, parks & recreation | 108 |
| Equity layers | disadvantaged communities, tribal lands | 102 |
| Economic layers | oil & gas, ski areas | 73 |
| All combined | everything above + federal lands | 583 |

**1.18 million legal congressional maps** (GerryChain ReCom; equal population, contiguous, counties kept together). For each list, we keep the 1% of maps that best preserve it and count the seats.

## Column 4 — Results

**1. The community list moves seats.** *(Figure: `slide2_importance.png`)*
- **Same legal maps, different communities:** across all legal maps 4–4 (41%) vs 5–3 (48%) is close to a coin flip. Keep resident communities together and Democrats win 5+ seats in **90%** of maps; keep the economic layers together and it's 4–4 in **75%**.
- Resident communities: +0.41 Democratic seats. Economic layers: −0.42.
- Weighting equally instead of by population: +0.41 → +0.13.

**2. It decides close races.** *(Figure: `slide_co8_real.png`)*
- CO-8 has the same lines every year; it was won by **0.7 points in 2022 and 0.8 in 2024**, by opposite parties.
- Community choices move a district like this by **1–2 points**.

**3. Location, not size.** *(Figure: `slide_springs_simple.png`)*
- Keeping the Colorado Springs communities whole packs Republican voters into one district: **4.83 vs 4.47** expected Democratic seats.
- Denver submitted 55% of resident maps but barely moves seats.

**No choice is neutral.** Population weights let big communities steer; equal weights lean slightly Republican; even the county rule moves about half a seat.

## Discussion and next steps

- **You can't make the choice neutral; make it public.** Commissions should publish which communities and weights they used, and report results under alternatives.
- **TCP's advantage is transparency:** a plain probability, with the weights as a number someone has to write down.
- **Next step:** derive weights from Colorado's 2021 public testimony (NLP) and test them the same way.

## Acknowledgements
*(Keep as is.)*

---

### Small print (for the methods corner, if there's room)
- Colorado congressional plans, ±5% population, county surcharge 0.55.
- Seats scored with 2020 presidential two-party vote; 7 statewide elections checked.
- 16 neutral chains, 750k steps each, every 10th step after a 10k burn-in.
- Communities larger than one district are dropped (removes only the Denver Basin).
