"""Step 4. Write outputs/DSP_DISCOVERY_STRATEGY_DECK.md. Every result is read from a workbook cell, so the two can't disagree.

Run: .venv/bin/python deck.py
"""
import csv, json, re
from collect import ROOT
from score import GENRES

CELLS = json.loads((ROOT / "data/cells.json").read_text())
claims = []


def say(key, kind="pct"):
    """The workbook value as the deck shows it, with a note of which cell it came from."""
    sheet, cell, value = CELLS[key]
    shown = value if isinstance(value, str) else f"{value:.0%}" if kind == "pct" else f"{value:.0f}"
    if not isinstance(value, str):
        claims.append({"key": key, "sheet": sheet, "cell": cell, "as": kind, "shown": shown})
    return shown


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(r) + " |" for r in rows)])


def fill(text):
    """Replace every {{key}} with its workbook value."""
    return re.sub(r"\{\{(num:)?((?:any|gap|search|ux|pie)\|[^}]+)\}\}", lambda m: say(m[2], "num" if m[1] else "pct"), text)


def used_sources(text):
    with open(ROOT / "data/sources.csv", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if f"[{r['id']}]" in text]


def save_claims(name, text):
    """Keep what the audit needs. Percentages quoted from other people's research must sit on a line that names its source."""
    plain = re.sub(r"<style>.*?</style>|<[^>]+>", "", text, flags=re.S)
    own = {c["shown"] for c in claims if c["as"] == "pct"}
    external = sorted({p for line in plain.splitlines() if re.search(r"\[S\d+\]", line) for p in re.findall(r"\d+(?:\.\d+)?%", line)} - own)
    path = ROOT / "data/deck_claims.json"
    saved = json.loads(path.read_text()) if path.exists() else {}
    saved = {k: v for k, v in saved.items() if "." in k}
    path.write_text(json.dumps({**saved, name: {"cells": claims, "external": external}}, ensure_ascii=False, indent=1))
    return external


def main():
    text = (ROOT / "docs/deck_template.md").read_text()
    text = text.replace("{{genre_table}}", table(["Genre (10 tracks each)", "Commercial facts", "Creator credits", "Gap, points"],
        [[g, say(f"gap|{g}|commercial"), say(f"gap|{g}|creator"), f"**{say(f'gap|{g}|gap', 'num')}**"] for g in [*GENRES, "All 50"]]))
    text = text.replace("{{creator_table}}", table(["Credit", *GENRES, "All 50", "95% range"],
        [[f, *[say(f"any|{f}|{g}") for g in GENRES], f"**{say(f'any|{f}|All')}**", f"{say(f'any|{f}|low')} to {say(f'any|{f}|high')}"] for f in ("Songwriters/Composers", "Producers", "Mix/Mastering Engineers")]))
    roles = {"writer": "Rap songwriters", "producer": "Dance producers", "mixer": "Dance mixers", "composer": "Classical composers", "conductor": "Conductors", "all": "All searches"}
    text = text.replace("{{search_table}}", table(["Who was searched for", "Searches", "Exact name", "Known aliases", "Credit held under any name"],
        [[n, say(f"search|{r}|n", "num"), say(f"search|{r}|exact"), say(f"search|{r}|alias"), say(f"search|{r}|linked")] for r, n in roles.items()]))
    text = text.replace("{{ux_table}}", table(["Service", "Rating (judged)", "Points checked"], [[p, say(f"ux|{p}|score"), say(f"ux|{p}|max", "num")] for p in ("TIDAL", "Spotify", "Apple Music", "YouTube Music")]))
    text = fill(text)
    used = used_sources(text)
    text = text.replace("{{sources}}", "\n".join(f"- [{r['id']}] [{r['title']}]({r['url']}), {r['publisher']}, {r['date']}. {r['how_far_checked']}." for r in used))
    (ROOT / "outputs/DSP_DISCOVERY_STRATEGY_DECK.md").write_text(text)
    external = save_claims("DSP_DISCOVERY_STRATEGY_DECK.md", text)
    print(f"Wrote DSP_DISCOVERY_STRATEGY_DECK.md: {len(claims)} numbers from the workbook, {len(external)} from cited sources")


if __name__ == "__main__":
    main()
