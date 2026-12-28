"""Step 1. Fetch what each public source says about the 50 tracks. Raw replies are kept in data/cache/.

Run: .venv/bin/python collect.py            uses the saved replies, fetches only what is missing
     .venv/bin/python collect.py --refresh  fetches everything again
No account is needed. Discogs is read only if its token is in .env.
Spotify and Deezer are left out on purpose: their developer terms rule out benchmarking and local copies. See docs/METHOD.md.
"""
import csv, hashlib, http.client, json, pathlib, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).parent
CACHE = ROOT / "data/cache"
AGENT = "CreditVisibilityBenchmark/1.0 (non-commercial student research)"
GAP = {"musicbrainz": 1.1, "wikidata": 1.0, "discogs": 1.1}  # seconds between requests
_last, REFRESH = {}, "--refresh" in sys.argv


def env():
    """Keys from .env, or an empty dictionary."""
    path, out = ROOT / ".env", {}
    if path.exists():
        for line in path.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                if value.strip():
                    out[key.strip()] = value.strip().strip("\"'")
    return out


def fetch(source, name, url, headers=None, body=None):
    """One JSON reply: from the cache if we have it, otherwise from the internet, slowly and with retries."""
    path = CACHE / source / f"{name}.json"
    if path.exists() and not REFRESH:
        return json.loads(path.read_text())["reply"]
    pause = 0
    for attempt in range(25):
        time.sleep(max(0, _last.get(source, 0) + GAP[source] - time.time()) + pause)
        _last[source] = time.time()
        try:
            request = urllib.request.Request(url, body, {"User-Agent": AGENT, "Accept": "application/json", **(headers or {})})
            with urllib.request.urlopen(request, timeout=40) as r:
                reply = json.load(r)
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                reply = {"error": 404}
                break
            if e.code in (401, 403):
                raise SystemExit(f"{source} refused the request ({e.code}). Check the key in .env.")
            problem, pause = e, int(e.headers.get("Retry-After") or 2)  # a busy site says how long to wait
        except (OSError, http.client.HTTPException, json.JSONDecodeError) as e:  # dropped connection, sleep or a cut-off reply
            problem, pause = e, min(2 ** attempt, 20)
    else:
        raise SystemExit(f"{source} did not answer: {problem}. Saved replies are kept; run again to continue.")
    for artist in reply.get("artists", []):  # listener tags are under a stricter licence and are never used here
        artist.pop("tags", None)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"url": url, "fetched": time.strftime("%Y-%m-%d"), "reply": reply}, ensure_ascii=False, indent=1))
    return reply


def sample():
    with open(ROOT / "data/sample.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def musicbrainz(tracks):
    """Two replies a track: the recording itself, then every edition it appears on."""
    base = "https://musicbrainz.org/ws/2/"
    for n, t in enumerate(tracks, 1):
        if t["mb_recording"]:
            fetch("musicbrainz", f"{t['track_id']}_recording", f"{base}recording/{t['mb_recording']}?fmt=json&inc=aliases+artist-credits+isrcs+artist-rels+work-rels+work-level-rels+url-rels")
            fetch("musicbrainz", f"{t['track_id']}_editions", f"{base}release?recording={t['mb_recording']}&limit=100&fmt=json&inc=artist-credits+labels+release-groups+artist-rels+url-rels")
        if n % 5 == 0:
            print(f"MusicBrainz: {n} of {len(tracks)} tracks", flush=True)


def saved(source, name):
    path = CACHE / source / f"{name}.json"
    return json.loads(path.read_text())["reply"] if path.exists() else None


def own_editions(t):
    """Editions credited to the track's own artist. Compilations by 'Various Artists' and DJ mixes are left out."""
    rec, ed = saved("musicbrainz", f"{t['track_id']}_recording"), saved("musicbrainz", f"{t['track_id']}_editions")
    if not rec or not ed:
        return []
    artists = {c["artist"]["id"] for c in rec["artist-credit"]}
    own = [r for r in ed["releases"] if artists & {c["artist"]["id"] for c in r["artist-credit"]} and r.get("status") in ("Official", None)
           and not {"Compilation", "DJ-mix"} & set(r["release-group"].get("secondary-types", []))]
    return sorted(own, key=lambda r: r.get("date") or "9999")


def credited(t):
    """MusicBrainz IDs of everyone credited on a track, its composition or its own editions."""
    rec = saved("musicbrainz", f"{t['track_id']}_recording")
    if not rec:
        return set()
    links = rec["relations"] + [r for x in rec["relations"] if x.get("work") for r in x["work"].get("relations", [])] + [r for e in own_editions(t) for r in e.get("relations", [])]
    return {r["artist"]["id"] for r in links if r.get("artist")}


def aliases(tracks):
    """Other names MusicBrainz stores for those people. Track replies leave these out for songwriters."""
    ids = sorted(set().union(*map(credited, tracks)))
    for n in range(0, len(ids), 50):
        query = "arid:(" + " OR ".join(ids[n:n + 50]) + ")"
        name = "names_" + hashlib.sha1(query.encode()).hexdigest()[:8]
        fetch("musicbrainz", name, "https://musicbrainz.org/ws/2/artist?" + urllib.parse.urlencode({"query": query, "limit": 100, "fmt": "json"}))


def wikidata(tracks):
    """Items that point at the same recording, single or composition through a MusicBrainz ID or ISRC."""
    keys = []
    for t in tracks:
        rec = saved("musicbrainz", f"{t['track_id']}_recording")
        if rec:
            ids = [("P4404", t["mb_recording"])] + [("P1243", i) for i in rec.get("isrcs", [])]
            ids += [("P435", r["work"]["id"]) for r in rec["relations"] if r.get("work")]
            ids += [("P436", g) for g in sorted({r["release-group"]["id"] for r in own_editions(t) if r["release-group"].get("primary-type") == "Single"})]
            keys += [f'("{t["track_id"]}" wdt:{p} "{v}")' for p, v in ids]
    fields = {"performer": "P175", "composer": "P86", "lyricist": "P676", "producer": "P162", "label": "P264", "date": "P577", "isrc": "P1243"}
    union = " UNION ".join(f'{{ ?item wdt:{p} ?v . BIND("{f}" AS ?field) }}' for f, p in fields.items())
    query = ("SELECT DISTINCT ?track ?via ?item ?field ?v ?vLabel WHERE { VALUES (?track ?via ?id) { " + " ".join(keys) + " } ?item ?via ?id . "
             + union + ' SERVICE wikibase:label { bd:serviceParam wikibase:language "en,mul". } }')
    name = "all_" + hashlib.sha1(query.encode()).hexdigest()[:8]
    fetch("wikidata", name, "https://query.wikidata.org/sparql", {"Accept": "application/sparql-results+json"},
          urllib.parse.urlencode({"query": query, "format": "json"}).encode())


def discogs(tracks, token):
    """Uses the exact Discogs release MusicBrainz links to, so no title guessing. Tracks without a link are left unmeasured."""
    for t in tracks:
        ids = [r["url"]["resource"].rstrip("/").split("/")[-1].split("-")[0] for e in own_editions(t) for r in e["relations"] if r["type"] == "discogs"]
        if ids:
            fetch("discogs", t["track_id"], f"https://api.discogs.com/releases/{ids[0]}", {"Authorization": f"Discogs token={token}"})


def main():
    tracks, keys = sample(), env()
    musicbrainz(tracks)
    aliases(tracks)
    wikidata(tracks)
    if "DISCOGS_TOKEN" in keys:
        discogs(tracks, keys["DISCOGS_TOKEN"])
    for s in GAP:
        n = len(list((CACHE / s).glob("*.json")))
        print(f"{s:12} {n} saved replies" if n else f"{s:12} not measured (no token in .env)")


if __name__ == "__main__":
    main()
