# Find the people behind the song
**A credit-visibility strategy for streaming services and distributors**

*Rebecca Wu · Data collected December 26 to 27, 2026 · Every result below comes from `dsp_credit_benchmark.xlsx`*

---

## Slide 1. The short version

- **The basics are nearly complete.** For 50 Grammy-winning recordings, open music data holds 95% of the commercial facts (artist, label, ISRC, release date) but 71% of the creator credits (writers, producers, mix or mastering engineers).
- **The hole is in classical and jazz, not hip-hop.** The gap is 45 points in classical and 47 in jazz, against 7 in hip-hop.
- **Names hide credits that already exist.** Searching a person's name exactly as the winners' list prints it gave a complete answer 43% of the time. Using aliases already stored in the same database raised that to 70%.

**Recommendation:** connect each person's names first, then collect the missing classical and jazz credits.

---

## Slide 2. Why this matters now

- The UK government's 2026 study found songwriter credits on 33% to 100% of distributors' catalogs, and no writer information on 20% of recordings that people had played [S1].
- Spotify widened its credits in November 2025 to cover producers, engineers, writers and featured artists. The credits come from labels and distributors, so what isn't delivered can't be shown [S6].
- In interviews with 27 listeners, people judged music search on two things: whether it worked and how much effort it took [S3]. A search that misses half of someone's songs fails on both.

**So what:** services are building credit features on top of supply they don't control.

---

## Slide 3. What was measured

| Part | What it is | Type |
|---|---|---|
| Coverage | 50 recordings, 10 per genre, 8 credit fields, read from MusicBrainz and Wikidata | **Observed** |
| Search test | 90 searches with a known right answer from Wikipedia's Grammy winners' tables [S24] | **Simulated** |
| Product rubric | 8 questions about 4 services, rated from published help pages | **Judged** |

The Recording Academy chose the tracks: one category per genre, last ten ceremonies [S23]. These are among the best-documented recordings anywhere, so ordinary music is probably worse.

---

## Slide 4. The gap is in classical and jazz

*Observed. sample_size: 50 tracks, 10 per genre. source: MusicBrainz + Wikidata.*

| Genre (10 tracks each) | Commercial facts | Creator credits | Gap, points |
|---|---|---|---|
| Pop | 100% | 100% | **0** |
| Hip-Hop | 100% | 93% | **7** |
| Classical | 95% | 50% | **45** |
| Jazz | 80% | 33% | **47** |
| Electronic | 100% | 80% | **20** |
| All 50 | 95% | 71% | **24** |

- I expected hip-hop and electronic to be weakest, because so many people work on each track. The data says otherwise.
- One jazz winner, John Daversa's "Don't Fence Me In", had no MusicBrainz entry I could find.

**So what:** aim the first clean-up at classical and jazz. With 10 tracks per genre this is a strong lead, not proof.

---

## Slide 5. Which credits go missing

*Observed. sample_size: 50 tracks. source: MusicBrainz + Wikidata.*

| Credit | Pop | Hip-Hop | Classical | Jazz | Electronic | All 50 | 95% range |
|---|---|---|---|---|---|---|---|
| Songwriters/Composers | 100% | 90% | 90% | 40% | 80% | **80%** | 67% to 89% |
| Producers | 100% | 100% | 30% | 30% | 80% | **68%** | 54% to 79% |
| Mix/Mastering Engineers | 100% | 90% | 30% | 30% | 80% | **66%** | 52% to 78% |

- Of 150 creator credits checked, 43 were missing and 6 sat only on the album, so they can't be tied to one song with certainty.
- Classical composers are nearly always credited. The producers and engineers of the same recordings mostly aren't.

---

## Slide 6. Credited, but not findable

*Simulated. sample_size: 90 searches. source: MusicBrainz, scored against the Grammy winners' lists. A search counts only if every right track comes back.*

| Who was searched for | Searches | Exact name | Known aliases | Credit held under any name |
|---|---|---|---|---|
| Rap songwriters | 44 | 30% | 75% | 75% |
| Dance producers | 20 | 50% | 60% | 75% |
| Dance mixers | 14 | 50% | 57% | 79% |
| Classical composers | 7 | 71% | 86% | 86% |
| Conductors | 5 | 80% | 80% | 80% |
| All searches | 90 | 43% | 70% | 77% |

- The winners' list says Dijon McFarlane. The database shows Mustard. Rap writers are usually printed under legal names, so an exact search finds 30% of them and an alias-aware one finds 75%.
- One missing link can hide many people. The "Savage" remix has a composition entry with no writers of its own, only a pointer to the original song. All nine winning writers vanish from that search.

**So what:** joining up names is probably the cheapest gain here, because it needs no new credits.

---

## Slide 7. Where the services stand

*Judged from published pages, not tested by hand. source: see the rubric tab.*

| Service | Rating (judged) | Points checked |
|---|---|---|
| TIDAL | 100% | 12 |
| Spotify | 69% | 16 |
| Apple Music | 71% | 14 |
| YouTube Music | 50% | 12 |

- **TIDAL** rates highest on the questions I could check. Part of the evidence is its 2019 launch notice [S12], and I couldn't open its help center, so confirm in the app before quoting this.
- **Spotify** shows the full team, but only songwriters with a Songwriter Page are clickable [S7]. Its search help lists filters for artist, label, year and genre, and none for writer, producer or engineer [S15].
- **Apple Music** shows detailed credits on the web even without a subscription [S11]. An outside check found the names don't lead anywhere [S14].
- **YouTube Music** lists writers, producers and performers when the label sends them [S13].

**So what:** most services now *show* credits. The open space is *searching* by them.

---

## Slide 8. Recommendations for streaming services

| Priority | Do this | Because | Measure it by |
|---|---|---|---|
| 1 | Give each person one identity that holds their legal, stage and past names | Exact-name searches were complete 43% of the time, alias-aware ones 70% | Share of credit searches that return every right track |
| 2 | Add writer, producer and engineer filters to search | No such filter appears in Spotify's published list [S15] | Use of the filters, and plays that follow |
| 3 | Make every credited name open a page, engineers included | TIDAL is the only one of the four found to do this [S14] | Taps from credits to another song |
| 4 | Say "not supplied" when a credit is missing, and link to how to fix it | An empty space looks as if nobody did the job | Credits corrected within 30 days |

---

## Slide 9. Recommendations for distributors and labels

| Priority | Do this | Because |
|---|---|---|
| 1 | Ask for producer and engineer on every classical and jazz delivery | Classical producers were found on 30% of tracks and jazz producers on 30% |
| 2 | Attach credits to the track, not only the album | 6 credits here couldn't be tied to one song |
| 3 | Collect legal name, stage name and an identifier such as ISNI or IPI together | Almost no distributor in the UK study supplied writer IPIs [S1] |
| 4 | Copy the writers across when a remix or new version is delivered | One unlinked remix hid nine writers |

---

## Slide 10. A 90-day pilot

**Question:** does joining names and filling classical and jazz credits help people find more music?

1. **Days 1 to 30.** Pick 1,000 classical and jazz recordings. Measure coverage. Have a person check 100 by hand.
2. **Days 31 to 60.** Join names, request missing credits from labels, and log how long each fix takes.
3. **Days 61 to 90.** Show tappable credits and role filters to a random half of listeners.

| Decide by | Target I propose |
|---|---|
| Complete answers to credit searches | Up by at least 20 points |
| Wrong links between two people | Fewer than 1 in 100 checked |
| Plays that start from a credit | Higher in the test group, with the test size set beforehand |

These targets are proposals, not forecasts. There is no revenue figure here because no public data supports one.

---

## Slide 11. What this can't tell you

- **Open databases stand in for streaming services.** Spotify, Apple and others hold credits the public can't download. One outside check found engineers for "Not Like Us" on Spotify [S14]. MusicBrainz lists no mix or mastering engineer for it.
- **Two sources, not three.** Discogs now requires a login to read its API, so it isn't measured. Spotify's developer policy rules out benchmarking [S18], so its API wasn't used.
- **Volunteers write MusicBrainz.** Some gaps show what volunteers care about, not what labels fail to deliver.
- **Small samples.** The 95% ranges are wide, and award winners aren't a random sample of music.
- **The searches are mine.** No real listener typed them, and 82 of the 90 have only one right track, because the sample is small.

---

## Sources

- [S1] [Executive Summary: Music streaming metadata report](https://www.gov.uk/government/publications/music-streaming-metadata-report-and-project-update/executive-summary-music-streaming-metadata-report), UK Intellectual Property Office, 2026-04-14. Read in full.
- [S3] [Just Give Me What I Want: How People Use and Evaluate Music Search (Hosey et al.)](https://doi.org/10.1145/3290605.3300529), CHI 2019, ACM, 2019. Abstract read.
- [S6] [Spotlighting the people, connections, and stories behind your music](https://artists.spotify.com/en/blog/spotlighting-the-people-connections-and-stories-behind-your-music), Spotify for Artists, 2025-11-19. Read.
- [S7] [Clickable song credits on Spotify; Songwriter Pages on Spotify](https://support.spotify.com/us/artists/article/song-credits/), Spotify support, Accessed 2026-12-26. Read.
- [S11] [View song credits in Apple Music on the web](https://support.apple.com/guide/music-web/view-song-credits-apdm3b93fb16/web), Apple Support, Accessed 2026-12-26. Read.
- [S12] [TIDAL Launches Enhanced Credits Feature](https://www.prnewswire.com/news-releases/tidal-launches-enhanced-credits-feature-to-spotlight-all-the-individuals-creating-music-300879572.html), TIDAL press release, 2019-07-02. Read.
- [S13] [View song credits in YouTube Music](https://support.google.com/youtubemusic/answer/13420518?hl=en), YouTube Music Help, Accessed 2026-12-26. Read.
- [S14] [How to find out who produced a song](https://tracknack.com/blog/how-to-find-out-who-produced-a-song), Tracknack, 2026-10. Key parts read.
- [S15] [Search on Spotify](https://support.spotify.com/us/article/search/), Spotify support, Accessed 2026-12-26. Read.
- [S18] [Spotify Developer Policy](https://developer.spotify.com/policy), Spotify for Developers, Accessed 2026-12-26. Relevant section read.
- [S23] [Annual Grammy Awards winners, 59th to 68th](https://www.grammy.com/awards/68th-annual-grammy-awards-2025), Recording Academy, 2017 to 2026. Read.
- [S24] [Best Rap Song, Dance/Electronic Recording, Orchestral Performance](https://en.wikipedia.org/wiki/Grammy_Award_for_Best_Rap_Song), Wikipedia, Accessed 2026-12-26. Read.
