#!/usr/bin/env python3
"""slop_scan.py - rule-based scanner for signs of AI-generated writing.

Rules are derived from Wikipedia:Signs of AI writing (WikiProject AI Cleanup),
plus a few clearly-marked "adapted" rules for commercial/SEO copy.

The output is SIGNAL DENSITY, not proof of authorship. The source page itself
warns that detectors and human judgment are both unreliable.

Usage:
  python3 -I slop_scan.py FILE_OR_DIR [FILE_OR_DIR ...] [--json] [--csv out.csv]
                          [--top N] [--detail] [--markdown-ok] [--check-links]
  cat draft.txt | python3 -I slop_scan.py -

Supported inputs: .txt .md .html .htm .docx (and stdin via "-").
Stdlib only.
"""
import argparse
import csv
import html
import json
import os
import re
import statistics
import sys
import zipfile
from html.parser import HTMLParser

# --------------------------------------------------------------------------
# Rule definitions
# --------------------------------------------------------------------------
# kind: hard  = near-unambiguous artifact (chatbot residue, placeholders ...)
#       soft  = density-scored pattern (points = min(cap, weight * hits_per_1000_words))
#       info  = reported, never scored
# origin: page = taken from the Wikipedia page; adapted = added for commercial copy

RULES = []


def R(rid, group, label, kind, weight, cap, pattern, note="", origin="page", flags=re.I | re.M):
    RULES.append(dict(id=rid, group=group, label=label, kind=kind, weight=weight, cap=cap,
                      rx=re.compile(pattern, flags), note=note, origin=origin))


Q = r"['’]"          # straight or curly apostrophe
SS = r"(?:^|[.!?][\"”')\]]*\s+)"   # sentence start

# ---- HARD ARTIFACTS ------------------------------------------------------
R("chatbot_residue", "Hard artifacts", "Chatbot correspondence left in text", "hard", 25, 50,
  r"\b(?:I hope this helps|Certainly!|Of course!|You" + Q + r"re absolutely right|Would you like me to|"
  r"Is there anything else I can|Here is a (?:more )?(?:detailed|concise|revised|polished|rewritten|neutral)\b|"
  r"as an AI(?: language model)?\b|as a large language model|I" + Q + r"m sorry,? but|"
  r"I cannot (?:offer|provide|assist)|I can" + Q + r"t (?:directly )?(?:add|browse|access))")
R("knowledge_cutoff", "Hard artifacts", "Knowledge-cutoff disclaimer", "hard", 25, 50,
  r"\b(?:as of my last (?:training|knowledge)(?: update| cutoff)?|up to my last training update|my knowledge cutoff)")
R("citation_artifacts", "Hard artifacts", "Chatbot citation/markup artifacts (oaicite, utm_source, arrows)", "hard", 25, 50,
  r"contentReference\[oaicite:\d+\]|oaicite|utm_source=(?:openai|chatgpt\.com|copilot\.com)|referrer=grok\.com|↩",
  flags=re.I)
R("placeholders", "Hard artifacts", "Unfilled placeholders / fill-in-the-blank templates", "hard", 20, 60,
  r"\[(?:Insert|Add|Your|Company|Brand|Client|Entertainer" + Q + r"s Name|Name|Date|Year|City|Location|Founder|"
  r"Link|URL|Source|Keyword|Industry|Product)[^\]\n]{0,60}\]|\((?:Add your|If available)[^)\n]{0,50}\)|"
  r"INSERT_[A-Z_]+|\b20\d\d-XX-XX\b|Evidence to be supplied|lorem ipsum")
R("example_urls", "Hard artifacts", "example.com subpage used as a source URL", "hard", 15, 45,
  r"https?://(?:www\.)?example\.(?:com|org)/[^\s)\]\"<]+")
R("hidden_instructions", "Hard artifacts", "Editing instructions / reviewer notes left in text or HTML comments", "hard", 20, 60,
  r"<!--[\s\S]{0,400}?(?:\badd\b|\bverify\b|\bcheck\b|\breplace\b|\binsert\b|before (?:publish|submit)|do not|TODO)[\s\S]{0,400}?-->|"
  r"\b(?:Reviewer note|Delete this section before|Drafting note|Submission note|Editor" + Q + r"?s? note:)")

# ---- MARKDOWN LEFTOVERS (hard unless the input is markdown/html) ----------
R("markdown_leftovers", "Markup", "Markdown syntax in plain text (** bold, # headings, ---, ``` fences, [t](u) links)", "mdsoft", 2.0, 12,
  r"\*\*[^*\n]{1,80}\*\*|^#{1,6}\s+\S|^-{3,}\s*$|```|\[[^\]\n]{1,80}\]\(https?://[^)\s]+\)")

# ---- CONTENT: significance, notability, analysis --------------------------
R("significance", "Content", "Undue emphasis on significance / legacy / broader trends", "soft", 3.0, 20,
  r"\b(?:is a testament|are a testament|a testament to|is a reminder|"
  r"plays? an? (?:\w+ ){0,2}(?:crucial|pivotal|vital|significant|key|important|essential) (?:role|part)|"
  r"(?:crucial|pivotal|vital|significant|key) (?:role|moment|turning point)|"
  r"underscor(?:es|ing|ed)? (?:its|the|their) (?:importance|significance)|"
  r"highlights? (?:its|the|their) (?:importance|significance)|reflects? (?:the )?broader|"
  r"symboliz(?:es|ing) (?:its|the|their) (?:ongoing|enduring|lasting)|setting the stage for|"
  r"(?:marks?|represents?) (?:a )?(?:significant |major |pivotal )?shift|evolving landscape|focal point|"
  r"indelible mark|deeply rooted|forms? part of the wider|(?:lasting|enduring) (?:legacy|impact)|"
  r"contribut(?:es|ing) to the (?:broader|wider|overall|growth|development)|shap(?:es|ing) the (?:future|landscape))\b")
R("shaped_discussions", "Content", "Claims a topic 'shaped conversations/debate' about related topics", "soft", 5.0, 10,
  r"\b(?:has|have|had) (?:shaped|sparked|generated|prompted|fueled|fuelled|ignited|inspired) (?:\w+ ){0,2}"
  r"(?:conversations?|discussions?|debates?|reflections?|dialogue)\b")
R("notability_media", "Content", "Canned emphasis on notability / media coverage", "soft", 2.0, 10,
  r"\b(?:independent coverage|(?:local|regional|national|international) media(?: outlets)?|"
  r"(?:music|business|tech|trade|industry) (?:outlets|publications)|trade publications|"
  r"(?:cited|featured|profiled|covered) (?:in|by) (?:several|multiple|numerous|major|leading)|"
  r"extensively documented|(?:received|garnered) (?:significant |widespread )?(?:media )?(?:coverage|attention))\b")
R("identification_sources", "Content", "Stress on how databases/records 'identify' or 'list' the subject", "soft", 2.0, 6,
  r"\b(?:databases?|records?|listings?|filings?|profiles?) (?:identify|identifies|list|lists|describe|describes)\b|"
  r"\bis listed (?:in|on|as)\b|\bwas identified (?:by|as)\b")
R("online_presence", "Content", "'Maintains an active digital/social media presence'", "soft", 4.0, 8,
  r"\bmaintains? (?:an? )?(?:active |strong |robust |vibrant )?(?:digital|social media|online) presence\b")
R("superficial_ing", "Content", "Superficial analysis via trailing '-ing' phrase", "soft", 2.5, 15,
  r",\s+(?:highlighting|underscoring|emphasizing|ensuring|reflecting|symbolizing|contributing to|cultivating|"
  r"fostering|encompassing|enhancing|showcasing)\b")
R("vague_association", "Content", "Vague 'connected with / associated with'", "soft", 1.0, 5,
  r"\b(?:in connection (?:with|to)|connected (?:with|to)|in association with|associated with)\b")
R("vague_attribution", "Content", "Vague attributions / overgeneralized opinions", "soft", 3.0, 12,
  r"\b(?:industry (?:reports|experts|analysts|observers)|observers (?:have )?(?:cited|noted|say)|"
  r"experts (?:argue|say|believe|agree|suggest)|(?:some )?critics (?:argue|say|claim)|"
  r"several (?:sources|publications|studies|experts)|many (?:experts|believe|argue)|"
  r"studies (?:show|suggest|have shown)|research (?:shows|suggests|indicates)|"
  r"it is (?:widely|commonly|generally) (?:believed|said|thought|regarded|considered)|widely (?:regarded|considered|recognized))\b",
  note="Legitimate when followed by a named, linked source; flag only if none.")
R("challenges_formula", "Content", "'Despite ... faces challenges' / Future Outlook formula", "soft", 6.0, 12,
  r"\bDespite (?:its|these|the|this|their|such)\b[^.]{0,120}?\b(?:faces?|continues? to face|encounters?)\b[^.]{0,40}?\bchallenges?\b|"
  r"\bDespite these challenges\b|^#{0,6}\s*(?:Challenges and (?:Legacy|Future)|Future (?:Outlook|Prospects))\b")
R("awards_recognition_heading", "Content", "'Awards and recognition' style 'X and Y' section", "soft", 3.0, 6,
  r"^#{0,6}\s*(?:Awards and (?:recognition|accolades)|Recognition and (?:awards|impact)|Legacy and impact)\s*$")
R("hedging_disclaimers", "Content", "Hedging disclaimers / editorial commentary / source-availability caveats", "soft", 3.0, 15,
  r"\b(?:it(?:" + Q + r"s| is) (?:important|worth) (?:to )?(?:note|noting|mention|mentioning|remember|keep in mind)|"
  r"worth (?:noting|mentioning)|no (?:discussion|overview|guide) (?:of [^.]{0,40} )?would be complete without|"
  r"based on (?:the )?available (?:information|sources|data)|(?:in|from) the (?:provided|available) (?:sources|search results|materials)|"
  r"while (?:specific )?details (?:are|remain) (?:limited|scarce|unclear)|"
  r"(?:not|isn" + Q + r"t) (?:widely|publicly|readily) (?:available|documented|disclosed|known)|"
  r"does not (?:by itself )?establish|should (?:not )?be (?:treated|presented|viewed|seen|read) as [^.]{0,60}rather than|"
  r"should not be confused with|maintains? a low profile|keeps? (?:his|her|their) personal (?:details|life) private)")
R("section_summaries", "Content", "Section-ending summaries ('In summary', 'In conclusion', 'To sum up'...)", "soft", 3.0, 10,
  SS + r"(?:In (?:summary|conclusion|essence)|To (?:summarize|sum up)|All in all)\b,?")
R("summary_openers_weak", "Content", "'Overall,' / 'Ultimately,' sentence openers (common in human text)", "soft", 0.8, 3,
  SS + r"(?:Overall|Ultimately)\b,?")
R("conclusion_heading", "Content", "'Conclusion' heading", "soft", 3.0, 3, r"^#{1,6}\s*Conclusion\s*$")

# ---- LANGUAGE & GRAMMAR ---------------------------------------------------
R("copula_avoidance", "Language", "Avoids 'is/are': serves as, stands as, functions as, operates as, boasts", "soft", 1.5, 10,
  r"\b(?:serves? as|serving as|stands? as|functions? as|operates? as|boasts?)\b")
R("copula_weak", "Language", "Soft copula substitutes (features/offers/represents/marks a, refers to) - normal in product copy", "soft", 0.4, 3,
  r"\b(?:features? an?|offers? an?|represents? an?|marks? an?|refers? to)\b")
R("not_only_but", "Language", "'Not only ... but (also)' (common in human writing too)", "soft", 1.0, 6,
  r"\bnot only\b[^.!?]{1,150}?\bbut(?: also)?\b")
R("negative_parallelism", "Language", "Negative parallelism ('it's not X, it's Y', 'no X, no Y, just Z', 'Not X, but Y')", "soft", 3.0, 20,
  r"\b(?:it" + Q + r"?s|it is|this is|that" + Q + r"?s|that is|they" + Q + r"?re|they are|isn" + Q + r"t|wasn" + Q + r"t|aren" + Q +
  r"t|is not|are not|was not) (?:not )?(?:just|merely|simply|only|about)\b[^.!?]{1,100}?[,;:\u2014\u2013-]\s*"
  r"(?:it" + Q + r"?s|it is|they" + Q + r"?re|but|this is|that" + Q + r"s|rather)|"
  r"\bno [a-z]+(?: [a-z]+)?, no [a-z]+(?: [a-z]+)?,? (?:just|only|simply)\b|"
  r"\bnot (?:a |an |the )?[a-z']+(?: [a-z']+){0,3}, but\b")
R("contrast_pivot", "Language", "Contrast pivot ('I wasn't X; I was Y', 'This isn't X - it's Y')", "soft", 1.5, 8,
  r"\b(?:wasn|isn|aren|weren|didn|doesn|don)" + Q + r"t\b[^.;!?]{1,70}[;\u2014\u2013]\s*(?:I|it|this|that|they|we|you|he|she)\b|"
  r"\b(?:was|is|are|were) not\b[^.;!?]{1,70}[;\u2014\u2013]\s*(?:I|it|this|that|they|we|you|he|she)\b")
R("rather_than", "Language", "'Y rather than X' (recent pattern)", "soft", 0.8, 6, r"\brather than\b",
  note="Common in human text; only meaningful in volume.")
R("rule_of_three", "Language", "Rule-of-three triads ('A, B, and C') - weak", "soft", 0.4, 5,
  r"\b[A-Za-z-]{3,}(?: [A-Za-z-]{2,})?, [A-Za-z-]{3,}(?: [A-Za-z-]{2,})?,? and [A-Za-z-]{3,}(?: [A-Za-z-]{2,})?\b",
  flags=re.I)
R("transitions", "Language", "Sentence-initial formal transitions (weak on their own)", "soft", 0.5, 4,
  SS + r"(?:Moreover|Furthermore|Consequently|Notably|Importantly|In addition)\b")
R("puffery_page", "Language", "Promotional puffery (historical tell, 2023-25)", "soft", 2.0, 12,
  r"\b(?:boasts? an?|rich (?:history|heritage|culture|tapestry)|profound|exemplif(?:ies|y)|commitment to|natural beauty|"
  r"nestled|in the heart of|groundbreaking|renowned|diverse array)\b")
R("puffery_commercial", "Language", "Commercial-copy puffery (ADAPTED, not from the page)", "soft", 1.0, 8,
  r"\b(?:seamless(?:ly)?|game-?chang(?:er|ing)|unparalleled|world-class|state-of-the-art|cutting-edge|breathtaking|"
  r"elevate[sd]?|unlock(?:s|ing)? the (?:full )?potential|take(?:s)? (?:it|your \w+) to the next level)\b",
  origin="adapted")
R("let_me_know", "Language", "'Let me know if...' chatbot sign-off", "soft", 3.0, 6,
  r"\blet me know if (?:you|there)\b")


# ---- ADAPTED RULES (added after the first real audit; not from the Wikipedia page) ----
R("stock_openers", "Language", "Stock rhetorical setups ('Here is the catch', 'Limits are real') (ADAPTED)", "soft", 2.0, 8,
  r"\bhere(?:" + Q + r"s| is) the (?:catch|thing|truth|kicker|deal)\b|\bthe (?:truth|reality|bottom line) is\b|"
  r"\blet" + Q + r"s (?:be honest|face it)\b|\bat the end of the day\b|\bwhen it comes to\b|"
  r"\bin today" + Q + r"s (?:fast-paced|digital|ever-changing|modern)\b|"
  r"\b(?:limits|costs|risks|stakes|challenges|consequences|rules) (?:are|is) real\b",
  origin="adapted")
R("cliches_commercial", "Language", "Chatbot-marketing clichés ('Let's break it down', 'dive deep', 'secret weapon', 'ahead of the curve') (ADAPTED)", "soft", 2.0, 10,
  r"\blet" + Q + r"s (?:break (?:it|this) down|dive (?:in|deeper|into))\b|\bdive(?:s)? (?:deep|deeper) into\b|\bwith great power comes\b|"
  r"\bsecret weapon\b|\bone step ahead\b|\bahead of the (?:curve|game)\b|\b(?:next|new) level\b|\bgone are the days\b|"
  r"\btruly (?:revolutionary|remarkable|transformative|game-?changing)\b|\bunmatched\b|\bspread like wildfire\b|"
  r"\bnot just a (?:trend|buzzword)\b",
  origin="adapted")
R("platitudes", "Content", "Generic-advice platitudes ('takes discipline', 'one step at a time') (ADAPTED)", "soft", 3.0, 12,
  r"\b(?:takes? (?:discipline|dedication|commitment|patience|hard work)|one \w+ at a time|(?:small|tiny) (?:start|steps?) beats?|"
  r"momentum (?:finishes|builds|wins)|stay organized,? set goals|head start|every (?:credit|step) counts)\b",
  origin="adapted")
R("cta_urgency", "Content", "Urgent call-to-action stuffed into body/FAQ copy ('email ... today') (ADAPTED)", "soft", 4.0, 8,
  r"\b(?:email|contact|call|reach out to|sign up|enroll|start|begin)\b[^.\n]{0,60}\btoday\b",
  origin="adapted")

# ---- STYLE ----------------------------------------------------------------
R("em_dash", "Style", "Em dash density (weak alone; page: use only with other signs)", "soft", 1.0, 8, r"—")
R("bold_overuse", "Style", "Boldface density (weak: SEO copy bolds keywords)", "soft", 0.4, 4, r"\*\*[^*\n]{1,80}\*\*|<(?:strong|b)>")
R("inline_header_lists", "Style", "Inline-header vertical lists ('**Term**: text')", "soft", 0.8, 6,
  r"^\s*(?:[-*•]|\d+[.)])?\s*\*\*[^*\n]{2,60}\*\*\s*[:—-]")
R("emoji_markers", "Style", "Emoji at start of headings / list items", "soft", 3.0, 12,
  r"^\s*(?:[-*•]|#{1,6})?\s*[\U0001F300-\U0001FAFF☀-➿⭐✅]")

# ---- VOCABULARY (handled separately, see VOCAB) ---------------------------
# (word-regex, weight, era note)
VOCAB = [
    (r"delv(?:e|es|ed|ing)", 1.5, "2023-24"), (r"tapestry", 1.5, "2023-24"), (r"testament", 1.5, "2023-24"),
    (r"pivotal", 1.0, "2023-25"), (r"intricate|intricacies", 1.0, "2023-24"), (r"vibrant", 1.0, "2023-25"),
    (r"meticulous(?:ly)?", 1.0, "2023-24"), (r"garner(?:s|ed|ing)?", 1.0, "2023-24"), (r"interplay", 1.0, "2023-24"),
    (r"bolster(?:s|ed|ing)?", 1.0, "2023-25"), (r"underscor(?:e|es|ed|ing)", 1.0, "2023-26"),
    (r"boasts", 1.0, "2023-24"), (r"deep dive", 1.0, "any"), (r"valuable insights?", 1.0, "any"),
    (r"(?:evolving|ever-changing|changing|digital|competitive|cultural|regulatory|media|business|technological|"
     r"political|economic|modern|current|shifting) landscape|landscape of", 1.0, "2023-24"),
    (r"crucial", 0.7, "2023-25"), (r"enduring", 0.7, "2023-25"), (r"showcas(?:e|es|ed|ing)", 0.7, "2024-26"),
    (r"resonate[sd]? with", 0.7, "any"), (r"foster(?:s|ed|ing)?", 0.5, "2024-26"),
    (r"enhanc(?:e|es|ed|ing)", 0.5, "2024-26"), (r"emphasiz(?:e|es|ed|ing)", 0.5, "2023-26"),
    (r"align(?:s|ed|ing)? with", 0.5, "2024-25"), (r"cultivat(?:e|es|ed|ing)", 0.5, "any"),
    (r"encompass(?:es|ed|ing)?", 0.5, "any"), (r"multifaceted", 0.5, "2026+"),
    (r"valuable", 0.3, "2023-24"), (r"highlight(?:s|ed|ing)", 0.3, "2024-26"),
    (r"leverag(?:e|es|ed|ing)", 0.3, "2026+"),
    (r"dependable|universally|quietly|prioritiz(?:e|es|ed|ing)", 0.2, "2026+ (low confidence)"),
]
VOCAB_RX = [(re.compile(r"\b(?:" + p + r")\b", re.I), w, era) for p, w, era in VOCAB]
ADDITIONALLY_RX = re.compile(SS + r"Additionally\b", re.I | re.M)
VOCAB_CAP = 30

MIN_WORDS_FOR_DENSITY = 300  # densities are computed as if the text were at least this long
HARD_FLOOR = 50  # any hard artifact forces score >= this

BANDS = [(60, "HIGH"), (35, "ELEVATED"), (15, "SOME SIGNALS"), (0, "LOW")]


# --------------------------------------------------------------------------
# Input handling
# --------------------------------------------------------------------------
class _H(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.hrefs = [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self.skip += 1
        elif re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in ("p", "div", "br", "tr", "section", "article", "ul", "ol", "blockquote"):
            self.out.append("\n")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("strong", "b"):
            self.out.append("**")
        elif tag == "a":
            self.hrefs.append(dict(attrs).get("href") or "")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg"):
            self.skip = max(0, self.skip - 1)
        elif tag in ("strong", "b"):
            self.out.append("**")
        elif tag == "a":
            href = self.hrefs.pop() if self.hrefs else ""
            if href.startswith("http"):
                self.out.append(f" [{href}]")
        elif re.fullmatch(r"h[1-6]", tag) or tag in ("p", "li"):
            self.out.append("\n")

    def handle_comment(self, data):
        self.out.append("<!--" + data + "-->")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_to_text(raw):
    p = _H()
    p.feed(raw)
    return re.sub(r"\n{3,}", "\n\n", "".join(p.out))


def docx_to_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf8", "ignore")
    paras = re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S)
    lines = []
    for p in paras:
        txt = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, flags=re.S))
        m = re.search(r'<w:pStyle w:val="Heading(\d)"', p)
        txt = html.unescape(txt)
        lines.append(("#" * int(m.group(1)) + " " + txt) if m and txt else txt)
    return "\n".join(lines)


_DATAURI = re.compile(r"!?\[[^\]\n]*\]\(\s*<?data:[^)]*\)|<?data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=\s]+>?", re.I)


def load(path):
    """returns (text, markdown_ok). Embedded base64 images are removed (they are not prose)."""
    text, md = _load(path)
    return _DATAURI.sub("", text), md


def _load(path):
    if path == "-":
        return sys.stdin.read(), False
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return docx_to_text(path), True
    raw = open(path, encoding="utf8", errors="ignore").read()
    if ext in (".html", ".htm"):
        return html_to_text(raw), True
    return raw, ext in (".md", ".markdown")


def collect(paths):
    files = []
    for p in paths:
        if p == "-":
            files.append(p)
        elif os.path.isdir(p):
            for root, _, names in os.walk(p):
                for n in sorted(names):
                    if os.path.splitext(n)[1].lower() in (".txt", ".md", ".markdown", ".html", ".htm", ".docx"):
                        files.append(os.path.join(root, n))
        else:
            files.append(p)
    return files


# --------------------------------------------------------------------------
# Scanning
# --------------------------------------------------------------------------
def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def snippet(text, m, width=70):
    s = max(0, m.start() - width // 2)
    e = min(len(text), m.end() + width // 2)
    return re.sub(r"\s+", " ", text[s:e]).strip()


def isbn_ok(s):
    d = re.sub(r"[^0-9Xx]", "", s)
    if len(d) == 10:
        try:
            tot = sum((10 if c in "Xx" else int(c)) * (10 - i) for i, c in enumerate(d))
        except ValueError:
            return False
        return tot % 11 == 0
    if len(d) == 13 and d.isdigit():
        return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(d)) % 10 == 0
    return None


def sentence_stats(text):
    body = re.sub(r"^#{1,6}.*$|^\s*[-*\u2022].*$|^\s*\|.*$", "", _LINKURL.sub("]", text), flags=re.M)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", body) if len(s.split()) >= 3]
    if len(sents) < 5:
        return None
    lens = [len(s.split()) for s in sents]
    return dict(sentences=len(lens), mean_len=round(statistics.mean(lens), 1),
                stdev=round(statistics.pstdev(lens), 1),
                pct_8_20=round(100 * sum(1 for n in lens if 8 <= n <= 20) / len(lens)))



STRUCT_META = {
    "low_specificity": ("Content", "Low-specificity blocks (no numbers, names, or sources) - the page's regression-to-the-mean tell (ADAPTED proxy)", 1.5, 9),
    "faq_unanswered": ("Content", "FAQ question not directly answered in the first words (ADAPTED)", 3.0, 6),
    "short_punch": ("Language", "Very short punchline sentences (<=4 words), 3+ needed (ADAPTED)", 0.3, 3),
    "adjacent_anaphora": ("Language", "Adjacent short sentences opening with the same word ('Done right... Done wrong...') (ADAPTED)", 1.5, 6),
}
_LINKURL = re.compile(r"\]\(https?://[^)\s]*\)")
_OPENERS = set("""the this that these those it its they them their we our i my you your he she his her if when while
but and or so then there here what which who how why where as at by for from in of on to with without after before
because since although though however also each every some many most all any no not one two three more less such
plus still yet only just even now today overall that's it's here's let's""".split())
_MODAL = re.compile(r"\b(?:yes|no|not|it depends|depends|usually|typically|generally|often|can|cannot|can't|may|might|must|should|do|does|will|is|are)\b", re.I)


def _sents(block):
    return [x for x in re.split(r"(?<=[.!?])\s+", block.strip()) if x]


def structure_checks(text, per1k):
    out = {k: [] for k in STRUCT_META}
    lines = text.split("\n")
    # words seen capitalised mid-sentence anywhere = known proper nouns (so "Dana filmed..." counts, "Stay organized" does not)
    known_proper = set()
    for ln in _LINKURL.sub("]", re.sub(r"[*_`]+", "", text)).split("\n"):
        if ln.lstrip().startswith(("#", "|")):
            continue
        ln = re.sub(r"^\s*(?:[-*\u2022]|\d+[.)])\s+", "", ln)
        for sx in _sents(ln):
            for t in sx.split()[1:]:
                t2 = t.strip("()[]\"'.,;:!?\u201c\u201d")
                if len(t2) > 1 and t2[:1].isupper():
                    known_proper.add(t2)
    # paragraph blocks (blank-line separated); skip headings, tables, code, html comments
    i, n = 0, len(lines)
    while i < n:
        if not lines[i].strip():
            i += 1
            continue
        j = i
        while j < n and lines[j].strip():
            j += 1
        blk = lines[i:j]
        first = blk[0].lstrip()
        skip = first.startswith(("#", "|", "```", "<!--", ">")) or all(l.lstrip().startswith("|") for l in blk)
        body = _LINKURL.sub("]", " ".join(blk))
        body_clean = re.sub(r"[*_`]+", "", body)
        words = len(re.findall(r"\b[\w'\u2019-]+\b", body_clean))
        prev_is_question_heading = i >= 2 and lines[i - 2].lstrip().startswith("#") and lines[i - 2].rstrip().endswith("?")
        question_list = sum(1 for l in blk if l.rstrip().endswith("?")) >= 2
        if not skip and words >= 20 and not prev_is_question_heading and not question_list:
            sents = _sents(body_clean)
            spec = 0
            for sx in sents:
                toks = [t.strip("()[]\"'.,;:!?\u201c\u201d") for t in sx.split()]
                toks = [t for t in toks if t]
                for idx, t2 in enumerate(toks):
                    if re.search(r"\d", t2) or "$" in t2 or "%" in t2:
                        spec += 1
                    elif len(t2) > 1 and t2.isupper() and t2.isalpha():      # acronym: ACE, CLEP, GAO (even at sentence start)
                        spec += 1
                    elif t2[:1].isupper() and len(t2) > 1 and (idx > 0 or t2 in known_proper):   # proper noun; sentence-initial only if seen capitalised mid-sentence elsewhere
                        spec += 1
            if spec == 0 and len(sents) >= 2:
                out["low_specificity"].append(dict(line=i + 1, text=" ".join(body_clean.split()[:22]) + "..."))
        # punchy fragments + anaphora in prose paragraphs
        if not skip and not first.startswith(("-", "*", "1.", "2.", "3.", "4.", "5.")):
            ss = _sents(body_clean)
            for k, sx in enumerate(ss):
                w = sx.split()
                if 2 <= len(w) <= 4 and sx.endswith(".") and not re.search(r"[\d$%]", sx):
                    out["short_punch"].append(dict(line=i + 1, text=sx))
                if k + 1 < len(ss):
                    a, b = ss[k].split(), ss[k + 1].split()
                    if 3 <= len(a) <= 12 and 3 <= len(b) <= 12 and a[0].lower() == b[0].lower() and len(a[0]) > 2:
                        out["adjacent_anaphora"].append(dict(line=i + 1, text=ss[k] + " " + ss[k + 1]))
        i = j
    # FAQ answer-fit: "### Question?" followed by an answer paragraph
    for m in re.finditer(r"^#{2,4}\s+(.+\?)\s*$\n+([^\n#][^\n]*)", text, flags=re.M):
        q, a = m.group(1), m.group(2)
        if re.match(r"(?:can|could|does|do|did|is|are|will|would|should|must|may)\b", q, re.I):
            head = " ".join(re.sub(r"[*_`]+", "", a).split()[:10])
            if not _MODAL.search(head):
                out["faq_unanswered"].append(dict(line=line_of(text, m.start(2)), text=f"Q: {q}  A: {head}..."))
    res = []
    for k, hits in out.items():
        if not hits or (k == "short_punch" and len(hits) < 3):
            continue
        grp, label, w, cap = STRUCT_META[k]
        density = len(hits) * per1k if k in ("short_punch", "adjacent_anaphora") else len(hits)
        pts = min(cap, w * density) if k in ("short_punch", "adjacent_anaphora") else min(cap, w * len(hits))
        note = ("review lines: " + ", ".join(str(h["line"]) for h in hits[:20])) if k == "low_specificity" else ""
        res.append(dict(id=k, group=grp, label=label, kind="soft", hits=len(hits), per_1k=round(len(hits) * per1k, 2),
                        points=round(pts, 1), origin="adapted", note=note, examples=hits[:3]))
    return res


def scan_text(text, markdown_ok=False):
    words = max(1, len(re.findall(r"\b[\w'’-]+\b", text)))
    per1k = 1000.0 / words
    results, hard_found = [], False

    for r in RULES:
        if r["kind"] == "mdsoft" and markdown_ok:
            continue
        ms = list(r["rx"].finditer(text))
        if not ms:
            continue
        n = len(ms)
        if r["kind"] == "hard":
            pts, hard_found = min(r["cap"], r["weight"] * n), True
        elif r["kind"] == "mdsoft":
            pts = min(r["cap"], r["weight"] * n * per1k)
        else:
            pts = min(r["cap"], r["weight"] * n * per1k)
        results.append(dict(id=r["id"], group=r["group"], label=r["label"], kind=r["kind"], hits=n,
                            per_1k=round(n * per1k, 2), points=round(pts, 1), origin=r["origin"], note=r["note"],
                            examples=[dict(line=line_of(text, m.start()), text=snippet(text, m)) for m in ms[:3]]))

    # invalid ISBNs
    bad = []
    for m in re.finditer(r"ISBN[-: ]*((?:97[89][- ]?)?[0-9][0-9- ]{8,15}[0-9Xx])", text, flags=re.I):
        if isbn_ok(m.group(1)) is False:
            bad.append(m)
    if bad:
        hard_found = True
        results.append(dict(id="invalid_isbn", group="Hard artifacts", label="Invalid ISBN checksum (possible hallucinated reference)",
                            kind="hard", hits=len(bad), per_1k=round(len(bad) * per1k, 2), points=min(45, 15 * len(bad)),
                            origin="page", note="", examples=[dict(line=line_of(text, m.start()), text=snippet(text, m)) for m in bad[:3]]))

    results.extend(structure_checks(text, per1k))

    # vocabulary
    vhits, distinct, vweight, vex = 0, set(), 0.0, []
    for rx, w, era in VOCAB_RX:
        for m in rx.finditer(text):
            vhits += 1
            vweight += w
            distinct.add(m.group(0).lower())
            if len(vex) < 6:
                vex.append(dict(line=line_of(text, m.start()), text=snippet(text, m, 50), word=m.group(0).lower(), era=era))
    for m in ADDITIONALLY_RX.finditer(text):
        vhits += 1
        vweight += 0.5
        distinct.add("additionally")
    if vhits:
        base = 2.0 * vweight * per1k
        cap = 40 if len(distinct) >= 8 else VOCAB_CAP   # broad co-occurrence is the page's strongest tell
        pts = min(cap, (base if len(distinct) >= 3 else base * 0.5) + 1.5 * max(0, len(distinct) - 2))  # page: one or two words is coincidence
        results.append(dict(id="ai_vocabulary", group="Language", label="'AI vocabulary' density (co-occurring words)", kind="soft",
                            hits=vhits, per_1k=round(vhits * per1k, 2), points=round(pts, 1), origin="page",
                            note=f"{len(distinct)} distinct: " + ", ".join(sorted(distinct)[:12]),
                            examples=[dict(line=e["line"], text=f'[{e["era"]}] ' + e["text"]) for e in vex[:3]]))

    # multiple H1 (style)
    h1 = len(re.findall(r"^#\s+\S", text, flags=re.M))
    if h1 > 1:
        results.append(dict(id="multiple_h1", group="Style", label="Multiple level-1 headings", kind="soft", hits=h1, per_1k=0,
                            points=0.0, origin="page", note="", examples=[]))

    # Convergence: the page says AI signs co-occur and are most useful in combination.
    conv = [r for r in results if r["kind"] != "hard" and r["origin"] != "adapted" and r["points"] >= 2.0]
    if len(conv) > 3:
        results.append(dict(id="convergence", group="Combined", label=f"Convergence bonus: {len(conv)} independent signal families fire together",
                            kind="soft", hits=len(conv), per_1k=0, points=float(min(12, 2 * (len(conv) - 3))), origin="page", note="", examples=[]))
    # Axis 1: AI-pattern density (rules taken from the Wikipedia page + hard artifacts)
    # Axis 2: generic / low-effort content (ADAPTED rules). Human writers fail this axis too, so it is reported separately.
    score = sum(r["points"] for r in results if r["origin"] != "adapted")
    qscore = int(round(min(100, sum(r["points"] for r in results if r["origin"] == "adapted"))))
    if hard_found:
        score = max(score, HARD_FLOOR)
    score = int(round(min(100, score)))
    band = next(b for t, b in BANDS if score >= t)
    qband = next(b for t, b in BANDS if qscore >= t)
    if hard_found:
        band = "CHATBOT RESIDUE" if score < 60 else band + " + RESIDUE"

    conf = "low (short text)" if words < 150 else "medium" if words < 400 else "high"
    results.sort(key=lambda r: -r["points"])
    return dict(words=words, score=score, band=band, quality_score=qscore, quality_band=qband,
                hard_artifacts=hard_found, confidence=conf,
                signals=results, sentence_stats=sentence_stats(text))


def extract_links(text):
    urls = set(re.findall(r"https?://[^\s)\]\"'<>]+", text))
    for d in re.findall(r"\b10\.\d{4,9}/[^\s\"<>\])]+", text):
        urls.add("https://doi.org/" + d.rstrip(".,;"))
    return sorted(u.rstrip(".,;") for u in urls)


def check_links(urls, workers=6, timeout=8):
    import urllib.request
    import urllib.error
    from concurrent.futures import ThreadPoolExecutor

    def one(u):
        for method in ("HEAD", "GET"):
            try:
                req = urllib.request.Request(u, method=method, headers={"User-Agent": "Mozilla/5.0 slop-scan"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return u, r.status
            except urllib.error.HTTPError as e:
                if e.code in (404, 410):
                    return u, e.code
                if method == "GET":
                    return u, e.code
            except Exception as e:  # DNS failure, timeout ...
                if method == "GET":
                    return u, f"error:{type(e).__name__}"
        return u, "?"

    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(one, urls[:60]))


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------
def render(name, res, top=8, links=None):
    L = [f"SLOP AUDIT - {name}",
         f"AI-pattern score {res['score']}/100 ({res['band']}) | Generic/low-effort score {res['quality_score']}/100 ({res['quality_band']}) | "
         f"{res['words']} words | confidence: {res['confidence']}",
         "Signal density, not proof of authorship. See 'Not scored' below.", ""]
    hard = [s for s in res["signals"] if s["kind"] == "hard"]
    if hard:
        L.append("HARD ARTIFACTS (near-unambiguous):")
        for s in hard:
            for e in s["examples"]:
                L.append(f"  L{e['line']}: [{s['label']}] ...{e['text']}...")
        L.append("")
    for title, pred in (("AI-PATTERN SIGNALS (from the Wikipedia catalog)", lambda s: s["origin"] != "adapted"),
                        ("GENERIC / LOW-EFFORT SIGNALS (adapted; human writers trigger these too)", lambda s: s["origin"] == "adapted")):
        soft = [s for s in res["signals"] if s["kind"] != "hard" and s["points"] > 0 and pred(s)]
        if not soft:
            continue
        L.append(title + ":")
        L.append(f"  {'pts':>5} {'hits':>4} {'/1k':>5}  signal")
        for s in soft[:top]:
            L.append(f"  {s['points']:>5} {s['hits']:>4} {s['per_1k']:>5}  {s['label']}")
        for s in soft[:top]:
            if s["examples"]:
                e = s["examples"][0]
                extra = f"  ({s['note']})" if s["id"] in ("ai_vocabulary", "low_specificity") and s["note"] else ""
                L.append(f"    L{e['line']} [{s['id']}] ...{e['text']}...{extra}")
        L.append("")
    ss = res.get("sentence_stats")
    if ss:
        L.append(f"INFO (unscored): {ss['sentences']} sentences, mean {ss['mean_len']} words, stdev {ss['stdev']}, "
                 f"{ss['pct_8_20']}% of sentences are 8-20 words (very uniform = weak signal for newest models).")
    if links is not None:
        dead = [(u, c) for u, c in links if c in (404, 410)]
        unver = [(u, c) for u, c in links if str(c).startswith("error")]
        L.append(f"LINKS checked: {len(links)}; dead (404/410): {len(dead)}; unverifiable (network/DNS/blocked): {len(unver)}")
        for u, c in dead[:10]:
            L.append(f"  {c}  {u}")
        if unver and len(unver) == len(links):
            L.append("  All checks failed to connect - network is probably restricted here. Run --check-links on a machine with open internet.")
    L.append("Not scored (page: ineffective indicators): perfect grammar, formal/'fancy' register, mixed registers, "
             "transitions in isolation, unsourced content.")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--csv")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--detail", action="store_true", help="full report per file in batch mode")
    ap.add_argument("--markdown-ok", action="store_true", help="do not penalize Markdown syntax")
    ap.add_argument("--check-links", action="store_true", help="HEAD-check URLs and DOIs (needs network)")
    a = ap.parse_args()

    files = collect(a.inputs)
    if not files:
        sys.exit("no input files found")
    out = []
    for f in files:
        try:
            text, md_ok = load(f)
        except Exception as e:
            out.append(dict(file=f, error=str(e)))
            continue
        res = scan_text(text, markdown_ok=md_ok or a.markdown_ok)
        res["file"] = f
        if a.check_links:
            res["links"] = check_links(extract_links(text))
        out.append(res)

    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["file", "ai_score", "ai_band", "generic_score", "generic_band", "words", "confidence", "hard_artifacts", "top_signals"])
            for r in out:
                if "error" in r:
                    w.writerow([r["file"], "", "ERROR", "", "", "", "", "", r["error"]])
                    continue
                w.writerow([r["file"], r["score"], r["band"], r["quality_score"], r["quality_band"], r["words"], r["confidence"], r["hard_artifacts"],
                            "; ".join(s["id"] for s in r["signals"] if s["points"] > 0)[:200]])
    if a.json:
        print(json.dumps(out if len(out) > 1 else out[0], indent=2, ensure_ascii=False))
        return
    if len(out) == 1:
        r = out[0]
        print(r["error"] if "error" in r else render(r["file"], r, a.top, r.get("links")))
        return
    ok = sorted([r for r in out if "error" not in r], key=lambda r: -r["score"])
    print(f"{'AI':>4} {'band':<14} {'generic':>7} {'words':>6}  file")
    for r in ok:
        print(f"{r['score']:>4} {r['band']:<14} {r['quality_score']:>7} {r['words']:>6}  {os.path.basename(r['file'])[:70]}")
    for r in out:
        if "error" in r:
            print(f"ERROR  {r['file']}: {r['error']}")
    if a.detail:
        for r in ok:
            print("\n" + "=" * 70)
            print(render(r["file"], r, a.top, r.get("links")))


if __name__ == "__main__":
    main()
