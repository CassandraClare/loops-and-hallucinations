# Beating the baselines: result

Run on 11 December 2026 (job 3786505, Gemma-2-2B) against the [plan](PREREG.md). The sealed questions were opened once, after the final detector was committed (b737aa1).

**Result: the final detector beat every single baseline on the sealed questions. But a mix of signals people already use does just as well, so the gain comes from mixing, not from our new signals.**

| Sealed test | Result | Verdict |
|---|---|---|
| **Main: beat the best single baseline by 0.02** | 0.854 against 0.830 for whole-name probability: **+0.024** [0.004, 0.045] | **Win** |
| Second: beat a mix of known signals | 0.854 against 0.853: +0.001 [-0.018, 0.015] | **Fail** |

Scores are AUROC within kinds: 0.5 is a coin toss. Square brackets are 95% intervals.

| | Old questions | Sealed questions |
|---|---|---|
| Final detector | 0.911 | **0.854** |
| Mix of known signals | 0.901 | 0.853 |
| Asking six ways, whole name | 0.887 | 0.848 |
| Whole-name probability | 0.867 | 0.830 |
| First-word probability | 0.868 | 0.806 |
| Best probe on the model's inside | 0.845 | 0.786 |

If we keep the best-scoring 70% of right answers, 18% of the wrong ones get through, against 20% for whole-name probability.

## What this means

- **Mixing helps, and it carries over** to fresh facts and to kinds of question never trained on (producer and screenwriter).
- **Our new signals added nothing** on the sealed set. Asking backwards (0.694), half a name (0.643) and the same-fact probe (0.557 at best) were all weak alone.
- **Asking six ways is most of it.** Averaging the whole answer's probability over the other wordings scores 0.848 alone. Others have used rewordings too (2601.07058).
- **Whole name beats first word** (0.830 to 0.806). Earlier tests here used the first word, so that baseline was a little weak.

## Limits

- **Only 4 kinds could be scored.** The model got almost none of the sealed authors and directors right (1 of 149, and 0 of 221), because they are less famous.
- The win is small, and the interval only just clears 0.
- Signals are rescaled within each kind, so this needs a batch of similar questions.
- One small model.

## Predictions

| | Confidence | Outcome |
|---|---|---|
| A combination beats every baseline by 0.02 on old questions | 50% | Yes |
| It then wins the sealed test | 30%, then 75% after the old questions | Yes |
| It beats the mix of known signals | 35% | No |
| The weakest word beats the first token | 65% | 0.869 against 0.868 on old questions, 0.812 against 0.806 sealed: barely |
| Asking backwards adds something | 40% | No clear sign: 0.900 against 0.899 on old questions |
| The same-fact probe beats the ordinary probes | 20% | No |
