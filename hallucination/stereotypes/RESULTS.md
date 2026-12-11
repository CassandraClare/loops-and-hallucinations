# Are hallucinations stereotypes about facts? First result

Run on 11 December 2026, Gemma-2-2B, against the [pre-registration](PREREG.md).

**Result: undecided.** The gate was not met. The people were too famous: the model got 95% right, so only 47 people had the kind of mistake we wanted, 16 of them in the testing half. The plan needed 60 and 25.

## The tests

| Test | Result | Verdict |
|---|---|---|
| Gate: 60 people, 25 testing | 47 and 16 | **Not met** |
| 1. Mistakes are the stereotype | 50% own style against 0% other styles; difference 50 points [26, 74], n = 16 | Reaches the marks, but **does not count** without the gate |
| 2. Same place for guesses and facts | Guesses hand over at layer 14, facts at 17 | **Different place** |
| 3. Can we undo it | Fixes 54% [31, 77], breaks 2% [1, 3] | Reaches the marks, but **do not trust it** |

**Why not to trust Test 3.** Overall accuracy stayed at 96%. Subtracting *all* invented names fixed nearly as many mistakes (49%) as names of the person's own style (54%), and names of other styles fixed 36%. So there is no sign that removing the *stereotype* is what helped.

**Hints in favour of Test 1.** Over all 47 people, 53% of the mistakes were the stereotype. The clearest case is Italian-sounding Americans: Frank Sinatra, Al Pacino and Martin Scorsese are given as born in Italy. But they are 11 of the 47, so this may be a small, special case.

## Predictions

| # | Prediction | Confidence | Outcome |
|---|---|---|---|
| 1 | The gate is met | 65% | **Wrong** |
| 2 | Test 1 passes | 60% | Undecided |
| 3 | Test 2 says same place | 45% | **Wrong: different place**, as 2410.14405 suggested |
| 4 | Test 3 passes | 30% | Undecided |
| 5 | To-type people at least 15 points better | 75% | **Wrong: 4 points** (98% against 94%) |

## Limits

- Test 2 has its own problem: invented names moved the answer at most 60% of the time, real ones 88%. A weaker signal may look like an earlier handover.
- One wording ("On a map of the world ...") rarely led to a country: the list covered only 16% of the probability.

A fair retry needs less famous people.
