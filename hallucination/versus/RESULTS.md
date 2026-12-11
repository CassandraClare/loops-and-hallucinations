# Head-to-head: result

Run on 11 December 2026 (job 3786494, Gemma-2-2B) against the [pre-registration](PREREG.md). Numbers are from the job's log.

**Result: we did not beat the rival detectors. All four tests failed. The best detector was the simplest one: the model's own confidence.**

| Test | Result | Verdict |
|---|---|---|
| Gate | 408 hard mistakes, 1,265 right answers above the line, 4 kinds scored | Met |
| **1. We beat them on hard mistakes (main)** | 0.845 against 0.871 for confidence: -0.026 [-0.052, -0.002] | **Fail** |
| 2. The shortcut is real | The change alone, the wrong way round, scores 0.592 pooled; 0.69 was needed | **Fail** |
| 3. Half a name helps | -0.017 [-0.037, 0.003] | **Fail** |
| 4. We beat them on all mistakes | 0.868 against 0.869: -0.001 [-0.009, 0.007] | **Fail** |

Scores are AUROC within kinds: 0.5 is a coin toss. Square brackets are 95% intervals.

## Noticed afterwards: the winner changes with the test

| Detector | Fair version | Their version |
|---|---|---|
| The model's confidence | **0.871** (1st) | 0.748 |
| Last token's state, layer 14 | 0.795 | **0.817** (1st) |
| Change when the subject is hidden: less change means right | 0.323 | 0.643 |

The wrong answers are the same 408 in both columns. Only the right answers differ: the fair version keeps the ones above the line, as it does for wrong answers, and their version keeps all of them.

- **The winner swaps.** Detectors that read the model's inside come first in their version, and confidence comes first in the fair one.
- **One signal turns around.** Normally, an answer that depends more on the subject is more likely to be right. In their version it is more likely to be wrong, because only wrong answers were picked for depending on it.

**This was not a planned test.** Test 2, which was, failed.

## Checked afterwards: the swap is real here, but our reason for it was wrong

Last token's state (layer 14) minus confidence:

| Fair version | Their version | Change |
|---|---|---|
| -0.076 [-0.120, -0.033] | +0.069 [0.027, 0.116] | **+0.144** [0.097, 0.198] |

- **It is mostly not the shortcut.** We thought detectors were learning the selection rule. But the layer-14 detector trained their way barely separates right answers below the line from right answers above it (0.617), which it would do well if it had mainly learned the rule.
- **It is confidence being set up to lose.** Picking mistakes that depend on the subject mostly picks confident ones: -1.40 on average, against -2.61 for other mistakes. They are then compared with right answers that include unsure ones (-1.54).
- **So their version asks something reasonable:** can you catch *confident* mistakes among *all* right answers? Reading the inside does that better than confidence.
- **It rests mostly on birth cities** (+0.200 in their version). Capitals show no swap, and the other two kinds have only 28 and 21 hard mistakes.

**There is also something beyond confidence inside.** Among answers the model is about equally sure of, the layer-14 detector scores 0.670 [0.637, 0.704] on all mistakes, where confidence itself scores 0.565. Fame may explain part of it: page views alone score 0.620.

## Limits

- **Some "mistakes" are not clear mistakes.** Of the 15 hard mistakes listed in the log, at least two are arguable: Plymouth for Montserrat and Tarawa for Kiribati. Most hard mistakes (214 of 408) are capitals.
- One small model, and our questions differ from theirs. Our best score on their version is 0.82, against their 0.69, so this is not a replication.

## Predictions

| | Confidence | Outcome |
|---|---|---|
| Gate met | 75% | Met |
| 1. We beat them on hard mistakes | 20% | Failed |
| 2. The shortcut is real | 60% | Failed |
| 3. Half a name helps | 35% | Failed |
| 4. We beat them on all mistakes | 25% | Failed |
