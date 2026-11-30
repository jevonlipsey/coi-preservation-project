"""Build the talk deck (figures/deck/whose_community_counts.pptx) in the look of the summer deck:
cream background, Vidaloka titles, Montserrat body, thin dark rules. Speaker notes hold the script.
Import into Google Slides by dragging the .pptx into Drive and opening it with Google Slides.

usage (repo root): python analysis/make_deck.py   (needs python-pptx, pillow)
old-deck images are read from figures/deck/old/ (cropped from the summer deck PDF)
"""
import os, math
from PIL import Image, ImageOps
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

OUT = 'figures/deck'
OLD = f'{OUT}/old'
CROP = f'{OUT}/cropped'
SL = 'figures/slides'
W, H = 10.0, 5.625
BG, INK, INK2, RULE = RGBColor(0xF5, 0xF2, 0xEE), RGBColor(0x1C, 0x1A, 0x19), RGBColor(0x5E, 0x57, 0x52), RGBColor(0x3D, 0x36, 0x33)
TITLE_FONT, BODY_FONT = 'Vidaloka', 'Montserrat'


def crop_fig(name, skip_blocks=2):
    """Drop a figure's own title and subtitle (the slide title replaces them) and trim white margins."""
    os.makedirs(CROP, exist_ok=True)
    out = f'{CROP}/{name}.png'
    src = f'figures/{name}.png' if name.startswith('fig') else f'{SL}/{name}.png'
    im = Image.open(src).convert('RGB')
    g = ImageOps.grayscale(im)
    w, h = g.size
    px = g.load()
    ink = [any(px[x, y] < 200 for x in range(0, w, 3)) for y in range(h)]
    blocks, y = [], 0
    while y < h:
        if ink[y]:
            y0 = y
            while y < h and ink[y]:
                y += 1
            blocks.append((y0, y))
        y += 1
    top = blocks[skip_blocks - 1][1] + 1 if len(blocks) > skip_blocks else 0
    body = im.crop((0, top, w, h))
    bbox = ImageOps.invert(ImageOps.grayscale(body)).point(lambda v: 255 if v > 30 else 0).getbbox()
    m = 25
    body = body.crop((max(bbox[0] - m, 0), max(bbox[1] - m, 0), min(bbox[2] + m, body.width), min(bbox[3] + m, body.height)))
    body.save(out)
    return out


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]


def rules(s):
    for y in (0.42, 5.2):
        ln = s.shapes.add_connector(1, Inches(0), Inches(y), Inches(W), Inches(y))
        ln.line.color.rgb = RULE; ln.line.width = Pt(1.75)


def curve(s, x0, y0, x1, y1, n=40):
    """A soft S-curve like the summer deck's corner flourishes."""
    pts = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * (0.5 - 0.5 * math.cos(math.pi * t))) for t in [i / n for i in range(n + 1)]]
    fb = s.shapes.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), scale=1.0)
    fb.add_line_segments([(Inches(x), Inches(y)) for x, y in pts[1:]], close=False)
    shp = fb.convert_to_shape()
    shp.fill.background(); shp.line.color.rgb = RULE; shp.line.width = Pt(1.75)


def text(s, x, y, w, h, runs, size=16, font=BODY_FONT, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         bullets=False, space=6, line=1.15):
    """runs: list of paragraphs; each paragraph is a str or a list of (text, bold) pieces."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space); p.line_spacing = line
        pieces = [(para, False)] if isinstance(para, str) else para
        if bullets:
            pieces = [('•  ', False)] + list(pieces)
        for t, b in pieces:
            r = p.add_run(); r.text = t
            r.font.name = font; r.font.size = Pt(size); r.font.bold = b; r.font.color.rgb = color
    return tb


def new_slide(title=None, notes=''):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    rules(s)
    if title:
        text(s, 0.6, 0.55, 8.8, 0.62, [title], size=24, font=TITLE_FONT, anchor=MSO_ANCHOR.MIDDLE)
    s.notes_slide.notes_text_frame.text = notes.strip()
    return s


def picture(s, path, x, y, w=None, h=None):
    """Place an image inside the box (x, y, w, h), keeping its aspect ratio, centered horizontally."""
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    return s.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y), Inches(pw), Inches(ph)), ph


def fig_slide(title, fig, caption, notes, box_h=None):
    """Figure under the title, caption under the figure; the figure shrinks so the caption never crosses the bottom rule."""
    s = new_slide(title, notes)
    path = crop_fig(fig)
    lines = math.ceil(len(caption) / 82)
    cap_h = lines * 11.5 * 1.25 / 72 + 0.1
    box_h = box_h or (5.08 - 1.3 - 0.1 - cap_h)
    _, ph = picture(s, path, 0.6, 1.3, 8.8, box_h)
    text(s, 0.9, 1.3 + ph + 0.08, 8.2, cap_h, [caption], size=11.5, color=INK2, align=PP_ALIGN.CENTER)
    return s


# ---------------------------------------------------------------- slides
# 1 title
s = new_slide(notes="""
Hi, I'm ___. This is work with Noe Del Toro and Emma Sandusky.
Our question is simple: when a redistricting commission promises to "keep communities together," who decides which communities count, and does that choice change who wins?
""")
curve(s, 0, 1.55, 2.6, 0.0); curve(s, 7.4, 5.62, 10, 4.3)
text(s, 0.8, 1.45, 8.4, 1.0, ['Whose Community Counts?'], size=44, font=TITLE_FONT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.8, 2.5, 8.4, 0.5, ['Community preservation in Colorado redistricting'], size=18, color=INK2, align=PP_ALIGN.CENTER)
text(s, 0.8, 3.55, 8.4, 0.4, ['Noe Del Toro, Jevon Lipsey, Emma Sandusky'], size=15, align=PP_ALIGN.CENTER)
text(s, 0.8, 3.95, 8.4, 0.4, ['MCURE 2026'], size=12, color=INK2, align=PP_ALIGN.CENTER)

# 2 redistricting
s = new_slide('Redistricting decides who represents us', """
Every ten years, states redraw their district lines, and those lines decide who represents us.
Good districts follow a few rules: equal population, connected, compact, the Voting Rights Act, and keeping communities and counties together.
This is Colorado's map. Since 2021 it has been drawn by an independent commission: four Democrats, four Republicans and four unaffiliated members, so no party draws its own lines.
That should make it fair. But even an independent commission has to make choices, and that's what we studied.
""")
text(s, 0.6, 1.4, 4.6, 3.6, [
    'Districts are supposed to be:',
    [('Equal in population', False)], [('Connected (contiguous)', False)], [('Compact', False)],
    [('Fair to minority voters (VRA)', False)],
    [('Respectful of ', False), ('communities of interest', True), (' and counties', False)]],
    size=15, space=7)
for p in list(s.shapes[-1].text_frame.paragraphs)[1:]:
    p.runs[0].text = '•  ' + p.runs[0].text
_, ph = picture(s, f'{OLD}/enacted.png', 5.4, 1.35, 4.0, 2.9)
text(s, 5.4, 1.35 + ph + 0.08, 4.0, 0.8, ["Colorado's congressional map, drawn in 2021 by an independent commission of 4 Democrats, 4 Republicans and 4 unaffiliated members."],
     size=11, color=INK2, align=PP_ALIGN.CENTER)

# 3 then vs now
s = new_slide('Gerrymanders no longer need strange shapes', """
This is what most people picture when they hear "gerrymandering": a strange shape drawn to win. Pennsylvania's courts struck this one down.
Now look at North Carolina. The districts look ordinary. But the legislators said openly that they drew this map, using past election results, to elect 10 Republicans and 3 Democrats. In 2018 Republicans won about half the votes and 10 of the 13 seats.
Federal courts tried to strike it down, but in 2019 the U.S. Supreme Court said federal courts can't decide partisan gerrymandering cases. What stopped it was a North Carolina state court, using the state's own constitution. The redrawn map elected 8 Republicans and 5 Democrats in 2020.
So the rules states write for themselves, like "keep communities together," are what's left.
And with computers, you don't need strange shapes. You can generate millions of normal-looking, legal maps and pick the one you like, with a good-sounding reason. "We kept communities together" is a reason almost everyone agrees with.
""")
_, ph = picture(s, f'{OLD}/pa_map.png', 0.6, 1.35, 4.2, 2.75)
text(s, 0.6, 1.35 + ph + 0.08, 4.2, 0.9, ["Pennsylvania's 7th District (drawn 2011): an obvious shape, struck down by the state's supreme court in 2018."],
     size=11, color=INK2, align=PP_ALIGN.CENTER)
ph_box = s.shapes.add_shape(1, Inches(5.2), Inches(1.35), Inches(4.2), Inches(ph))
ph_box.fill.solid(); ph_box.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF); ph_box.line.color.rgb = RGBColor(0xC8, 0xC2, 0xBC)
ph_box.text_frame.text = 'Insert: North Carolina 2016 congressional map\n(Wikipedia, "North Carolina\'s congressional districts", 2017–2019 map)'
for p_ in ph_box.text_frame.paragraphs:
    p_.alignment = PP_ALIGN.CENTER
    for r_ in p_.runs: r_.font.size = Pt(11); r_.font.name = BODY_FONT; r_.font.color.rgb = INK2
text(s, 5.2, 1.35 + ph + 0.08, 4.2, 0.9, ['North Carolina (2016 map): ordinary-looking districts, drawn to elect 10 Republicans of 13. Federal courts could not stop it; '
     'a state court did in 2019, and the redrawn map elected 8 Republicans and 5 Democrats.'], size=11, color=INK2, align=PP_ALIGN.CENTER)

# 3 communities of interest
s = new_slide('Colorado must preserve communities of interest', """
A community of interest is a group of people with shared interests, like a neighborhood, a farming region, or a tribal nation. Keeping it in one district lets it speak with one voice.
Colorado's constitution tells its independent commission to keep these communities whole "as much as is reasonably possible."
But communities overlap, they have messy edges, and you can't keep them all whole. In this toy state, any set of lines cuts some of them.
And the law never says which communities count, or how much each one matters. Someone has to decide that.
""")
text(s, 0.6, 1.4, 5.0, 3.6, [
    [('A community of interest', True), (' is a group with shared interests: a neighborhood, a farming region, a tribal nation.', False)],
    'Communities overlap, have irregular edges, and are defined by people, so no map can keep them all whole.',
    [('Colorado requires preserving them, but never says ', False), ('which ones count', True), (' or ', False), ('how much each matters.', True)]],
    size=15, space=12, bullets=True)
_, ph = picture(s, f'{OLD}/toy_top.png', 6.0, 1.4, 1.65, 1.65)
picture(s, f'{OLD}/toy_bottom.png', 7.75, 1.4, 1.65, 1.65)
text(s, 6.0, 1.4 + ph + 0.1, 3.4, 0.8, ['Toy state: communities (purple) before and after drawing three districts.'], size=11, color=INK2, align=PP_ALIGN.CENTER)

# 4 TCP
s = new_slide('We measure preservation with TCP', """
To measure how well a map keeps a community together, we use Total Community Preservation, or TCP.
It answers one plain question: pick two people from the same community at random. What's the chance they end up in the same district?
If the community is kept whole, that's 100 percent. Split down the middle, it's 50 percent. A small 90/10 trim, which equal population forces all the time, still scores 0.82.
Compare that to just counting splits: both of these count as "one split." TCP can tell a small trim from a real split, and it's easy to explain.
""")
_, ph = picture(s, f'{OLD}/tcp_5050.png', 0.8, 1.35, 4.0, 2.85)
picture(s, f'{OLD}/tcp_9010.png', 5.2, 1.35, 4.0, 2.85)
text(s, 0.9, 1.35 + ph + 0.12, 8.2, 0.9, ['TCP is the chance that two members of a community end up in the same district: 1 when kept whole, 0.5 when split in half. '
     'A simple split count calls both of these "one split."'], size=12, color=INK2, align=PP_ALIGN.CENTER)

# 5 weights
fig_slide('Which plan wins depends on how communities count', 'slide_toy_weights',
          'One large community (600,000 people) and three small ones (50,000 each). Weight communities by population and Plan A wins; '
          'count every community equally and Plan B wins. Every preservation score builds in one of these choices.', """
Here's the catch. Two maps of the same toy state: one big community and three small ones.
Plan A keeps the big one whole and cuts the three small ones. Plan B does the opposite.
Which map preserves communities better? If each person counts the same, Plan A. If each community counts the same, Plan B. The split count also picks Plan B.
So "preserve communities" isn't one rule. Someone has to decide which communities count and how much each one counts. TCP makes that a number you have to write down. Most scores hide it.
""")

# 6 collections
fig_slide('Picking the communities is itself a weighting', 'slide0_collections',
          "All five come from Colorado's 2021 redistricting public portal. Each list comes from one kind of source; the last combines them. "
          'Darker areas are overlapping communities.', """
These all come from Colorado's own process. In 2021 Colorado collected community maps from the public and from state agencies. We sorted them into five lists, each from one kind of source:
maps drawn by residents, library and park districts, disadvantaged communities and tribal lands, economic regions like oil and gas and ski areas, and everything combined.
Each is a reasonable answer to "which communities should we keep together?" The question is whether the answer you pick changes the outcome.
""")

# 7 experiment
s = new_slide('We compared 1.18 million legal maps', """
Here's the experiment.
We used a computer program to generate random Colorado congressional maps. Each step makes a small random change, and every map follows the rules: equal population, connected districts, and few county splits, like the real map.
That gave us 1.18 million legal maps, a picture of all the maps a commission could reasonably draw.
For each community list, we keep the 1 percent of maps that keep those communities together best, and count how many seats each party would win, using the 2020 presidential vote.
No one is drawing a gerrymander here. We're just choosing, from a pile of legal maps, the ones that best "preserve communities."
[Play the video: you can watch the program draw map after map. The line at the bottom is the running average of Democratic seats, and the two lists pull it apart.]
""")
text(s, 0.6, 1.4, 4.9, 3.6, [
    [('Generate', True), (' 1.18 million random legal maps of Colorado\'s 8 congressional districts (equal population, connected, few county splits).', False)],
    [('Choose', True), (' the 1% that keep each community list together best.', False)],
    [('Count', True), (' the seats each party would win, using the 2020 presidential vote.', False)]],
    size=15, space=14, bullets=True)
_, ph = picture(s, 'videos/lever_communities.png', 5.7, 1.4, 3.7, 3.0)
text(s, 5.7, 1.4 + ph + 0.08, 3.7, 0.8, ['The map-drawing program at work: every frame is a new legal map. Here it is nudged toward keeping each list together.'],
     size=11, color=INK2, align=PP_ALIGN.CENTER)

# 8 main finding
fig_slide('Which communities count shifts the delegation', 'slide2_importance',
          'Across all 1.18 million legal maps, a 4–4 split (41%) and 5–3 (48%) are close to a coin flip. Keep the resident communities together and Democrats '
          'win 5 or more seats in 90% of maps; keep the economic regions together and it is 4–4 in 75%.', """
This is the main result. Each bar compares the best-preserving maps for one list with all legal maps.
Keep the communities residents drew together, and Democrats gain about four-tenths of a seat. Keep the economic regions together, and Republicans gain about the same.
What that means in practice: across all legal maps, 4–4 versus 5–3 is close to a coin flip. Pick the resident list and Democrats win five or more seats in 90 percent of maps. Pick the economic list and it's 4–4 in 75 percent.
The rules and the pile of legal maps are the same, and none of these maps has a strange shape. Only the list of communities changed.
And look at the second bar: same resident communities, but counting each community equally instead of by population. The effect drops by two-thirds. How much each community counts matters too.
""")

# 9 CO-8
fig_slide("Colorado's 8th District is a coin flip", 'slide_co8_real',
          'Same lines in both years. Democrats won almost the same share of the statewide House vote, but CO-8 flipped by under a point, '
          'and the delegation went from 5–3 to 4–4.', """
Why does a fraction of a seat matter? Because of districts like this one.
This is Colorado's real map, the same lines in 2022 and 2024. Democrats won about the same share statewide both years.
But the 8th District is drawn so close to 50/50 that it flipped by less than a point each time: a Democrat by 0.7, then a Republican by 0.8. The delegation went from 5–3 to 4–4.
The lines didn't change; voters shifted a little. When a district sits that close to the line, small things decide it.
""")

# 10 swing district
fig_slide('Community choices move the swing district', 'slide1_swing_district',
          'The swing district is the 4th most Republican of 8: whoever wins it decides 4–4 or 5–3. "Best 1%": the 1% of legal maps that keep '
          'that list of communities together best.', """
In our maps, the district that decides between 4–4 and 5–3 is the fourth most Republican of the eight. On the real map, that's the 8th.
On a typical legal map it sits at 50.8 percent Democratic: a toss-up.
Keep the resident communities together and it moves to 51.9. Keep the economic regions together and it drops to 49.5, across the line.
So the choice of communities moves this district by one to two points, which is exactly the margin these races are decided by.
""")

# 11 Springs
fig_slide('Colorado Springs, not Denver, swings seats', 'slide_springs_where',
          'Darker areas are more often part of the swing district (the 4th most Republican of 8) across neutral legal maps. '
          'Denver sent 55% of the resident-drawn maps, but it is so Democratic that no line inside it changes a winner.', """
Which communities drive this? We checked every community: do maps that keep it whole win different seats than maps that split it? The biggest effect by far is Colorado Springs.
Here's why. Every district needs the same number of people, and most Coloradans live in one long strip from Pueblo up to Fort Collins. El Paso County, which is Colorado Springs, has almost exactly one district's worth of people.
Keep it whole, and it fills one district by itself: a safe Republican seat, with all of the Springs' Republican voters inside it. The other districts get built from what's left, and the toss-up district ends up 51 percent Democratic. Democrats win five or more seats in 69 percent of these maps.
Split it, and about a third of El Paso has to go into a neighboring district. That district now has too many people, so it gives some away to the next one, and so on up the Front Range, like dominoes. When it settles, the toss-up district is a different mix, usually up north in Weld and Larimer, and a point more Republican. Democrats win five or more seats in only 40 percent of these maps.
So the Springs aren't in the swing district. They're the first domino.
Meanwhile Denver sent more than half of the community maps residents drew, but Denver is so Democratic that no line inside it changes a winner. What matters is where a community sits, more than how many people spoke up for it.
""")

# 12 no neutral
s = new_slide('There is no neutral choice', """
So is there a neutral option? We looked, and we couldn't find one.
Count communities by population, and a few big ones steer the map. In Colorado the biggest communities are suburbs, around Colorado Springs, in Douglas County, in Weld County. Keeping them whole packs Republican-leaning voters together, which helps Democrats.
Count every community equally, and hundreds of small neighborhoods count just as much as those suburbs. Most of them are in Democratic areas like Denver. Keeping those whole packs Democrats together, and maps lean slightly Republican in almost every election.
That's our explanation, and it matches a known pattern: Democrats are concentrated in cities, so rules that reward keeping small local areas together tend to pack them.
Even Colorado's county rule moves the expected delegation by about half a seat on its own.
And keeping a huge community whole packs its voters. The oil and gas region in our data holds 4.4 million people. No map can keep it whole, so we drop any community bigger than one district.
So the goal isn't a perfectly neutral rule, because there isn't one. It's a rule whose choices are written down.
""")
text(s, 0.9, 1.45, 8.2, 2.9, [
    [('Weight by population: ', True), ('the biggest communities, suburbs around Colorado Springs and Denver, steer the map.', False)],
    [('Weight every community equally: ', True), ('hundreds of small, mostly Democratic neighborhoods count as much, and maps lean slightly Republican.', False)],
    [('Keep counties whole: ', True), ('moves the expected delegation about half a seat on its own.', False)],
    [('Keep a huge community whole: ', True), ('packs its voters. The Denver Basin oil and gas region holds 4.4 million people, six districts\' worth.', False)]],
    size=14.5, space=9, bullets=True)
text(s, 0.9, 4.45, 8.2, 0.6, ["No rule is neutral, so the choices behind it should be written down."], size=19, font=TITLE_FONT, align=PP_ALIGN.CENTER)

# 13 takeaways
s = new_slide('Takeaways', """
Three things to remember.
One: "preserve communities" hides choices: which communities count, and how much each one counts. Both move seats, and when someone actively optimizes a score, even the choice of score matters.
Two: these choices matter most in close races, which are the ones that decide control.
Three: since no choice is neutral, it should at least be made in public. Commissions should say which communities and weights they used, and show the results under alternatives. That's why we like TCP: its weights are a number you have to write down, and it means something in plain English.
Our next step is to set those weights from the thousands of public comments Colorado already collected.
And we want to repeat this for the state legislature. A congressional district has 720,000 people, so most small communities stay whole no matter what. A state House district has about 89,000, so that's where neighborhood-sized communities actually get split, and where these choices matter most.
""")
text(s, 0.6, 1.35, 8.8, 2.5, [
    [('"Preserve communities" hides choices: ', False), ('which communities count', True), (' and ', False), ('how much each counts.', True), (' Both move seats.', False)],
    'They matter most in close races, the ones that decide control.',
    [('Commissions should ', False), ('state', True), (' their communities and weights, and show results under alternatives. TCP makes the weights an explicit, plain-language number.', False)]],
    size=15, space=12, bullets=True)
text(s, 0.6, 3.15, 8.8, 0.45, ['Next steps'], size=22, font=TITLE_FONT)
text(s, 0.6, 3.62, 8.8, 1.45, [
    "Weight communities using Colorado's 2021 public testimony (natural language processing).",
    'Repeat for state legislative maps (35 Senate, 65 House districts), where districts are small enough to split neighborhood-sized communities.'], size=15, space=6, bullets=True)

# 14 thank you
s = new_slide(notes="""
Preserving communities isn't neutral. The question is whose community counts, and that should be decided in public. Thank you, happy to take questions.
""")
curve(s, 0, 1.55, 2.6, 0.0); curve(s, 7.4, 5.62, 10, 4.3)
text(s, 0.8, 1.7, 8.4, 1.0, ['Thank you'], size=48, font=TITLE_FONT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.8, 2.85, 8.4, 0.5, ['Questions?'], size=18, color=INK2, align=PP_ALIGN.CENTER)

# 15 citations
s = new_slide('Citations')
text(s, 0.6, 1.3, 8.8, 3.8, [
    'Becker, A., and Gold, D. The gameability of redistricting criteria. Journal of Computational Social Science 5, 2 (2022), 1735–1777.',
    'Chen, J., and Rodden, J. Unintentional gerrymandering: Political geography and electoral bias in legislatures. Quarterly Journal of Political Science 8, 3 (2013), 239–269.',
    'Chen, S. J., Wang, S. S.-H., Grofman, B., Ober Jr, R. F., Barnes, K. T., and Cervas, J. R. Turning communities of interest into a rigorous standard for fair districting. Stan. JCR & CL 18 (2022), 101.',
    'Colorado Department of Natural Resources. Colorado spatial data portal. https://geodata.colorado.gov/, 2026.',
    'Colorado Independent Redistricting Commissions. Public Portal. https://redistricting.colorado.gov/, 2021. Accessed 2026-07-27.',
    'DeFord, D., Duchin, M., and Solomon, J. Recombination: A family of Markov chains for redistricting. Harvard Data Science Review 3, 1 (2021).',
    'Smith, G. S. Lining Up: Public Participation and Spatial History in Colorado Congressional Redistricting. PhD thesis, University of Colorado Boulder, 2024.'],
    size=12, space=9)

# backup
s = new_slide()
text(s, 0.8, 2.0, 8.4, 1.0, ['Backup slides'], size=36, font=TITLE_FONT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
fig_slide('Backup: does the formula matter?', 'slide3_formula',
          'Choosing from random maps (left), the formula barely matters once the weights are fixed. When a map is steered toward a higher score (right), '
          'switching weights (+0.24 to +0.10) and switching formula (+0.10 to −0.06) move seats by about the same amount.', """
If asked whether TCP versus split count matters: when you only pick from random maps, hardly at all once the weights are fixed. When someone actively steers toward a score, the formula matters about as much as the weights. Split count leans Republican in every collection.
""")
s = new_slide('Backup: is it true for every metric?', """
If asked whether the resident-versus-economic result depends on TCP: when choosing from random maps, resident communities favor Democrats more than the economic layers under every score we tried. The size of the gap depends on the score, from about a quarter of a seat to more than three-quarters. When a map is steered toward split count, the gap disappears.
""")
rows = [['Score (best 1% of legal maps)', 'Resident', 'Economic', 'Gap'],
        ['TCP, population weights', '+0.41', '−0.42', '0.83'], ['Effective splits', '+0.39', '−0.36', '0.75'],
        ['Square-root entropy', '+0.15', '−0.42', '0.57'], ['Shannon entropy', '+0.14', '−0.42', '0.56'],
        ['TCP, equal weights', '+0.13', '−0.40', '0.53'], ['Fragments', '+0.15', '−0.21', '0.36'], ['Split count', '+0.08', '−0.20', '0.28']]
tbl = s.shapes.add_table(len(rows), 4, Inches(1.4), Inches(1.35), Inches(7.2), Inches(0.33 * len(rows))).table
for j, wd in enumerate([3.6, 1.2, 1.2, 1.2]): tbl.columns[j].width = Inches(wd)
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        c = tbl.cell(i, j); c.text = val; c.fill.solid(); c.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i else RGBColor(0xEA, 0xE5, 0xDF)
        for p_ in c.text_frame.paragraphs:
            p_.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
            for r_ in p_.runs: r_.font.size = Pt(12.5); r_.font.name = BODY_FONT; r_.font.bold = (i == 0); r_.font.color.rgb = INK
text(s, 1.4, 1.45 + 0.33 * len(rows), 7.2, 0.9, ['Change in expected Democratic seats, 2020 presidential vote. Under every score, maps that best keep resident communities together favor Democrats more '
     'than maps that best keep the economic layers together. When a map is steered toward a score instead, the gap is 0.46 seats for TCP, 0.30 for equal-weight TCP, and none for split count.'],
     size=11.5, color=INK2, align=PP_ALIGN.CENTER)
fig_slide('Backup: close elections', 'slide4_close_elections',
          'Seat swing between maps that best preserve resident submissions and economic layers, under seven statewide elections. '
          'It is large only when about one district sits near 50%.', """
If asked whether this is just 2020: the size depends on the election. The swing is big only when a district sits near 50 percent, which is the 2020 presidential vote in our data.
""")
fig_slide('Backup: communities too big to keep whole', 'fig12_feasibility_rule',
          'The Denver Basin oil and gas polygon holds 4.4 million people. Dropping every community larger than one district removes only it, '
          'and halves the economic-layer effect.', """
If asked about the oil and gas community: it's one polygon with 4.4 million people, six districts' worth. No map can keep it whole. We drop any community bigger than one district, a rule applied to every list, and it removes only this one.
""")

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_notes
for i, sl in enumerate(prs.slides, 1):
    if i in deck_notes.NOTES:
        sl.notes_slide.notes_text_frame.text = deck_notes.note(i)

os.makedirs(OUT, exist_ok=True)
prs.save(f'{OUT}/whose_community_counts.pptx')
print('saved', f'{OUT}/whose_community_counts.pptx', len(prs.slides), 'slides')
