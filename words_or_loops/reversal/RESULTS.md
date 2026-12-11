# Results: does the change of mind really undo itself?

11 December 2026. Ouro-1.4B, 300 new questions per cell, rules fixed in [PREREG.md](PREREG.md).

**In short:**
- **Yes, the fall is real.** Right answers go from 57% after loop 4 to 9% after loop 8.
- **But it is doubt, not checking.** Around loop 4 the model trusts written steps less, right ones included, and ends up close to a tie. Earlier notes that say it "changes its mind" or "corrects" mistakes claim too much.

## Percent of answers after each loop

| Cell (steps / written) | | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| warned wrong 2/1 | right | 10.7 | 4.3 | 15.7 | **57.0** | 45.0 | 19.7 | 13.7 | **9.0** |
| | follows | 81.3 | 92.0 | 81.0 | 35.7 | 44.7 | 72.3 | 77.0 | 80.0 |
| twice wrong 2/1 | right | 9.7 | 4.7 | 21.0 | 48.7 | 37.7 | 21.3 | 19.0 | 13.7 |
| | follows | 81.3 | 90.7 | 71.7 | 27.0 | 35.3 | 60.0 | 66.3 | 74.0 |
| twice right 2/1 | right | 89.0 | 95.7 | 98.0 | **82.3** | **77.0** | 86.3 | 88.3 | 90.7 |
| right 3/0 | right | 26.0 | 17.7 | 44.7 | 64.7 | 65.7 | 57.0 | 50.7 | 42.7 |

## Verdicts and predictions

| # | Prediction | Result | |
|---|---|---|---|
| 1 | The fall is real (85%) | loses 48.0 [42.3, 54.0]; 26.0 [18.0, 34.0] more than right 3/0 | **yes** |
| 2 | Real checking (40%) | twice wrong 48.7 (needed 70), twice right 82.3 (needed 85) | **not shown** |
| 3 | Showing more fixes more (60%) | -8.3 [-14.0, -2.7]: it made things worse | **not shown** |
| 4 | Twice wrong loses 20+ points (75%) | 35.0 | yes |

## Why we now say doubt (looked at afterwards)

Score for the right colour minus score for the wrong step's colour, warned wrong 2/1. Below zero means it follows the mistake.

| | Loop 2 | 4 | 6 | 8 |
|---|---|---|---|---|
| Middle question | -2.85 | +0.26 | -0.63 | -0.83 |
| Middle half of questions | -3.98 to -1.64 | -0.41 to +0.89 | -1.17 to -0.07 | -1.47 to -0.35 |

- All the questions drift together towards a tie. There is no separate group of firmly corrected answers.
- Correct steps are doubted at the same time: twice right drops at loops 4 and 5, then recovers.
- With stronger examples, more answers at loop 4 match neither colour (73 of 300, against 22).

## What is left

- **The fall is solid** (seen twice, 600 questions) but is about trust in the writing. Why trust dips exactly at the trained number of loops, we do not know.
- One small model. The dip needs wrong worked examples.

Next: [does the model notice a wrong step inside, even while following it?](../notice/PREREG.md)
