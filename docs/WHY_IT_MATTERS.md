# Why this matters (draft prose for the talk and the paper's introduction)

## The big idea

People picture gerrymandering as a district shaped like a salamander. That picture is out of date. A computer can now generate millions of legal maps in an afternoon, every one of them compact, contiguous, population-balanced, and respectful of county lines. A mapmaker doesn't need to draw a strange shape to gain an advantage. They only need to choose, from a huge pile of reasonable-looking maps, the one that happens to favor their side, and then justify the choice with a criterion that sounds neutral.

"Preserving communities of interest" is an ideal justification, because the law never says what a community is. We show how much room that leaves. Picking, from 1.18 million legal Colorado maps, the ones that best preserve one defensible list of communities rather than another moves the expected congressional delegation by 0.83 seats, nearly one seat out of eight. That's more than the effect of preserving counties at all. No odd shapes, no rule broken: just a choice of which communities to count.

## No rule is neutral

Every redistricting rule changes outcomes compared with ignoring it, including rules everyone accepts:
- Colorado's county-preservation practice alone moves the expected delegation by about half a seat.
- Keeping a large community together in one district concentrates its voters there, which is mechanically the same as packing. Our largest example, the Denver Basin oil and gas region (4.4 million people, 60% Democratic), lowers expected Democratic seats when it's preserved.
- Weighting every community equally sounds neutral. In our data it leans slightly Republican in nearly every election.
- Weighting communities by population sounds neutral too. In practice it hands the score to a few very large communities, and the outcome moves in whichever direction those communities point.

The honest goal isn't a neutral rule; there isn't one. It's a rule whose choices are stated, so the public can see them and argue about them.

## The metric debate, and what it misses

Researchers have proposed several ways to measure how well a plan keeps communities together:
- **Counting:** how many communities are split, and into how many pieces (fragments).
- **Information theory** (Shannon entropy, square-root entropy): how scattered a community is, in "bits". These scores were developed mainly for counties, which don't overlap and have clean boundaries.
- **Concentration measures** (effective splits, TCP).

Becker and Gold (2022) showed that criteria like these can be gamed. Most of the debate since has been about which formula is best.

Our results suggest the formula matters less than that debate implies when maps are chosen from random legal maps, and that something else matters at least as much:
- Shannon entropy, square-root entropy, effective splits and TCP belong to one mathematical family. They differ only in how harshly they treat small fragments.
- When the weights are held fixed, they pick nearly the same best maps: within 0.07 seats when choosing from random maps.
- What moves outcomes is the weighting: how much each community counts. Equal weights vs population weights changes the result by 0.28 seats for the same communities.
- The exception is active optimization: when a mapmaker steers toward a score, the formula matters about as much as the weights (equal-weight TCP +0.10 seats vs split count −0.06, same communities).

Most metrics hide this choice. Split count and the entropies weight every community equally by construction; that's a decision nobody made out loud.

## Why TCP

TCP is the probability that two randomly chosen members of a community live in the same district. Its advantages are about transparency, not neutrality:
1. **Plain meaning.** "There's a 90% chance two members of this neighborhood share a representative" needs no training. "This neighborhood has 0.47 bits of entropy" does.
2. **Graded, and forgiving of nibbles.** Equal population forces small trims everywhere. A 95/5 trim scores 0.90 under TCP, while split count treats it the same as cutting the community in half. Communities of interest, unlike counties, overlap and have irregular edges, so small nibbles are unavoidable. A metric that punishes them heavily rewards the wrong maps.
3. **Weights are a stated input with a meaning.** Weighted TCP is still a probability (pick a community according to its weight, then two of its members). That turns the weighting into a number a commission has to write down and defend.
4. **It's an established formula.** TCP is the Simpson index (1949), the same formula as the Herfindahl–Hirschman Index used in U.S. antitrust review. It's not an exotic invention.

## Why now

- **Colorado's maps were just fought over.** In 2026 the Colorado Supreme Court blocked a ballot measure to pause the independent commission and redraw the map mid-decade, and voters rejected a counter-amendment (Amendment 86, about 47% yes, needing 55%). The commission's 2021 map stands, and the next redraw is in 2031. The rules for that redraw will be written in the next few years.
- **Close seats are decided by these choices.** Colorado's 8th District, drawn by the commission in 2021, was won by under a point in 2022 and again in 2024. Our analysis shows that community-preservation choices move a district like this by 1–2 points.
- **Redistricting is being contested nationally.** Several states redrew or tried to redraw their maps mid-decade in 2025–26. Independent commissions are where criteria like "communities of interest" carry the most weight, which makes their definitions matter more.
- **The data now exist.** Colorado collected thousands of public comments and resident-drawn community maps in 2021. Those comments are the natural source for principled weights, and that's our next step.

## What we can and can't say

We can say:
- The definition of "community" and the weights move seats.
- The effect is largest when districts are close.
- The common metrics differ mostly in their implicit weights.
- A stated rule handles communities too big to keep whole.

We can't say yet:
- What the right weights are.
- Which kinds of communities (neighborhoods, ethnic communities, economic regions) drive the effect; the community-level analysis is under way.
- Whether these results hold for other states or for state legislative maps.

**The direct next step:** weights derived from Colorado's 2021 public testimony, tested the same way.

*Check before publishing: the 2026 ballot facts, CO-8 margins, and the national mid-decade redistricting examples. They come from news reports.*
