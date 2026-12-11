# Wrong question or wrong lookup? First result

Run on 11 December 2026, Gemma-2-2B, against the [pre-registration](PREREG.md). Checked by hand with `audit.py`.

**Result:** by the rule set beforehand, the verdict is **wrong question**. About a quarter of the wrong answers were fixed by a donor that could not know the answer. Most were not fixed, so this explains some hallucinations, not all.

## The tests

| Test | All 118 pairs | 106 hand-checked pairs | Verdict |
|---|---|---|---|
| Gate: at least 100 pairs, 40 testing | 118, 75 testing | 106, 70 testing | Met |
| 1. Three layers (18, 20, 25) close at least 50% of the gap | 51% [46, 56], random 23% | 51% [46, 56], random 22% | **Pass, only just** |
| 2. Question effect at layer 6 | 25% against 3%: **23 points** [12, 33] | 21% against 3%: **19 points** [9, 29] | **Wrong question** |
| 3. Above 0 in at least 4 testing kinds | 3 of the 4 with enough pairs | 3 of 4 | **Fail** |

Square brackets are 95% intervals. City-to-country questions gave no pairs, and US capitals only 6.

## The hand check

Twelve of the 118 "wrong" answers were not real hallucinations, and are dropped in the third column. Two came from a marking bug: names after the fifth word were cut off. The rest were nearly right (a city's real suburb) or about something else with the same title. I could see which pairs had been fixed while I read, so the check was not blind.

One worry turned out to be wrong. A birth-city wording scored 0% right, but its answers were mostly "now a museum", which were left out and gave no pairs.

## Predictions

| # | Prediction | Confidence | Outcome |
|---|---|---|---|
| 1 | The gate is met | 60% | Right |
| 2 | Test 1 passes | 40% | Right, only just |
| 3 | Wrong question | 40% | Right |
| 4 | Best layer between 8 and 18 | 65% | **Wrong: layer 6** |
| 5 | At most 5% of never-right facts fixed | 70% | Right: 0 of 16, a small number |
| 6 | At most 10% of right answers broken | 45% | Right: 7%, against 1% for the control |
| 7 | Test 3 passes | 45% | **Wrong** |

## Seen afterwards, so not yet tested

- **A later, larger effect.** In the testing half, the effect grows to 31-37 points at layers 13-17, where about half of the pairs are fixed. In the choosing half it is only 3-14 points there. So the place may differ between kinds of fact, as Test 3 suggests.
- **No extra help from knowing the answer, until layer 14.** Up to there, the donor that knows the answer fixes no more than the one that does not (49% against 51% at layer 13).

## Limits

- The pairs are not spread evenly: 33 of the 75 are birth cities.
- Full written answers at layer 6: 25% right, against 3% for the control, over both halves.
- One model. The layer was chosen on only 43 pairs.
