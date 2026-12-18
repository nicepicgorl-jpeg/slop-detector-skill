# Signs of AI writing: catalog

Source: Wikipedia:Signs of AI writing (WikiProject AI Cleanup advice page), retrieved 2026-12-16. Items marked **[ADAPTED]** are not from the page; they are additions for commercial/SEO copy. Items marked **[JUDGMENT]** are not scanned and need a human/Claude read. Scanner rule ids are in `code`.

The page is descriptive, not prescriptive. It is a catalog of patterns seen in real edits, written for Wikipedia, and says some signs (especially punctuation and formatting) may not transfer to other contexts. Its dates are approximate and model eras overlap.

## 0. Caveats the source insists on

- **Detection tools** (GPTZero, Pangram etc.) beat chance but have non-trivial error rates and break under paraphrasing, markup or spacing changes, or models they were not trained on.
- **Human judgment** is near chance for casual readers (2025 studies: no better than random; 57%/64% on German theses). Heavy ChatGPT users did far better (one study: expert annotators caught 90% with 3.3% false positives).
- **Human writing is converging toward LLM style** (studies of podcasts and academic writing), so patterns drift into human text. The reverse is not true.
- **Text from before 30 Nov 2022 (ChatGPT launch) cannot be AI-generated**; check the document date or revision history if available.
- **Check consistency of an author's voice over time.** A sudden jump in polish is a signal; unchanged quirks (bold, lists) since before 2022 argue for human.
- **Ask the author to explain a choice or an odd source.** Honest errors have explanations.
- False accusations do harm. Use findings to improve the content, not to accuse.

## 1. Why the tells exist

LLMs predict the statistically likely continuation, then get tuned on human feedback toward broadly palatable prose. Result: specific, unusual, nuanced facts are replaced by generic, positive, widely-applicable statements, and importance is asserted louder as detail fades. This is the single most reliable idea on the page. **[JUDGMENT]** The genericness test: swap the subject; if the sentence still works, it is slop.

## 2. Hard artifacts (near-unambiguous) - scanner kind `hard`

| Sign | Examples | Rule |
|---|---|---|
| Chatbot correspondence | "I hope this helps", "Certainly!", "Of course!", "You're absolutely right!", "Would you like me to...", "Is there anything else", "Here is a more detailed...", "As an AI language model", "I'm sorry, but", "I cannot offer medical advice, but I can..." | `chatbot_residue` |
| Knowledge-cutoff disclaimers | "As of my last knowledge update", "up to my last training update" | `knowledge_cutoff` |
| Citation/markup debris | `contentReference[oaicite:N]`, `utm_source=openai`, `utm_source=chatgpt.com`, `utm_source=copilot.com`, `referrer=grok.com`, `↩` footnote arrows | `citation_artifacts` |
| Unfilled placeholders | `[Entertainer's Name]`, `(Add your channel URL here)`, `INSERT_SOURCE_URL_##`, `2025-XX-XX`, "Evidence to be supplied", `[Year]`, `[Founder Names]` | `placeholders` |
| example.com sub-URLs as sources | `https://example.com/source1` | `example_urls` |
| Instructions/notes left in comments or text | "Delete this section before submission", "Reviewer note (for AfC)", HTML comments saying add/verify/replace before publishing | `hidden_instructions` |
| Invalid ISBN checksum | ISBN-10/13 that fails its checksum (possible hallucinated reference) | `invalid_isbn` |
| **[JUDGMENT]** DOIs that resolve to unrelated papers | plausible-looking DOI, real paper is about something else | use `--check-links`, then compare titles |
| **[JUDGMENT]** Fabricated/unverifiable book citations | generic book, no page number, no URL; or pages that do not contain the claim | verify by hand |
| **[JUDGMENT]** Dead links never archived | multiple broken external links in a new document | `--check-links` (404/410) |
| **[JUDGMENT]** Abrupt cut-off | text stops mid-thought (old "continue generating" limit; can also be bad copy-paste or plagiarism) | read the ending |
| **[JUDGMENT]** Outdated access dates | citation access-date far older than the document | read citations |

Note on the `utm_source` tell: it near-proves ChatGPT was used somewhere in the pipeline, not that it wrote the prose (people use it to find sources).

## 3. Content patterns - scanner kind `soft`

| Sign | Words/phrases to watch | Rule |
|---|---|---|
| Undue emphasis on significance, legacy, broader trends | stands/serves as, is a testament/reminder, crucial/pivotal/vital/significant/key role/moment, underscores/highlights its importance/significance, reflects broader, symbolizing its ongoing/enduring/lasting, contributing to the, setting the stage for, marks/represents a shift, key turning point, evolving landscape, focal point, indelible mark, deeply rooted, forms part of the wider. Often applied to mundane subjects; sometimes a hedge first ("of relatively low importance, but...") | `significance` |
| Claims a topic "shaped the conversation" | has/have shaped conversations/discussions/debate about; often in a rule of three ("about X, Y, and Z") | `shaped_discussions` |
| Canned notability/media-coverage emphasis | independent coverage, local/regional/national media outlets, trade publications, cited/featured/profiled in; strongest in tools from mid-2025 to mid-2026; focus is on the sources themselves | `notability_media` |
| Stress on identification by primary/tertiary sources | databases/records/filings/listings identify/list/describe [subject] as...; is listed in; stronger when the fact is trivial | `identification_sources` |
| "Maintains an active online presence" | maintains an active/strong digital presence; social media presence | `online_presence` |
| Superficial analysis via trailing -ing | ", highlighting...", ", underscoring...", ", ensuring...", ", reflecting/symbolizing...", ", contributing to...", ", cultivating/fostering...", ", encompassing...", ", enhancing..."; also valuable insights, align/resonate with. With search-enabled models these get attached to named sources that may not say it | `superficial_ing` |
| Vague "connected/associated with" | in connection with, connected to, in association with, associated with (instead of a direct statement like "was CEO of X") | `vague_association` |
| Vague attributions / overgeneralized opinion | industry reports, observers have cited, experts argue, some critics argue, several sources (when one or two are cited). Page notes its examples are dated | `vague_attribution` |
| Formulaic "Challenges" outline | "Despite its [positive word], X faces challenges..." then "Despite these challenges..." then "Future Outlook/Prospects" | `challenges_formula` |
| "X and Y" section headings | "Awards and recognition" (near-ubiquitous in AI articles), "Legacy and impact" | `awards_recognition_heading` |
| Hedging disclaimers about sources | should be treated as X rather than Y; based on available information; does not (by itself) establish that; while specific details are limited/scarce; not widely documented; in the provided sources; "maintains a low profile"; "should not be confused with". Very rare before mid-2026 per the page | `hedging_disclaimers` |
| Editorial commentary (older) | it's important to note, it is worth noting, no discussion would be complete without | `hedging_disclaimers` |
| Section-ending summaries | In summary, In conclusion, Overall (historical tell, 2023+) | `section_summaries`, `conclusion_heading` |
| **[JUDGMENT]** Biology/ecosystem over-emphasis | tenuous links to the wider ecosystem; conservation status belabored when unknown | read |
| **[JUDGMENT]** "Leads treating broad titles as proper nouns" | "Historic churches of X refers to the churches located in X" | read first sentences |
| **[JUDGMENT]** Elegant variation | synonym cycling to avoid repeating a word (older models with repetition penalties; non-native writers also do this) | read |
| **[JUDGMENT]** Bias in content | skew toward Western sources; hallucination in low-resource languages | read |

## 4. Language and grammar - scanner kind `soft`

### 4a. "AI vocabulary" (rule `ai_vocabulary`)
One or two of these words is coincidence. **Lots of them, lots of times, co-occurring, is one of the strongest tells.** The scanner scores total weighted density plus the number of distinct words.

By era (approximate, overlapping):
- **2023 to mid-2024 (GPT-4):** Additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate/intricacies, interplay, key, landscape (abstract), meticulous(ly), pivotal, underscore, tapestry (abstract), testament, valuable, vibrant
- **Mid-2024 to mid-2025 (GPT-4o):** align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant
- **Mid-2025 to mid-2026 (GPT-5):** emphasizing, enhance, highlighting, showcasing (+ the notability/media phrasing above)
- **Mid-2026 on (GPT-6):** challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally; more periods and commas, shorter sentences in a strict 8-20 word band. **The page flags this source as potentially unreliable**, and several of these are ordinary words, so the scanner weights them at 0.2-0.5 and skips challenge, clearer, echoed, matters, practical, steady.
- **Grok:** "scientific"-sounding causal, empirical, correlate; still over-uses underscore. (Not scanned.)
- `key` is in the page's 2023-24 list but is far too common to scan.
- Context matters: "underscore" can be a literal character; synonyms of AI words are not AI tells.

### 4b. Other language patterns
| Sign | Detail | Rule |
|---|---|---|
| Copula avoidance | "serves as / stands as / marks / functions as / operates as / represents a", "boasts / features / offers / maintains a" instead of "is / has"; lead sentences "X refers to..." Page notes its examples are dated | `copula_avoidance` |
| Negative parallelism | "Not only X but also Y"; "It's not just X, it's Y"; "It's not X, it's Y"; "no X, no Y, just Z"; also across sentences ("however, took a path that intertwined...") | `negative_parallelism` |
| "Y rather than X" | reversed form, common in recent output | `rather_than` (weak) |
| Rule of three | adjective/phrase triplets; stronger where humans would not bother (edit summaries, short notes) | `rule_of_three` (weak) |
| Formal transitions | Additionally, Moreover, Furthermore, Consequently, Notably (page: NOT a strong tell in isolation) | `transitions` (weak) |
| Promotional puffery (2023-25, now less common) | boasts a, vibrant, rich, profound, enhancing, showcasing, exemplifies, commitment to, natural beauty, nestled, in the heart of, groundbreaking, renowned, featuring, diverse array. "Reads like a TV commercial or travel guide" | `puffery_page` |
| **Absent simple human constructions** | humans use more: simple "is/has" phrases; plain words (wrote, moved, used, tried, died vs authored, relocated, utilized, attempted, passed away); superlatives ("one of the best", "the first"); qualifiers/intensifiers (very, perhaps, tends to); wordy-but-ordinary phrases (as a result of, in order to, the fact that) | **[JUDGMENT]** |
| **Sentence-length uniformity** | newest models: strict ~8-20 word band, heavy comma/period use, em dashes suppressed | info line only (weak, unreliable source) |

## 5. Style and formatting - mostly scanner kind `soft`

| Sign | Notes | Rule |
|---|---|---|
| Em dashes | LLMs use more than non-professional humans, in places where commas/colons/parentheses fit, often spaced and "punched up". Use only in combination with other signs. Newer models are being tuned to avoid them (a 2026 study found only Claude above professional-writer rates) | `em_dash` |
| Excess boldface | including broken `**asterisks**` in prose | `bold_overuse` |
| Inline-header vertical lists | `**Term**: explanation` bullets | `inline_header_lists` |
| Emoji at start of headings/list items | | `emoji_markers` |
| Multiple H1 / wrong heading levels | H1 title inside body, several H1 | `multiple_h1` |
| Markdown in non-Markdown medium | `**`, `#`, `---`, ``` fences, `[text](url)` | `markdown_leftovers` (skipped for .md/.html/.docx) |
| Title Case headings | Wikipedia expects sentence case; **very common in normal marketing/SEO headings, so NOT scored here** | **[JUDGMENT]** |
| Curly quotes/apostrophes | Wikipedia-specific; Word and CMS editors add them, so NOT scored | **[JUDGMENT]** |
| Canned user-page / bio templates | "Welcome To My Page!", "About Me", "Let's Connect!" with emoji | read |

## 6. Wikipedia-only signs (not applicable to ordinary content; not scanned)

Wikitext/template artifacts, nonexistent categories/templates, pre-declined AfC templates, infobox comments, edit-summary patterns (canned policy assurances, "preserved/retained/avoided", "added sourced information", parameter-name itemization, "per reviewer feedback"), submission statements, permissions gaming, unused named `<ref>` definitions, comment-specific tells (made-up policy shortcuts, clerk-like apologies, appeals to "point out specific issues"). Useful analogues in commercial work: **canned assurances of compliance** ("ensured this meets Google's E-E-A-T guidelines"), and changelog/revision notes that narrate what was *preserved*.

## 7. Ineffective indicators (the page says do NOT use these)

- Perfect grammar (many human writers have it)
- Mixing casual and formal registers, or clinical and emotional tone
- "Bland" or "robotic" prose (the tells are specific, not general blandness)
- "Fancy", academic, formal prose in general
- Transition words in isolation
- Unsourced content (modern chatbots cite sources, accurately or not)
- Odd wikitext/HTML glitches (usually tooling bugs)
- Correct wikitext/markup

## 8. Signs of human writing (counter-evidence)

- Text predates 30 Nov 2022
- Consistent style with the same author's older, pre-LLM work
- The author can explain odd choices or errors and supply the real source
- Specific, unusual, checkable details; named people, prices, dates, first-hand observation
- Simple "is/has" constructions, plain words, qualifiers and intensifiers

## 9. [ADAPTED] Extra checks for commercial / SEO copy

These are not on the Wikipedia page; they are reasonable extensions of its "generic, positive, unsupported" principle. Treat as hypotheses, weigh lightly.

- **Commercial puffery** (`puffery_commercial`, low weight): seamless, game-changing, unparalleled, world-class, state-of-the-art, cutting-edge, breathtaking, elevate, unlock the full potential, take it to the next level.
- **Unsourced statistics** ("studies show 87% of..."): check every number has a named source.
- **Fake social proof**: invented testimonials, "trusted by thousands" without evidence.
- **Interchangeable FAQs and intros**: could the same FAQ appear on a competitor's page after a find-and-replace?
- **Funnel fit**: mid/bottom-funnel pages (comparisons, pricing, product, alternatives) should be dense with specifics (prices, specs, named alternatives, constraints). Generic "benefits" copy on a BOFU page is a defect regardless of authorship.
- **Low-specificity blocks** (`low_specificity`): a paragraph of 20+ words with no number, acronym or proper noun. This is a proxy for the page's "regression to the mean" idea. Noisy: about half of flags are legitimate transitions. Review, do not auto-fail.
- **Generic-advice platitudes** (`platitudes`): "takes discipline", "one course at a time", "a small start beats...", "momentum finishes...", "head start".
- **Stock rhetorical setups** (`stock_openers`): "Here is the catch", "The truth is", "when it comes to", "X is real" ("Limits are real").
- **Punchline fragments and anaphora** (`short_punch`, `adjacent_anaphora`): three or more sentences of four words or fewer; adjacent short sentences opening with the same word ("Done right... Done wrong..."). Related to the page's "punched up" parallelism tell, but weak.
- **FAQ answer-fit** (`faq_unanswered`) and **stuffed CTA** (`cta_urgency`): a yes/no question whose answer does not start with an answer; "email X today" inside explanatory copy. Evidence of a register shift or a patched-in answer.
- **Chatbot-marketing clichés** (`cliches_commercial`): "Let's break it down", "dive deep", "with great power comes responsibility", "secret weapon", "one step ahead", "next level", "gone are the days", "truly revolutionary".
- **Scoring notes (v1.2):** `not_only_but`, `copula_weak` and `summary_openers_weak` are deliberately low-weight because ordinary human marketing copy uses them ("not only...but also", "offers a", "Overall,"). `contrast_pivot` ("I wasn't X; I was Y") belongs to the page's negative-parallelism family. `convergence` is a synthetic bonus, not a pattern.
- **Search-grounded hedges** ("based on available information", "in the provided sources") that leaked from a research tool into published copy.
