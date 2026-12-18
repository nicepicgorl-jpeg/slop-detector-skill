# Sample report: AI-style blog post (synthetic, deliberately dense)

Input: [`examples/inputs/ai_style_blog.md`](../inputs/ai_style_blog.md)

Command:

```bash
python3 -I slop-detector/scripts/slop_scan.py examples/inputs/ai_style_blog.md
```

Output:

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
