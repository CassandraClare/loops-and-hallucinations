# Pre-registration: asking again on the inside

Written 11 December 2026, before any run. Changes after this commit go in section 7.

## 1. The idea

Can the "wrong question" result make a model hallucinate less?

**Fixing has a low ceiling.** In the [repeat test](../repeat/RESULTS.md), only 14% of the wrong answers were right in any other wording (checked afterwards). For the rest, the model may not know. So most hallucinations cannot be fixed by a better question. The model has to *hold back*.

**So we use the swap as a lie detector.** A *question vector* is the average state of other subjects at the last token: it holds the question, not the answer. Putting in the vectors of the other wordings makes the model ask itself the same question in several ways, without rewriting the prompt.

- **Asking again:** if the answer survives, trust it. If it collapses, say "I don't know".
- **Nobody there:** put the vector in at the last layer and we get the guess the model makes for nobody in particular. An answer that is likely anyway owes little to the person asked about.

## 2. Closest work

- Agreement between reworded prompts as a sign of reliability: 2601.07058. We also compare with really rewording.
- Shaking the inside of the model and measuring the change: 2506.02696 (learned noise), 2601.17467 (reasoning models). Our nudge is not noise or learned: it is the same question in other words.
- Comparing an answer with what the model would say anyway is an old idea (mutual information, 2210.13210).
- **Warning:** 2605.17028 finds that many detectors do not survive fair tests. So the bar is the model's own confidence, not chance.

## 3. Data

The 1,752 facts and 200 pairs of the repeat test, with the answers and marks it saved. Nothing was known about the scores below when this was written; the marks and how often wordings agree were known.

Facts are split in half within each kind, at random. **The learning half** only builds question vectors: the average state of its right answers, for each kind and wording (at least 5). **The testing half** gives the results: every answer that is clearly right or clearly wrong and starts with a capital letter.

Scores use the log probability of the answer's first token:

- **confidence:** in the normal run;
- **asking again:** averaged over the other wordings' question vectors, put in at layer **10** (6 and 14 are reported);
- **nobody there:** confidence minus the score with the same wording's vector put in at the last layer;
- **really rewording:** averaged over the five other real wordings (for comparison; needs whole extra prompts).

Scores are combined by adding them, each standardised within its kind. **How good a score is:** the chance that a right answer scores above a wrong one of the same kind (AUROC), averaged over kinds with at least 20 of each. Intervals: 2,000 bootstrap draws over facts.

## 4. Tests

| Test | Pass mark |
|---|---|
| **A. Fairer check of "wrong question"** | Layer 14: the good wording's vector fixes at least 10 points more than a *third* wording's that also fails on that fact, interval above 0 |
| **B. Asking again beats confidence (main)** | Confidence + asking again: AUROC at least 0.02 above confidence, interval above 0 |
| C. Asking again works at all | Alone: AUROC at least 0.60, interval above 0.50 |
| D. Nobody there beats confidence | Confidence + nobody there: as in B |
| E. It can also fix | Vote (average probabilities of the normal run and the asking-again runs): right answers gained minus lost above 0, interval above 0 |

**A** uses the pairs with a third failing wording: 106 of the 200. The vectors are averages over the same other subjects as in the repeat test.

**Plain-words number for B:** if we keep the 70% of right answers that score highest, how many wrong answers still get through?

## 5. Predictions

| Test | Confidence it passes |
|---|---|
| A | 50% |
| B | 40% |
| C | 65% |
| D | 40% |
| E | 25% |

If A fails, the "wrong question" story is over, but B can still hold: an answer that is easily nudged away may still be a bad answer.

## 6. Limits we already know

- It needs a few known right answers for each kind of question.
- One model, short answers, first token only.
- Marks come from our own rules, which leave out many unclear answers.

## 7. Changes

All before any run:

- An answer is scored only if its own wording has a question vector and at least two other wordings do.
- The job stops if more than 5% of the 200 pairs do not behave as in the repeat test, since it then measures something else.
