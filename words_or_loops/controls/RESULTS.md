# Results: three checks on the written-step test

11 December 2026. Ouro-1.4B, 300 new questions per cell, rules fixed in [PREREG.md](PREREG.md).

**Update, same day:** the [repeat test](../reversal/RESULTS.md) found that this is *doubt*, not checking. Around loop 4 the model trusts written steps less, even right ones. Read "corrects" and "changes its mind" below with that in mind.

**In short:**
- Writing a step helps by more than repeating a fact, and longer questions really are harder.
- **Blind trust was partly our doing.** Warned that a step may be wrong, the model often corrects it between loops 2 and 4 on two-step questions, but almost never on three-step ones.

So the [first test's](../exchange/RESULTS.md) line "looping does not fix the mistake" holds only when the model has no warning, or the question is longer.

## Percent of answers after each loop

| Cell (steps / written) | | Loop 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| right 3/0 | right | 22.0 | 12.7 | 35.7 | 55.7 |
| right 3/1 | right | 33.0 | 57.0 | 87.7 | 96.0 |
| recap 3/1 | right | 23.3 | 15.3 | 28.0 | 54.7 |
| even 2/0 | right | 40.0 | 82.0 | 97.7 | 97.3 |
| even 3/1 | right | 33.0 | 51.0 | 83.0 | 93.3 |
| even 4/2 | right | 22.7 | 35.7 | 62.3 | 77.7 |
| wrong 3/1, no warning | follows wrong step | 36.0 | 63.7 | 82.7 | 90.0 |
| | right | 18.0 | 8.0 | 5.3 | 2.0 |
| **warned wrong 2/1** | follows wrong step | 83.0 | 93.7 | 78.7 | **42.3** |
| | right | 8.7 | 5.0 | 17.7 | **50.7** |
| warned wrong 3/1 | follows wrong step | 34.0 | 58.0 | 81.0 | 80.0 |
| | right | 18.3 | 9.7 | 4.0 | 4.3 |
| warned right 3/1 | right | 31.0 | 49.7 | 78.0 | 83.7 |

## Verdicts and predictions

| # | Prediction | Result | |
|---|---|---|---|
| 1 | More than repeating (70%) | right step beats recap by 41.7 [35.7, 47.7] | hit |
| 2 | Length still costs (70%) | 46.3, 35.3 and 19.7 apart | hit |
| 3 | Stubborn trust (55%) | 42.3 and 80.0 follow: **partly our examples** | **miss** |
| 4 | Warned right 3/1 at 80% or more (75%) | 83.7 | hit |

## Looked at afterwards (not predicted)

- **It changes its mind.** Warned, two steps: 139 of 300 answers follow the wrong step after loop 2 and are right after loop 4. Three go the other way.
- **Repeating does nothing:** recap minus nothing written is -1.0 points [-6.3, 4.3] after loop 4.
- **Early loops answer a shorter question** (first test's questions, rerun). Asked about Frank's friend's box, after loop 2 the model names *Frank's own* box 61% of the time. After loop 4 it names the friend's box 68% of the time. With the boss already written in (4/1), it settles on the boss's box (59%) and never takes the last step.

## Be careful

- **The warning has two parts**, a sentence and a worked example. We cannot yet tell which one worked.
- **Half right may be a coin toss** between the fact and the written step, not real checking.
- **The whose-box rerun went one question at a time**, not in batches of 20, and low-precision rounding changed right/wrong on at most 7 of 300 answers per loop.

Next: [more than four loops](../more_loops/PREREG.md).
