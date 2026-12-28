"""Step 3. Build outputs/dsp_credit_benchmark.xlsx from data/results.json, data/rubric.csv and data/sources.csv.

Run: .venv/bin/python workbook.py
Every percentage is a live Excel formula over the track-by-track tab. The value is saved beside it so previews work too.
"""
import csv, json
import xlsxwriter
from xlsxwriter.utility import xl_col_to_name as col, xl_rowcol_to_cell as ref
from collect import ROOT
from score import COMMERCIAL, CREATOR, EDITION, FIELDS, FOUND, GENRES, MISSING, NA, NOT_MEASURED, NOT_OFFERED, is_found, wilson

OUT = ROOT / "outputs/dsp_credit_benchmark.xlsx"
CARD, GRID, RUBRIC, SEARCH, SOURCES = "Executive Scorecard", "Track-by-Track Credit Matrix", "Product UX & Search Rubric", "Simulated Search Test", "Sources & Method"
FIRST, LAST = 6, 55  # Excel rows of the 50 tracks on the matrix tab
BLOCKS = ["Any open source", "MusicBrainz", "Wikidata", "Discogs"]
PLATFORMS = ["Spotify", "Apple Music", "TIDAL", "YouTube Music"]
ROLES = {"writer": "Songs written by a named rap songwriter", "producer": "Tracks produced by a named dance producer", "mixer": "Tracks mixed by a named dance mixer",
         "composer": "Recordings of a named classical composer", "conductor": "Recordings led by a named conductor"}
WINNERS = "https://en.wikipedia.org/wiki/Grammy_Award_for_"  # + category
INK, LINE = "#1F2A44", "#D5DAE3"


def block_col(block, field):
    return 6 + BLOCKS.index(block) * len(FIELDS) + FIELDS.index(field)


def wikidata_pages():
    """The Wikidata item that supplied the most facts for each track, linked from the matrix."""
    pages = {}
    for path in sorted((ROOT / "data/cache/wikidata").glob("*.json")):
        for row in json.loads(path.read_text())["reply"]["results"]["bindings"]:
            pages.setdefault(row["track"]["value"], []).append(row["item"]["value"].replace("http://", "https://"))
    return {t: max(sorted(set(p)), key=p.count) for t, p in pages.items()}


def build():
    data = json.loads((ROOT / "data/results.json").read_text())
    tracks, grid = data["tracks"], data["grid"]
    book = xlsxwriter.Workbook(OUT)
    base = {"font_name": "Arial", "font_size": 10, "valign": "vcenter"}
    F = lambda **k: book.add_format({**base, **k})
    title, sub, h2 = F(bold=True, font_size=18, font_color=INK), F(font_color="#5A6478", text_wrap=True, valign="top"), F(bold=True, font_size=13, font_color=INK)
    head = F(bold=True, bg_color=INK, font_color="white", text_wrap=True, border=1, border_color=LINE, align="center")
    text, wrap = F(border=1, border_color=LINE), F(border=1, border_color=LINE, text_wrap=True)
    pct, pts, num = [F(border=1, border_color=LINE, align="center", num_format=n) for n in ("0%", '0" pts"', "0")]
    boldpct = F(border=1, border_color=LINE, align="center", num_format="0%", bold=True)
    link, pages = F(border=1, border_color=LINE, font_color="#1757AC", underline=1), wikidata_pages()
    small = F(border=1, border_color=LINE, font_size=8)
    mid = F(border=1, border_color=LINE, align="center", text_wrap=True)
    good, warn, bad, grey = F(bg_color="#D9F0E1", font_color="#14532D"), F(bg_color="#FDF0CC", font_color="#7A4B00"), F(bg_color="#F9D9D6", font_color="#8A1C13"), F(bg_color="#ECEEF2", font_color="#6B7280")
    sheets = {n: book.add_worksheet(n) for n in (CARD, GRID, RUBRIC, SEARCH, SOURCES)}
    for s in sheets.values():
        s.hide_gridlines(2)
        s.set_landscape(), s.fit_to_pages(1, 0)
    cells = {}  # name -> (sheet, cell, value): lets the deck quote exact cells

    def put(ws, name, r, c, formula, fmt, value, key=None):
        ws.write_formula(r, c, formula, fmt, "" if value is None else value)
        if key:
            cells[key] = [name, ref(r, c), value]

    # --- Track-by-track tab -------------------------------------------------
    m = sheets[GRID]
    m.write(0, 0, "Track-by-track credit matrix", title)
    m.write(1, 0, "OBSERVED. 50 Grammy-winning recordings, 10 per genre. 'Missing' means the open database has no entry, not that nobody did the job.", F(font_color="#5A6478"))
    m.write(2, 0, "Found on album only = the credit sits on the album, so it can't be tied to one song with certainty. Not offered = that source has no place for this credit. CHECK IT YOURSELF: click a track name for its public MusicBrainz page, or an award for the published list of winners.", F(font_color="#5A6478"))
    for c, h in enumerate(["track_id", "Genre", "Award year", "Artist", "Track", "Award category"]):
        m.write(4, c, h, head)
    for b in BLOCKS:
        c0 = block_col(b, FIELDS[0])
        m.merge_range(3, c0, 3, c0 + len(FIELDS) - 1, b if b != "Discogs" or b in data["measured"] else "Discogs (not measured: needs a free token)", head)
        for f in FIELDS:
            m.write(4, block_col(b, f), f, head)
    extra = block_col("Discogs", FIELDS[-1]) + 1
    m.merge_range(3, extra, 3, extra + 4, "Who is credited", head)
    for k, h in enumerate(["Writers found", "Producers found", "Mix and mastering engineers found", "Note", "Wikidata page"]):
        m.write(4, extra + k, h, head)
    for i, t in enumerate(tracks):
        r, g = FIRST - 1 + i, grid[t["track_id"]]
        for c, k in enumerate(["track_id", "genre", "ceremony", "artist", "title", "category"]):
            m.write(r, c, int(t[k]) if k == "ceremony" else t[k], text)
        for f in FIELDS:
            for b in BLOCKS[1:]:
                m.write(r, block_col(b, f), g[b][f]["status"], mid)
            a = [ref(r, block_col(b, f)) for b in BLOCKS[1:]]
            has = lambda s: "OR(" + ",".join(f'{x}="{s}"' for x in a) + ")"
            put(m, GRID, r, block_col(BLOCKS[0], f), f'=IF({a[0]}="{NA}","{NA}",IF({has(FOUND)},"{FOUND}",IF({has(EDITION)},"{EDITION}","{MISSING}")))', mid, g[BLOCKS[0]][f]["status"])
        for k, f in enumerate(CREATOR):
            m.write(r, extra + k, ", ".join(g[BLOCKS[0]][f]["values"]), text)
        m.write(r, extra + 3, t["note"], text)
        if t["mb_recording"]:
            m.write_url(r, 4, f"https://musicbrainz.org/recording/{t['mb_recording']}", link, t["title"])
        m.write_url(r, 5, WINNERS + t["category"].replace(" ", "_"), link, t["category"])
        if t["track_id"] in pages:
            m.write_url(r, extra + 4, pages[t["track_id"]], link)
        else:
            m.write(r, extra + 4, "None found", text)
    area = f"G{FIRST}:{col(extra - 1)}{LAST}"
    for s, f in ((FOUND, good), (EDITION, warn), (MISSING, bad), (NA, grey), (NOT_OFFERED, grey), (NOT_MEASURED, grey)):
        m.conditional_format(area, {"type": "cell", "criteria": "==", "value": f'"{s}"', "format": f})
    m.freeze_panes(5, 5), m.autofilter(4, 0, LAST - 1, extra + 4)
    widths = [max(len(str(t[k])) for t in tracks) + 2 for k in ("track_id", "genre")] + [8] + [min(46, max(len(t[k]) for t in tracks) + 2) for k in ("artist", "title", "category")]
    for c, w in enumerate(widths):
        m.set_column(c, c, w)
    m.set_column(6, extra - 1, 14), m.set_column(extra, extra + 2, 44), m.set_column(extra + 3, extra + 4, 42), m.set_row(4, 32)

    # --- Scorecard ----------------------------------------------------------
    s = sheets[CARD]
    q = f"'{GRID}'!"
    rng = lambda c: f"{q}${col(c)}${FIRST}:${col(c)}${LAST}"
    genre_rng = rng(1)

    def share(block, field, genre=None):
        """Formula and value for the share of applicable tracks with this credit."""
        c = rng(block_col(block, field))
        extra_if = f'{genre_rng},"{genre}",' if genre else ""
        n_if = f'COUNTIF({genre_rng},"{genre}")' if genre else f"ROWS({c})"
        k = f'(COUNTIFS({extra_if}{c},"{FOUND}")+COUNTIFS({extra_if}{c},"{EDITION}"))'
        n = f'({n_if}-COUNTIFS({extra_if}{c},"{NA}"))'
        mine = [grid[t["track_id"]][block][field] for t in tracks if genre in (None, t["genre"])]
        kv, nv = sum(map(is_found, mine)), sum(x["status"] != NA for x in mine)
        return f'=IF({n}=0,"No cases",{k}/IF({n}=0,1,{n}))', (kv / nv if nv else "No cases"), n, nv, kv

    s.write(0, 0, "Streaming credit visibility: executive scorecard", title)
    s.merge_range(1, 0, 1, 11, f"How much of the story behind a recording can be found in open music data? 50 Grammy-winning recordings, 10 per genre, collected {data['collected'][-1]}. "
                  "These are among the best-documented recordings, so everyday music is probably worse. Open databases stand in for streaming services, whose own credit data isn't public.", sub)
    s.set_row(1, 42)
    row = 3
    s.write(row, 0, "1. Can the credit be found in at least one open source?", h2)
    top = row + 1
    for c, h in enumerate(["Credit", *GENRES, "All 50", "95% range, low", "95% range, high", "sample_size", "source", "type"]):
        s.write(top, c, h, head)
    for i, f in enumerate(FIELDS):
        r = top + 1 + i
        s.write(r, 0, f, text)
        for c, g in enumerate(GENRES, 1):
            fx, v, *_ = share("Any open source", f, g)
            put(s, CARD, r, c, fx, pct, v, f"any|{f}|{g}")
        fx, v, n, nv, kv = share("Any open source", f)
        put(s, CARD, r, 6, fx, boldpct, v, f"any|{f}|All")
        lo, hi = wilson(kv, nv)
        p, N = ref(r, 6), ref(r, 9)
        for c, sign, val in ((7, "-", lo), (8, "+", hi)):
            put(s, CARD, r, c, f"=({p}+1.96^2/(2*{N}){sign}1.96*SQRT({p}*(1-{p})/{N}+1.96^2/(4*{N}^2)))/(1+1.96^2/{N})", pct, val, f"any|{f}|{'low' if c == 7 else 'high'}")
        put(s, CARD, r, 9, "=" + n, num, nv, f"any|{f}|n")
        s.write(r, 10, " + ".join(data["measured"]), small), s.write(r, 11, "Observed", text)
    t1 = (top + 1, top + len(FIELDS))
    s.conditional_format(t1[0], 1, t1[1], 6, {"type": "3_color_scale", "min_type": "num", "mid_type": "num", "max_type": "num", "min_value": 0, "mid_value": 0.6, "max_value": 1, "min_color": "#F4B6AF", "mid_color": "#FBE8B6", "max_color": "#B7E1C5"})

    row = t1[1] + 2
    s.write(row, 0, "2. The attribution gap: commercial facts against creator credits", h2)
    top = row + 1
    for c, h in enumerate(["Genre", "Commercial facts", "Creator credits", "Attribution gap", "sample_size", "source", "type"]):
        s.write(top, c, h, head)
    for i, g in enumerate([*GENRES, "All 50"]):
        r, c = top + 1 + i, (GENRES.index(g) + 1 if g in GENRES else 6)
        s.write(r, 0, g, text)
        vals = []
        for k, group in ((1, COMMERCIAL), (2, CREATOR)):
            at = [ref(t1[0] + FIELDS.index(f), c) for f in group]
            v = sum(cells[f"any|{f}|{g if g in GENRES else 'All'}"][2] for f in group) / len(group)
            vals.append(v)
            put(s, CARD, r, k, f"=AVERAGE({','.join(at)})", pct, v, f"gap|{g}|{'commercial' if k == 1 else 'creator'}")
        put(s, CARD, r, 3, f"=({ref(r, 1)}-{ref(r, 2)})*100", pts, (vals[0] - vals[1]) * 100, f"gap|{g}|gap")
        put(s, CARD, r, 4, f'=COUNTIF({genre_rng},"{g}")' if g in GENRES else f"=ROWS({genre_rng})", num, 10 if g in GENRES else 50)
        s.write(r, 5, " + ".join(data["measured"]), small), s.write(r, 6, "Observed", text)
    t2 = (top + 1, top + 6)
    s.conditional_format(t2[0], 3, t2[1], 3, {"type": "data_bar", "bar_color": "#E08A7D", "bar_solid": True, "min_type": "num", "min_value": 0, "max_type": "num", "max_value": 100})
    s.merge_range(t2[1] + 1, 0, t2[1] + 1, 6, "Commercial facts = main artist, label, ISRC, release date. Creator credits = writers, producers, mix or mastering engineers. With 10 tracks per genre, treat differences between genres as leads, not proof.", sub)
    s.set_row(t2[1] + 1, 28)

    row = t2[1] + 3
    s.write(row, 0, "3. Which source holds the credit?", h2)
    top = row + 1
    for c, h in enumerate(["Credit", "MusicBrainz", "of which tied to the song itself", "Wikidata", "Discogs", "sample_size", "source", "type"]):
        s.write(top, c, h, head)
    for i, f in enumerate(FIELDS):
        r = top + 1 + i
        s.write(r, 0, f, text)
        fx, v, n, nv, _ = share("MusicBrainz", f)
        put(s, CARD, r, 1, fx, pct, v, f"mb|{f}")
        c = rng(block_col("MusicBrainz", f))
        kv = sum(grid[t["track_id"]]["MusicBrainz"][f]["status"] == FOUND for t in tracks)
        put(s, CARD, r, 2, f'=COUNTIF({c},"{FOUND}")/{n}', pct, kv / nv, f"mbtrack|{f}")
        for k, b in ((3, "Wikidata"), (4, "Discogs")):
            st = {grid[t["track_id"]][b][f]["status"] for t in tracks} - {NA}
            if len(st) == 1 and st & {NOT_OFFERED, NOT_MEASURED}:
                s.write(r, k, st.pop(), mid)
            else:
                fx, v, *_ = share(b, f)
                put(s, CARD, r, k, fx, pct, v, f"{b.lower()}|{f}")
        put(s, CARD, r, 5, "=" + n, num, nv)
        s.write(r, 6, "The source in each column", small), s.write(r, 7, "Observed", text)
    t3 = (top + 1, top + len(FIELDS))

    row = t3[1] + 2
    s.write(row, 0, "4. Could a listener or A&R find everything one person made? (simulated)", h2)
    top = row + 1
    for c, h in enumerate(["Search", "Searches run", "Complete answer, exact name typed", "Complete answer, known aliases used", "Complete answer, credit held under any name", "sample_size", "source", "type"]):
        s.write(top, c, h, head)
    hits = [x for x in data["search"] if x["source"] == "MusicBrainz"]
    sr = f"'{SEARCH}'!"
    n0, n1 = 6, 5 + len(hits)
    for i, (role, label) in enumerate([*ROLES.items(), ("all", "All searches")]):
        r = top + 1 + i
        mine = [x for x in hits if role in (x["role"], "all")]
        role_rng = f"{sr}$A${n0}:$A${n1}"
        cond = f'{role_rng},"{role}",' if role != "all" else ""
        s.write(r, 0, label, wrap)
        put(s, CARD, r, 1, f'=COUNTIF({role_rng},"{role}")' if role != "all" else f"=ROWS({role_rng})", num, len(mine), f"search|{role}|n")
        for k, (mode, letter) in enumerate((("exact", "F"), ("alias", "G"), ("linked", "H")), 2):
            v = sum(len(x[mode]) == len(x["tracks"]) for x in mine) / len(mine)
            put(s, CARD, r, k, f'=COUNTIFS({cond}{sr}${letter}${n0}:${letter}${n1},"Yes")/{ref(r, 1)}', pct, v, f"search|{role}|{mode}")
        put(s, CARD, r, 5, f"={ref(r, 1)}", num, len(mine))
        s.write(r, 6, "MusicBrainz vs Grammy lists", small), s.write(r, 7, "Simulated", text)
    t4 = (top + 1, top + 6)
    s.conditional_format(t4[0], 2, t4[1], 4, {"type": "data_bar", "bar_color": "#8FB8DE", "bar_solid": True, "min_type": "num", "min_value": 0, "max_type": "num", "max_value": 1})

    def chart(kind, name, series, x, y, **size):
        ch = book.add_chart(kind)
        for item in series:
            ch.add_series(item)
        ch.set_title({"name": name, "name_font": {"name": "Arial", "size": 12, "color": INK}, "overlay": False})
        ch.set_legend({"position": "bottom", "font": {"name": "Arial", "size": 9}})
        ch.set_size({"width": 560, "height": 300, **size})
        s.insert_chart(x, y, ch, {"object_position": 3})
        return ch
    ch = chart({"type": "column"}, "Creator credits trail commercial facts, most in classical and jazz",
               [{"name": [CARD, t2[0] - 1, k], "categories": [CARD, t2[0], 0, t2[1], 0], "values": [CARD, t2[0], k, t2[1], k], "fill": {"color": c}, "gap": 60,
                 "data_labels": {"value": True, "num_format": "0%", "font": {"name": "Arial", "size": 8}}} for k, c in ((1, "#9AA6BD"), (2, "#D1604F"))], t2[0] - 1, 8)
    ch.set_y_axis({"min": 0, "max": 1, "num_format": "0%", "major_gridlines": {"visible": True, "line": {"color": "#E6E9EF"}}}), ch.set_x_axis({"num_font": {"name": "Arial", "size": 9}})
    # Small table behind the pie: every creator credit on every track, by where it was found
    row = t4[1] + 3
    s.write(row, 0, "5. All creator credits checked (chart data)", h2)
    for c, h in enumerate(["Where it was found", "Credits", "Share", "sample_size", "source", "type"]):
        s.write(row + 1, c, h, head)
    creators = [rng(block_col("Any open source", f)) for f in CREATOR]
    total = 0
    for i, (st, label) in enumerate(((FOUND, "On the song"), (EDITION, "On the album only"), (MISSING, "Missing"))):
        v = sum(grid[t["track_id"]]["Any open source"][f]["status"] == st for t in tracks for f in CREATOR)
        r = row + 2 + i
        s.write(r, 0, label, text)
        put(s, CARD, r, 1, "=" + "+".join(f'COUNTIF({c},"{st}")' for c in creators), num, v, f"pie|{st}|n")
        put(s, CARD, r, 2, f"={ref(r, 1)}/SUM({ref(row + 2, 1, True, True)}:{ref(row + 4, 1, True, True)})", pct, v / 150, f"pie|{st}")
        put(s, CARD, r, 3, f"=SUM({ref(row + 2, 1, True, True)}:{ref(row + 4, 1, True, True)})", num, 150)
        s.write(r, 4, " + ".join(data["measured"]), small), s.write(r, 5, "Observed", text)
    chart({"type": "pie"}, "Where 150 creator credits were found", [{"categories": [CARD, row + 2, 0, row + 4, 0], "values": [CARD, row + 2, 1, row + 4, 1],
          "points": [{"fill": {"color": c}} for c in ("#4C9F70", "#E9B949", "#D1604F")], "data_labels": {"percentage": True, "font": {"name": "Arial", "size": 10}}}], t4[0] - 1, 8, width=420)
    s.set_column(0, 0, 44), s.set_column(1, 9, 18), s.set_column(10, 10, 22), s.set_column(11, 11, 12)
    for r in (4, t2[0] - 1, t3[0] - 1, t4[0] - 1):
        s.set_row(r, 44)
    s.freeze_panes(3, 1)

    # --- Rubric -------------------------------------------------------------
    u = sheets[RUBRIC]
    with open(ROOT / "data/rubric.csv", encoding="utf-8") as f:
        rub = list(csv.DictReader(f))
    crit = list(dict.fromkeys(x["criterion"] for x in rub))
    u.write(0, 0, "Product UX and search rubric", title)
    u.merge_range(1, 0, 1, 11, "JUDGED, NOT MEASURED. My ratings from published help pages and one outside check, read on 2026-12-26. The apps were not tested by hand. 2 = documented and works broadly, 1 = partial, 0 = documented as absent, or nothing found in the help pages read. "
                  "Blank = not verified, and left out of the total.", sub)
    u.set_row(1, 44)
    for c, h in enumerate(["What was judged", "Why it matters", *PLATFORMS, "sample_size", "source", "type"]):
        u.write(3, c, h, head)
    for i, k in enumerate(crit):
        r, mine = 4 + i, {x["platform"]: x for x in rub if x["criterion"] == k}
        u.write(r, 0, k, wrap), u.write(r, 1, mine["Spotify"]["why_it_matters"], wrap)
        for c, p in enumerate(PLATFORMS, 2):
            v = mine[p]["score"]
            u.write(r, c, int(v) if v else "Not verified", mid)
        put(u, RUBRIC, r, 6, f"=COUNT({ref(r, 2)}:{ref(r, 5)})", num, sum(bool(mine[p]["score"]) for p in PLATFORMS))
        u.write(r, 7, "; ".join(sorted({z for p in PLATFORMS for z in mine[p]["source"].split("; ") if z != "-"}, key=lambda z: int(z[1:]))), wrap), u.write(r, 8, "Judged", text)
    end = 3 + len(crit)
    for k, (label, fmt) in enumerate((("Score, share of points available", boldpct), ("Points checked out of", num))):
        r = end + 1 + k
        u.write(r, 0, label, F(border=1, border_color=LINE, bold=True)), u.write(r, 1, "", text)
        for c, p in enumerate(PLATFORMS, 2):
            v = [int(x["score"]) for x in rub if x["platform"] == p and x["score"]]
            a = f"{ref(4, c)}:{ref(end, c)}"
            put(u, RUBRIC, r, c, f"=SUM({a})/(2*COUNT({a}))" if k == 0 else f"=2*COUNT({a})", fmt, sum(v) / (2 * len(v)) if k == 0 else 2 * len(v), f"ux|{p}|{'score' if k == 0 else 'max'}")
        put(u, RUBRIC, r, 6, f"=COUNT({ref(4, 2)}:{ref(end, 5)})", num, sum(bool(x["score"]) for x in rub))
        u.write(r, 7, "Ratings above", text), u.write(r, 8, "Judged", text)
    u.conditional_format(4, 2, end, 5, {"type": "cell", "criteria": "==", "value": '"Not verified"', "format": grey})
    for v, f in ((2, good), (1, warn), (0, bad)):
        u.conditional_format(4, 2, end, 5, {"type": "formula", "criteria": f"=AND(ISNUMBER(C5),C5={v})", "format": f})
    r0 = end + 5
    u.write(r0 - 1, 0, "Evidence behind each rating", h2)
    for c, h in enumerate(["What was judged", "Platform", "Rating"]):
        u.write(r0, c, h, head)
    u.merge_range(r0, 3, r0, 6, "Evidence", head), u.write(r0, 7, "source", head), u.write(r0, 8, "type", head)
    for i, x in enumerate(rub):
        r = r0 + 1 + i
        u.write(r, 0, x["criterion"], wrap), u.write(r, 1, x["platform"], text), u.write(r, 2, int(x["score"]) if x["score"] else "Not verified", mid)
        u.merge_range(r, 3, r, 6, x["evidence"], wrap), u.write(r, 7, x["source"], text), u.write(r, 8, "Judged", text), u.set_row(r, 30)
    u.set_column(0, 0, 36), u.set_column(1, 1, 36), u.set_column(2, 5, 17), u.set_column(6, 6, 12), u.set_column(7, 7, 18), u.set_column(8, 8, 11), u.freeze_panes(4, 1)

    # --- Search test --------------------------------------------------------
    k = sheets[SEARCH]
    k.write(0, 0, "Simulated search test", title)
    k.merge_range(1, 0, 1, 8, "SIMULATED. Each row is one search, such as 'songs written by Aubrey Graham'. The right answer comes from the names on the Grammy winners' lists, not from the database being tested. "
                  "Complete = every right track in the 50 came back. No real listener typed these.", sub)
    k.set_row(1, 32)
    for c, h in enumerate(["Role", "Name on the winners' list", "Right tracks", "How many", "Credited under any name", "Complete: exact name", "Complete: known aliases", "Complete: any name", "source"]):
        k.write(4, c, h, head)
    k.set_row(4, 32)
    yes = lambda got, x: "Yes" if len(got) == len(x["tracks"]) else "No"
    for i, x in enumerate(hits):
        for c, v in enumerate([x["role"], x["person"], ", ".join(x["tracks"]), len(x["tracks"]), len(x["linked"]), yes(x["exact"], x), yes(x["alias"], x), yes(x["linked"], x), "MusicBrainz"]):
            k.write(5 + i, c, v, mid if c > 2 else text)
    for v, f in (("Yes", good), ("No", bad)):
        k.conditional_format(5, 5, n1 - 1, 7, {"type": "cell", "criteria": "==", "value": f'"{v}"', "format": f})
    k.set_column(0, 0, 12), k.set_column(1, 1, 38), k.set_column(2, 2, 34), k.set_column(3, 8, 15), k.freeze_panes(5, 2), k.autofilter(4, 0, n1 - 1, 8)

    # --- Sources ------------------------------------------------------------
    o = sheets[SOURCES]
    o.write(0, 0, "Sources and method", title)
    notes = ["Sample: the winner of one Grammy category per genre at each of the last ten ceremonies (2017 to 2026). For classical albums, the first track of the winning album.",
             "Observed: read from MusicBrainz and Wikidata. Simulated: the search test. Judged: the product rubric.",
             "Album credits count only from official editions by the track's own artist. Compilations and DJ mixes are left out.",
             "Discogs is not measured because its API now needs a token. Spotify and Deezer APIs were not used, because their terms rule out benchmarking (S18) and local copies (S19)."]
    for i, n in enumerate(notes):
        o.merge_range(1 + i, 0, 1 + i, 7, n, sub), o.set_row(1 + i, 28)
    with open(ROOT / "data/sources.csv", encoding="utf-8") as f:
        src = list(csv.reader(f))
    for c, h in enumerate(["ID", "Title", "Publisher", "Date", "Type", "Link", "What it supports", "How far it was checked"]):
        o.write(6, c, h, head)
    for i, line in enumerate(src[1:]):
        for c, v in enumerate(line):
            o.write_url(7 + i, c, v, F(border=1, border_color=LINE, font_color="#1D4ED8", underline=1, text_wrap=True), v[:80]) if c == 5 else o.write(7 + i, c, v, wrap)
        o.set_row(7 + i, 44)
    for c, w in enumerate((6, 44, 28, 20, 20, 48, 52, 30)):
        o.set_column(c, c, w)
    o.freeze_panes(7, 2)
    book.set_properties({"title": "Streaming credit visibility benchmark"})
    book.close()
    (ROOT / "data/cells.json").write_text(json.dumps(cells, ensure_ascii=False, indent=1))
    print(f"Wrote {OUT.name}: {len(cells)} named results")
    return cells


if __name__ == "__main__":
    build()
