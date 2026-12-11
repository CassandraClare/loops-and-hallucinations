# Pre-registration: can we spot the mistakes that others cannot?

Written 11 December 2026, before any run, and without having seen the results of [asking again](../inside/PREREG.md). Changes after this commit go in section 8.

## 1. The rival

[2510.09033](https://arxiv.org/abs/2510.09033) splits wrong answers in two: those that hardly depend on the subject, which detectors catch well (scores of 0.86-0.93), and those that depend on it strongly, like most right answers. On the second kind its best detector reaches **0.69** on LLaMA-3-8B and 0.63 on Mistral-7B (0.5 is a coin toss). We call these **hard mistakes**. We try to beat its detectors, side by side on one model.

## 2. Two problems we found first

- **They leave out questions that can be guessed from a name.** So a win on our questions is not yet a win on theirs. The two kinds they also use, father and mother, are reported separately.
- **A possible shortcut.** A mistake counts as hard if hiding the subject changes the output more than it does *on average for right answers*. So every hard mistake is above that line, but many right answers are below it. Noticing how much the subject matters could then score well, the wrong way round, without knowing what is true. We test this, and for our main test we make it fair: **only right answers above the same line.**

## 3. Our detector

Four numbers, combined by logistic regression:

1. **confidence:** log probability of the answer's first token;
2. **asking again:** the same, averaged over the other wordings' question vectors put in at layer 10;
3. **nobody there:** the same, with the same wording's question vector put in at the last layer;
4. **half a name:** the same, averaged over 8 lookalikes that keep half of the name. "Ludwig Feuerbach" becomes "Eleanor Feuerbach" and "Ludwig Arthur". If the answer survives, it came from part of the name. One-word names are replaced whole. Lookalikes are made automatically.

Question vectors for a fact come only from facts in the other folds.

## 4. Their detectors, on the same answers

Last token's state (last layer); subject's state (three layers in a row); attention from the last token to the subject (all heads); answer probability; page views; and agreement between 5 sampled answers (temperature 0.7, against the normal answer). Probes are logistic regressions, with the strength of the penalty chosen inside the training folds.

**In their favour:** their paper does not say which subject layers, so we try 5-7, 11-13 and 17-19, and also the last token at layers 14 and 20. Each is counted as a rival.

## 5. Data and scoring

The repeat test's 1,752 facts, answers and marks, on Gemma-2-2B: every clearly right or wrong answer that starts with a capital letter and whose wording, and at least two others, have question vectors. Five folds, split by fact, so no fact is in both training and testing.

**Hiding the subject:** later tokens cannot attend to the subject's tokens, at any layer. The change is the Jensen-Shannon divergence between the two output distributions. The line is its average over right answers.

**Score:** AUROC within each kind of question, averaged over kinds with at least 20 right and 20 wrong answers. The paper pools all kinds together, which lets a detector win by learning that some kinds are harder; pooled scores are reported too. Intervals: 2,000 bootstrap draws over facts.

## 6. Tests

**Gate:** at least 200 hard mistakes and 200 right answers above the line, and at least 3 kinds that can be scored. If not, test 1 is undecided.

| Test | Pass mark |
|---|---|
| **1. We beat them on hard mistakes (main, fair version)** | Our score at least 0.05 above the best rival, interval above 0 |
| 2. The shortcut is real | Their version, pooled: the change alone, the wrong way round, scores at least 0.69 |
| 3. Half a name helps | Fair version: our detector with it, minus without it, interval above 0 |
| 4. We beat them on all mistakes | At least 0.02 above the best rival, interval above 0 |

The best rival is the one that scores highest on the test itself, which is strict on us.

## 7. Predictions

| | Confidence |
|---|---|
| Gate met | 75% |
| 1. We beat them on hard mistakes | 20% |
| 2. The shortcut is real | 60% |
| 3. Half a name helps | 35% |
| 4. We beat them on all mistakes | 25% |

**If test 1 passes:** repeat on LLaMA-3-8B with their four questions. **If only test 2 passes:** that is a finding about how hallucination detectors are tested, and worth checking on their own data.

**Known limits:** one small model; our questions and marking differ from theirs; six wordings of each fact are not independent, so we resample facts.

## 8. Changes

All before any run on the real model:

- **The shortcut showed up in a dry run.** With a random stand-in model and coin-flip marks (739 answers), where there is nothing to learn, their version scored 0.71 for the change alone and 0.64 for the best detectors trained on the model's inside. The fair version and all answers together stayed near 0.5, as they should (0.38-0.59). So the recipe *can* reward a detector that knows nothing. Test 2 asks whether it does so in a real model.
- Sampled answers are cut at 8 tokens. They agree if they start with the same two words (one word for cities).
- The comparison is our copy of their recipe: hiding the subject from all later tokens at every layer, at the prompt's last token.
