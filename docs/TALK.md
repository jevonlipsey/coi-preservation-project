# The talk: "Whose Community Counts?"

Matches `figures/deck/whose_community_counts.pptx` slide for slide; the same script is in each slide's speaker notes.

**The whole talk in one sentence:** *"Keep communities together" sounds neutral, but someone has to decide which communities count and how much each one matters, and in a close race that decision can pick the winner.*

**How not to ramble:** say the slide's title out loud first; it's the point of the slide. Then walk through the picture. The caption under each figure says what it shows, so you don't have to explain every number.

**Timing:** about 1 minute per slide, 14–16 minutes total. Skip the backup slides unless asked.

---

## 1. Title

Hi, I'm ___. This is work with Noe Del Toro and Emma Sandusky.

Our question is simple: when a redistricting commission promises to "keep communities together," who decides which communities count, and does that choice change who wins?

## 2. Redistricting decides who represents us

Every ten years, states redraw their district lines, and those lines decide who represents us.

Good districts follow a few rules: equal population, connected, compact, the Voting Rights Act, and keeping communities and counties together.

This is Colorado's map. Since 2021 it has been drawn by an independent commission: four Democrats, four Republicans and four unaffiliated members, so no party draws its own lines.

That should make it fair. But even an independent commission has to make choices, and that's what we studied.

## 3. Gerrymanders no longer need strange shapes

This is what most people picture when they hear "gerrymandering": a strange shape drawn to win. Pennsylvania's courts struck this one down.

Now look at North Carolina. The districts look ordinary. But the legislators said openly that they drew this map, using past election results, to elect 10 Republicans and 3 Democrats. In 2018 Republicans won about half the votes and 10 of the 13 seats.

Federal courts tried to strike it down, but in 2019 the U.S. Supreme Court said federal courts can't decide partisan gerrymandering cases. What stopped it was a North Carolina state court, using the state's own constitution. The redrawn map elected 8 Republicans and 5 Democrats in 2020.

So the rules states write for themselves, like "keep communities together," are what's left.

And with computers, you don't need strange shapes. You can generate millions of normal-looking, legal maps and pick the one you like, with a good-sounding reason. "We kept communities together" is one of the best-sounding reasons there is.

## 4. Colorado must preserve communities of interest

A community of interest is a group of people with shared interests, like a neighborhood, a farming region, or a tribal nation. Keeping it in one district lets it speak with one voice.

Colorado's constitution tells its independent commission to keep these communities whole "as much as is reasonably possible."

But communities overlap, they have messy edges, and you can't keep them all whole. In this toy state, any set of lines cuts some of them.

And the law never says which communities count, or how much each one matters. Someone has to decide that.

## 5. We measure preservation with TCP

To measure how well a map keeps a community together, we use Total Community Preservation, or TCP.

It answers one plain question: pick two people from the same community at random. What's the chance they end up in the same district?

If the community is kept whole, that's 100 percent. Split down the middle, it's 50 percent. A small 90/10 trim, which equal population forces all the time, still scores 0.82.

Compare that to just counting splits: both of these count as "one split." TCP can tell a nibble from a cut, and you can explain it to anyone.

## 6. Which plan wins depends on how communities count

Here's the catch. Two maps of the same toy state: one big community and three small ones.

Plan A keeps the big one whole and cuts the three small ones. Plan B does the opposite.

Which map preserves communities better? If each person counts the same, Plan A. If each community counts the same, Plan B. The split count also picks Plan B.

So "preserve communities" isn't one rule. Someone has to decide which communities count and how much each one counts. TCP makes that a number you have to write down. Most scores hide it.

## 7. We tested five real lists of communities

We didn't make these up. In 2021 Colorado collected community maps from the public and from state agencies. We sorted them into five lists, each from one kind of source:

maps drawn by residents, library and park districts, disadvantaged communities and tribal lands, economic regions like oil and gas and ski areas, and everything combined.

Each is a reasonable answer to "which communities should we keep together?" The question is whether the answer you pick changes the outcome.

## 8. We compared 1.18 million legal maps

Here's the experiment.

We used a computer program to generate random Colorado congressional maps. Each step makes a small random change, and every map follows the rules: equal population, connected districts, and few county splits, like the real map.

That gave us 1.18 million legal maps, a picture of all the maps a commission could reasonably draw.

For each community list, we keep the 1 percent of maps that keep those communities together best, and count how many seats each party would win, using the 2020 presidential vote.

No one is drawing a gerrymander here. We're just choosing, from a pile of legal maps, the ones that best "preserve communities."

[Play the video: you can watch the program draw map after map. The line at the bottom is the running average of Democratic seats, and the two lists pull it apart.]

**If you want to name the method (about 20 seconds, while the video plays):** "There are far too many legal maps to list, so we sample them. The program starts from a legal map, makes a small random change (merge two neighboring districts and split them a new way), and repeats. That's a Markov chain. Each map is only a small change from the last, so you need a lot of steps to get a lot of genuinely different maps; that's why we run 750,000. Run it long enough, and the share of maps with, say, five Democratic seats stops changing. That share is our estimate of the odds. That's the Monte Carlo part: estimating odds by random sampling, like rolling dice many times."

## 9. Which communities count shifts the delegation

This is the main result. Each bar compares the best-preserving maps for one list with all legal maps.

Keep the communities residents drew together, and Democrats gain about four-tenths of a seat. Keep the economic regions together, and Republicans gain about the same.

What that means in practice: across all legal maps, 4–4 versus 5–3 is close to a coin flip. Pick the resident list and Democrats win five or more seats in 90 percent of maps. Pick the economic list and it's 4–4 in 75 percent.

Same rules, same pile of legal maps, no weird shapes. Just a different answer to "which communities?"

And look at the second bar: same resident communities, but counting each community equally instead of by population. The effect drops by two-thirds. How much each community counts matters too.

## 10. Colorado's 8th District is a coin flip

Why does a fraction of a seat matter? Because of districts like this one.

This is Colorado's real map, the same lines in 2022 and 2024. Democrats won about the same share statewide both years.

But the 8th District is drawn so close to 50/50 that it flipped by less than a point each time: a Democrat by 0.7, then a Republican by 0.8. The delegation went from 5–3 to 4–4.

The lines didn't change; voters shifted a little. When a district sits that close to the line, small things decide it.

## 11. Community choices move the swing district

In our maps, the district that decides between 4–4 and 5–3 is the fourth most Republican of the eight. On the real map, that's the 8th.

On a typical legal map it sits at 50.8 percent Democratic: a toss-up.

Keep the resident communities together and it moves to 51.9. Keep the economic regions together and it drops to 49.5, across the line.

So the choice of communities moves this district by one to two points, which is exactly the margin these races are decided by.

## 12. Colorado Springs, not Denver, swings seats

Which communities drive this? We checked every community: do maps that keep it whole win different seats than maps that split it? The biggest effect by far is Colorado Springs.

Here's why. Every district needs the same number of people, and most Coloradans live in one long strip from Pueblo up to Fort Collins. El Paso County, which is Colorado Springs, has almost exactly one district's worth of people.

Keep it whole, and it fills one district by itself: a safe Republican seat, with all of the Springs' Republican voters inside it. The other districts get built from what's left, and the toss-up district ends up 51 percent Democratic. Democrats win five or more seats in 69 percent of these maps.

Split it, and about a third of El Paso has to go into a neighboring district. That district now has too many people, so it gives some away to the next one, and so on up the Front Range, like dominoes. When it settles, the toss-up district is a different mix, usually up north in Weld and Larimer, and a point more Republican. Democrats win five or more seats in only 40 percent of these maps.

So the Springs aren't in the swing district. They're the first domino.

Meanwhile Denver sent more than half of the community maps residents drew, but Denver is so Democratic that no line inside it changes a winner. It's not who speaks up the most; it's where a community sits.

## 13. There is no neutral choice

So can we just pick the neutral option? We looked, and there isn't one.

Count communities by population, and a few big ones steer the map. In Colorado the biggest communities are suburbs, around Colorado Springs, in Douglas County, in Weld County. Keeping them whole packs Republican-leaning voters together, which helps Democrats.

Count every community equally, and hundreds of small neighborhoods count just as much as those suburbs. Most of them are in Democratic areas like Denver. Keeping those whole packs Democrats together, and maps lean slightly Republican in almost every election.

That's our explanation, and it matches a known pattern: Democrats are concentrated in cities, so rules that reward keeping small local areas together tend to pack them.

Even Colorado's county rule moves the expected delegation by about half a seat on its own.

And keeping a huge community whole packs its voters. The oil and gas region in our data holds 4.4 million people. No map can keep it whole, so we drop any community bigger than one district.

The honest goal isn't a neutral rule. It's a stated one.

## 14. Takeaways

Three things to remember.

One: "preserve communities" hides choices: which communities count, and how much each one counts. Both move seats, and when someone actively optimizes a score, even the choice of score matters.

Two: these choices matter most in close races, which are the ones that decide control.

Three: you can't make the choice neutral, but you can make it public. Commissions should say which communities and weights they used, and show the results under alternatives. That's why we like TCP: its weights are a number you have to write down, and it means something in plain English.

Our next step is to set those weights from the thousands of public comments Colorado already collected.

And we want to repeat this for the state legislature. A congressional district has 720,000 people, so most small communities stay whole no matter what. A state House district has about 89,000, so that's where neighborhood-sized communities actually get split, and where these choices bite hardest.

## 15. Thank you

Preserving communities isn't neutral. The real question is whose community counts, and that should be decided in public. Thank you, happy to take questions.

## 18. Backup: does the formula matter?

If asked whether TCP versus split count matters: when you only pick from random maps, hardly at all once the weights are fixed. When someone actively steers toward a score, the formula matters about as much as the weights. Split count leans Republican in every collection.

## 19. Backup: is it true for every metric?

If asked whether the resident-versus-economic result depends on TCP: when choosing from random maps, resident communities favor Democrats more than the economic layers under every score we tried. The size of the gap depends on the score, from about a quarter of a seat to more than three-quarters. When a map is steered toward split count, the gap disappears.

## 20. Backup: close elections

If asked whether this is just 2020: the size depends on the election. The swing is big only when a district sits near 50 percent, which is the 2020 presidential vote in our data.

## 21. Backup: communities too big to keep whole

If asked about the oil and gas community: it's one polygon with 4.4 million people, six districts' worth. No map can keep it whole. We drop any community bigger than one district, a rule applied to every list, and it removes only this one.

---

## Questions you might get (short answers)

- **"So is it biased?"** Every rule moves seats compared with ignoring it, even the county rule. The issue isn't bias, it's that the choice is hidden.
- **"Is TCP more neutral than split count?"** No. Nothing is neutral. TCP's advantage is that it states its weights and means something in plain English.
- **"If CO-8 is north of Denver, how can Colorado Springs matter?"** El Paso County has almost exactly one district's worth of people. Keep it whole and it fills one safe Republican district. Split it, and about a third of it spills into a neighbor, which shifts the lines all the way up the Front Range, and the toss-up district comes out a point more Republican. The Springs are the first domino, not the swing district. Why the Springs and not others: it's exactly district-sized, so whole vs split is a clean switch; it's big and Republican, so a split moves a lot of Republican voters; Denver is big too, but so Democratic that every district it touches stays safe. *(Slide 12.)*
- **"Why do population weights help Democrats and equal weights lean Republican?"** Our explanation: the biggest communities are suburbs (Colorado Springs, Douglas County, Weld County). Population weights reward keeping those whole, which packs Republican-leaning voters. Equal weights give hundreds of small, mostly Democratic neighborhoods (half of the small resident communities are in Denver) as much say, and keeping those whole packs Democrats. It fits a known pattern: Democrats are concentrated in cities, so rules that keep small local areas together tend to pack them (Chen and Rodden, 2013). We see it in the data, but it's an explanation, not a proof.
- **"Is resident vs economic true for every metric?"** When choosing from random maps, yes: resident communities favor Democrats more under every score we tried, by 0.28 to 0.83 seats. When steering toward split count, the gap disappears. *(Backup: every metric.)*
- **"Why does the video's line jump around at first and then flatten?"** It's a running average. Early on it averages only a few maps, so each new map moves it a lot; after hundreds of thousands, one more barely moves it. Each step also changes only two districts, so the seat count changes on only about 3% of steps. We throw away the first 10,000 steps as warm-up.
- **"Why does resident start high and economic low?"** Each chain starts from its own random map: the resident chain's first map happened to have 6 Democratic seats, the economic chain's had 5. That's the starting point, not the result. What matters is where the lines settle (4.95 vs 4.48, with typical maps at 4.69), and a second run of each from a different start lands within 0.03 seats of the same place.
- **"The video says 4.95, but your result says +0.24?"** The video is one run; the results average two runs per collection (4.93 for resident).
- **"How do you know 750,000 steps is enough?"** The running averages flatten out, and separate runs from different starting maps agree within 0.03 seats. Keeping every 10th map instead of every 100th changed results by at most 0.015 seats.
- **"Does it pick every legal map equally?"** Not exactly; this method (ReCom) favors compact maps, which is standard in the field. It's the same yardstick for every community list, so the comparisons are fair.
- **"Did the commission cheat?"** No. The real map keeps resident communities together better than about 80% of random legal maps, which is what its mandate asks. We're not saying anyone gamed it; we're showing how much room the rule leaves.
- **"Why did keeping the Springs together help Democrats? It's Republican."** Packing. Keeping it whole puts most of its Republican voters in one district, so they can't tip the swing district next door.
- **"What's the oil-and-gas 'community'?"** One polygon covering 4.4 million people, six districts' worth. No map can keep it whole, so we drop any community bigger than one district. That rule removes only this one. *(Backup slide: communities too big to keep whole.)*
- **"Does the formula matter?"** When you only pick from random maps, hardly at all once the weights are fixed. When someone actively optimizes, it matters about as much as the weights: with equal weights for both, TCP gives +0.10 seats and split count −0.06 for resident submissions.
  *Backup slide if asked: `slide3_formula.png`.*
- **"Only Colorado? Only 2020?"** Colorado congressional maps; the effect is biggest under the 2020 presidential vote, the closest race in our data. Other states are future work. *(Backup slide: close elections.)*
- **Don't know?** "Good question. I'd want to check the data before answering."
