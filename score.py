"""Step 2. Turn the saved replies into findings: data/results.json. Nothing here goes online.

Run: .venv/bin/python score.py
"""
import collections, json, math, re, unicodedata
from collect import CACHE, ROOT, own_editions, sample, saved
import csv

FIELDS = ["Primary Artist", "Featured Artists", "Songwriters/Composers", "Producers", "Mix/Mastering Engineers", "Record Label", "ISRC", "Release Date"]
CREATOR, COMMERCIAL = FIELDS[2:5], ["Primary Artist", "Record Label", "ISRC", "Release Date"]
GENRES = ["Pop", "Hip-Hop", "Classical", "Jazz", "Electronic"]
WRITER = {"writer", "composer", "lyricist", "librettist"}
FOUND, EDITION, MISSING, NA, NOT_OFFERED, NOT_MEASURED = "Found", "Found on album only", "Missing", "Not applicable", "Not offered", "Not measured"


def norm(name):
    name = unicodedata.normalize("NFKD", name.replace("‐", "-").replace("Ø", "O").replace("ø", "o"))
    return re.sub(r"[\W_]+", "", "".join(c for c in name if not unicodedata.combining(c)).casefold())  # keeps every alphabet


def people(relations, types):
    """Everyone linked in these roles: shown name, plus the other names MusicBrainz knows them by."""
    out = {}
    for r in relations or []:
        if r["type"] in types and r.get("artist"):
            a = r["artist"]
            out[a["name"]] = sorted({x["name"] for x in a.get("aliases", [])} | ({r["target-credit"]} if r.get("target-credit") else set()))
    return out


def cell(status, values=()):
    return {"status": status, "values": list(values)}


def pick(track_level, edition_level=()):
    return cell(FOUND, track_level) if track_level else cell(EDITION, edition_level) if edition_level else cell(MISSING)


def names_in(wanted, have):
    have = [norm(h) for h in have]
    return [w for w in wanted if norm(w) and any(norm(w) in h for h in have)]


def featured(t, credited):
    wanted = [n.strip() for n in t["featured"].split(";") if n.strip()]
    if not wanted:
        return cell(NA)
    got = names_in(wanted, credited)
    return cell(FOUND, got) if len(got) == len(wanted) else cell(MISSING, got)


def score_musicbrainz(t):
    rec, eds = saved("musicbrainz", f"{t['track_id']}_recording"), own_editions(t)
    if not rec:
        return {f: featured(t, []) if f == "Featured Artists" else cell(MISSING) for f in FIELDS}, {}
    ed_rel = [r for e in eds for r in e.get("relations", [])]
    works = [r for x in rec["relations"] if x.get("work") for r in x["work"].get("relations", [])]
    roles = {"writer": people(works, WRITER), "composer": people(works, WRITER), "producer": people(rec["relations"], {"producer"}),
             "mixer": people(rec["relations"], {"mix"}), "mastering": people(rec["relations"], {"mastering"}), "conductor": people(rec["relations"], {"conductor"})}
    on_album = {"producer": people(ed_rel, {"producer"}), "mixer": people(ed_rel, {"mix"}), "mastering": people(ed_rel, {"mastering"}), "conductor": people(ed_rel, {"conductor"})}
    labels = sorted({l["label"]["name"] for e in eds for l in e.get("label-info", []) if l.get("label")})
    credit = [c["name"] for c in rec["artist-credit"]]
    out = {"Primary Artist": pick(credit), "Featured Artists": featured(t, credit), "Songwriters/Composers": pick(roles["writer"]),
           "Producers": pick(roles["producer"], on_album["producer"]),
           "Mix/Mastering Engineers": pick({**roles["mixer"], **roles["mastering"]}, {**on_album["mixer"], **on_album["mastering"]}),
           "Record Label": pick(labels), "ISRC": pick(rec.get("isrcs")), "Release Date": pick([rec["first-release-date"]] if rec.get("first-release-date") else [])}
    return out, {r: {**on_album.get(r, {}), **roles[r]} for r in roles}


def score_wikidata(tracks):
    """Recording facts count only if the item is this recording or single; writer facts may also come from the composition."""
    rows = [{k: v["value"] for k, v in b.items()} for p in sorted((CACHE / "wikidata").glob("all_*.json"), key=lambda p: p.stat().st_mtime)[-1:]
            for b in json.loads(p.read_text())["reply"]["results"]["bindings"]]
    out, roles = {}, {}
    for t in tracks:
        mine = [r for r in rows if r["track"] == t["track_id"]]
        by_item = collections.defaultdict(list)
        for r in mine:
            by_item[r["item"]].append(r)
        artists = [norm(a) for a in t["artist"].split(";")]
        exact = {i for i, rs in by_item.items() if any(not r["via"].endswith("P435") for r in rs) or any(r["field"] == "performer" and norm(r["vLabel"]) in artists for r in rs)}
        get = lambda f, only_exact=True: sorted({r["vLabel"] for r in mine if r["field"] == f and (r["item"] in exact or not only_exact)})
        writers = sorted(set(get("composer", False)) | set(get("lyricist", False)))
        out[t["track_id"]] = {"Primary Artist": pick(get("performer")), "Featured Artists": featured(t, get("performer")), "Songwriters/Composers": pick(writers),
                              "Producers": pick(get("producer")), "Mix/Mastering Engineers": cell(NOT_OFFERED), "Record Label": pick(get("label")),
                              "ISRC": pick(get("isrc")), "Release Date": pick([d[:10] for d in get("date")])}
        roles[t["track_id"]] = {"writer": {w: [] for w in writers}, "composer": {w: [] for w in writers}, "producer": {p: [] for p in get("producer")}}
    return out, roles


def score_discogs(t):
    d = saved("discogs", t["track_id"])
    if not d or "error" in d:
        return {f: cell(NA if f == "Featured Artists" and not t["featured"] else NOT_MEASURED) for f in FIELDS}
    title = norm(t["title"].split("(")[0].split(":")[-1])
    song = next((x for x in d.get("tracklist", []) if title and title in norm(x["title"])), {})
    def who(*words):
        find = lambda credits: [c["name"] for c in credits or [] if any(w in c.get("role", "").lower() for w in words)]
        return find(song.get("extraartists")), find([c for c in d.get("extraartists", []) if not c.get("tracks")])
    codes = [i["value"] for i in d.get("identifiers", []) if "isrc" in i.get("type", "").lower()]
    credited = [a["name"] for a in (song.get("artists") or d.get("artists", []))] + [c["name"] for c in song.get("extraartists", []) if "featuring" in c.get("role", "").lower()] + [song.get("title", "")]
    writer, album_writer = who("written", "composed", "songwriter", "lyrics", "music by")
    return {"Primary Artist": pick([a["name"] for a in d.get("artists", [])]), "Featured Artists": featured(t, credited), "Songwriters/Composers": pick(writer, album_writer),
            "Producers": pick(*who("producer", "produced")), "Mix/Mastering Engineers": pick(*who("mixed", "mastered", "mastering")), "Record Label": pick([l["name"] for l in d.get("labels", [])]),
            "ISRC": pick(codes), "Release Date": pick([d["released"]] if d.get("released") else [])}


def is_found(c):
    return c["status"] in (FOUND, EDITION)


def wilson(k, n, z=1.96):
    """95% range for a share. It stays honest with samples as small as 10 (Wilson, 1927)."""
    if not n:
        return None, None
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, mid - half), min(1, mid + half)


def search_test(roles_by_source):
    """Simulated searches with a known right answer: each person-and-role on the Grammy winners' lists is one search."""
    with open(ROOT / "data/answer_key.csv", encoding="utf-8") as f:
        key = list(csv.DictReader(f))
    aliases = {}  # other names MusicBrainz knows, gathered from every saved recording
    for roles in roles_by_source["MusicBrainz"].values():
        for found in roles.values():
            for name, known in found.items():
                aliases.setdefault(name, set()).update(known)
    for path in (CACHE / "musicbrainz").glob("names_*.json"):
        for a in json.loads(path.read_text())["reply"]["artists"]:
            aliases.setdefault(a["name"], set()).update(x["name"] for x in a.get("aliases", []))
    groups = []
    for r in key:
        printed, names = norm(r["printed_name"]), {norm(n) for n in [r["printed_name"], *r["other_names"].split("|")] if n}
        # The same person printed two ways (Kendrick Duckworth, Kendrick Lamar) is one search. Two members of one band stay separate.
        same = next((g for g in groups if g["role"] == r["role"] and (printed in g["names"] or norm(g["person"]) in names)), None)
        if same:
            same["names"] |= names
            same["tracks"].append(r["track_id"])
        else:
            groups.append({"role": r["role"], "person": r["printed_name"], "names": names, "tracks": [r["track_id"]]})
    out = []
    for g in groups:
        typed = norm(g["person"])
        for source, roles in roles_by_source.items():
            exact, alias, linked = [], [], []
            for t in g["tracks"]:
                got = roles.get(t, {}).get(g["role"], {})
                shown = {norm(n) for n in got}
                known = shown | ({norm(x) for n in got for x in aliases.get(n, ())} if source == "MusicBrainz" else set())
                if typed in shown:
                    exact.append(t)
                if typed in known:
                    alias.append(t)
                if g["names"] & known:
                    linked.append(t)
            out.append({"source": source, "role": g["role"], "person": g["person"], "tracks": sorted(g["tracks"]), "exact": exact, "alias": alias, "linked": linked})
    return out


def main():
    tracks = sample()
    grid, roles = {}, {"MusicBrainz": {}, "Wikidata": {}}
    wd, roles["Wikidata"] = score_wikidata(tracks)
    for t in tracks:
        i = t["track_id"]
        mb, roles["MusicBrainz"][i] = score_musicbrainz(t)
        grid[i] = {"MusicBrainz": mb, "Wikidata": wd[i], "Discogs": score_discogs(t)}
        grid[i]["Any open source"] = {}
        for f in FIELDS:
            cells = [grid[i][s][f] for s in ("MusicBrainz", "Wikidata", "Discogs")]
            best = next((c for level in (FOUND, EDITION) for c in cells if c["status"] == level), None)
            grid[i]["Any open source"][f] = best or cell(NA if mb[f]["status"] == NA else MISSING)
    fetched = sorted({json.loads(p.read_text())["fetched"] for p in CACHE.glob("*/*.json")})
    out = {"collected": fetched, "tracks": tracks, "grid": grid, "roles": roles, "search": search_test(roles),
           "measured": [s for s in ("MusicBrainz", "Wikidata", "Discogs") if any((CACHE / s.lower()).glob("*.json"))]}
    (ROOT / "data/results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for s in [*out["measured"], "Any open source"]:
        print(s)
        for f in FIELDS:
            cells = {g: [grid[t["track_id"]][s][f] for t in tracks if t["genre"] == g] for g in GENRES}
            row = [f"{sum(map(is_found, c))}/{sum(x['status'] != NA for x in c)}" for c in cells.values()]
            print(f"  {f:25}", *[f"{x:>7}" for x in row], "  ", collections.Counter(x["status"] for c in cells.values() for x in c).most_common(3))
    print("\nSearch test: searches where every right track came back (exact name / known aliases / credited under any name)")
    for s in roles:
        for r in ("writer", "producer", "mixer", "composer", "conductor"):
            q = [x for x in out["search"] if x["source"] == s and x["role"] == r]
            print(f"  {s:12}{r:10} n={len(q):3}", *[sum(len(x[m]) == len(x["tracks"]) for x in q) for m in ("exact", "alias", "linked")])


if __name__ == "__main__":
    main()
