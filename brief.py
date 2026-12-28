"""Step 5. Write the HTML brief and the interview outline. Every result is read from a workbook cell, as in deck.py.

Run: .venv/bin/python brief.py
"""
import html, json, re
import deck
from collect import ROOT
from deck import fill, say, used_sources

GENRES = ["Jazz", "Classical", "Electronic", "Hip-Hop", "Pop"]  # widest gap first
ROLES = {"writer": "Rap songwriters", "producer": "Dance producers", "mixer": "Dance mixers", "composer": "Classical composers", "conductor": "Conductors", "all": "All searches"}


def bar(key, color, what):
    value = deck.CELLS[key][2]
    return f'<div class="bar" title="{html.escape(what)}: {say(key)}"><i style="width:{value:.1%};background:var(--{color})"></i>{say(key)}</div>'


def chart(rows, colors, caption):
    key = "".join(f'<span><i style="background:var(--{c})"></i>{n}</span>' for c, n in colors)
    body = "".join(f'<div class="row"><b>{name}<small>{sub}</small></b><div>{"".join(bar(k, c, f"{name}, {n.lower()}") for k, (c, n) in zip(keys, colors))}</div></div>' for name, sub, keys in rows)
    return f'<figure><div class="key">{key}</div>{body}<figcaption>{caption}</figcaption></figure>'


def brief():
    text = (ROOT / "docs/brief_template.html").read_text()
    text = text.replace("{{gap_chart}}", chart(
        [(g, f"{say(f'gap|{g}|gap', 'num')}-point gap", [f"gap|{g}|commercial", f"gap|{g}|creator"]) for g in GENRES],
        [("facts", "Commercial facts (artist, label, ISRC, release date)"), ("creators", "Creator credits (writers, producers, mix or mastering engineers)")],
        "Observed. Share of credits found in MusicBrainz or Wikidata, 10 tracks per genre."))
    text = text.replace("{{search_chart}}", chart(
        [(n, f"{say(f'search|{r}|n', 'num')} searches", [f"search|{r}|exact", f"search|{r}|alias"]) for r, n in ROLES.items()],
        [("before", "Exact name"), ("after", "With known aliases")],
        "Simulated. Share of MusicBrainz searches that returned every right track in the sample. The smaller groups are only examples."))
    text = fill(text)
    links = "".join(f'<li>[{r["id"]}] <a href="{html.escape(r["url"])}">{html.escape(r["title"])}</a>, {html.escape(r["publisher"])}, {r["date"]}.</li>' for r in used_sources(text))
    return text.replace("{{sources}}", f'<ul style="list-style:none;padding:0">{links}</ul>')


def interview():
    text = (ROOT / "docs/interview_template.md").read_text()
    text = text.replace("{{gap_rows}}", "\n".join(f"| {g} | {say(f'gap|{g}|commercial')} | {say(f'gap|{g}|creator')} | {say(f'gap|{g}|gap', 'num')} |" for g in GENRES))
    text = fill(text)
    return text.replace("{{sources}}", "\n".join(f"- [{r['id']}] [{r['title']}]({r['url']}), {r['publisher']}, {r['date']}." for r in used_sources(text)))


if __name__ == "__main__":
    for name, make in (("CREDIT_VISIBILITY_BRIEF.html", brief), ("INTERVIEW_OUTLINE.md", interview)):
        deck.claims.clear()
        text = make()
        (ROOT / "outputs" / name).write_text(text)
        deck.save_claims(name, text)
        print(f"Wrote {name}: {len(deck.claims)} numbers from the workbook")
