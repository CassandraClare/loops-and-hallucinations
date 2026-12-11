# Words or loops: results of the small test

Run on 11 December 2026, Ouro-1.4B, against the [pre-registration](PREREG.md).

**Result:** by the rule set beforehand, the verdict is **shared**. But a control added before the main test shows that this verdict says little: the words' lead over the swapped state comes from *how* we swap, not from the words being written. The more useful findings are in section 3.

## 1. The tests

| Step | Mark | Result | Verdict |
|---|---|---|---|
| 0. Own state put back | no change | no change | Pass |
| 1. Looping helps two-step questions | +10 points, and 10 beyond one-step | **+48.2** [42.8, 53.8], and **+34.2** [29.0, 39.5] beyond | Pass |
| 2. Swap before the answer sentence | 50% (35% = weak) | 12.8% (Set B) | **Miss** |
| 2, backup. Change at the last word | 50% (35% = weak) | **47.1%** [42.8, 51.4], unrelated question 6.9% | **Weak swap** |
| 3. Words against loops | see plan | words keep 78.7%, loops keep 28.3%, difference 50 points [42, 59] | **Shared** |

Square brackets are 95% intervals. Step 3 uses 533 of 600 questions. With all 600 the verdict is the same.

## 2. Why the verdict says little

| Arm | Follows the words | Follows the swap |
|---|---|---|
| 4. Edited words, no swap | 96.1 | 0.9 |
| **6. The clash: edited words and swap** | **75.6** | **13.3** |
| 8. The *facts* give that box, no swap | 94.6 | 1.9 |
| **9. The *facts* give that box, and swap** | **77.5** | **13.5** |

Arms 6 and 9 are almost the same: words lead by -1.9 points [-5.4, 1.9]. So whatever box the model already has in mind wins, however it got there. Our swap adds to that box's signal instead of replacing it.

Two more limits:
- **Not about the loops.** Changes in loops 1 to 3 did almost nothing, so this is about hidden state inside the last loop.
- **The same-box control failed.** It should have changed nothing, but only 55.0% of answers stayed right and 24.8% moved to the donor answer's *line*.

## 3. What we did learn

None of these was predicted, so each needs a fresh test.

**a. One written step is worth about one loop.** All 600 questions, right answers after each loop:

| | Loop 1 | Loop 2 | Loop 3 | Loop 4 |
|---|---|---|---|---|
| Nothing written (filler) | 41.7 | 86.7 | 93.5 | 93.7 |
| Right step written | **88.3** | 100.0 | 100.0 | 99.3 |

Partly expected: writing the first step turns a two-step question into a one-step one. The real test is longer questions.

**b. More loops do not fix a wrong written step.** The model follows an edited step 97.7%, 98.2% and 96.5% of the time after loops 2, 3 and 4, although left alone it gets 93.7% of these questions right.

**c. The state seems to say *which line* as well as *which box*.** When both agree, the change moves 91.0% of answers, against 47.1% when they disagree.

**d. The state also steers what gets written.** Changed just before the model writes the box, it makes the model write the swapped box 88.0% of the time. This had no unrelated-question control, and the change sits close to the output.

**e. Layout matters.** Two blank lines move one-step accuracy after loop 1 from 29.0 to 98.5 (200 questions).

## 4. Predictions

| # | Prediction | Confidence | Outcome |
|---|---|---|---|
| 1 | Looping adds 25 to 45 points | 85% | **Wrong: 48.2** |
| 2 | One-step at least 90% after loop 1 | 85% | **Wrong for colour: 84.8** |
| 3 | Held swap beats one-loop swap by 10 points | 70% | **Wrong: 7.2** |
| 4 | Step 2 reaches 50% | 45% | **Wrong** |
| 5 | Step 2 reaches 35% | 65% | **Wrong** (the backup did) |
| 6 | Edited words followed at least 60% | 75% | Right: 96.1 |
| 7 | Words lead | 60% | **Wrong: shared** |
| 8 | Right words cut the swap by 15 points | 70% | **Wrong: 9.6** |
| 9 | Little change from loop 2 to 4 in arm 4 | 55% | Right: 1.3 points |

Two of nine were right, so I was much too sure. Of the later guesses, the backup reaching 35%, its place (layers 9 to 18) and the aligned twin were right. "Words beat facts by 10 points" was wrong.

## 5. Where next

The swap design is a dead end for "words against loops" as it stands. Findings **a** and **b** need no swaps, and suggest a simpler claim: *loops do the steps that were not written down, and trust the ones that were, right or wrong.*
