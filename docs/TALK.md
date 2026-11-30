# The talk: "Whose Community Counts?"

**The whole talk in one sentence:** *"Keep communities together" sounds neutral, but someone has to decide which communities count and how much each one matters, and in a close race that decision can pick the winner.*

**How not to ramble:** each slide has one **bold sentence**. Say it first, then point at the picture. If you lose your place, say the bold sentence again and move on. Never explain a number you don't need.

---

## 1. The old gerrymander vs the new one
*Picture: the Pennsylvania "Goofy kicking Donald Duck" district (on the poster).*

**"You don't need weird shapes to gerrymander anymore."**

- This is what people picture: a strange shape drawn to win. Courts throw these out.
- Today a computer can draw millions of normal-looking, perfectly legal maps in an afternoon.
- To get an advantage, you just *pick* one, and give a good-sounding reason.
- One of the best-sounding reasons is "we kept communities together."

## 2. What does "keep a community together" mean?
*Picture: `slide_toy_metrics.png`*

**"We measure it with one plain question: what's the chance two neighbors in a community end up with the same representative?"**

- That's TCP. Kept whole, it's 100%. Cut in half, it's 50%.
- A small trim, which equal population forces all the time, barely lowers it.
- A simple count of "how many communities got split" treats a tiny trim the same as cutting a town in half.

## 3. The catch: which communities, and how much each counts
*Picture: `slide_toy_weights.png`*

**"Which map is 'better' depends on which communities you count, and how much each one counts."**

- Same two maps. Count by people, and Plan A wins. Count each community once, and Plan B wins.
- Colorado's law says "preserve communities of interest." It never says which ones, or how to weigh them.
- So that choice is made quietly, by whoever runs the numbers.

## 4. What we did
*Picture: `slide0_collections.png`*

**"We made 1.18 million legal Colorado maps and asked: if you keep the maps that best preserve *these* communities, who wins?"**

- Five real lists of communities, all from Colorado's own 2021 redistricting site: maps residents drew, library and park districts, disadvantaged communities, oil-and-gas and ski regions, and everything combined.
- Every map follows the rules: equal population, connected districts, counties kept together.

## 5. The finding
*Picture: `slide2_importance.png`*

**"Same pile of legal maps, a different list of communities, and the likely result goes from a 4–4 split to 5–3."**

- Keep resident-drawn communities together: Democrats gain about 0.4 seats on average.
- Keep the economic regions together: Republicans gain about 0.4.
- No weird shapes, no rule broken. Just a choice of which communities to count.
- Counting each community equally instead of by population cuts the first effect by two-thirds. The weighting matters too.

## 6. Why it matters: close races
*Pictures: `slide_co8_real.png`, then `slide1_swing_district.png`*

**"Colorado's 8th District is drawn almost exactly 50/50, and our community choices move it by 1–2 points."**

- Same lines in 2022 and 2024. The Democrat won by 0.7 points, then the Republican won by 0.8. The delegation went 5–3, then 4–4.
- The lines didn't change; voters shifted slightly. When a district sits that close to 50/50, a small push decides it.
- Our community choices are exactly that kind of push.
- In lopsided elections, none of this matters. In close ones, it decides seats.

## 7. Which communities? Colorado Springs
*Picture: `slide_springs_simple.png`*

**"The communities that swing seats aren't the ones that submitted the most; they're the ones sitting where a line has to go."**

- Keep the Colorado Springs communities together, and Republican El Paso County stays packed into one district. The swing district next door gets more Democratic: 4.83 vs 4.47 expected Democratic seats.
- Denver submitted over half of all resident maps, but it's so Democratic that no line inside it changes a seat.
- **There's no neutral choice.** Counting by population lets big communities steer. Counting each community equally leans slightly Republican. Even Colorado's county rule moves about half a seat on its own.

## 8. So what
**"You can't make this choice neutral, but you can make it public."**

- Commissions should say which communities they used, how much each counted, and which score they used, and show the result under other choices.
- TCP helps because its weights are a number you have to write down. "A 90% chance two neighbors share a representative" is something anyone can check.
- **Next step:** set the weights from the thousands of public comments Colorado already collected, and test them the same way.

**Closing line:** *"Preserving communities isn't neutral. The real question is whose community counts, and that should be decided in public."*

---

## Questions you might get (short answers)

- **"So is it biased?"** Every rule moves seats compared with ignoring it, even the county rule. The issue isn't bias, it's that the choice is hidden.
- **"Is TCP more neutral than split count?"** No. Nothing is neutral. TCP's advantage is that it states its weights and means something in plain English.
- **"Did the commission cheat?"** No. The real map keeps resident communities together better than about 80% of random legal maps, which is what its mandate asks. We're not saying anyone gamed it; we're showing how much room the rule leaves.
- **"Why did keeping the Springs together help Democrats? It's Republican."** Packing. Keeping it whole puts most of its Republican voters in one district, so they can't tip the swing district next door.
- **"What's the oil-and-gas 'community'?"** One polygon covering 4.4 million people, six districts' worth. No map can keep it whole, so we drop any community bigger than one district. That rule removes only this one.
- **"Does the formula matter?"** When you only pick from random maps, hardly at all once the weights are fixed. When someone actively optimizes, it matters about as much as the weights: with equal weights for both, TCP gives +0.10 seats and split count −0.06 for resident submissions.
  *Backup slide if asked: `slide3_formula.png`.*
- **"Only Colorado? Only 2020?"** Colorado congressional maps; the effect is biggest under the 2020 presidential vote, the closest race in our data. Other states are future work.
- **Don't know?** "Good question. I'd want to check the data before answering."
