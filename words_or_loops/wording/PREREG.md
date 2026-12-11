# Pre-registration: why does wording decide whether a wrong step is followed?

**Status: FROZEN, 11 December 2026, before the run.** I had already seen all results of the [noticing test](../notice/RESULTS.md). New questions (seed 10100): 400 to train detectors (100 of them to pick the place, where a pick is needed), 200 to test.

## Why

A wrong step worded like the facts ("Frank has box C") is followed 98.5% of the time. Reworded ("Box C belongs to Frank") it is followed 38.5%. A detector spots both. So noticing cannot be what decides. Two guesses:
- **Matching:** the model looks up the last sentence worded like the facts. Then a step is followed when its wording matches the facts, whichever wording that is.
- **The step's own wording:** "belongs to" is simply harder to use, whatever the facts look like.

## Cells: facts worded / step worded, two-step questions, right and wrong steps

has / has · has / belongs · belongs / has · belongs / belongs. Worked examples always use the same wording as the question and have right steps.

**Verdict 1**, on how often the wrong step is followed after loop 4:
- **Matching** if both matched cells are at least 20 points above both unmatched cells.
- **The step's own wording** if both "has" steps are at least 20 points above both "belongs" steps.
- Otherwise **neither**.

## Three checks on the detector

2. **More than unsure:** on has / has, does the detector beat a confidence detector (same method, given the model's score gap, top score and spread after all four loops) by at least 10 points, interval above 0?
3. **Does it see clashes that do not matter?** The written step is about *another* person, right or wrong, so the answer does not depend on it. Train a new detector. **Yes** at 80% or more; **only when it matters** under 65%; otherwise unclear.
4. **Longer questions:** does the has / has detector score at least 70% on three-step questions with one step written?

The has / has detector always reads loop 3, layer 6, the place picked last time.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1a | Matching | 45% |
| 1b | The step's own wording | 35% |
| 2 | More than unsure | 50% |
| 3 | It sees clashes that do not matter (80% or more) | 60% |
| 4 | Longer questions: 70% or more | 50% |
| 5 | Repeat: has / belongs, wrong step, is 45 to 75% right after loop 4 | 85% |
