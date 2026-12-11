# Head-to-head: result

Run on 11 December 2026 (job 3786494, Gemma-2-2B) against the [pre-registration](PREREG.md). Numbers are from the job's log; the detailed results file has not been checked yet.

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

**This was not a planned test.** Test 2, which was, failed. The gap has no interval yet, and the right answers below the line may simply be harder for confidence. It needs a check on their own model and questions before anyone relies on it.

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
