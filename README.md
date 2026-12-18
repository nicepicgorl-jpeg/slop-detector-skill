# slop-detector

A Claude skill that audits written content for signs of AI-generated "slop". It combines a local scanner (rules derived from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) guide) with a judgment pass by Claude, and returns a compact, line-level report.

> **It measures signal density, not authorship.** The source guide itself warns that detection tools and human judgment are both unreliable. Use this to find weak, generic, unverifiable or machine-sounding copy, not to accuse anyone.

## What you get

- **Two scores per document**
  - **AI-pattern score (0-100):** patterns catalogued by Wikipedia's AI Cleanup project: "AI vocabulary" clusters (*delve, tapestry, pivotal, underscore*...), significance puffery, negative parallelism ("it's not just X, it's Y"), superficial "-ing" tails, vague attributions, hedging disclaimers, em-dash density, and more.
  - **Generic/low-effort score (0-100):** adapted checks that human writers trigger too: paragraphs with no numbers, names or sources; platitudes; stock openers; FAQ answers that dodge the question; stuffed calls to action.
- **Hard artifacts, reported first:** chatbot leftovers ("I hope this helps"), `oaicite` / `utm_source=chatgpt.com` debris, unfilled `[Placeholders]`, `example.com` source links, knowledge-cutoff disclaimers, editing notes in HTML comments, and ISBNs that fail their checksum. Any one of these floors the AI score at 50.
- **Batch mode:** point it at a folder and get a ranked table (and CSV).
- **Input formats:** `.txt`, `.md`, `.html`, `.htm`, `.docx`, or stdin. Embedded base64 images are stripped automatically.
- **Runs locally.** Standard-library Python only. The only network use is the optional `--check-links` flag.

## Install

### Claude (web, desktop or mobile app)

1. Download **[`dist/slop-detector.zip`](slop-detector-skill/slop-detector-skill/dist)** from this repository (open the file on GitHub and use the download button).
2. In Claude, open your settings, find the **Skills** section (under Capabilities, depending on your plan and app version) and upload the zip.
3. Make sure the skill is switched on.

Skills may require a plan that supports them and, on team plans, admin permission. Menu names change between app versions; if you cannot find the upload option, check Anthropic's current help pages on custom skills.

### Claude Code

Copy the skill folder into your skills directory:

```bash
git clone <this-repo-url>
cp -r slop-detector-skill/slop-detector ~/.claude/skills/
```

(Use `.claude/skills/` inside a project to scope it to that project.)

## Use it

Attach or paste the content and ask in plain language:

- "Use the slop-detector skill to audit this draft."
- "Run slop-detector on every file in this folder and rank them."
- "Does this sound like AI? Check the citations too."

Claude runs the scanner, then does the part regexes cannot: reading flagged lines in context, testing whether sentences are generic ("could this paragraph be pasted into an article about a different subject?"), checking that claims have named sources, spotting dangling references and answers that do not answer their question, and writing the report.

### Run the scanner directly

```bash
python3 -I slop-detector/scripts/slop_scan.py draft.md                 # one file, full report
python3 -I slop-detector/scripts/slop_scan.py ./content --csv out.csv  # folder, ranked table + CSV
python3 -I slop-detector/scripts/slop_scan.py draft.html --json        # machine-readable
python3 -I slop-detector/scripts/slop_scan.py draft.md --check-links   # HEAD-check URLs and DOIs (needs internet)
cat draft.txt | python3 -I slop-detector/scripts/slop_scan.py -        # stdin
```

## Reading the scores

| Score | Band | Meaning |
|---|---|---|
| 0-14 | LOW | Little or no pattern density |
| 15-34 | SOME SIGNALS | A few patterns; usually fixable by tightening |
| 35-59 | ELEVATED | Several families of patterns co-occur; review for generic content and unsupported claims |
| 60+ | HIGH | Dense; verify every factual claim |
| any + RESIDUE | | A hard artifact is present |

| AI-pattern | Generic/low-effort | Typical meaning |
|---|---|---|
| High | High | Machine-style and padded; rewrite with real specifics |
| High | Low | Machine-style vocabulary and structure, but concrete content |
| Low | High | Weak, generic copy (any author); add specifics or cut |
| Low | Low | No pattern density; still do a claim and citation check |

A **low score does not mean the text is good or human.** The scanner cannot see unsupported claims, dangling references or fabricated sources that avoid tell-tale words. That is why the skill always adds a judgment pass.

Texts under 150 words get "low confidence", and densities are computed as if the text were at least 300 words so short excerpts do not saturate.

## Sample reports

All samples in [`examples/inputs`](slop-detector-skill/slop-detector-skill/examples/inputs) are **synthetic**, written for this repository. The AI-style sample is deliberately exaggerated.

```text
AI band           generic  words  file
 100 HIGH                43    350  ai_style_blog.md
 100 HIGH + RESIDUE       0     87  leftover_artifacts.md
  13 LOW                 29    293  generic_padded.md
   2 LOW                  2    322  human_blog.md
```

### 1. AI-style blog post (deliberately dense)

Full report: [`examples/reports/ai_style_blog.md`](slop-detector-skill/slop-detector-skill/examples/reports/ai_style_blog.md)

```text
SLOP AUDIT - examples/inputs/ai_style_blog.md
AI-pattern score 100/100 (HIGH) | Generic/low-effort score 43/100 (ELEVATED) | 350 words | confidence: medium
Signal density, not proof of authorship. See 'Not scored' below.

AI-PATTERN SIGNALS (from the Wikipedia catalog):
    pts hits   /1k  signal
     40   22 62.86  'AI vocabulary' density (co-occurring words)
     20    4 11.43  Undue emphasis on significance / legacy / broader trends
   17.1    2  5.71  Negative parallelism ('it's not X, it's Y', 'no X, no Y, just Z', 'Not X, but Y')
     15    5 14.29  Superficial analysis via trailing '-ing' phrase
     12    2  5.71  Vague attributions / overgeneralized opinions
     12    2  5.71  'Despite ... faces challenges' / Future Outlook formula
   12.0   15     0  Convergence bonus: 15 independent signal families fire together
    8.6    1  2.86  Hedging disclaimers / editorial commentary / source-availability caveats
    L3 [ai_vocabulary] ...[2023-24] ent software stands as a testament to how modern teams coll...  (21 distinct: additionally, crucial, cultivating, digital landscape, enhanced, enhances, ever-changing landscape, evolving landscape, fostering, highlighting, interplay, intricate)
    L3 [significance] ...ject management software stands as a testament to how modern teams collaborate. It's...
    L3 [negative_parallelism] ...t to how modern teams collaborate. It's not just a tool—it's a game-changing solution that empo...
    L7 [superficial_ing] ...enhances visibility across projects, ensuring that every stakeholder remains inf...
    L9 [vague_attribution] ...r remains informed. Additionally, experts agree that teams using these platforms s...
    L22 [challenges_formula] ...t forget to leverage free trials. Despite its many advantages, adopting project management software faces several challenges, including change management, trai...
    L20 [hedging_disclaimers] ...it comes to selecting a platform, it's important to note that no single solution fits every...

GENERIC / LOW-EFFORT SIGNALS (adapted; human writers trigger these too):
    pts hits   /1k  signal
     10    2  5.71  Chatbot-marketing clichés ('Let's break it down', 'dive deep', 'secret weapon', 'ahead of the curve') (ADAPTED)
      9    7  20.0  Low-specificity blocks (no numbers, names, or sources) - the page's regression-to-the-mean tell (ADAPTED proxy)
      8    3  8.57  Commercial-copy puffery (ADAPTED, not from the page)
      8    2  5.71  Stock rhetorical setups ('Here is the catch', 'Limits are real') (ADAPTED)
      8    1  2.86  Urgent call-to-action stuffed into body/FAQ copy ('email ... today') (ADAPTED)
    L30 [cliches_commercial] ...lock their full potential and stay one step ahead of the curve. Ready to take your t...
    L3 [low_specificity] ...In today's fast-paced digital landscape, project management software stands as a testament to how modern teams collaborate. It's not just a tool—it's......  (review lines: 3, 7, 9, 20, 22, 26, 30)
    L3 [puffery_commercial] ...orate. It's not just a tool—it's a game-changing solution that empowers organizatio...
    L3 [stock_openers] ...t Software: A Comprehensive Guide In today's fast-paced digital landscape, project managem...
    L30 [cta_urgency] ...take your team to the next level? Start your free trial today and experience the difference....

INFO (unscored): 17 sentences, mean 15.6 words, stdev 3.2, 94% of sentences are 8-20 words (very uniform = weak signal for newest models).
Not scored (page: ineffective indicators): perfect grammar, formal/'fancy' register, mixed registers, transitions in isolation, unsourced content.
```

### 2. Generic, padded copy (low AI score, high generic score)

This text has none of the AI vocabulary, but nearly every paragraph could be pasted into any article about any business. Full report: [`examples/reports/generic_padded.md`](slop-detector-skill/slop-detector-skill/examples/reports/generic_padded.md)

```text
SLOP AUDIT - examples/inputs/generic_padded.md
AI-pattern score 13/100 (LOW) | Generic/low-effort score 29/100 (SOME SIGNALS) | 293 words | confidence: medium
Signal density, not proof of authorship. See 'Not scored' below.

AI-PATTERN SIGNALS (from the Wikipedia catalog):
    pts hits   /1k  signal
   10.2    1  3.41  Hedging disclaimers / editorial commentary / source-availability caveats
    2.7    2  6.83  Rule-of-three triads ('A, B, and C') - weak
    L3 [hedging_disclaimers] ...ess comes to those who keep going. It is important to remember that growth happens one step at a...
    L11 [rule_of_three] ...ey will treat your customers well. Offer training, give feedback, and say thank you. A motivated team can make all...

GENERIC / LOW-EFFORT SIGNALS (adapted; human writers trigger these too):
    pts hits   /1k  signal
     12    3 10.24  Generic-advice platitudes ('takes discipline', 'one step at a time') (ADAPTED)
      9    7 23.89  Low-specificity blocks (no numbers, names, or sources) - the page's regression-to-the-mean tell (ADAPTED proxy)
      8    1  3.41  Urgent call-to-action stuffed into body/FAQ copy ('email ... today') (ADAPTED)
    L3 [platitudes] ...Business Running a small business takes discipline. Every entrepreneur faces ups and...
    L3 [low_specificity] ...Running a small business takes discipline. Every entrepreneur faces ups and downs, and success comes to those who keep going. It is......  (review lines: 3, 5, 7, 9, 11, 13, 15)
    L17 [cta_urgency] ...tions about growing your business, reach out to us today and we will be happy to help....

INFO (unscored): 29 sentences, mean 9.9 words, stdev 4.1, 69% of sentences are 8-20 words (very uniform = weak signal for newest models).
Not scored (page: ineffective indicators): perfect grammar, formal/'fancy' register, mixed registers, transitions in isolation, unsourced content.
```

### 3. Human-style blog post

Specific numbers, names, a stated uncertainty and an admitted mistake. Full report: [`examples/reports/human_blog.md`](slop-detector-skill/slop-detector-skill/examples/reports/human_blog.md)

```text
SLOP AUDIT - examples/inputs/human_blog.md
AI-pattern score 2/100 (LOW) | Generic/low-effort score 2/100 (LOW) | 322 words | confidence: medium
Signal density, not proof of authorship. See 'Not scored' below.

AI-PATTERN SIGNALS (from the Wikipedia catalog):
    pts hits   /1k  signal
    2.5    1  3.11  'Y rather than X' (recent pattern)
    L15 [rather_than] ...y. I can't prove the tool did that rather than the Monday reviews, and I suspect...

GENERIC / LOW-EFFORT SIGNALS (adapted; human writers trigger these too):
    pts hits   /1k  signal
    1.5    1  3.11  Low-specificity blocks (no numbers, names, or sources) - the page's regression-to-the-mean tell (ADAPTED proxy)
    L19 [low_specificity] ...If you're under eight people and your sheets still work, I wouldn't bother. Ours stopped working when we crossed twelve.......  (review lines: 19)

INFO (unscored): 23 sentences, mean 13.4 words, stdev 7.5, 65% of sentences are 8-20 words (very uniform = weak signal for newest models).
Not scored (page: ineffective indicators): perfect grammar, formal/'fancy' register, mixed registers, transitions in isolation, unsourced content.
```

### 4. Pasted chatbot leftovers

Full report: [`examples/reports/leftover_artifacts.md`](slop-detector-skill/slop-detector-skill/examples/reports/leftover_artifacts.md)

```text
SLOP AUDIT - examples/inputs/leftover_artifacts.md
AI-pattern score 100/100 (HIGH + RESIDUE) | Generic/low-effort score 0/100 (LOW) | 87 words | confidence: low (short text)
Signal density, not proof of authorship. See 'Not scored' below.

HARD ARTIFACTS (near-unambiguous):
  L10: [Chatbot correspondence left in text] ...current quarter may be incomplete. I hope this helps! Would you like me to expand on an...
  L10: [Chatbot correspondence left in text] ...be incomplete. I hope this helps! Would you like me to expand on any section? <!-- TODO:...
  L3: [Chatbot citation/markup artifacts (oaicite, utm_source, arrows)] ...riven by mobile checkout adoption.[contentReference[oaicite:2]{index=2}] Analysts at [Company Nam...
  L7: [Chatbot citation/markup artifacts (oaicite, utm_source, arrows)] ...s://www.retailreport.com/q3-trends?utm_source=chatgpt.com - Smith, J. (2021). Retail Futures...
  L3: [Unfilled placeholders / fill-in-the-blank templates] ...e[oaicite:2]{index=2}] Analysts at [Company Name] expect the trend to continue into...
  L3: [Unfilled placeholders / fill-in-the-blank templates] ...expect the trend to continue into [Year]. Sources: - https://www.example.c...
  L10: [Knowledge-cutoff disclaimer] ...Futures. ISBN 978-0-13-110362-1. As of my last knowledge update in January 2022, figures for the c...
  L12: [Editing instructions / reviewer notes left in text or HTML comments] ...like me to expand on any section? <!-- TODO: verify all statistics before publishing -->...
  L6: [example.com subpage used as a source URL] ...continue into [Year]. Sources: - https://www.example.com/source1 - https://www.retailreport.com/q3-...
  L8: [Invalid ISBN checksum (possible hallucinated reference)] ...Smith, J. (2021). Retail Futures. ISBN 978-0-13-110362-1. As of my last knowledge update i...

INFO (unscored): 5 sentences, mean 12.2 words, stdev 6.7, 60% of sentences are 8-20 words (very uniform = weak signal for newest models).
Not scored (page: ineffective indicators): perfect grammar, formal/'fancy' register, mixed registers, transitions in isolation, unsourced content.
```

### What the final Claude report looks like

After the scanner, Claude adds the judgment pass and answers in a fixed compact format:

```text
SLOP AUDIT: ai_style_blog.md | AI-pattern 100/100 (HIGH) | Generic/low-effort 43/100 (ELEVATED) | 350 words | confidence: medium
Verdict: Very high density of AI-associated patterns across vocabulary, structure and formatting; high confidence in the pattern reading, no claim about authorship.
Hard artifacts: none
Top signals:
- AI vocabulary cluster (stands as a testament, crucial, fostering, intricate interplay, vibrant, showcases...)
- Negative parallelism: "It's not just a tool—it's a game-changing solution"
- Formula challenges paragraph: "Despite its many advantages... faces several challenges... Despite these challenges..."
Real problems behind the signs:
- No numbers, names or sources anywhere; "experts agree" and "industry reports suggest" are unattributed
- Every paragraph could be pasted into an article about any software category
- Closing CTA is bolted on and changes register
Fix first:
1. Replace each unsourced claim with a named, linked source, or delete it
2. Add concrete specifics: tool names, prices, a real team size or case
3. Cut the "Despite these challenges" paragraph and the summary section
```

*(The block above is illustrative of the format; the exact wording is written by Claude for each document.)*

## How it was built and calibrated

- The pattern catalog comes from [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), read on 2026-12-16. Rules are tagged **page-derived** or **adapted** (added for commercial and SEO copy) in [`slop-detector/references/signs.md`](slop-detector-skill/slop-detector-skill/slop-detector/references/signs.md).
- Weights were tuned on seven real drafts that are not included here, plus the synthetic samples. Older human marketing copy scored between 0 and 16 on the AI-pattern axis, articles with dense AI-style patterns between about 48 and 51, and a clean first-person control scored 0. **Treat all weights as provisional**; tune them on your own content.
- The scoring logic, rule list and weights live in [`slop-detector/scripts/slop_scan.py`](slop-detector-skill/slop-detector-skill/slop-detector/scripts/slop_scan.py).

## Known limits

- Rules were written against English text, and several come from Wikipedia-specific advice. Some signs (title-case headings, curly quotes) are deliberately not scored.
- "AI vocabulary" shifts with each model generation. Refresh the word lists in `VOCAB` every few months.
- Newer models avoid some older tells (em dashes, "delve"), so a low score on very recent output is weak evidence.
- Ineffective indicators are ignored on purpose: perfect grammar, formal register, transitions in isolation, and unsourced content are not evidence of AI use.
- `--check-links` only distinguishes 404/410 from everything else, and needs open internet.

## Repository layout

```text
slop-detector-skill/
├── README.md
├── dist/
│   └── slop-detector.zip        # upload this to Claude
├── slop-detector/               # the skill source
│   ├── SKILL.md
│   ├── scripts/slop_scan.py
│   └── references/signs.md
└── examples/
    ├── inputs/                  # synthetic sample texts
    └── reports/                 # scanner output for each sample
```

## Attribution

The pattern catalog in `slop-detector/references/signs.md` is a summary derived from the Wikipedia advice page *Signs of AI writing* by WikiProject AI Cleanup and its contributors, which is available under the [Creative Commons Attribution-ShareAlike 4.0 license](https://creativecommons.org/licenses/by-sa/4.0/). If you reuse or redistribute that file, keep this attribution and the same license.
