"""Step 7. Write the review panel: one page to flip through the slides, look up any track and open any file.

It draws the slides from the finished PowerPoint and the tracks from data/results.json, so it can't say anything different.
Run: .venv/bin/python panel.py
"""
import html, json, re
import openpyxl
from pptx import Presentation
from pptx.oxml.ns import qn
import deck
from collect import ROOT
from slides import COLORS, OUT as SLIDES
from workbook import WINNERS, wikidata_pages

OUT = "PROJECT_PANEL.html"
CREDITS = ["Songwriters/Composers", "Producers", "Mix/Mastering Engineers"]
WIDE, TALL = 12192000, 6858000  # slide size in PowerPoint's units
THEME = {"tx1": "dk1", "bg1": "lt1", "tx2": "dk2", "bg2": "lt2"}
esc = html.escape


def color(node, default=None):
    """The hex color of a fill or a run."""
    found = node.find(".//" + qn("a:schemeClr")) if node is not None else None
    return "#" + COLORS[THEME.get(found.get("val"), found.get("val"))] if found is not None else default


def em(points):
    return f"calc({points / 72 / 13.333 * 100:.3f} * var(--u))"


def words(frame, size, ink):
    out = []
    for p in frame.paragraphs:
        runs = ""
        for r in p.runs:
            size_now = r.font.size.pt if r.font.size else size
            style = f"font-size:{em(size_now)};color:{color(r._r.find(qn('a:rPr')), ink)}" + (";font-weight:700" if r.font.bold or size == 30 else "")
            text = f'<span style="{style}">{esc(r.text)}</span>'
            runs += f'<a href="{esc(r.hyperlink.address)}" target="_blank" rel="noopener">{text}</a>' if r.hyperlink.address else text
        centred = ";text-align:center" if p.alignment is not None and "CENTER" in str(p.alignment) else ""
        out.append(f'<p style="margin:0 0 {em(p.space_after.pt if p.space_after is not None else 0)}{centred}">{runs}</p>')
    return "".join(out)


def bars(chart):
    plot = chart.plots[0]
    tones = [color(s._element.find(qn("c:spPr"))) for s in plot.series]
    key = "".join(f'<span><i style="background:{t}"></i>{esc(s.name)}</span>' for s, t in zip(plot.series, tones))
    rows = "".join(f'<div class="group"><b>{esc(str(c))}</b><div>' + "".join(
        f'<div class="bar"><i style="width:{s.values[n] * 88:.1f}%;background:{t}"></i>{s.values[n]:.0%}</div>' for s, t in zip(plot.series, tones)) + "</div></div>" for n, c in enumerate(plot.categories))
    return f'<div class="key">{key}</div>{rows}'


def slide(s, n):
    ground = color(s._element.find(".//" + qn("p:bg")), "#FFFFFF")
    parts = []
    for x in s.shapes:
        place = f"left:{x.left / WIDE:.3%};top:{x.top / TALL:.3%};width:{x.width / WIDE:.3%};"
        height = f"height:{x.height / TALL:.3%};"
        if x.is_placeholder and "SLIDE_NUMBER" in str(x.placeholder_format.type):
            continue
        if x.has_chart:
            parts.append(f'<div class="chart" style="{place}{height}">{bars(x.chart)}</div>')
        elif x.has_table:
            cols = "".join(f'<col style="width:{c.width / x.width:.2%}">' for c in x.table.columns)
            rows = "".join(f'<tr style="height:{r.height / WIDE * 100:.2f}cqw">' + "".join(f'<{"th" if k == 0 else "td"} style="background:{color(c._tc.find(qn("a:tcPr")), "#FFFFFF")}">{words(c.text_frame, 16, "#1F2A44")}</{"th" if k == 0 else "td"}>' for c in r.cells) + "</tr>" for k, r in enumerate(x.table.rows))
            parts.append(f'<table style="{place}"><colgroup>{cols}</colgroup>{rows}</table>')
        else:
            title = x.is_placeholder
            fill = color(x._element.spPr.find(qn("a:solidFill")))
            shape = (f"background:{fill};" if fill else "") + ("border-radius:50%;" if "ellipse" in x._element.xml else "")
            middle = "display:flex;flex-direction:column;justify-content:center;" if title or "ellipse" in x._element.xml else ""
            tag = 'h2 class="title"' if title else "div"
            parts.append(f'<{tag} style="{place}{height}{shape}{middle}">{words(x.text_frame, 30 if title else 16, "#1F2A44")}</{tag.split()[0]}>')
    return f'<div class="slide" style="background:{ground}">{"".join(parts)}</div>', s.notes_slide.notes_text_frame.text


def files():
    """Each deliverable, how long it is and what it covers."""
    book = openpyxl.load_workbook(ROOT / "outputs/dsp_credit_benchmark.xlsx", read_only=True).sheetnames
    about = {"Executive Scorecard": "coverage by genre, the attribution gap, both sources, the search results and two charts",
             "Track-by-Track Credit Matrix": "all 50 tracks and 8 credit fields, with links to the public pages",
             "Product UX & Search Rubric": "4 streaming services rated on 8 questions, with the evidence",
             "Simulated Search Test": "every search and whether it found the right tracks",
             "Sources & Method": "25 sources, how far each was checked, and the rules"}
    story = re.findall(r"^## (.+)$", (ROOT / "outputs/DSP_DISCOVERY_STRATEGY_DECK.md").read_text(), re.M)
    talk = re.findall(r"^## (.+)$", (ROOT / "outputs/INTERVIEW_OUTLINE.md").read_text(), re.M)
    brief = re.findall(r"<h2>(.+?)</h2>", (ROOT / "outputs/CREDIT_VISIBILITY_BRIEF.html").read_text())
    clean = lambda heads: [re.sub(r"^Slide \d+\. ", "", h) for h in heads]
    slides = lambda heads: sum(h.startswith("Slide") for h in heads)
    return [("Workbook", "dsp_credit_benchmark.xlsx", f"{len(book)} tabs", "The numbers. Everything else is taken from here.", [f"<strong>{esc(b)}:</strong> {about[b]}" for b in book]),
            ("Slide deck", SLIDES, f"{len(Presentation(ROOT / 'outputs' / SLIDES).slides)} slides", "The PowerPoint shown in this panel, with speaker notes.", []),
            ("Short brief", "CREDIT_VISIBILITY_BRIEF.html", f"1 web page, {len(brief)} sections", "To send or print.", [esc(html.unescape(b)) for b in brief]),
            ("Interview outline", "INTERVIEW_OUTLINE.md", f"{slides(talk)} slides, plus preparation notes", "What to show, what to say and likely questions.", [esc(h) for h in clean(talk)]),
            ("Full strategy report", "DSP_DISCOVERY_STRATEGY_DECK.md", f"{slides(story)} sections, plus sources", "The longest written version.", [esc(h) for h in clean(story)])]


def main():
    show = Presentation(ROOT / "outputs" / SLIDES)
    drawn = [(s.shapes.title.text, *slide(s, n)) for n, s in enumerate(show.slides, 1)]
    data = json.loads((ROOT / "data/results.json").read_text())
    pages = wikidata_pages()
    menu = "".join(f'<button data-slide="{n}"><span>{n}</span>{esc(t)}</button>' for n, (t, *_) in enumerate(drawn, 1))
    stage = "".join(f'<section class="page" id="s{n}" aria-label="Slide {n}: {esc(t)}">{body}<p class="notes"><strong>Notes.</strong> {esc(note)}</p></section>' for n, (t, body, note) in enumerate(drawn, 1))
    rows = ""
    for t in data["tracks"]:
        g = data["grid"][t["track_id"]]["Any open source"]
        cells = "".join(f'<td data-id="{t["track_id"]}" data-field="{f}" data-status="{g[f]["status"]}"><b class="{g[f]["status"].split()[0].lower()}{" album" if "album" in g[f]["status"] else ""}">{g[f]["status"]}</b>{esc(", ".join(g[f]["values"]))}</td>' for f in CREDITS)
        links = [f'<a href="https://musicbrainz.org/recording/{t["mb_recording"]}" target="_blank" rel="noopener">MusicBrainz</a>'] if t["mb_recording"] else ["No MusicBrainz entry found"]
        links += [f'<a href="{pages[t["track_id"]]}" target="_blank" rel="noopener">Wikidata</a>'] if t["track_id"] in pages else []
        links += [f'<a href="{WINNERS}{t["category"].replace(" ", "_")}" target="_blank" rel="noopener">Winners\' list</a>']
        rows += f'<tr data-genre="{t["genre"]}"><td><strong>{esc(t["title"])}</strong>{esc(t["artist"])}<small>{t["genre"]}, {t["ceremony"]} award</small></td>{cells}<td>{"<br>".join(links)}</td></tr>'
    cards = "".join(f'<article><h3><a href="{f}">{n}</a></h3><p class="size">{size}</p><p>{why}</p>' + (f'<ul>{"".join(f"<li>{x}</li>" for x in topics)}</ul>' if topics else "") + "</article>" for n, f, size, why, topics in files())
    genres = "".join(f"<option>{g}</option>" for g in dict.fromkeys(t["genre"] for t in data["tracks"]))
    page = (ROOT / "docs/panel_template.html").read_text()
    for name, value in {"menu": menu, "stage": stage, "count": str(len(drawn)), "genres": genres, "heads": "".join(f"<th>{f}</th>" for f in CREDITS), "rows": rows, "files": cards}.items():
        page = page.replace("{{" + name + "}}", value)
    (ROOT / "outputs" / OUT).write_text(page)
    saved = json.loads((ROOT / "data/deck_claims.json").read_text())
    deck.claims[:] = saved[SLIDES]["cells"]
    deck.save_claims(OUT, page.replace("</p>", "</p>\n"))
    print(f"Wrote {OUT}: {len(drawn)} slides, {len(data['tracks'])} tracks, {len(files())} files")


if __name__ == "__main__":
    main()
