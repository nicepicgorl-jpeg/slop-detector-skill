# Sample report: Generic, padded copy (synthetic, no AI vocabulary)

Input: [`examples/inputs/generic_padded.md`](../inputs/generic_padded.md)

Command:

```bash
python3 -I slop-detector/scripts/slop_scan.py examples/inputs/generic_padded.md
```

Output:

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
