# Pre-registration: three checks on the written-step test

**Status: FROZEN, 11 December 2026, before the run.** I had already seen all results of the [first test](../exchange/PREREG.md). New questions (300, seed 6160), same model, same two worked examples.

## Why

The first test left three other explanations open.

| Worry | Check |
|---|---|
| A right step may help only because it **repeats** a fact close to the question | **Recap:** repeat all four "friend" facts there instead of only the needed one |
| Longer questions may be harder only because their prompts held **more facts** | **Even:** give every question all 16 facts |
| The model may trust a wrong step only because **our worked examples always had right steps** | **Warned:** say the sentence after "Answer" may be wrong, and make the second worked example show a wrong step with the right colour after it |

## Cells (steps / written)

right 3/0, right 3/1, recap 3/1 · even 2/0, 3/1, 4/2 · wrong 3/1, warned wrong 2/1, warned wrong 3/1, warned right 3/1

## Verdicts (paired, 10,000 resamples, 95%)

1. **More than repeating** if right 3/1 beats recap 3/1 by at least 20 points after loop 2, interval above 0. Otherwise **repeating may explain it**.
2. **Length still costs** if even 2/0, 3/1 and 4/2 differ by more than 10 points after any of loops 2 to 4. Otherwise **it was the extra facts**.
3. After loop 4, warned wrong 2/1 and 3/1: **stubborn trust** if at least 60% follow the wrong step in both; **it was our examples** if at most 30% follow it in both; otherwise **partly our examples**.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | More than repeating | 70% |
| 2 | Length still costs | 70% |
| 3 | Stubborn trust | 55% |
| 4 | Warned right 3/1 stays at 80% or more after loop 4 | 75% |

Any result from a four-question code check is thrown away, and does not change anything above.
