# Does the misread question hold on other models? Result

Run on 11 December 2026 (job 3786793) against the [plan](PREREG.md). Numbers are from the job's log.

**Result: it holds. All five tests passed on OLMo-2-7B, and on the two side models as well. But one other explanation is not ruled out yet** (below), so we should not call it proven.

## The main model, OLMo-2-7B

| Test, at layer 17 | Result | Verdict |
|---|---|---|
| Gate: 60 pairs with a third failing wording | 207 | Met |
| **1. It holds (main)** | Good wording fixes 37%, another failing wording 18%: **19 points** [13, 26] | **Pass** |
| 2. Against the failing wording itself | 38% against 13%: 25 points [21, 30] | Pass |
| 3. Full answers agree | 34% against 18%: 16 points [10, 23] | Pass |
| 4. Same across kinds | All 7 kinds at 10 points or more | Pass |
| **5. The wrong question breaks right answers** | Failing wording breaks 72%, another working one 49%: **23 points** [17, 30] | **Pass** |

Square brackets are 95% intervals.

## All three models

| | OLMo-2-7B | Gemma-2-2B | OLMo-2-1B |
|---|---|---|---|
| Fixing: good minus third | 19 [13, 26] | 18 [9, 26] | 15 [7, 24] |
| Breaking: failing minus working | 23 [17, 30] | 19 [11, 27] | 10 [1, 19] |
| Wrong answers that are right in another wording | 24% | 14% | 14% |

Gemma's fixing result repeats an earlier one. OLMo-2-1B passes test 5 only narrowly, and fails it at its early layer (5 [-3, 14]).

## The hole: successful answers, not just good questions

The states we copy come from other subjects that were answered **right in the good wording**. In the failing wordings, the same subjects were often answered wrong. So the good state may carry "I found the answer" as well as "this is the question". That alone could produce the gap. **It affects both fixing and breaking, in every run so far.**

**The check:** copy states only from subjects answered right in *both* wordings. If the gap stays, it is about the question.

A second check: some wordings may simply be worse prompts for every fact. We should see whether the gap stays where the failing wording is the better one overall.

## Other limits

- **Copying does damage by itself.** At layer 17 of the 7B, even the right wording's own question breaks 40% of right answers. At layer 8 that is 8%, and the gap is still there: 60% against 34%.
- **Most mistakes are not of this kind:** three quarters of the 7B's wrong answers were wrong in every wording, or never clearly right.
- Asking in the better wording would fix these answers too.

## Predictions

| | Confidence | Outcome |
|---|---|---|
| Gate | 75% | Met |
| 1. It holds | 60% | Passed |
| 2. Against the failing wording | 65% | Passed |
| 3. Full answers | 50% | Passed |
| 4. Same across kinds | 45% | Passed |
| 5. It breaks right answers | 60% | Passed |
