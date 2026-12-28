"""Step 6. Write the PowerPoint. Every result is read from a workbook cell, as in deck.py.

Run: .venv/bin/python slides.py
"""
import copy, re
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_THEME_COLOR as T
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
import deck
from collect import ROOT
from deck import say, used_sources

OUT = "CREDIT_VISIBILITY_SLIDES.pptx"
COLORS = {"dk1": "1F2A44", "lt1": "FFFFFF", "dk2": "56617A", "lt2": "EEF2F8", "accent1": "257DE0", "accent2": "F47230", "accent3": "9DC8F7", "accent4": "1B64BE", "accent5": "D9F0E1", "accent6": "F9D9D6", "hlink": "1757AC", "folHlink": "56617A"}
INK, SOFT, PALE, WHITE, FACTS, CREATORS, BEFORE, AFTER = T.TEXT_1, T.TEXT_2, T.BACKGROUND_2, T.BACKGROUND_1, T.ACCENT_1, T.ACCENT_2, T.ACCENT_3, T.ACCENT_4
GENRES = ["Jazz", "Classical", "Electronic", "Hip-Hop", "Pop"]  # widest gap first
seen = []  # all text on the slides and in the notes, for the audit


def setup():
    """The standard blank deck, widened, with this project's colors and one title layout."""
    p = Presentation()
    p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)
    master = p.slide_master
    theme = next(r.target_part for r in master.part.rels.values() if r.reltype.endswith("/theme"))
    xml = theme.blob.decode()
    for name, value in COLORS.items():
        xml = re.sub(rf"<a:{name}>.*?</a:{name}>", f'<a:{name}><a:srgbClr val="{value}"/></a:{name}>', xml, flags=re.S)
    theme._blob = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*', r"\1Arial", xml).encode()
    layout = p.slide_layouts[5]
    for other in [l for l in p.slide_layouts if l != layout]:
        p.slide_layouts.remove(other)
    for holder in (master, layout):
        for s in list(holder.placeholders):
            kind = s.placeholder_format.type
            if "TITLE" in str(kind):
                s.left, s.top, s.width, s.height = Inches(.7), Inches(.45), Inches(11.93), Inches(1.05)
            elif "SLIDE_NUMBER" in str(kind):
                s.left, s.top, s.width, s.height = Inches(11.63), Inches(6.9), Inches(1), Inches(.35)
            elif "BODY" in str(kind):
                s.left, s.top, s.width, s.height = Inches(.7), Inches(1.7), Inches(11.93), Inches(5)
            else:
                s._element.getparent().remove(s._element)
    style = master._element.find(qn("p:txStyles")).find(qn("p:titleStyle")).find(qn("a:lvl1pPr"))
    style.set("algn", "l")
    style.find(qn("a:defRPr")).set("sz", "3000"), style.find(qn("a:defRPr")).set("b", "1")
    return p, layout


def write(frame, paragraphs, size=16, color=INK, bold=False, align=None, gap=6):
    """Each paragraph is a string or a list of (text, bold) runs."""
    frame.word_wrap = True
    for n, para in enumerate(paragraphs):
        q = frame.paragraphs[0] if n == 0 else frame.add_paragraph()
        q.space_after = Pt(gap)
        if align:
            q.alignment = align
        for text, strong in ([(para, bold)] if isinstance(para, str) else para):
            r = q.add_run()
            r.text, r.font.size, r.font.bold = text, Pt(size), strong
            r.font.color.theme_color = color
        seen.append("".join(r.text for r in q.runs))


def box(slide, x, y, w, h, paragraphs, anchor=MSO_ANCHOR.TOP, **style):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    f = s.text_frame
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.vertical_anchor = anchor
    write(f, paragraphs, **style)
    return s


def panel(slide, x, y, w, h, color=PALE, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.theme_color = color
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def table(slide, y, widths, rows, height=.5, size=14, fills=None, x=.7, center=()):
    t = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(height * len(rows))).table
    t._tbl.tblPr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # no built-in style
    for c, w in enumerate(widths):
        t.columns[c].width = Inches(w)
    for r, row in enumerate(rows):
        t.rows[r].height = Inches(.42 if r == 0 else height)
        for c, value in enumerate(row):
            cell = t.cell(r, c)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(.12)
            cell.fill.solid()
            cell.fill.fore_color.theme_color = INK if r == 0 else (fills or {}).get((r, c), PALE if r % 2 == 0 else WHITE)
            write(cell.text_frame, [value], size=size, bold=r == 0 or c == 0, color=WHITE if r == 0 else INK, align=PP_ALIGN.CENTER if c in center else None, gap=0)


def bars(slide, names, series, x, y, w, h):
    """series: (label, color, workbook keys). Labels show the value, so the chart needs no axis."""
    data = CategoryChartData(number_format="0%")
    data.categories = names
    for label, _, keys in series:
        data.add_series(label, [deck.CELLS[k][2] for k in keys])
        seen.extend(say(k) for k in keys)
    chart = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    chart.font.size, chart.font.color.theme_color = Pt(14), INK
    chart.has_title, chart.has_legend = False, True
    chart.legend.position, chart.legend.include_in_layout = XL_LEGEND_POSITION.TOP, False
    chart.category_axis.reverse_order = True
    chart.category_axis.format.line.color.theme_color = SOFT
    chart.category_axis.has_major_gridlines = False
    v = chart.value_axis
    v.visible, v.has_major_gridlines, v.minimum_scale, v.maximum_scale = False, False, 0, 1.1
    plot = chart.plots[0]
    plot.gap_width, plot.overlap, plot.has_data_labels = 55, -8, True
    plot.data_labels.show_value, plot.data_labels.number_format, plot.data_labels.number_format_is_linked = True, "0%", False
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    for s, (_, color, _) in zip(plot.series, series):
        s.format.fill.solid()
        s.format.fill.fore_color.theme_color = color


def build():
    p, layout = setup()

    def new(title, notes, foot="", dark=False):
        s = p.slides.add_slide(layout)
        s.shapes.title.text = title
        seen.append(title)
        if dark:
            s.background.fill.solid()
            s.background.fill.fore_color.theme_color = INK
            s.shapes.title.text_frame.paragraphs[0].runs[0].font.color.theme_color = WHITE
        for h in layout.placeholders:
            if "SLIDE_NUMBER" in str(h.placeholder_format.type) and not dark:
                s.shapes._spTree.append(copy.deepcopy(h._element))
        if foot:
            box(s, .7, 6.9, 10.8, .35, [foot], size=11, color=SOFT)
        s.notes_slide.notes_text_frame.text = notes
        seen.append(notes)
        return s

    # 1
    s = new("Find the people behind the song", "The short version: the basic facts about a recording are nearly always in open data. The people who made it often aren't, and some who are credited can't be found by the name on the winners' list.", dark=True)
    s.shapes.title.top, s.shapes.title.left, s.shapes.title.width, s.shapes.title.height = Inches(.75), Inches(.7), Inches(11.93), Inches(.95)
    s.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(44)
    box(s, .7, 1.75, 11.9, .5, ["A credit-visibility strategy for streaming services and distributors"], size=20, color=BEFORE)
    for n, (big, small) in enumerate([(say("gap|All 50|commercial"), "of commercial facts found: artist, label, ISRC and release date"),
                                      (say("gap|All 50|creator"), "of creator credits found: writers, producers and engineers"),
                                      (f"{say('search|all|exact')} to {say('search|all|alias')}", "complete search answers, from exact names to known aliases")]):
        x = .7 + [0, 3.6, 7.2][n]
        box(s, x, 2.95, 5.2 if n == 2 else 3.2, 1.05, [big], size=54, color=WHITE, bold=True)
        box(s, x, 4.05, 4.6 if n == 2 else 2.9, 1.1, [small], size=16, color=BEFORE)
    box(s, .7, 5.55, 11.9, .8, [[("Recommendation: ", True), ("connect each person's names first, then collect the missing classical and jazz credits.", False)]], size=18, color=WHITE)
    box(s, .7, 6.75, 11.9, .4, ["Rebecca Wu, December 2026. Based on 50 Grammy-winning recordings."], size=12, color=BEFORE)

    # 2
    s = new("Services now show credits they don't control", "The UK government study found songwriter credits on 33% to 100% of distributors' catalogs, and no writer information on 20% of played recordings [S1]. Spotify's credits come from labels and distributors [S6]. The listener study [S3] was read as an abstract only.", "Sources: UK Intellectual Property Office [S1], Spotify for Artists [S6], CHI 2019 [S3]")
    for n, (big, head, body) in enumerate([("20%", "of played recordings had no writer information", "UK government study, 2026 [S1]"),
                                           ("Nov 2025", "Spotify widened its credits", "Producers, engineers, writers and featured artists, but only when labels and distributors deliver them [S6]"),
                                           ("27", "listeners told researchers what makes search good", "Whether it worked, and how much effort it took [S3]")]):
        x = .7 + n * 4.06
        panel(s, x, 1.8, 3.8, 4.2)
        box(s, x + .3, 2.1, 3.3, .9, [big], size=40, bold=True, color=AFTER)
        box(s, x + .3, 3.1, 3.2, 1.0, [head], size=18, bold=True)
        box(s, x + .3, 4.25, 3.2, 1.6, [body], size=15, color=SOFT)

    # 3
    s = new("What was measured, and how sure each part is", "Observed means read from a database. Simulated means I ran the search by rule. Judged means my rating of published help pages. Winners come from grammy.com [S23]; the right answers for searches come from Wikipedia's winners' tables [S24].", "Tracks: Recording Academy winners, one category per genre, last ten ceremonies [S23]. Search answers: Wikipedia [S24].")
    table(s, 1.8, [2.4, 7.3, 2.23], [["Part", "What it is", "Type"],
        ["Credit coverage", "50 recordings, 10 per genre, 8 credit fields, read from MusicBrainz and Wikidata", "Observed"],
        ["Search test", f"{say('search|all|n', 'num')} searches with a known right answer", "Simulated"],
        ["Product rubric", "8 questions about 4 streaming services, rated from their published help pages", "Judged"]], height=.85, size=16)
    box(s, .7, 5.3, 11.9, 1.2, ["Genres: pop, hip-hop, classical, jazz and electronic.", "Grammy winners are probably better documented than most music, so ordinary music may do worse."], size=16)

    # 4
    s = new("The missing credits are in jazz and classical", "I expected hip-hop and electronic to be weakest, because so many people work on each track. The data says otherwise. With 10 tracks per genre this is a strong lead, not proof.", "Observed. 50 tracks, 10 per genre. Source: MusicBrainz and Wikidata.")
    bars(s, GENRES, [("Commercial facts", FACTS, [f"gap|{g}|commercial" for g in GENRES]), ("Creator credits", CREATORS, [f"gap|{g}|creator" for g in GENRES])], .6, 1.6, 7.9, 5.1)
    box(s, 9.0, 2.1, 3.6, 4.4, [[(f"{say('gap|Jazz|gap', 'num')} points", True), (" is the gap in jazz", False)], [(f"{say('gap|Classical|gap', 'num')} points", True), (" in classical", False)], [(f"{say('gap|Hip-Hop|gap', 'num')} points", True), (" in hip-hop, where I expected a large gap", False)], "Ten tracks per genre is a lead, not proof."], size=18, gap=16)

    # 5
    fields = {"Songwriters/Composers": "Writers or composers", "Producers": "Producers", "Mix/Mastering Engineers": "Mix or mastering engineers"}
    s = new("Producers and engineers go missing most", f"Of 150 creator credits checked, {say('pie|Missing|n', 'num')} were missing and {say('pie|Found on album only|n', 'num')} sat only on the album, so they can't be tied to one song with certainty.", "Observed. 50 tracks, 10 per genre. Source: MusicBrainz and Wikidata. Green: 8 or more tracks in 10. Red: 4 or fewer.")
    fills = {(r, c): T.ACCENT_5 if deck.CELLS[f"any|{f}|{g}"][2] >= .8 else T.ACCENT_6 if deck.CELLS[f"any|{f}|{g}"][2] <= .4 else WHITE for r, f in enumerate(fields, 1) for c, g in enumerate(GENRES, 1)}
    table(s, 1.8, [3.43, *[1.4] * 5, 1.5], [["Share of tracks with the credit", *GENRES, "All 50"], *[[n, *[say(f"any|{f}|{g}") for g in GENRES], say(f"any|{f}|All")] for f, n in fields.items()]], height=.8, size=16, fills=fills, center=range(1, 7))
    box(s, .7, 5.0, 11.9, 1.5, ["Classical composers are nearly always named. The producers and engineers of the same recordings mostly aren't.", f"{say('pie|Found on album only|n', 'num')} credits sat only on the album, so they can't be tied to one song."], size=16)

    # 6
    roles = {"writer": "Rap songwriters", "producer": "Dance producers", "mixer": "Dance mixers", "composer": "Classical composers", "conductor": "Conductors", "all": "All searches"}
    s = new("Many credited people can't be found by name", "A search counts only if every right track comes back. The Savage remix entry only points to the original song, so all nine winning writers vanish from that search.", f"Simulated. {say('search|all|n', 'num')} searches of MusicBrainz, scored against the winners' lists. Some groups are very small.")
    bars(s, [f"{n} ({say(f'search|{r}|n', 'num')})" for r, n in roles.items()], [("Exact name", BEFORE, [f"search|{r}|exact" for r in roles]), ("With known aliases", AFTER, [f"search|{r}|alias" for r in roles])], .6, 1.6, 7.9, 5.1)
    box(s, 9.0, 2.1, 3.6, 4.4, [[("Dijon McFarlane", True), (" is on the winners' list. The database shows ", False), ("Mustard", True), (".", False)], f"Using stored aliases took complete answers from {say('search|all|exact')} to {say('search|all|alias')}.", "Joining names needs no new credits, so it's probably the cheapest gain."], size=18, gap=16)

    # 7
    s = new("Services show credits, but few let you search by them", "These ratings are my judgment from published pages. I did not test the apps by hand. TIDAL's rating rests partly on a 2019 notice [S12], so check it in the app before quoting it.", "Judged from published pages, not tested in the apps. Sources: [S7] [S11] [S12] [S13] [S14] [S15]")
    said = {"TIDAL": "Names lead to a contributor page. Part of the evidence is from 2019 [S12]", "Apple Music": "Detailed credits, even without a subscription [S11]. Names didn't lead anywhere in an outside check [S14]", "Spotify": "Full team shown, but only some songwriters are clickable [S7]. No writer or producer filter listed [S15]", "YouTube Music": "Lists writers, producers and performers when the label sends them [S13]"}
    table(s, 1.8, [2.2, 1.5, 1.6, 6.63], [["Service", "Rating", "Points checked", "What I found"], *[[n, say(f"ux|{n}|score"), say(f"ux|{n}|max", "num"), t] for n, t in said.items()]], height=.95, size=15, center=(1, 2))

    def actions(title, rows, notes, foot):
        s = new(title, notes, foot)
        for n, (do, why) in enumerate(rows):
            y = 1.75 + n * 1.25
            c = panel(s, .7, y + .05, .6, .6, AFTER, MSO_SHAPE.OVAL)
            c.text_frame.margin_left = c.text_frame.margin_right = 0
            c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            write(c.text_frame, [str(n + 1)], size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER, gap=0)
            box(s, 1.6, y, 5.6, 1.0, [do], size=18, bold=True)
            box(s, 7.6, y, 5.0, 1.0, [why], size=16, color=SOFT)

    # 8, 9
    actions("What streaming services should do first", [
        ("Give each person one identity that holds legal, stage and past names", f"Complete answers rose from {say('search|all|exact')} to {say('search|all|alias')} with aliases"),
        ("Add writer, producer and engineer filters to search", "None appears in Spotify's published list [S15]"),
        ("Make every credited name open a page, engineers included", "TIDAL is the only one of the four found to do this [S14]"),
        ("Say \u201cnot supplied\u201d when a credit is missing", "An empty space looks as if nobody did the job")],
        "Measure these by the share of credit searches that return every right track, use of the new filters, taps from credits to another song, and credits corrected within 30 days.", "Left: the action, in priority order. Right: the reason.")
    actions("What distributors and labels should do first", [
        ("Ask for producer and engineer on every classical and jazz delivery", f"Producers were found on {say('any|Producers|Classical')} of classical and {say('any|Producers|Jazz')} of jazz tracks"),
        ("Attach credits to the track, not only the album", f"{say('pie|Found on album only|n', 'num')} credits here couldn't be tied to one song"),
        ("Collect legal name, stage name and an ID such as ISNI or IPI together", "Almost no distributor in the UK study supplied writer IPIs [S1]"),
        ("Copy the writers across when a remix or new version is delivered", "One unlinked remix hid nine writers")],
        "ISNI and IPI are standard ID numbers for people who make music. They keep two people with the same name apart.", "Left: the action, in priority order. Right: the reason. ISNI and IPI are standard ID numbers for creators.")

    # 10
    s = new("Test it in 90 days", "These targets are proposals, not forecasts. There is no revenue figure because I found no public data to support one.", "Targets are my proposals, not forecasts.")
    for n, (days, head, body) in enumerate([("Days 1 to 30", "Measure", "Pick 1,000 classical and jazz recordings. Have a person check 100 by hand."), ("Days 31 to 60", "Fix", "Join names, ask labels for missing credits, and log how long each fix takes."), ("Days 61 to 90", "Try it with listeners", "Show tappable credits and role filters to a random half of listeners.")]):
        x = .7 + n * 4.06
        panel(s, x, 1.75, 3.8, 2.35)
        box(s, x + .3, 1.95, 3.2, .35, [days], size=14, color=AFTER, bold=True)
        box(s, x + .3, 2.3, 3.2, .45, [head], size=20, bold=True)
        box(s, x + .3, 2.85, 3.2, 1.2, [body], size=15)
    table(s, 4.5, [6.2, 5.73], [["Decide by", "Target"], ["Complete answers to credit searches", "Up by at least 20 points"], ["Wrong links between two people", "Fewer than 1 in 100 checked"], ["Plays that start from a credit", "Higher in the test group"]], height=.55, size=15)

    # 11
    s = new("What this can't tell you", "MusicBrainz lists no mix or mastering engineer for Not Like Us, while an outside check found engineers for it on Spotify [S14]. That's why open data can't stand in fully for the services. Spotify's API wasn't used because its developer policy rules out benchmarking [S18].", "Discogs isn't included because its API now needs a login. Spotify's policy rules out benchmarking through its API [S18].")
    table(s, 1.75, [3.4, 8.53], [["Limit", "What it means"],
        ["Open data only", "Spotify, Apple and others hold credits the public can't download"],
        ["Volunteers write it", "Some MusicBrainz gaps show what volunteers care about, not what labels fail to deliver"],
        ["Small sample", "Ten tracks per genre gives leads, not proof"],
        ["Award winners", "They're probably better documented than most music"],
        ["Simulated searches", "I made the searches by rule. No real listener typed them"]], height=.8, size=16)

    # 12
    listed = used_sources("\n".join(seen))
    s = new("Sources", "All 25 sources, and how far each one was checked, are in the workbook's Sources & Method tab.")
    half = (len(listed) + 1) // 2
    for n, part in enumerate((listed[:half], listed[half:])):
        b = box(s, .7 + n * 6.1, 1.7, 5.7, 5, [f"[{r['id']}] {r['title']}. {r['publisher']}, {r['date']}" for r in part], size=13, gap=11)
        for q, r in zip(b.text_frame.paragraphs, part):
            q.runs[0].hyperlink.address = r["url"]

    p.core_properties.title, p.core_properties.author = "Find the people behind the song", "Rebecca Wu"
    p.save(ROOT / "outputs" / OUT)
    deck.save_claims(OUT, "\n".join(seen))
    print(f"Wrote {OUT}: {len(p.slides)} slides, {len(deck.claims)} numbers from the workbook")


if __name__ == "__main__":
    build()
