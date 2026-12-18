# Pre-registration: what undoes box-first mistakes?

**Status: FROZEN, 18 December 2026, before the run.** A two-question smoke test was run on Ouro-1.4B to check the code. 200 new questions, seed 18121. Runs together with the [real-facts test](../realfacts/PREREG.md).

## Why

On made-up boxes, both Ouro models believe a wrong step after loop 2 and undo box-first ones ("Box C belongs to Frank") in loops 3-4. Person-first ones ("Frank has box C") are not undone. We do not know how. [Cross-Loop Query Handoff](https://arxiv.org/abs/2610.34639) found that on this kind of task, later loops help because the last position's attention *query* looks the box up again. Freezing that query at its loop-1 value removed the gain.

## Design

Same prompts as the [order test](../order/PREREG.md): two-step questions, two worked examples. Wrong steps in four wordings (Frank has box C / Frank owns box C / Box C belongs to Frank / Box C is owned by Frank). Controls: right steps ("has" and "belongs"), and no step (2/0). Ouro-1.4B and Ouro-2.6B, loops 1-4.

Three conditions, applied in loops 3 and 4 at every layer:
- **plain:** nothing changed (this also repeats the order test on new questions).
- **q frozen:** the last position's attention queries are held at their loop-2 values. The last position can no longer ask anything new.
- **kv frozen:** every position's attention keys and values are held at their loop-2 values. The prompt's words can no longer be re-read in a new way.

In the plain condition we also save how much the last position attends to the true fact's box letter and to the wrong step's box letter, at every loop and layer.

## Verdicts (each model)

Let **undo** be how much less box-first wrong steps are followed after loop 4 in the plain condition than after loop 2 (two wordings averaged).
1. **The last position's new question does the undoing** if, with q frozen, box-first wrong steps are followed after loop 4 at least 30 points more than in the plain condition (two wordings averaged), while both right-step controls stay at least 90% right.
2. **Re-reading the prompt does the undoing:** the same rule, with kv frozen.
Both can hold. If undo is under 20 points for a model (no undoing to explain), its verdicts are void.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | Verdict 1 holds in Ouro-2.6B | 55% |
| 2 | Verdict 2 holds in Ouro-2.6B | 35% |
| 3 | Plain condition repeats the order effect in both models (name-first followed at least 20 points more than box-first after loop 4) | 85% |
| 4 | Ouro-1.4B, no step: freezing q removes at least half of the gain from loop 2 to loop 4 | 60% |
| 5 | Attention, plain, from loop 2 to loop 4 (layers averaged): the share on the true fact's letter minus the share on the wrong step's letter grows more for box-first than for name-first wrong steps | 50% |
