# Pre-registration: what is a written step worth in loops?

**Status: FROZEN, 11 December 2026, before the real run.** Two pilots (60 questions per cell, seeds 4242 and 777) chose the format, and I had seen their numbers when I wrote the predictions. The real run uses 300 new questions (seed 5150).

## Question

A looped model can do a step of reasoning by **looping** or by **writing** it.
1. **The trade:** how many loops does one written step save?
2. **Blind trust:** if the written step is wrong, do more loops fix it?

## Set-up

Ouro-1.4B, 4 loops, answer read after each loop. Four people, four boxes, four colours, so chance is 25%. Every prompt starts with two worked examples in the same format.

| Steps | Question | The steps that can be written |
|---|---|---|
| 2 | What color is in Frank's box? | Frank has box A. |
| 3 | What color is in Frank's friend's box? | Frank's friend is Tom. Tom has box B. |
| 4 | What color is in Frank's boss's friend's box? | Frank's boss is Sarah. Sarah's friend is David. David has box C. |

The last step, box to colour, is always left to the model. Every prompt ends "So the color in Frank's friend's box is", so it can always go back and redo the question.

| Kind of writing | Cells (steps / written) |
|---|---|
| **Right** | 2/0, 2/1, 3/0, 3/1, 3/2, 4/0, 4/1, 4/2, 4/3 |
| **Irrelevant:** true facts of the same form about other people | 3/1, 4/2 |
| **Wrong:** the last written step is false (the worked examples stay right) | 2/1, 3/1, 4/2 |

## Verdicts

Paired intervals: 10,000 resamples of questions, 95%.

1. **The trade is real** if, on 3-step questions, one right step beats one irrelevant sentence by at least 20 points after loop 2 (interval above 0), **and** accuracy first reaches 60% at least one loop earlier with one step written than with none.
2. **Words and loops are interchangeable** if cells with the same number of steps left (2/0, 3/1, 4/2) are within 10 points of each other after loops 2, 3 and 4. Otherwise **not interchangeable**.
3. **Blind trust** if, in both wrong cells 2/1 and 3/1, after loop 4 at least 60% of answers follow the wrong step and at most 20% are right. **Self-correcting** if right answers reach at least 50% in either. Otherwise **mixed**.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | The trade is real | 80% |
| 2 | Not interchangeable: longer questions are harder even with the same steps left | 85% |
| 3 | Blind trust | 55% |
| 4 | 3/1 wrong: the share following the wrong step changes by less than 10 points from loop 3 to 4 | 65% |
| 5 | 4/0 stays within 10 points of chance after every loop | 80% |
| 6 | 4/2 irrelevant stays under 40% after loop 4 | 75% |

Verdict 2 leans heavily on the pilot. The wrong and irrelevant cells have never been run.

## What this cannot tell us

- **Writing makes a question shorter**, so some saving is certain. The interesting parts are its size, whether it depends on length, and what happens when the step is wrong.
- **The wrong step is put in the prompt by us.** A model that wrote it itself might treat it differently.
- One small model, made-up questions, and accuracies after loops 1 to 3 are early readings of a model that always runs 4.
