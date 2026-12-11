# Where do right and made-up answers differ inside? Result

Run on 11 December 2026 (job 3786545, Gemma-2-2B) against the [plan](PREREG.md). Numbers are from the job's log.

**Result: all five tests failed. Right and made-up answers do differ inside the model, but no part stands out, and the averages show nothing we can tell apart from luck once confidence is matched.**

| Test | Result | Verdict |
|---|---|---|
| **1. A pattern beyond confidence (main)** | Head 6 of layer 8: 0.563 [0.509, 0.615]; 0.65 was needed | **Fail** |
| 2. Within one fact | 0.457 [0.390, 0.527] | **Fail** |
| 3. A feature shows it | 0.50 [0.438, 0.556] | **Fail** |
| 4. Graphs differ (150 pairs) | The subject's share: 34.1% right, 35.6% made-up; -1.5 points [-3.2, 0.4] | **Fail** |
| 5. It matters | 3.4% of made-up answers come right, control 1.9%: +1.5 points [0.2, 2.9]; 3 were needed | **Fail** |

Scores are AUROC: 0.5 is a coin toss. Square brackets are 95% intervals.

## What the averages show

| Layer, last token | All answers | Same confidence |
|---|---|---|
| 0 | 0.54 | 0.52 |
| 5 | 0.64 | 0.51 |
| 10 | 0.73 | 0.54 |
| 16-19 (best) | 0.78 | 0.56-0.57 |
| 25 | 0.68 | 0.50 |

- **The difference builds up gradually**, and never reaches plain confidence (0.858 on the same answers).
- **A big gap is not a useful gap.** The largest average differences are in layer 25 (35-39% of the output), which is worse than the middle layers at spotting made-up answers.
- **At the same confidence the best layer or block reaches 0.60.** With shuffled marks, the best reached 0.54 to 0.63.
- **No feature stood out as marking made-up answers.** The 15 best on the learning half all fire more for right answers, and did not hold up.

## Do not over-read this

- **It does not show that nothing is there.** A detector *trained* on layer 14 scores 0.670 [0.637, 0.704] at about equal confidence ([head-to-head](https://github.com/CassandraClare/loops-and-hallucinations/blob/study-b/versus/hallucination/versus/RESULTS.md)). Simple averages miss that.
- Matching on confidence was not perfect: confidence itself still scored 0.553.
- Noticed afterwards: made-up answers switch on about 770 more features (12,291 against 11,525). The graphs cover the whole question, so longer names could cause this. Not checked.

## Predictions

| | Confidence | Outcome |
|---|---|---|
| Some part scores 0.80 or more before matching | 90% | Not among the layers and blocks printed (best 0.78); heads not checked |
| 1. A pattern beyond confidence | 35% | Failed |
| 2. Within one fact | 30% | Failed |
| 3. A feature | 30% | Failed |
| 4. Graphs differ | 35% | Failed |
| 5. It matters | 15% | Failed |
| The chosen part is in layers 10-19 | 60% | No: layer 8 |
