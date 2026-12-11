# Pre-registration: is any of this about looping?

**Status: FROZEN, 11 December 2026, before the run.** I had already seen all Ouro-1.4B results. Neither new model has been run on any of our questions. New questions (200 per cell, seed 13130).

## Why

On Ouro-1.4B, a wrong step that names the box first is believed after loop 2 and undone by loops 3 to 5. A wrong step that names the person first is not undone. That may have nothing to do with looping: an ordinary model might do the same thing, either in its final answer or from layer to layer.

## Models

- **Qwen2.5-1.5B**, an ordinary model, 28 layers. Its real answer is the last layer. Earlier layers are read through the final norm and output layer, which is only a rough reading.
- **Ouro-2.6B**, a bigger looped model, read after loops 1 to 8. It was trained on four.

Same prompts as the [word-order test](../order/PREREG.md): the six wordings, each with right and wrong steps, plus two-step questions with nothing written (2/0).

## Verdicts

1. **Qwen, final answer: order decides** if every name-first wrong step is followed at least 20 points more than every box-first one.
2. **Qwen, layer by layer: believe, then undo** if every box-first wrong step is followed at least 80% at some layer, and at least 20 points less at the last layer.
3. **Ouro-2.6B: order decides** after loop 4 (rule as in 1).

If 1 and 2 both hold, the effect is **not special to looping**. If 1 holds but not 2, only the timing is ours to study. If 1 fails, the order effect may be special to looped models, at least these.

## Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | Qwen: order decides | 45% |
| 2 | Qwen: believe, then undo | 30% |
| 3 | Ouro-2.6B: order decides | 70% |
| 4 | Qwen answers 2/0 at least 90% right | 80% |
| 5 | Qwen follows "Frank has box C." mistakes at least 80% | 75% |
| 6 | Ouro-2.6B: box-first undoing is bigger after loop 5 than after loop 4 (both wordings averaged) | 50% |
