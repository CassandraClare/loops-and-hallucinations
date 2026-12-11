# Plan: where do right and made-up answers differ inside the model?

Written 11 December 2026, before any run. Changes after this commit go in section 7.

## 1. The question

The user asked for circuit tracing, and for the average output of every layer, head, attention block and MLP, **right answers against made-up ones**. Is there a pattern? If some parts differ a lot, we work there next.

We had avoided comparing raw averages, because a difference does not show a cause. So differences are only the first step here: part C tests whether they matter.

## 2. Three traps

- **Any two averages differ.** So a difference is learned on half the facts and must tell right from wrong on the other half. Shuffled marks show how large a difference luck can produce.
- **It may only be confidence again.** Our detectors failed because they repeated what the model's confidence already says. So right and wrong answers are also compared **at the same confidence**: same kind of question, same tenth of confidence.
- **It may only be fame.** The model gets famous facts right. So we also compare answers **about the same fact**: right in one wording, wrong in another (206 facts, 926 answers).

Close to us: [2403.18167](https://arxiv.org/abs/2403.18167) blames early MLPs (the fact is not known) and late heads (the wrong fact is picked). It does not match on confidence or on the fact, as far as we have read.

## 3. What we measure

Gemma-2-2B, the repeat test's 4,983 clearly right or wrong answers. Facts are split in half: learn and test.

**A. Averages.** For every layer, attention block and MLP (26 each) and head (208), at the subject's last token and at the last token of the question:

- the average output for right minus wrong, within each kind and wording. A new answer's score is how far it lies along that difference;
- the size of the output;
- the **push**: how much the part raises the given answer over the five next-best words (last token only);
- each head's attention to the subject.

**B. Circuit tracing.** With `circuit-tracer` and the GemmaScope transcoders:

- **Features:** all 425,984 features at both places, on every answer. Which fire more for right, or for made-up, answers?
- **Graphs:** up to 150 pairs, one right and one made-up answer of the same kind, wording and confidence (as close as we can get). How much of the answer traces back to the subject's words, to each layer, and to the part the tracer cannot explain?

**C. Does it matter?** Add the average difference (right minus wrong, same kind) to made-up answers, at every layer and at both places, at once and four times its size. Control: a difference of the same length made from shuffled marks.

## 4. Scoring

AUROC within each kind, averaged over kinds. "At the same confidence" counts only pairs of answers in the same tenth of confidence. As a check, confidence itself should then score about 0.5. Intervals: 1,000 bootstrap draws over facts. **The part to test is chosen on the learning half alone**, by the "at the same confidence" score, using two folds.

## 5. Tests

| Test | Pass mark |
|---|---|
| **1. There is a pattern beyond confidence (main)** | The chosen part scores at least 0.65 on the testing half at the same confidence, interval above 0.5 |
| 2. It holds within one fact | The same part scores at least 0.60 within facts, interval above 0.5 |
| 3. A feature shows it too | The feature chosen on the learning half scores at least 0.60 at the same confidence, interval above 0.5 |
| 4. Graphs differ | The subject's share of the graph differs between right and made-up, interval of the paired difference excludes 0 |
| 5. It matters | At the layer, place and size chosen on the learning half, adding the difference makes the true answer come first for at least 3 points more made-up answers than the control, interval above 0 |

## 6. Predictions

| | Confidence |
|---|---|
| Some part scores 0.80 or more before matching | 90% |
| 1. A pattern beyond confidence | 35% |
| 2. Within one fact | 30% |
| 3. A feature | 30% |
| 4. Graphs differ | 35% |
| 5. It matters | 15% |
| The chosen part is in layers 10-19 | 60% |

**If test 1 passes:** look at that part closely. **If it fails:** made-up and right answers look the same inside at equal confidence, as far as these measures can see. That would be worth knowing too, because it would explain why no detector beat confidence.

**Known limits:** one small model; circuit tracing was weak for us before (switching features off moved the gender answer by about 0%); PopQA's marks contain some mistakes; the learn and test halves are questions we have used before, though not for this.

## 7. Changes

All before any run on the real model:

- **The subject's share of a graph** is the share of its end points (word embeddings and unexplained parts) that sit on the subject's tokens.
- **Directions come in two forms:** the plain average difference, and the same scaled by how much each number normally varies. Every measure competes to be the chosen part.
- **Features and other unfitted measures** use the whole learning half to pick the measure and which way round it goes. Features must fire on at least 5% of the learning answers, and the 400 with the largest differences are tested.
- The [baselines job](https://github.com/CassandraClare/loops-and-hallucinations/blob/study-b/beat/hallucination/beat/PREREG.md) printed its results on the old questions before this job ran. They did not change this plan.
