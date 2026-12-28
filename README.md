# Credit Visibility Benchmark

**When you love a song, can you find the people who made it, and everything else they made?**

| | |
|---|---|
| **Why** | Streaming services now show credits, but a credit nobody can search for doesn't help anyone get discovered. |
| **What** | A test of 50 Grammy-winning recordings: which credits exist in open music data, and which can be found. |
| **How** | I read 8 credit fields per track from MusicBrainz and Wikidata, then ran 90 simulated searches against Wikipedia's tables of Grammy winners. |
| **Purpose** | To show services and distributors which credit problem to fix first. |
| **Insight** | Searching the name as the winners' list prints it worked 43% of the time. Using aliases the database already holds made it 70%. |
| **Takeaway** | Join up people's names first, then fill in classical and jazz producers and engineers. |

## Open it
Double-click `Start.command`, then choose a number. Or open the files directly:
- **[Review panel](outputs/PROJECT_PANEL.html): start here.** Flip through the slides, look up any track and open every file
- [PowerPoint](outputs/CREDIT_VISIBILITY_SLIDES.pptx): 12 slides with speaker notes
- [Workbook](outputs/dsp_credit_benchmark.xlsx): scorecard, track-by-track matrix, product rubric, search test, sources
- [Strategy deck](outputs/DSP_DISCOVERY_STRATEGY_DECK.md): 11 slides with recommendations and a 90-day pilot
- [Brief](outputs/CREDIT_VISIBILITY_BRIEF.html): the short version, ready to print
- [Interview outline](outputs/INTERVIEW_OUTLINE.md): 6 slides, with what to say and likely questions

## What I found
| Genre (10 tracks each) | Commercial facts | Creator credits | Gap |
|---|---|---|---|
| Pop | 100% | 100% | 0 points |
| Hip-Hop | 100% | 93% | 7 |
| Electronic | 100% | 80% | 20 |
| Classical | 95% | 50% | 45 |
| Jazz | 80% | 33% | 47 |

I expected hip-hop and electronic to be weakest. They weren't.

## How it works
| Step | File |
|---|---|
| Fetch and save every reply, one request a second | `collect.py` |
| Score the credits and run the searches | `score.py` |
| Build the workbook with live formulas | `workbook.py` |
| Write the deck from workbook cells | `deck.py` |
| Write the brief and the interview outline the same way | `brief.py` |
| Write the PowerPoint, then the review panel that shows it | `slides.py`, `panel.py` |
| Check the files, including a second calculation of every formula | `audit.py` |

The 50 tracks are in `data/sample.csv`, the right answers in `data/answer_key.csv`, and all 25 sources in `data/sources.csv`. The rules and reasons are in [the method notes](docs/METHOD.md).

## Check it yourself
In the workbook's track-by-track tab, click a track name to open its public [MusicBrainz](https://musicbrainz.org) page, or an award to open the list of winners. The last column links to [Wikidata](https://www.wikidata.org). One track, *Don't Fence Me In*, has no MusicBrainz link because I found no entry for it.

## Limits
- Open databases stand in for streaming services, whose own credit data isn't public.
- Discogs isn't measured yet. It needs a free token in `.env`.
- Spotify's API wasn't used, because its developer policy rules out benchmarking.
- The product ratings come from help pages. I didn't test the apps by hand.
- Ten tracks per genre gives leads, not proof. Award winners are better documented than most music.

## Data and credit
- Credits come from [MusicBrainz](https://musicbrainz.org/doc/About/Data_License) and [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing), both CC0 for the data used here.
- Winners' names were read from Wikipedia's Grammy tables and checked against [grammy.com](https://www.grammy.com). This project isn't connected to the Recording Academy or any streaming service.
- I set the question, the genres and the rules. The code was written with Claude.

## Related project
*20 Music Projects* counts missing **codes** (ISWC and ISRC). This one looks at missing **people**.
