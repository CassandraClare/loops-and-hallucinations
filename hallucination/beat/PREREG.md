# Plan: try many ideas, then one sealed test

Written 11 December 2026, before any run. The [head-to-head](../versus/PREREG.md) had started, and its results had not been seen. Changes after this commit go in section 7.

## 1. Why a sealed set

[Asking again](../inside/RESULTS.md) did not beat the model's own confidence. If we try enough ideas on the same answers, one will win by luck. So:

- **Old questions** (the 1,752 facts of the repeat test): try anything.
- **Sealed questions** (955 facts from PopQA, none asked before): the job saves their results but prints none. Before we open them, the final detector is fixed and committed. **They are opened once.**

The sealed questions are less famous (100 or more page views a month, or 30 for birth cities) and have two new kinds, screenwriter and producer. No subject is in the old set.

## 2. Why confidence can be beaten

Confidence looks only at the answer's first token. But 30% of wrong birth cities start with a vague word such as "St" or "New", against 12% of right ones. The guess happens later.

## 3. New signals

1. **Weakest word:** the least sure token of the whole name, not the first.
2. **Whole name, asked six ways:** the probability of the whole name in the other five wordings.
3. **Ask it backwards:** does "Steve Pink is the director of" make "Accepted" more likely than other names do? A cousin of 2403.02889, which writes the question back from the answer and compares the texts.
4. **Half a name:** does the whole answer survive when half of the name is swapped? As in the head-to-head, with 4 lookalikes.
5. **Hide the subject:** how likely is the answer when the model cannot see who the question is about?
6. **Same-fact probe:** a probe trained only on facts the model gets right in one wording and wrong in another, after taking away each fact's average. It cannot learn which facts are famous. Only our data has such pairs in number.

## 4. Baselines to beat

First-token probability; whole-name probability; agreement of 5 samples; the probability of the name in the other wordings; page views; the model's own yes or no to "is this answer correct?"; and probes on the model's state at the last prompt token and the last name token (layers 14, 20 and 25). **Probes on the name itself are stronger than any we used before.**

## 5. The sealed test

Score: AUROC within each kind, averaged over kinds with at least 20 right and 20 wrong answers. Intervals: 2,000 bootstrap draws over facts.

- **We win if** our final detector scores at least 0.02 above the best baseline, interval above 0. The best baseline is the one that scores highest on the sealed set.
- **Also reported:** how many wrong answers get through if we keep the best-scoring 70% of right ones.
- **Undecided** if fewer than 3 kinds can be scored.

Probes are trained on the old questions only, so on the sealed set they must work for new facts and new kinds.

## 6. Predictions

| | Confidence |
|---|---|
| On old questions, the best new combination beats every baseline by 0.02 | 50% |
| **It then wins the sealed test** | 30% |
| The weakest word beats the first token | 65% |
| Asking backwards adds something | 40% |
| The same-fact probe beats the ordinary probes | 20% |

## 7. Changes

After the results on the old questions (job 3786505), and **before opening the sealed ones**:

- **The final detector is "mix: everything"** ([final.py](final.py)): a logistic regression on 23 signals, trained on all old questions, with every kind counting the same and penalty 0.01. It scored highest on the old questions (0.911), including on kinds left out of training (0.912). We compared nine mixes, two weightings and two penalties.
- **A second, harder test:** it must also beat the "mix of known signals", trained the same way, with an interval above 0. Nearly all of the gain on the old questions came from mixing signals at all (0.901 for the known ones), so beating single baselines says little about *our* signals.
- **Standardising uses the sealed answers, not their marks:** each signal is rescaled within its kind. In real use, that needs a batch of questions of the same kind.
- **New predictions:** the main test is won, 75% (was 30%). The second test passes, 35%. In a rehearsal on the old questions, training on half, the first passed (+0.036) and the second failed (+0.006 [-0.007, 0.019]).
