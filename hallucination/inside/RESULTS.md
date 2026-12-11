# Asking again on the inside: result

Run on 11 December 2026 (job 3786479, Gemma-2-2B) against the [pre-registration](PREREG.md). Numbers are from the job's log.

**Result: the "wrong question" finding survives its fairer check, but asking again is not a better lie detector than the model's own confidence.**

| Test | Result | Verdict |
|---|---|---|
| **A. Fairer check of "wrong question"** | Good wording fixes 29%, a third failing wording 11%: **18 points** [9, 26], 106 pairs | **Pass** |
| **B. Asking again beats confidence (main)** | 0.873 against 0.877: -0.004 [-0.013, 0.004] | **Fail** |
| C. Asking again works at all | 0.834 [0.801, 0.861] | Pass |
| D. Nobody there beats confidence | -0.034 [-0.056, -0.014]: it makes things worse | **Fail** |
| E. It can also fix | 49 right answers gained, 42 lost | **Fail** |

Scores are AUROC: 0.5 is a coin toss. Square brackets are 95% intervals.

## What this means

- **"Wrong question" is not just a nudge.** A third wording that also fails on the same fact fixes about as little as the original one (9%). What helps is the wording that works.
- **The model's confidence is hard to beat.** Keep the 70% of right answers it is surest of, and only 13% of the wrong ones get through (12% with asking again added). Birth cities are the exception: there, asking again scores 0.79 against 0.75. That was noticed afterwards.
- **Really rewording** the question does not clearly help either: +0.005 [-0.013, 0.021].

## Do not read too much into this

After the vote, clearly wrong answers fell from 1,415 to 1,076. But only answers that started out clearly right or wrong were counted, so any change at all would turn some of them into unclear ones. This is not evidence of fewer hallucinations.

## Predictions

| Test | Confidence it passes | Outcome |
|---|---|---|
| A | 50% | Passed |
| B | 40% | Failed |
| C | 65% | Passed |
| D | 40% | Failed |
| E | 25% | Failed |

Same limits as before: one model, short answers, 52 of the 106 pairs in test A are birth cities.
