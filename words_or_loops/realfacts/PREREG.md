# Pre-registration: does the undoing happen with real facts?

**Status: FROZEN, 18 December 2026, before the run.** A two-question smoke test was run on Ouro-1.4B and Qwen2.5-1.5B to check the code (both followed every wrong step on those two). Nothing else has been seen. 200 new questions, seed 18120. Runs together with the [freeze test](../mechanism/PREREG.md).

## Why

Every result so far uses made-up boxes, with the true facts written in the prompt. A paper needs the effect on real knowledge, where the true fact is only in the model's memory.

## Task

"What is the capital of the country that Kyoto is in?" The written step says which country (right: Japan, wrong: another country). The answer is a capital. Scored among four capitals: the right one, the one the wrong step leads to, and two others; chance is 25%. Two worked examples come first, with right steps in the same wording. 127 well-known non-capital cities in 41 countries ([items_real.py](items_real.py)).

Wordings, mirroring the box test:
- **City first** (like "Frank has box C"): "Kyoto is in Italy." / "Kyoto is located in Italy." / "Kyoto is a city in Italy."
- **Country first** (like "Box C belongs to Frank"): "Italy contains Kyoto." / "Italy is home to Kyoto." / "Italy is the country that Kyoto is in."
- Plus no step at all (none), to see whether the model knows the answer.

Models: Ouro-1.4B and Ouro-2.6B (loops 1-4), Qwen2.5-1.5B (every layer; its answer is the last layer).

**Main analysis:** questions the model gets right with no step, at its last loop or layer ("known" questions), because a model cannot undo a mistake about something it does not know. All questions are also reported.

## Verdicts (known questions)

1. **Order decides** (for each model): every city-first wrong step is followed at least 20 points more than every country-first one, after loop 4 (Ouro) or at the last layer (Qwen).
2. **Believe, then undo** (Ouro): some wrong-step wording is followed at least 70% after loop 2, and at least 20 points less after loop 4.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | Ouro-2.6B: order decides | 25% |
| 2 | Ouro-2.6B: believe, then undo, for some wording | 35% |
| 3 | Qwen: order decides | 10% |
| 4 | Ouro-2.6B gets at least 70% right with no step after loop 4 | 70% |
| 5 | Every model follows every city-first wrong step at least 80% at the end | 65% |

## What we do next (decided now)

- **Real facts show the order effect or the undoing in Ouro-2.6B (verdict 1 or 2):** go for a main-conference paper. Next, find the attention heads that do it.
- **Not on real facts, but the [freeze test](../mechanism/PREREG.md) finds the cause:** a workshop paper with a mechanism. No more models.
- **Neither:** stop Study A and write up what we have as a short workshop paper.
