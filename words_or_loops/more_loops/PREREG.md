# Pre-registration: more than four loops

**Status: FROZEN, 11 December 2026, before the run.** I had already seen all results of the [first test](../exchange/RESULTS.md) and the [checks](../controls/RESULTS.md). Nothing has been run past loop 4. New questions (300, seed 7170).

## Why

Warned that a written step may be wrong, the model corrects it on two-step questions between loops 2 and 4, but not on three-step ones. Two guesses:
1. Three steps just need **more loops**. The model always ran 4, but the same layers can run 8.
2. Four is all it has: it was trained on 4, and may fall apart after that.

Also: which half of the warning works, the **sentence** (told) or the **worked example** (shown)?

## Cells (steps / written), each read after loops 1 to 8

right 2/0, right 3/0 · wrong 2/1, wrong 3/1 · warned wrong 2/1, warned wrong 3/1, warned right 2/1 · told wrong 2/1 (sentence only), shown wrong 2/1 (example only)

## Verdicts

1. **The model survives extra loops** if right 2/0 is still at 85% or more after loop 8. If not, verdict 2 says little.
2. **More loops fix longer mistakes** if, on warned wrong 3/1, right answers after loop 8 beat loop 4 by at least 20 points (paired, 10,000 resamples, 95% interval above 0).
3. **The example (or the sentence) does the work** if, on wrong 2/1 after loop 4, it gives at least 20 points more right answers than the other. Otherwise **no clear winner**.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | The model survives extra loops | 60% |
| 2 | More loops fix longer mistakes | 30% |
| 3 | The example does the work | 80% |
| 4 | Repeat: warned wrong 2/1 is 40 to 60% right after loop 4 | 80% |
| 5 | Not a coin toss: warned wrong 2/1 is at least 65% right after some loop from 5 to 8 | 45% |
| 6 | Unwarned, 2/1 and 3/1 both still follow the wrong step at 80% or more after loop 8 | 65% |
