# Sample report: Human-style blog post (synthetic, specific and first-hand)

Input: [`examples/inputs/human_blog.md`](../inputs/human_blog.md)

Command:

```bash
python3 -I slop-detector/scripts/slop_scan.py examples/inputs/human_blog.md
```

Output:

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
