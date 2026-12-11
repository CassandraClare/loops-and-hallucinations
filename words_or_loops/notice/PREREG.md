# Pre-registration: does the model notice a wrong step while following it?

**Status: FROZEN, 11 December 2026, before the run.** Nothing inside the model has been looked at for this question.

## Question

With no warning, Ouro-1.4B follows a wrong written step about 98% of the time on two-step questions. Either it **does not notice** that the step clashes with the facts, or it **notices and follows anyway**. If it notices, can we read that from its hidden state, and does looping make it clearer?

## Set-up

600 new two-step questions (seed 9190), each in two versions that differ only in the written step: "Frank has box A." (right) or "Frank has box C." (wrong). Both worked examples are right.

- **Detector:** a simple linear one (ridge, fixed strength) that reads the hidden state at the **last word**, where the answer is formed. It must say whether the step was right or wrong. Guessing gets 50%.
- **400 questions to train on**, 100 of them used to pick the best loop and layer. **200 to test on**, used once.
- **New-wording test:** the same detector on the 200 test questions with the step and the worked examples' steps reworded: "Box A belongs to Frank." A right step in the usual wording copies a fact word for word, so the detector could just be spotting copies. This guards against that.
- **Sanity check:** the same detector trained on shuffled labels should get about 50%.

## Verdict

- **Notices but follows** if the detector scores at least 80% in the usual wording and at least 70% in the new wording, **and** the model follows the wrong step at least 80% of the time after loop 4 in both.
- **Does not notice (as far as a linear detector can tell)** if it scores under 65% in the usual wording.
- Otherwise **unclear**.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | Usual wording: detector at 80% or more | 75% |
| 2 | New wording: detector at 70% or more | 45% |
| 3 | Best layer in loop 4 beats best layer in loop 1 by at least 5 points (usual wording, test questions) | 50% |
| 4 | New wording: wrong step followed at least 80% after loop 4 | 85% |

## What this cannot tell us

That the detector can read something does not mean the model uses it.
