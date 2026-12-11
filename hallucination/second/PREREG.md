# Plan: does the misread question hold on other models?

Written 11 December 2026, before any run. Changes after this commit go in section 7.

## 1. Why

On Gemma-2-2B, some wrong answers come from how the question was read. Put the question, as the model holds it in a *working* wording, into the run that failed, and 37% of the wrong answers come right, against 10% for the failing wording's own question ([repeat](../repeat/RESULTS.md)). Another wording that also fails fixes only 11%, against 29% ([fairer check](https://github.com/CassandraClare/loops-and-hallucinations/blob/study-b/inside/hallucination/inside/RESULTS.md)). **But that is one small model.**

Close to us, seen only as search summaries: 2609.17537 (the relation is settled before the entity) and 2410.14387 (the last token holds the relation). Neither appears to ask whether mistakes come from this.

## 2. Models

Our notes say all three are already on the cluster. Nothing is downloaded; if one is missing, the job is not submitted.

| Model | Layers | Role |
|---|---|---|
| **OLMo-2-7B** | 32 | **Main.** Bigger, and from a different maker |
| OLMo-2-1B | 16 | Side: the same family, small |
| Gemma-2-2B | 26 | Side: the one we know, for the new test below |

## 3. Method

The same 1,752 PopQA facts, six wordings and marking as the [repeat test](../repeat/PREREG.md). One random pair per fact, right in one wording and wrong in another. Question states are averages over up to 40 *other* subjects, so they cannot hold the answer.

**Layers are fixed now**, at the same relative depth as before: 17 (main) and 8 for the 7B; 8 and 3 for the 1B; 14 and 6 for Gemma.

**Fixing.** Into the wrong run, at the last token, we put the question from:
- **good:** the wording that works for this fact;
- **third:** another wording that also fails on it;
- **bad:** the failing wording itself.

**Breaking (new).** The reverse: into the *right* run we put the question from the **failing** wording, or from **another wording that works**. If the question is what goes wrong, the failing wording should break more right answers. An answer counts as broken when its first word changes.

## 4. Tests, on OLMo-2-7B

**Gate:** at least 60 pairs with a third failing wording. If not, test 1 is undecided.

| Test | Pass mark |
|---|---|
| **1. It holds (main)** | Good minus third at least 10 points, interval above 0 |
| 2. It holds against the failing wording itself | Good minus bad at least 15 points, interval above 0 |
| 3. Full answers agree | Writing 12 tokens: good minus third at least 10 points, interval above 0 |
| 4. Same across kinds | Good minus bad at least 10 points in all but at most one of the kinds with 10 or more pairs (undecided with fewer than 3) |
| **5. The wrong question breaks right answers** | Failing minus working at least 10 points, interval above 0, with at least 60 pairs |

The other two models get the same tests, reported as side results. Intervals: 10,000 bootstrap draws over facts.

## 5. Predictions

| | OLMo-2-7B |
|---|---|
| Gate | 75% |
| 1. It holds | 60% |
| 2. Against the failing wording | 65% |
| 3. Full answers | 50% |
| 4. Same across kinds | 45% |
| 5. It breaks right answers | 60% |

**If tests 1 and 5 pass:** "some hallucinations are misread questions" holds on two model families and in both directions, and is worth writing up. **If test 1 fails:** it may be special to Gemma, and we say so.

## 6. Known limits

- Asking in the better wording would fix these answers too, so this explains mistakes more than it repairs them.
- In Gemma, only 14% of wrong answers were right in any other wording. Most mistakes are not of this kind. We report the same share for each model.
- The working wording was picked because it worked for that same fact. The third wording controls for this only in part; breaking has the same issue the other way round.
- The same facts as before, so only the models are new. Gemma's fixing results are a repeat, not new evidence.

## 7. Changes

None yet.
