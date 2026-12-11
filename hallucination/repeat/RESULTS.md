# Does "wrong question" hold on new facts? Result

Run on 11 December 2026 (job 3786463, Gemma-2-2B) against the [pre-registration](PREREG.md). Numbers are from the job's log.

**Result: it holds.** On 200 new pairs, a donor that could not know the answer fixed 37% of the wrong answers at layer 14, against 10% for the same subjects in the wrong wording. **But our comparison has a weak spot**, below, so we should not yet say the question was "wrong".

## The tests

| Test | Result | Verdict |
|---|---|---|
| Gate: 100 pairs | 200 | Met |
| **1. It holds, layer 14 (main)** | **26 points** [20, 33] | **Pass** |
| 2. The first run's layer, 6 | 21 points [16, 27] | Pass |
| 3. Later is stronger | 6 points [-2, 13] | **Fail** |
| 4. Same across kinds | 6 of 7 kinds at 10 points or more | Pass |
| 5. Full answers agree | 36% against 14%: 22 points [15, 28] | Pass |
| 6. We can see it coming | 52% [45, 59], a coin toss | **Fail** |

Square brackets are 95% intervals. The effect is flat, 20 to 26 points, from layer 4 to 17. So the bump at layers 13-17 in the first run was probably chance.

By kind at layer 14: composer 47 (30 pairs), mother 45 (11), director 26 (35), birth city 25 (67), author 19 (21), capital 19 (21), father 0 (15).

## The weak spot

- **The control may be too easy.** The "bad question" comes from the wording the model just failed on, so copying it in changes little. Any *other* wording might shake the model off its wrong answer.
- **The good wording was picked because it worked** for that same fact.
- **A hint that this matters.** In the first run, the fixes were mostly near misses. At layer 14, the good question fixed 65% of the third where the right answer was closest to winning, and 26% of the third where it was furthest. This was checked afterwards.

**The check that settles it:** use a *third* wording that also fails on this fact. If it fixes as many mistakes, the effect is only a nudge. If not, the wording's question really matters.

## Predictions

| # | Prediction | Confidence | Outcome |
|---|---|---|---|
| 0 | The gate is met | 70% | Right |
| 1 | It holds at layer 14 | 65% | Right |
| 2 | It holds at layer 6 | 55% | Right |
| 3 | Later is stronger | 55% | **Wrong** |
| 4 | Same across kinds | 40% | It passed; we had leaned against it |
| 5 | Full answers agree | 60% | Right |
| 6 | We can see it coming | 35% | It failed, as we leaned |

## Other limits

- Most wrong answers (63%) were not fixed.
- The strict marking left out many answers (53-79% for people, 21% for birth cities, 5% for capitals), so these are the clearest mistakes only.
- Of the 30 printed pairs, at least 2 are doubtful: "Lana Wachowski" for The Matrix is half right, and one "right" answer started with "himself". Fixes were not shown in that list.
- One model.
