---
name: slop-detector
description: Audit content for signs of AI-generated "slop" using the pattern catalog from Wikipedia's "Signs of AI writing". Runs a scanner, adds a judgment pass, returns a scored report with line-level flags and fixes. Use when asked to audit, check, scan, score or review drafts, client deliverables, blog posts, landing pages or folders of files for AI writing, slop, AI tells, or "does this sound like AI". Not for rewriting; hand off to humanizer for that.
---

# Slop Detector

Audits text for the patterns Wikipedia's WikiProject AI Cleanup documented across thousands of real AI-written edits (source: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing, read 2026-12-16). A deterministic scanner finds the pattern hits; you then do the judgment pass the scanner cannot.

## Ground rules (these come from the source page and are not optional)

1. **Output is signal density, never proof of authorship.** The page states that detection tools have non-trivial error rates and that humans detect AI text at roughly chance level. Never write "this was written by AI". Write "high density of AI-associated patterns".
2. **The signs are symptoms.** The page's central point: LLMs regress to the mean, so they swap specific facts for generic, positive, important-sounding statements ("inventor of the first train-coupling device" becomes "a revolutionary titan of industry"). The real defects are unsupported claims, missing specifics, fabricated sources and promotional drift. Fix those, not the surface words.
3. **Do not synonym-swap.** A word being overused by AI does not mean its synonyms are. Replacing "pivotal" with "key" leaves the emptiness intact.
4. **Hard artifacts outrank everything.** Chatbot residue, placeholders, `oaicite`, `utm_source=chatgpt.com`, invalid ISBN checksums and the like are near-unambiguous and should be reported first.
5. **Skip the ineffective indicators.** Perfect grammar, formal or "fancy" prose, mixed registers, transitions in isolation, and unsourced content are NOT evidence. Do not flag them.

## Workflow (default: no questions, run it)

1. **Get the text.** File path, folder, pasted text, or URL (fetch it first and save to a file). Supported: `.txt .md .html .htm .docx`, stdin via `-`. For other formats convert first.
2. **Run the scanner** (stdlib only, from this skill's folder):
   ```
   python3 -I scripts/slop_scan.py <file-or-folder> [--csv out.csv] [--detail] [--json] [--check-links]
   ```
   - One file: full report. Folder or several files: ranked table (use `--detail` for per-file reports, `--csv` to save).
   - `--check-links` HEAD-checks every URL and DOI and flags 404/410. It needs open internet; if everything comes back "unverifiable", the network is restricted, so say so and skip.
   - HTML input is converted to text with headings and bold preserved, so audit the live page HTML for web copy.
3. **Judgment pass on the top flags** (the scanner is regex; you are the filter):
   - Read each flagged sentence in context. Drop false positives (a literal "underscore" character, "features a" in a real product spec, "studies show" followed by a named, linked study).
   - **Genericness test** (the page's core idea): could this sentence be pasted into an article about a different subject and still read fine? If yes, it is slop regardless of vocabulary.
   - **Claim check**: every significance, impact, "widely regarded" or "experts say" claim needs a named, checkable source. If none, it is unsupported.
   - **Citation check**: do the listed sources exist and say what is claimed? Look for citations with no page numbers, DOIs that resolve to unrelated papers, generic books with no URL, `↩` footnote arrows, dead links that were never archived. The scanner only catches ISBN checksums and placeholders; verify the rest by hand or with `--check-links`.
   - **Continuity check**: does any sentence refer to something the text never introduced (a leftover from an earlier draft or a pasted-in fragment)? Scanners cannot see this. Example found in the first real audit: "So the idea of finishing almost a whole bachelor's degree..." with no such idea earlier.
   - **Answer-fit and register check** (FAQs, Q&A, "key takeaways"): does the first sentence of each answer actually answer its question? Does any answer shift register (neutral explanation, then an urgent imperative CTA like "email your registrar today")? A sudden shift usually means a different hand or version. The scanner flags `faq_unanswered` and `cta_urgency` as candidates; you decide.
   - **Low-specificity candidates**: the scanner lists blocks with no numbers, acronyms or names (`low_specificity`, "review lines"). Roughly half are legitimate transitions or summaries; the ones that are generic advice you could paste into any article ("takes discipline", "one course at a time") are the real hits. Judge each.
   - **Context check**: several rules are Wikipedia-tuned (title-case headings, curly quotes, notability phrasing). Weigh them lightly in marketing copy; see `references/signs.md` for which rules are page-derived vs adapted.
4. **Report** in the fixed format below.
5. **Offer the rewrite** only if asked. If the `humanizer` skill is available, hand the flagged passages to it. Otherwise rewrite by adding the missing specifics, or cutting the sentence when no specifics exist.

## Report format (keep it compact)

```
SLOP AUDIT: <file> | AI-pattern NN/100 (BAND) | Generic/low-effort NN/100 (BAND) | N words | confidence: X
Verdict: <one sentence: what the density suggests and how sure you are>
Hard artifacts: none | list with line numbers
Top signals: <3-5 bullets: signal, count, one quoted example with line number>
Real problems behind the signs: <2-4 bullets: generic claims, unsupported attribution, unverifiable citations, promo drift>
Fix first: <3 ordered actions>
```

For batches: the ranked table first, then the report format only for files scoring 35 or more or containing hard artifacts.

## A LOW score does not mean clean

The scanner measures pattern density. It cannot see unsupported claims, dangling references, filler paragraphs without tell-words, or answers that dodge their question. In the first real audit (a 1,700-word commercial article) the original scanner gave 4/100 while the judgment pass found generic filler, a broken sentence and an unanswered FAQ. Always run the judgment pass and report both: the density score and the real problems. If they disagree, say so plainly in the Verdict line.

## Two scores, not one

- **AI-pattern score**: rules taken from the Wikipedia page (vocabulary clusters, significance puffery, negative parallelism, superficial -ing tails, hard artifacts, em dashes, etc.), plus a convergence bonus when 4+ independent families fire together (the page says these co-occur and are most useful in combination).
- **Generic/low-effort score**: ADAPTED checks that are not from the page (low-specificity blocks, platitudes, stock openers, chatbot-marketing clichés, FAQ non-answers, stuffed CTAs). Human writers fail these too, so they are reported separately and never inflate the AI-pattern score. A high generic score with a low AI score means "weak, padded copy", not "machine-written".

## Score bands (apply to both scores)

| Score | Band | Meaning |
|---|---|---|
| 0-14 | LOW | Little or no pattern density |
| 15-34 | SOME SIGNALS | A few patterns; usually fixable by tightening |
| 35-59 | ELEVATED | Multiple co-occurring patterns; review for generic content and unsupported claims |
| 60+ | HIGH | Dense; treat as likely machine-drafted and verify every factual claim |
| any | + RESIDUE | Hard artifact present; score is floored at 50 |

Texts under 150 words get "low confidence"; densities are computed as if the text were at least 300 words so short excerpts do not saturate the score. Treat short-text scores as indicative only.

## Calibration samples (v1.2 results)

Seven real drafts plus controls. Pre-ChatGPT human copy (2020-2022 agency pieces) lands at AI 6-16; two 2023-24 style articles with heavy AI vocabulary land at AI 48-51; a clean first-person control scores 0. Use these as sanity anchors: if a new human sample scores above ~25 AI-pattern, look for a rule that over-fires on that genre and tune it. Embedded base64 images in converted `.docx.md` files are stripped automatically before scanning.

## Changelog

- v1 (2026-12-16): rules from the Wikipedia page, hard artifacts, vocabulary eras, ISBN checksum, batch mode.
- v1.1 (2026-12-18): after the first real audit added ADAPTED checks (not from the page): `low_specificity`, `faq_unanswered`, `platitudes`, `stock_openers`, `cta_urgency`, `short_punch`, `adjacent_anaphora`; fixed word count (link URLs excluded) and sentence stats (tables excluded). These were tuned on one commercial draft plus synthetic controls, so treat their weights as provisional and tune them on more real drafts.

- v1.2 (2026-12-18): tuned on 7 more samples. Split the report into AI-pattern vs Generic/low-effort scores; lowered weights of rules that human SEO copy trips constantly (bold, inline-header lists, "features/offers a", "Overall,", "not only...but"); vocabulary needs 3+ distinct words for full weight and gets a higher cap at 8+; added convergence bonus, `contrast_pivot` ("I wasn't X; I was Y") and `cliches_commercial`; multiple H1 is info-only; base64 images stripped.

## Keeping it current

The page says "AI vocabulary" shifts with each model generation (e.g. "delve" peaked in 2023-24 then collapsed; newer models avoid em dashes and over-use commas and short uniform sentences). The word list in `scripts/slop_scan.py` (`VOCAB`) and the era notes in `references/signs.md` should be refreshed from the live page every few months. When the user asks for a refresh, re-fetch the page (the built-in browser works when WebFetch is blocked) and diff the "Words to watch" lists.

## Files

- `scripts/slop_scan.py`: the scanner (rules, weights, caps, batch mode, HTML/docx input, ISBN checksum, optional link check)
- `references/signs.md`: full catalog of signs, eras, strength, false-positive notes, what is scanned vs judgment-only, and the SEO/commercial adaptations
