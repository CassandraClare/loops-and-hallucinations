# Results: what is a written step worth in loops?

11 December 2026. Ouro-1.4B, 300 new questions per cell, rules fixed in [PREREG.md](PREREG.md). Chance is 25%.

**Update, same day:** the [checks](../controls/RESULTS.md) show that blind trust is partly our doing. When warned, the model follows a wrong step much less often on two-step questions, though [later tests](../reversal/RESULTS.md) suggest that is doubt, not checking.

**In short:**
- One right written step saves about a loop.
- A wrong written step is followed almost as often as a right one, and **more often with each loop**. Here, looping does not fix the mistake.

All six predictions held, but two leaned on pilots (see "Be careful").

## Percent right after each loop

| Steps / written | Loop 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 2 / 0 | 56.3 | 92.3 | 98.3 | 98.3 |
| 2 / 1 | 93.0 | 100 | 100 | 100 |
| 3 / 0 | 19.7 | 17.7 | 43.3 | 65.3 |
| 3 / 1 | 33.3 | 56.7 | 88.7 | 96.0 |
| 3 / 2 | 91.3 | 99.3 | 100 | 100 |
| 4 / 0 | 25.7 | 19.0 | 20.0 | 22.7 |
| 4 / 1 | 26.7 | 16.7 | 16.0 | 17.3 |
| 4 / 2 | 26.3 | 32.7 | 60.0 | 77.3 |
| 4 / 3 | 78.7 | 99.0 | 100 | 100 |
| 3 / 1, irrelevant sentence | 24.7 | 16.7 | 23.3 | 34.3 |
| 4 / 2, irrelevant sentences | 21.7 | 25.3 | 21.3 | 22.0 |

## When the written step is wrong

| Steps / written | | Loop 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 2 / 1 | follows the wrong step | 86.0 | 99.3 | 98.7 | 98.0 |
| | right | 7.0 | 0.7 | 1.0 | 1.3 |
| 3 / 1 | follows the wrong step | 30.7 | 60.7 | 85.0 | 93.3 |
| | right | 24.7 | 8.3 | 3.7 | 1.3 |
| 4 / 2 | follows the wrong step | 23.7 | 35.0 | 58.3 | 82.3 |
| | right | 22.7 | 15.3 | 11.0 | 3.7 |

## Verdicts

| Rule | Result | Verdict |
|---|---|---|
| Right step beats irrelevant sentence by 20+ after loop 2; 60% reached a loop earlier | +40.0 [34.0, 46.0]; loop 3 instead of 4 | **Trade is real** |
| 2/0, 3/1 and 4/2 within 10 points | 59.7, 38.3 and 21.0 apart | **Not interchangeable** |
| Wrong step followed by 60%+, right 20% or less | 98.0 and 93.3; 1.3 and 1.3 | **Blind trust** |

| # | Prediction | Result | |
|---|---|---|---|
| 1 | Trade is real (80%) | yes | hit |
| 2 | Not interchangeable (85%) | yes | hit |
| 3 | Blind trust (55%) | yes | hit |
| 4 | 3/1 wrong, loop 3 to 4 changes under 10 points (65%) | 8.3 | hit, narrowly |
| 5 | 4/0 within 10 points of chance (80%) | at most 6.0 | hit |
| 6 | 4/2 irrelevant under 40% (75%) | 22.0 | hit |

## Looked at afterwards (not predicted)

- **A wrong step is followed about as well as a right one.** At 3/1 after loop 4 the gap is -2.7 points [-6.3, 1.0]. At 2/1 it is -2.0 [-3.7, -0.7], so small but real.
- **The model drops answers it could get itself.** It gets 196 of the 300 three-step questions right with nothing written. Given a wrong step, it follows it on 180 of those and stays right on 3.

## Be careful

- **Prediction 2 leaned on a pilot**, and the pilots also chose the format.
- **The pre-registration says the wrong and irrelevant cells had never been run.** That is not quite true: a four-question code check covered every cell shortly before the file was committed.
- **The worked examples always had right steps**, which may teach the model to trust them.
- **Longer questions also held more facts**, so "not interchangeable" may not be about length.
- **A right step repeats a fact near the question**, so part of its help may be the repeating.
- **We wrote the wrong step.** The model may treat its own mistakes differently.

The third, fourth and fifth are tested in the [checks](../controls/RESULTS.md).
