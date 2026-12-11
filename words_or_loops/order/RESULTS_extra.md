# Results: does the undoing last past loop 4?

11 December 2026. Ouro-1.4B, 200 new questions per cell, rules fixed in [PREREG_extra.md](PREREG_extra.md).

**In short:**
- **It peaks at loop 5, then fades slowly.** On box-first wrong steps, right answers are 64.5 and 62.0% after loop 4, 68.5 and 74.0% after loop 5, and 39.5 and 47.0% after loop 8.
- That lasts much longer than in the [warned case](../reversal/RESULTS.md), which fell from 57% to 9%.

## Percent after each loop

| Wrong step | | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Box C belongs to Frank. | right | 2.5 | 2.5 | 28.0 | 64.5 | **68.5** | 62.5 | 52.0 | 39.5 |
| | follows | 90.0 | 96.5 | 71.5 | 32.0 | 26.5 | 32.5 | 42.0 | 55.5 |
| Box C is owned by Frank. | right | 1.5 | 3.0 | 25.5 | 62.0 | **74.0** | 67.5 | 59.5 | 47.0 |
| | follows | 91.5 | 96.5 | 73.5 | 33.5 | 21.0 | 27.5 | 35.5 | 48.5 |
| Frank owns box C. | right | 7.5 | 0.5 | 1.5 | 18.5 | 24.0 | 12.5 | 5.5 | 3.5 |
| | follows | 83.5 | 99.0 | 98.0 | 80.5 | 72.0 | 83.5 | 90.5 | 92.0 |
| Frank has box C. | right | 5.0 | 1.0 | 0.0 | 1.0 | 1.5 | 0.5 | 1.0 | 1.0 |
| | follows | 86.0 | 99.0 | 100.0 | 98.0 | 97.5 | 98.5 | 97.0 | 97.0 |

Right steps: 97.5% or more right after every loop from 2 to 8, in all four wordings.

## Verdict and predictions

Box-first right answers lose 25.0 and 15.0 points from loop 4 to 8, so the verdict is **in between**.

| # | Prediction | Result | |
|---|---|---|---|
| 1 | Fragile (60%) | lost 25.0 and 15.0 | no |
| 2 | Lasting (20%) | | no |
| 3 | Right steps at 95% or more after loop 8 (80%) | lowest 97.5 | yes |
| 4 | Name-first followed 20+ points more after loop 8 (60%) | smallest gap 36.5 | yes |

## Looked at afterwards (not predicted)

- Of the questions right after loop 4, 52 and 35 (of 200) follow the mistake again by loop 8.
- **The best loop is 5, not 4,** although the model was trained on 4.
