# Is it the question, or just "I found the answer"? Result

Run on 11 December 2026 (job 3786925) against the [plan](PREREG.md). Numbers are from the job's log.

**Result:** the found-answer worry is ruled out. **But a new problem appeared:** where the failing wording is about as good a way to ask in general, the gap goes away. So most of the effect may be "some wordings are worse ways to ask about this kind of fact", not "the model misread this particular question". Those groups are small, though, so a smaller effect specific to the fact is not ruled out.

## OLMo-2-7B (main)

| Test, at layer 17 | Result | Verdict |
|---|---|---|
| **1. Fixing, subjects right in both** | 34% against 21%: **13 points** [7, 19] | **Pass** |
| 2. Fixing, subjects wrong in both | 37% against 21%: 17 points [10, 23] | Pass |
| **3. Breaking, subjects right in both** | 69% against 52%: **17 points** [11, 23] | **Pass** |
| 4. Where the failing wording is as accurate overall (60 pairs) | 28% against 27%: **2 points** [-12, 15] | **Fail** |
| 5. Full answers | 31% against 21%: just under 10 points [3, 16] | Fail (narrowly) |

Not part of the tests:
- **What finding the answer adds:** right-in-both against wrong-in-both subjects, -4 points [-9, 1]. It adds nothing, so the worry is ruled out.
- **The old comparison, on the same pairs:** 19 points [13, 26].
- **Where the model was as sure about the subjects in the failing wording (73 pairs):** 0 points [-11, 11].

## All three models

| | OLMo-2-7B | Gemma-2-2B | OLMo-2-1B |
|---|---|---|---|
| Fixing, right in both | 13 [7, 19] | 19 [11, 27] | 12 [3, 20] |
| Fixing, wrong in both | 17 [10, 23] | 11 [1, 20] | 14 [5, 23] |
| What finding the answer adds | -4 [-9, 1] | 1 [-4, 6] | 0 [-5, 5] |
| Breaking, right in both | 17 [11, 23] | 14 [7, 22] | 9 [0, 18] |
| Failing wording as accurate overall | 2 [-12, 15], 60 pairs | 5 [-7, 17], 42 | 8 [-8, 25], 36 |
| Equally sure about the subjects | 0 [-11, 11], 73 pairs | 8 [-3, 18], 38 | 6 [-6, 17], 54 |

## What it means

1. **Finding the answer is not what we copy.** States from subjects the model got *wrong* fix as many answers as states from subjects it got right, on all three models. So the earlier gap is not "I found the answer".
2. **But it may be about the wording in general.** The gap stays when the failing wording is the worse way to ask overall, and shrinks to about 0 on the 7B when it is not. If so, the state carries "this wording asks about this kind of fact well", not something about this particular fact. That would be closer to [Relation Before Entity](https://arxiv.org/abs/2609.17537) than to a new finding.
3. **That is not settled.** The groups are 36 to 73 pairs, with intervals about 25 points wide. On all three models the numbers lean positive (2 to 8 points), so a smaller fact-specific effect is still possible.

**Next:** decide between "wording in general" and "this fact" with enough pairs. That needs new PopQA facts, picked so that the failing wording is as accurate overall as the working one.

## Predictions

| | Confidence | Outcome |
|---|---|---|
| 1. Fixing holds | 55% | Passed |
| 2. Wrong in both | 40% | Passed |
| 3. Breaking holds | 50% | Passed |
| 4. Not just better prompts | 40% | Failed |
| 5. Full answers | 50% | Failed (narrowly) |
