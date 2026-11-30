# The talk: "Whose Community Counts?"

Matches the deck slide for slide; the same script, with the likely questions for each slide ("If asked…"), is in each slide's speaker notes. Source: `analysis/deck_notes.py`.

**The whole talk in one sentence:** *"Keep communities together" sounds neutral, but someone has to decide which communities count and how much each one matters, and in a close race that decision can pick the winner.*

**How not to ramble:** say the slide's title out loud first; it's the point of the slide. Then walk through the picture. The caption under each figure says what it shows, so you don't have to explain every number.

**Timing:** about 1 minute per slide, 14–16 minutes total. Skip the backup slides unless asked.

---

## 1. Title

Hi, I'm Jevon Lipsey. This is work with Noe Del Toro and Emma Sandusky, through MCURE.

Our question is simple: when a redistricting commission promises to "keep communities together," who decides which communities count, and does that choice change who wins?

Short answer: yes, it can. And in a close race, it can decide the seat.

## 2. Redistricting decides who represents us

Every ten years, after the census, states redraw their district lines. Those lines decide who represents us.

Good districts follow a few rules: equal population, connected, compact, fair to minority voters under the Voting Rights Act, and keeping communities and counties together.

This is Colorado's map. Since 2021 it has been drawn by an independent commission: four Democrats, four Republicans and four unaffiliated members, so no party draws its own lines.

Same lines, very different results: 5–3 Democratic in 2022, 4–4 in 2024, and 7–1 in the 2026 wave. Before this, under the old court-drawn 7-district map, it was 4–3.

That should make it fair. But even an independent commission has to make choices, and that's what we studied.

- If asked why Colorado: it has an independent commission, communities of interest are its top priority after the federal rules, and there is no official list of which communities count.

## 3. Gerrymanders no longer need strange shapes

This is what most people picture when they hear "gerrymandering": a strange shape drawn to win. This is Pennsylvania's 7th District, nicknamed "Goofy kicking Donald Duck." Pennsylvania's supreme court struck it down in 2018.

Now look at North Carolina. These districts look ordinary. But the legislators said openly that they drew this map, using past election results, to elect 10 Republicans and 3 Democrats. One of them said they only stopped at 10 because they didn't think 11 was possible.

And it worked. In 2018, Republicans won about half the votes statewide and 10 of the 13 seats.

Federal courts struck the map down in 2018. But in 2019, in Rucho v. Common Cause, the U.S. Supreme Court said federal courts can't decide partisan gerrymandering cases at all.

What finally stopped it was a North Carolina state court, using the state's own constitution. The legislature had to redraw, and in 2020 the new map elected 8 Republicans and 5 Democrats.

So federal courts are out. The rules states write for themselves, like "keep communities together," are what's left.

And with computers, you don't need strange shapes anymore. You can generate millions of normal-looking, legal maps and pick the one you like, with a good-sounding reason. "We kept communities together" is a reason almost everyone agrees with.

- If asked which case: the federal case was Common Cause v. Rucho (the League of Women Voters case was heard with it); the state case was Harper v. Lewis (2019).

## 4. Colorado must preserve communities of interest

A community of interest is a group of people with shared interests: a neighborhood, a farming region, a tribal nation. Keeping it in one district lets it speak with one voice to its representative.

Colorado's constitution tells the commission to keep these communities whole "as much as is reasonably possible."

But communities overlap, they have messy edges, and nobody agrees exactly where they are. You can't keep them all whole. In this toy state, any set of lines cuts some of them.

And the law never says which communities count, or how much each one matters. Someone has to decide that. That's the hidden choice we're looking at.

## 5. We measure preservation with TCP

To measure how well a map keeps a community together, we use Total Community Preservation, or TCP.

It answers one plain question: pick two people from the same community at random. What's the chance they end up in the same district?

Kept whole, that's 100 percent. Split down the middle, it's 50 percent. A small 90/10 trim, which equal population forces all the time, still scores 0.82.

Compare that with just counting splits: both of these count as "one split." TCP can tell a small trim from a real split, and it's easy to explain.

- If asked whether TCP is new: it's the same formula as the Simpson index (1949) and the Herfindahl–Hirschman index used in antitrust review. What's new is using it for communities and testing it on real maps.

- If asked about entropy: Shannon and square-root entropy (Becker and Gold, 2022) behave similarly; they're in the same mathematical family. TCP's advantage is the plain-English meaning.

## 6. Which plan wins depends on how communities count

Here's the catch. Two maps of the same toy state: one big community of 600,000 people and three small ones of 50,000.

Plan A keeps the big one whole and cuts the three small ones in half. Plan B does the opposite.

Which plan preserves communities better? Weight communities by population, and Plan A wins, because most people stay together. Weight every community equally, and Plan B wins, because three of the four communities stay whole. A simple split count also picks Plan B.

So "preserve communities" isn't one rule. Someone has to decide which communities count, and how much each one counts. We call that the weights.

Every preservation score has to make this choice. A split count, for example, gives every community the same weight. With TCP, the weights are a number you write down.

And that's with the list of communities already decided. There's a bigger choice that comes first: which communities are on the list at all.

## 7. Picking the communities is itself a weighting

Slide 6 assumed we already knew which communities to protect. In real life, someone has to pick them first. These lists all come from Colorado's own process: in 2021 the state collected community maps from the public and from state agencies on its redistricting portal. We sorted them into five lists, each from one kind of source:

maps drawn by residents, library and park districts, disadvantaged communities and tribal lands, economic regions like oil and gas fields and ski areas, and everything combined.

Each is a reasonable answer to "which communities should we keep together?" And picking a list is a weighting too: a community on the list counts, and a community left off counts for zero. So the question is: does the list you pick change who wins?

Keep an eye on two of these maps: the green one, communities residents drew themselves, and the purple one, economic regions like oil and gas fields and ski areas. Those are the two we'll compare for the rest of the talk.

- If asked why five lists and not the summer's eight: four of the eight were near-duplicates, so we rebuilt them so each list comes from one kind of source.

- If asked whether the economic result is just the giant oil and gas polygon (the Denver Basin, 4.4 million people, about 90 percent of that list's population): it's part of the story, not all of it. Dropping every community bigger than one district removes only that polygon. The economic effect halves, from −0.42 to −0.20 seats, but still leans Republican, and the gap with the resident list is still about 0.6 seats. (Backup: communities too big to keep whole.)

If asked why oil and gas fields or ski areas count as communities: people live and work there, and decisions about energy, public lands and tourism shape their daily lives together. Colorado's own definition of a community of interest includes shared economic and industry interests that federal policy can affect, and most ski areas sit on federal Forest Service land. These layers also came from the state's own redistricting portal. Whether they should count is exactly the kind of choice we're saying should be made in public.

## 8. We compared 1.2 million legal maps

Here's the experiment.

There are far too many legal maps to list, so we sample them. The program starts from a legal map, picks two neighboring districts, merges them, and splits that area a new way. Then it repeats, hundreds of thousands of times.

Each new map depends only on the current one, with no memory of how it got there. That's what makes it a Markov chain. Because each map is only a small change from the last, you need a lot of steps to get a lot of genuinely different maps, which is why each run is 750,000 steps.

Run it long enough, and how often each outcome shows up, say five Democratic seats, settles down. That share is our estimate of the odds. That's the Monte Carlo part: estimating odds by random sampling, like rolling dice many times.

Every map follows the rules: equal population, connected districts, and few county splits, like the real map. Altogether we have 1.2 million legal maps.

For each community list, we keep the 1 percent of maps that keep those communities together best, and count how many seats each party would win, using the 2020 presidential vote.

[Play the video.] This is the program at work. Every frame is a new legal map. Here it's nudged toward keeping each list together. The line at the bottom is the running average of Democratic seats: resident communities in green, economic regions in purple, typical maps as the dashed line.

No one is drawing a gerrymander here. We're just choosing, from a pile of legal maps, the ones that best "preserve communities."

- If asked why the line jumps at first: it's a running average. Early on it averages only a few maps, so each new one moves it a lot; after hundreds of thousands, one more barely moves it. We also throw away the first 10,000 steps as warm-up.

- If asked why green starts high and purple low: each run starts from its own random map (6 and 5 Democratic seats). That's the starting point, not the result. What matters is where they settle: 4.95 vs 4.48, with typical maps at 4.69. A second run of each, from a different start, lands within 0.03 seats of the same place.

- If asked why the video says 4.95 but the results say +0.24: the video is one run; the results average two runs per list (4.93).

- If asked whether 750,000 steps is enough: the averages flatten out, separate runs agree within 0.03 seats, and keeping every 10th map instead of every 100th changed results by at most 0.015 seats.

- If asked whether it picks every legal map equally: not exactly. This method, called ReCom, favors compact maps, which is standard in the field. It's the same yardstick for every list, so the comparisons are fair.

(Say "merge and re-split," not "flip": flip chains move one precinct at a time; ours moves whole districts.)

## 9. Which communities count shifts the delegation

This is the main result. Each bar compares the best-preserving maps for one list with all 1.2 million legal maps.

Keep the communities residents drew together, and Democrats gain about four-tenths of a seat on average. Keep the economic regions together, and Republicans gain about the same.

What that means in practice: across all legal maps, 4–4 versus 5–3 is close to a coin flip, 41 versus 48 percent. Pick the resident list, and Democrats win five or more seats in 90 percent of maps. Pick the economic list, and it's 4–4 in 75 percent.

The rules and the pile of legal maps are the same, and none of these maps has a strange shape. Only the list of communities changed.

And look at the second bar: the same resident communities, but counting each community equally instead of by population. The effect drops by two-thirds. How much each community counts matters too.

- If asked whether it's just TCP: no. Under every score we tried, resident communities favor Democrats more than the economic layers, by a quarter of a seat to more than three-quarters. (Backup: every metric.)

- If asked whether 4–4 (like 2024) is unusual: no. Across all legal maps, Democrats average 4.69 seats, but that's an average: 5–3 happens in 48% of maps and 4–4 in 41%. It's close to a coin flip, which is why the community choice matters: it tips the coin.

If asked about the Denver Basin: dropping communities bigger than one district halves the economic effect, to −0.20. (Backup.)

## 10. Colorado's 8th District is a coin flip

Why does a fraction of a seat matter? Because of districts like this one.

This is Colorado's real map, the same lines in 2022 and 2024. Democrats won about the same share of the statewide House vote both years: 55 and 54 percent.

But the 8th District is drawn so close to 50/50 that it flipped by less than a point each time: a Democrat by 0.7, then a Republican by 0.8. The delegation went from 5–3 to 4–4.

The lines didn't change; voters shifted a little. When a district sits that close to the line, small things decide it. In the 2026 wave, the Democrat won it by about 15, and the delegation went 7–1.

- If asked how a district that voted 52 percent for Biden elected a Republican: House races aren't presidential races. Candidates, turnout and ticket-splitting all differ, and 2024 was a better year for Republicans.

## 11. Community choices move the swing district

In our maps, the district that decides between 4–4 and 5–3 is the fourth most Republican of the eight. On the real map, that's the 8th.

On a typical legal map it sits at 50.8 percent Democratic: a toss-up.

Keep the resident communities together and it moves to 51.9. Keep the economic regions together and it drops to 49.5, across the line.

So the choice of communities moves this district by one to two points, which is exactly the margin these races are decided by.

- If asked whether it's only 2020: the size depends on the election. It's biggest when a district sits near 50 percent, which is the 2020 presidential vote in our data. In lopsided elections these choices barely move seats. (Backup: close elections.)

## 12. Colorado Springs, not Denver, swings seats

Which communities drive this? We checked every community: do maps that keep it whole win different seats than maps that split it? The biggest effect by far is Colorado Springs.

Here's why. Every district needs the same number of people, about 722,000, and most Coloradans live in one long strip from Pueblo up to Fort Collins. El Paso County, which is Colorado Springs, has 730,000 people: almost exactly one district.

Look at Map A. Colorado Springs is kept whole, so it fills one district by itself, the red one: a safe Republican seat with the Springs' Republican voters packed inside. The rest of the map gets built from what's left, and the toss-up district, in gold, pairs the Douglas County suburbs with Jefferson County. It's 52.8 percent Democratic, so a Democrat wins it: 5 Democratic seats.

Now Map B. Colorado Springs is split among three districts, the three reds, so its Republicans are cracked. One piece joins Douglas County and makes that district safely Republican. Those neighbors now have too many people, so they pass some to the next district, and so on up the Front Range, like dominoes. When it settles, the toss-up district is up north in Larimer and Weld, at 49.9 percent. A Republican wins it: 4 Democratic seats.

These are just two maps, but the pattern holds across all of them: Democrats win five or more seats in 69 percent of maps that keep the Springs whole, and 40 percent of maps that split it.

So the Springs aren't in the swing district. They're the first domino. Keeping them whole packs Republicans; splitting them cracks them.

Meanwhile Denver sent more than half of the community maps residents drew, but Denver is so Democratic that no line inside it changes a winner. What matters is where a community sits, more than how many people spoke up for it.

- If asked why the Springs and not other communities: it's exactly district-sized, so whole versus split is a clean switch; it's big and Republican, so a split moves a lot of Republican voters; most other communities are small, so splitting one moves only a few thousand people.

- If asked whether keeping the Springs together causes this: it's a pattern across random legal maps, not proof of cause. But the mechanism, packing, is the same one we see with the Denver Basin.

## 13. There is no neutral choice

So is there a neutral option? We looked, and we couldn't find one.

Count communities by population, and a few big ones steer the map. In Colorado the biggest communities are suburbs: around Colorado Springs, in Douglas County, in Weld County. Keeping them whole packs Republican-leaning voters together, which helps Democrats.

Count every community equally, and hundreds of small neighborhoods count just as much as those suburbs. Most of them are in Democratic areas like Denver. Keeping those whole packs Democrats together, and maps lean slightly Republican in almost every election.

That's our explanation, and it matches a known pattern (Chen and Rodden, 2013): Democrats are concentrated in cities, so rules that reward keeping small local areas together tend to pack them.

Even Colorado's county rule moves the expected delegation by about half a seat on its own.

And keeping a huge community whole packs its voters. The oil and gas region in our data holds 4.4 million people, six districts' worth. No map can keep it whole, so we drop any community bigger than one district.

So the goal isn't a perfectly neutral rule, because there isn't one. It's a rule whose choices are written down.

- If asked "so is it biased?": every rule moves seats compared with ignoring it, even the county rule. Our concern is that this choice usually isn't stated.

- If asked whether TCP is more neutral than split count: no; nothing is neutral. TCP's advantage is that it states its weights and means something in plain English.

## 14. Takeaways

Three things to remember.

One: "preserve communities" hides choices: which communities count, and how much each one counts. Both move seats, and when someone actively optimizes a score, even the choice of score matters.

Two: these choices matter most in close races, which are the ones that decide control.

Three: since no choice is neutral, it should at least be made in public. Commissions should say which communities and weights they used, and show the results under alternatives. That's why we like TCP: its weights are a number you have to write down, and it means something in plain English.

Remember North Carolina: federal courts are out, so state rules like this one are the guardrail. They should be written in public.

Our next step is to set those weights from the thousands of public comments Colorado already collected.

And we want to repeat this for the state legislature. A congressional district has about 720,000 people, so most small communities stay whole no matter what. A state House district has about 89,000, so that's where neighborhood-sized communities actually get split, and where these choices matter most.

## 14b. The takeaway (statement slide, added in Google Slides)

Pause here and say it slowly. This is the line people should leave with.

People want to be represented accurately. "Keep communities together" sounds like it delivers that, but it hides levers that can swing seats: which communities count, and how much each one counts.

Those choices should be made on purpose and in public, before they quietly tip the scales.

## 15. Thank you

Preserving communities isn't neutral. The question is whose community counts, and that should be decided in public.

Thank you. Happy to take questions.

- If asked whether the commission cheated: no. The real map keeps resident communities together better than about 80 percent of random legal maps, which is what its mandate asks. We're not saying anyone gamed it; we're showing how much room the rule leaves.

- If asked "only Colorado?": yes, Colorado congressional maps. Other states and the state legislature are next.

## 18. Backup: does the formula matter?

- If asked whether TCP versus split count matters: when you only pick from random maps, hardly at all once the weights are fixed. When someone actively steers toward a score, the formula matters about as much as the weights: for resident communities, switching weights moves +0.24 to +0.10, and switching formula moves +0.10 to −0.06. Split count leans Republican in every collection.

## 19. Backup: is it true for every metric?

- If asked whether the resident-versus-economic result depends on TCP: when choosing from random maps, resident communities favor Democrats more than the economic layers under every score we tried. The gap ranges from 0.28 seats (split count) to 0.83 (TCP). When a map is steered toward split count, the gap disappears.

## 20. Backup: close elections

- If asked whether this is just 2020: the size depends on the election. The swing is big only when about one district sits near 50 percent, which is the 2020 presidential vote in our data. In lopsided elections the community choice barely moves seats.

## 21. Backup: communities too big to keep whole

- If asked about the oil and gas community: it's one polygon with 4.4 million people, six districts' worth. No map can keep it whole. We drop any community bigger than one district, a rule applied to every list, and it removes only this one. That halves the economic effect: −0.42 to −0.20 when choosing, −0.22 to −0.10 when steering.

---

## All questions in one place (short answers)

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
