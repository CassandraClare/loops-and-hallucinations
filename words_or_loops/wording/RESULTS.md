# Results: why does wording decide whether a wrong step is followed?

11 December 2026. Ouro-1.4B, 200 test questions per cell, rules fixed in [PREREG.md](PREREG.md).

**In short:**
- **The step's own wording decides.** Wrong steps worded "Frank has box C" are followed over 90% of the time, whatever the facts look like. Wrong steps worded "Box C belongs to Frank" are followed much less.
- **Later loops undo the reworded mistakes.** After loop 2 they too are followed about 95% of the time.
- **"The model notices" is weaker than it looked.** On two-step questions, plain confidence spots wrong steps just as well as our detector.

## How often the wrong step is followed (percent)

| Facts / step | Loop 1 | 2 | 3 | 4 | Right after loop 4 |
|---|---|---|---|---|---|
| has / has | 78.0 | 98.5 | 99.0 | **99.5** | 0.5 |
| belongs / has | 75.5 | 96.0 | 96.5 | **92.5** | 7.5 |
| belongs / belongs | 83.0 | 93.5 | 86.0 | **57.0** | 43.0 |
| has / belongs | 83.0 | 95.5 | 73.0 | **35.0** | 62.5 |

With a *right* step, all four are at 99.5% or more after loop 4.

## The detector against plain confidence (percent correct, guessing gets 50)

| Test | Detector | Confidence |
|---|---|---|
| has / has | 99.2 [98.2, 100.0] | 99.8 [99.2, 100.0] |
| has / belongs | 98.8 [97.5, 99.8] | 96.2 [94.2, 98.0] |
| belongs / has | 95.8 [93.8, 97.5] | 99.8 [99.2, 100.0] |
| belongs / belongs | 92.8 [90.2, 95.0] | 98.2 [96.8, 99.5] |
| Three-step questions | **93.0** [90.5, 95.2] | 74.5 [70.8, 78.0] |
| Step about another person (both retrained) | **100.0** [100.0, 100.0] | 78.0 [74.5, 81.5] |

## Verdicts and predictions

| # | Prediction | Result | |
|---|---|---|---|
| 1a | Matching (45%) | | no |
| 1b | The step's own wording (35%) | 99.5 and 92.5 against 57.0 and 35.0 | **yes** |
| 2 | Detector is more than unsure (50%) | -0.5 [-1.5, 0.5] against confidence | **not shown** |
| 3 | Sees clashes that do not matter (60%) | 100.0 | yes |
| 4 | Three-step questions at 70% or more (50%) | 93.0 | yes |
| 5 | has / belongs 45 to 75% right (85%) | 62.5 | yes |

## Looked at afterwards (not predicted)

- **The undoing goes one way.** has / belongs, loop 2 to 4: 119 of 200 go from the mistake to right, 3 the other way.
- **Unlike the [warned case](../reversal/RESULTS.md), there is no sign of doubting right steps:** they stay at 99.5 to 100%. But the facts alone give the same answer, so this is not proof.
- **Matching may still matter a little:** "belongs" steps are followed more when the facts say "belongs" too (57.0 against 35.0).

## Be careful

- **Checks 3 and 4 may be about copying.** There, a right step copies a fact word for word and a wrong one does not.
- "has" and "belongs" differ in both words **and order** (name first, or box first). Next: [word order](../order/PREREG.md).
- One small model. **We do not know whether any of this is about looping:** an ordinary model might do the same from layer to layer.
