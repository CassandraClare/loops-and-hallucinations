# Results: does the model notice a wrong step while following it?

11 December 2026. Ouro-1.4B, 400 training questions and 200 test questions, rules fixed in [PREREG.md](PREREG.md).

**Verdict by our rule: unclear.** The detector passed easily. But the rule also needed the model to follow wrong steps in the new wording, and there it mostly did not.

**In short:**
- **In the usual wording, it looks like the model notices and follows anyway.** The detector tells right steps from wrong ones 99.8% of the time, while the model follows the wrong step 98.5% of the time.
- **Wording changes what it does, not what can be read.** With "Box C belongs to Frank", the detector still scores 98.2%, but the model now gets 59.5% right and follows only 38.5%, with no warning at all.

## The detector

Best place on the picking questions: loop 3, layer 6 of 24. Guessing gets 50%.

| | Score |
|---|---|
| Usual wording | 99.8 [99.2, 100.0] |
| New wording | 98.2 [96.8, 99.5] |
| Shuffled labels | 54.0 |

| Best layer in each loop | Loop 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Usual wording | 90.0 | 99.3 | 99.8 | 100.0 |
| New wording | 73.0 | 97.3 | 98.3 | 99.0 |

In loop 1 it scores near 50% up to layer 10, then climbs (picking questions).

## What the model answers when the step is wrong (percent)

| | | Loop 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Usual wording | follows | 82.0 | 98.5 | 100.0 | 98.5 |
| | right | 9.0 | 1.5 | 0.0 | 1.5 |
| New wording | follows | 85.0 | 96.0 | 70.0 | 38.5 |
| | right | 7.5 | 3.5 | 27.0 | 59.5 |

When the step is right, it answers right at least 99% of the time from loop 2 on, in both wordings.

## Predictions

| # | Prediction | Result | |
|---|---|---|---|
| 1 | Usual wording at 80% or more (75%) | 99.8 | yes |
| 2 | New wording at 70% or more (45%) | 98.2 | yes |
| 3 | Loop 4 beats loop 1 by 5+ points (50%) | 10.0 | yes |
| 4 | New wording followed at least 80% (85%) | 38.5 | **no** |

## Be careful

- **"Notices" may only mean "less sure".** A wrong step puts two answers in play. The detector may read that, not the clash itself. A plain confidence score might do as well.
- **The model may just look up the last sentence worded like the facts.** That would explain why new wording is resisted.
- A detector being able to read something does not mean the model uses it.
- One small model, made-up questions.

## Already published, for ordinary models

- **arXiv 2608.07528** ("The Knowing-Saying Gap") puts wrong steps into worked answers and finds that a detector spots them (AUROC above 0.98) but says little about whether the final answer fails. So **"notices but follows" is not new by itself.** It does not vary the wording, does not say where the answer is decided, and uses no looped models.
- **arXiv 2605.09502** finds the same kind of gap for mistakes models make themselves. Pushing on the signal barely helped.

(An agent read both, partly through summaries.) Our opening is the wording: next, [why does wording decide what the model does?](../wording/PREREG.md)
