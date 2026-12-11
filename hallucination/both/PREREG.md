# Plan: is it the question, or just "I found the answer"?

Written 11 December 2026, before any run. Changes after this commit go in section 6.

## 1. The hole

On [three models](../second/RESULTS.md), copying in the question from a working wording fixes more wrong answers than copying it from another failing one. But the copied states come from other subjects answered **right in the working wording**, and often wrong in the failing one. So the gap may carry "I found the answer" rather than "this is the question". Every run so far has this problem.

## 2. The check

We change which subjects the states come from. **Both sides of each comparison now use the same subjects, with the same marks:**

| | Working wording | Another failing wording |
|---|---|---|
| **Subjects right in both** | A | B |
| **Subjects wrong in both** | C | D |

- **A minus B:** does the wording matter when every subject was answered right?
- **C minus D:** does it matter when *no* subject was? These states hold the question but no found answer.
- **A minus C:** how much does finding the answer add?

"Right" and "wrong" here are about the *other* subjects. "Working" and "failing" are about the fact we are trying to fix.

## 3. Method

The same pairs, models and layers as the second-model run: OLMo-2-7B (main, layer 17; early 8), Gemma-2-2B (14; 6), OLMo-2-1B (8; 3). Saved answers are reused. At least 5 and at most 40 subjects per average, of the same kind. None may share an accepted answer with the fact, or have begun its own answer with the fact's right or wrong first word. If the earlier third wording has too few subjects, another failing one is drawn.

**Breaking** gets the same treatment: the failing wording against another working one, with subjects answered right in both.

## 4. Tests, on OLMo-2-7B

**Gate:** at least 60 pairs for the test in question. If not, it is undecided.

| Test | Pass mark |
|---|---|
| **1. Fixing holds with subjects right in both (main)** | A minus B at least 10 points, interval above 0 |
| 2. And with subjects wrong in both | C minus D at least 5 points, interval above 0 |
| **3. Breaking holds with subjects right in both** | Failing minus working at least 10 points, interval above 0 |
| 4. It is not just better prompts | A minus B at least 5 points, interval above 0, on pairs where the failing wording is at least as accurate overall, for that kind, as the working one (40 pairs needed) |
| 5. Full answers agree | Writing 12 tokens: A minus B at least 10 points, interval above 0 |

Intervals: 10,000 bootstrap draws over facts. Also reported: the old comparison on the same pairs, A minus C, how confident the model was about the copied subjects, and the other two models.

## 5. Predictions

| | Confidence |
|---|---|
| 1. Fixing holds | 55% |
| 2. Wrong in both | 40% |
| 3. Breaking holds | 50% |
| 4. Not just better prompts | 40% |
| 5. Full answers | 50% |

**If 1 and 3 pass:** the misreading idea survives, and is worth writing up. **If 1 fails:** the earlier gap was at least partly about finding the answer, and we say so.

**Known limits:** subjects right in both wordings are the easy, famous ones. Even among right answers, the model may be more confident in the working wording, so confidence is reported. The pairs are the ones we saw the effect on, so a smaller gap is to be expected.

## 6. Changes

None yet.
