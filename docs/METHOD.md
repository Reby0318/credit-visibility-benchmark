# How the benchmark works

## The question
When a recording's facts are easy to find, are the people who made it just as easy to find?

## Choices, and why
| Choice | Reason |
|---|---|
| 50 Grammy winners, 10 per genre, 2017 to 2026 | The Recording Academy picks the tracks, so I can't pick ones that suit my argument. Every winner was checked on grammy.com. |
| One category per genre | Best Pop Solo Performance, Rap Song, Dance/Electronic Recording, Orchestral Performance, and the main jazz solo or performance award |
| First track of a winning classical album | That award goes to an album. A fixed rule avoids choosing a convenient track. |
| MusicBrainz and Wikidata | Both are open data that anyone may use and check |
| Names on the winners' lists as the answer key | The right answers come from outside the databases being tested. The names were read from Wikipedia's winners' tables. |

## Three kinds of number
| Label | Meaning |
|---|---|
| **Observed** | Read from a database reply saved in `data/cache/` |
| **Simulated** | A search I ran by rule, with a known right answer. No real listener typed it. |
| **Judged** | My rating of a published help page. I did not test the apps by hand. |

## Rules
- **Found:** the credit is attached to the recording or its composition.
- **Found on album only:** the credit sits on an official album or single by the same artist. Compilations and DJ mixes don't count.
- **Missing:** the database has no entry. The person still did the work.
- **Not applicable:** the winners' list names no featured artist.
- **Not offered:** Wikidata has no dedicated property for mix or mastering engineers that I could find.
- **Attribution gap:** average share found for main artist, label, ISRC and release date, minus the average for writers, producers and engineers.
- **95% range:** Wilson's method, which stays honest with small samples. It describes chance only. Grammy winners aren't a random sample of music.
- **Search test:** a search is complete only if every right track in the sample comes back. "Exact name" compares the name as printed on the winners' list. "Known aliases" adds the other names MusicBrainz stores. "Any name" also adds stage names I matched by hand in `data/answer_key.csv`.

## What was left out on purpose
| Source | Why |
|---|---|
| Spotify Web API | Its [developer policy](https://developer.spotify.com/policy) says not to analyze Spotify content for benchmarking. Its published documentation was read instead. |
| Deezer API | Its [terms](https://developers.deezer.com/termsofuse) rule out local copies and separate databases. |
| [Spotify Global Music Dataset](https://www.kaggle.com/datasets/wardabilal/spotify-global-music-dataset-20092025) on Kaggle | Its page lists popularity, followers and genres, but no writers, producers or engineers. It was taken from Spotify's API, so the policy above is a concern too. |
| Discogs | Its API now asks for a login even to read one release. Add a free token to `.env` to measure it. Read Discogs' API terms first: the page refused automated reading, so I haven't checked them. |

## Limits
- Open databases stand in for streaming services. They show what public data can support, not what Spotify or Apple hold.
- MusicBrainz is written by volunteers, so gaps partly reflect what volunteers care about.
- Award winners are better documented than most music.
- Ten tracks per genre is enough to find leads, not to rank genres.
- The rubric depends on what companies publish. TIDAL's help center couldn't be opened, and its launch notice is from 2019.
