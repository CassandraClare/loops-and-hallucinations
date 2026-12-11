# Pre-registration: is it the order of the words?

**Status: FROZEN, 11 December 2026, before the run.** I had already seen all results of the [wording test](../wording/RESULTS.md). New questions (200 per cell, seed 11110), facts always worded "Frank has box A.", two steps, one written. Worked examples use the same wording as the question and have right steps.

## Why

"Frank has box C" (name first) is followed. "Box C belongs to Frank" (box first) is dropped in loops 3 and 4. Is it the words or the order?

| Name first | Box first |
|---|---|
| Frank has box C. | Box C belongs to Frank. |
| Frank owns box C. | Box C is owned by Frank. |
| Frank is the owner of box C. | Box C is Frank's. |

Each is run with right and wrong steps.

## Verdicts

1. **Order decides** if every name-first wrong step is followed at least 20 points more than every box-first one after loop 4.
2. **Later loops undo box-first mistakes** if, for all three box-first wordings, right answers rise by at least 20 points from loop 2 to loop 4.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | Order decides | 55% |
| 2 | Later loops undo box-first mistakes | 65% |
| 3 | All six right steps are at 95% or more after loop 4 | 80% |
