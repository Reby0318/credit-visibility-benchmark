# Six slides for an interview

**Find the people behind the song** · Rebecca Wu · about 6 minutes, one minute a slide

*Put only the "On the slide" text on screen. The rest is for you. Results come from `dsp_credit_benchmark.xlsx`.*

---

## Slide 1. When you love a song, can you find who made it?

**On the slide**
- 50 Grammy-winning recordings, 5 genres
- Commercial facts found: **95%**
- Creator credits found: **71%**

**Show:** the two percentages, large, side by side.

**Say:** "Streaming services now show song credits. I wanted to know how much of that information exists in open music data, and whether you can search by it. For Grammy winners, the artist, label, recording code and release date are nearly always there. The writers, producers and engineers often aren't."

**They may ask: why does this matter to a business?**
A 2026 UK government study found no writer information on 20% of recordings that people had played [S1]. Credits are also a way to lead a listener to the next song. I haven't put a revenue figure on that, because I found no public data to support one.

---

## Slide 2. How I tested it

**On the slide**
- 10 winners each from pop, hip-hop, classical, jazz and electronic
- 8 credit fields, read from MusicBrainz and Wikidata
- 90 simulated searches with known right answers

**Show:** three boxes in a row: sample, coverage, search test.

**Say:** "I used Grammy winners so I couldn't pick songs that suited my argument. The right answers for the searches came from the published winners' tables, not from the databases I was testing. I kept what I observed separate from what I simulated."

**They may ask: why not use Spotify's data?**
Its developer policy rules out analyzing its content for benchmarking [S18]. I used open data that anyone can check.

---

## Slide 3. The gap is in jazz and classical

**On the slide**

| Genre | Commercial facts | Creator credits | Gap, points |
|---|---|---|---|
| Jazz | 80% | 33% | 47 |
| Classical | 95% | 50% | 45 |
| Electronic | 100% | 80% | 20 |
| Hip-Hop | 100% | 93% | 7 |
| Pop | 100% | 100% | 0 |

**Show:** the genre bar chart from the HTML brief.

**Say:** "I expected hip-hop and electronic to be worst, because so many people work on each track. The data said otherwise. Jazz and classical had gaps of 47 and 45 points. Classical composers are nearly always named, but producers were found on only 30% of those tracks."

**They may ask: is ten tracks per genre enough?**
Enough to show where to look, not to prove a ranking. That's why I recommend a larger pilot before anyone spends real money.

---

## Slide 4. Some people are credited but can't be found

**On the slide**
- Exact name: **43%** of searches complete
- With known aliases: **70%**
- Rap songwriters: **30%** to **75%**

**Show:** two bars, before and after. Add the example: Dijon McFarlane = Mustard.

**Say:** "This is the finding I'd act on first. The winners' list says Dijon McFarlane, and the database shows Mustard. The same database already stores his other names. Using aliases like that raised complete answers from 43% to 70% without collecting one new credit."

**They may ask: could joining names link the wrong people?**
Yes, and that's the main risk. So the pilot has a limit: fewer than 1 wrong link in every 100 checked.

---

## Slide 5. What I'd do first

**On the slide**
1. Connect each person's legal, stage and past names
2. Collect producer and engineer credits for jazz and classical
3. Test both in 90 days, on 1,000 recordings

**Show:** a three-step timeline: measure, fix, test with listeners.

**Say:** "Names come first because the information is already there. Then I'd ask labels and distributors for the missing credits. In the last month, a random half of listeners would see tappable credits and role filters. I'd look for complete search answers to rise by at least 20 points."

**They may ask: where did 20 points come from?**
It's a target I propose, not a forecast. Aliases alone moved my small test from 43% to 70%, so it's ambitious but reasonable to test.

---

## Slide 6. What I'm sure of, and what I'm not

**On the slide**
- **Observed:** credit coverage in two open databases
- **Simulated:** the searches. No real listener typed them
- **Not known:** what streaming services hold privately

**Show:** the three lines, nothing else.

**Say:** "Open data isn't the same as what Spotify or Apple hold. Volunteers write MusicBrainz, so some gaps show what volunteers care about. With access to your own catalog, I'd run the same test there first. The method would carry over."

**They may ask: did you write the code yourself?**
Be straightforward. For example: "I used Claude to write and run the code. I set the question, the genres, the credit fields and the rules for honest labels." Change this to match what you did, and be ready to explain any number on these slides.

---

## Before the interview

- **Practice two examples:** "Mustard", and the "Savage" remix, whose entry only points to the original song and so hides all nine winning writers.
- **Learn two definitions.** *ISRC* is the code for one recording. *Attribution gap* is the share of commercial facts found minus the share of creator credits found.
- **Leave out the app ratings** unless you've checked them in the apps. They come from help pages.
- **Change the last line of slide 6** to name the company you're meeting.

## Sources

- [S1] [Executive Summary: Music streaming metadata report](https://www.gov.uk/government/publications/music-streaming-metadata-report-and-project-update/executive-summary-music-streaming-metadata-report), UK Intellectual Property Office, 2026-04-14.
- [S18] [Spotify Developer Policy](https://developer.spotify.com/policy), Spotify for Developers, Accessed 2026-12-26.
