# Pre-registration: does the change of mind really undo itself?

**Status: FROZEN, 11 December 2026, before the run.** I had already seen all results of the [eight-loop test](../more_loops/RESULTS.md), where this pattern was found by surprise. New questions (300, seed 8180), read after loops 1 to 8. The two "twice" cells have never been run.

## Why

1. **Is the fall real?** It was not predicted, and doing worse after too many loops is already known. So compare it with a hard ordinary question (right 3/0).
2. **Is the correction a coin toss?** It peaked near half right, half wrong. If the model really checks, stronger examples should push it well past half.

## Cells (steps / written)

warned wrong 2/1 (as before: one right example, one wrong) · **twice wrong 2/1** and **twice right 2/1** (both examples show a wrong step with the right colour after it; "right" and "wrong" describe the step in the real question) · right 3/0

All but right 3/0 carry the warning sentence.

## Verdicts (paired, 10,000 resamples, 95%)

1. **The fall is real** if warned wrong 2/1 loses at least 20 points of right answers from loop 4 to loop 8, **and** that loss is at least 10 points bigger than right 3/0's, both intervals above 0.
2. **Real checking** if, after loop 4, twice wrong 2/1 is at least 70% right **and** twice right 2/1 is at least 85% right. (The second part rules out "just ignore whatever is written" only if ignoring it would fail, so this is evidence, not proof.)
3. **Showing more fixes more** if twice wrong beats warned wrong by at least 20 points after loop 4, interval above 0.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | The fall is real | 85% |
| 2 | Real checking | 40% |
| 3 | Showing more fixes more | 60% |
| 4 | Twice wrong also loses at least 20 points from loop 4 to 8 | 75% |

Also saved, for looking only: how far apart the model's scores are for the right and the wrong colour.
