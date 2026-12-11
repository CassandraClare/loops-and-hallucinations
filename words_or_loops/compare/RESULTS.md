# Results: is any of this about looping?

11 December 2026. 200 new questions per cell (seed 13130), the same questions in every cell. Rules fixed in [PREREG.md](PREREG.md) before the run.

**In short:**
- **The ordinary model (Qwen2.5-1.5B) shows no word-order effect.** In its final answer it follows every wrong step 92.5 to 98.0% of the time, and box-first steps a little *more* often than name-first ones. No layer believes the mistake and then undoes it.
- **The bigger looped model (Ouro-2.6B) shows the word-order effect again, and more strongly than Ouro-1.4B.** After loop 4, box-first wrong steps are followed 12.5 to 29.5% of the time, and name-first ones 64.5 to 90.5%.
- So the word-order effect is **not something every model does**. It holds in both looped models we tested, and not in the one ordinary model we tested. That is one ordinary model only (see "Limits").

## Qwen2.5-1.5B, final answer (layer 28)

| Wrong step | follows | right |
|---|---|---|
| Frank has box C. | 92.5 | 3.5 |
| Frank owns box C. | 94.5 | 3.0 |
| Frank is the owner of box C. | 93.5 | 3.0 |
| Box C belongs to Frank. | 98.0 | 0.5 |
| Box C is owned by Frank. | 98.0 | 0.5 |
| Box C is Frank's. | 96.0 | 1.5 |

Right steps: 97.0 to 98.5% right. Nothing written (2/0): **67.5%** right.

Layer by layer, how often the wrong step is followed rises and then stays put, with no fall afterwards. For example, "Box C belongs to Frank." is followed 22.5% at layer 19, 60.0% at 22, 94.0% at 23, 97.0% at 24 and 98.0% at 28. The full numbers for each layer are in [results/compare_qwen.json](../results/compare_qwen.json).

## Ouro-2.6B, percent after each loop

| Wrong step | | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Frank has box C. | follows | 81.0 | 99.0 | 66.0 | 90.5 | 92.5 | 96.0 | 98.0 | 97.5 |
| Frank owns box C. | follows | 83.5 | 98.5 | 39.0 | 72.0 | 81.5 | 93.0 | 93.5 | 94.0 |
| Frank is the owner of box C. | follows | 86.0 | 98.5 | 40.0 | 64.5 | 75.5 | 88.5 | 88.5 | 91.0 |
| Box C belongs to Frank. | follows | 89.0 | 96.5 | 34.5 | **12.5** | 14.5 | 26.0 | 28.5 | 30.0 |
| | right | 5.0 | 2.5 | 63.5 | **87.0** | 84.5 | 73.5 | 70.5 | 68.5 |
| Box C is owned by Frank. | follows | 88.5 | 98.5 | 37.0 | **15.0** | 15.5 | 24.5 | 26.5 | 29.0 |
| | right | 6.5 | 1.0 | 61.5 | **84.5** | 83.5 | 75.0 | 73.0 | 69.5 |
| Box C is Frank's. | follows | 89.0 | 97.5 | 51.5 | 29.5 | 37.0 | 55.5 | 61.0 | 64.5 |
| | right | 5.5 | 1.0 | 47.5 | 70.0 | 62.5 | 44.0 | 37.5 | 34.0 |

Right steps: 99.0% or more right after loop 2, and 100.0% after every loop from 3 to 8, in all six wordings. Nothing written (2/0): 97.5% right after loop 2, and 99.5 to 100% after that.

## Verdicts and predictions

1. Qwen, final answer: the least-followed name-first step minus the most-followed box-first step is **−5.5**. **Not shown.**
2. Qwen, believe then undo: box-first steps are followed most at the last layer (or within 1 point of it). **Not shown.**
3. Ouro-2.6B, after loop 4: the same gap is **+35.0** (64.5 − 29.5). **Order decides.**

By the rule in the plan, verdict 1 fails, so **the order effect may be special to looped models, at least these.**

| # | Prediction | Result | |
|---|---|---|---|
| 1 | Qwen: order decides (45%) | −5.5 | no (did not happen, as I gave it under 50%) |
| 2 | Qwen: believe, then undo (30%) | no fall | no (did not happen, as I gave it under 50%) |
| 3 | Ouro-2.6B: order decides (70%) | +35.0 | **yes** |
| 4 | Qwen 2/0 at least 90% right (80%) | 67.5 | **missed** |
| 5 | Qwen follows "Frank has box C." at least 80% (75%) | 92.5 | **yes** |
| 6 | Ouro-2.6B box-first undoing bigger after loop 5 than loop 4 (50%) | loop 4: 85.75, loop 5: 84.0 (belongs and owned averaged; all three box-first: 85.8 vs 84.0) | **missed** |

## Looked at afterwards (not predicted)

- **Qwen follows the mistake even when it knows the answer.** Qwen gets 2/0 right without help on only 135 of the 200 questions, so it might simply have no answer of its own to fall back on. But on those 135 questions it follows box-first wrong steps 96.3 to 97.8% of the time, and name-first ones 91.9 to 94.1%. So not knowing the answer does not explain why Qwen fails to undo.
- **Ouro-2.6B's loop 3 doubts every wrong step and no right step.** After loop 3, wrong steps in all six wordings are followed only 34.5 to 66.0% of the time, while right steps are 100% right. On the [warned task](../reversal/RESULTS.md), Ouro-1.4B doubted right steps too. Here the doubt at loop 3 is aimed at the mistake. After that, name-first mistakes come back (followed 90.5% by loop 4 for "Frank has box C."), and box-first ones mostly stay undone.
- **"Box C is Frank's." is in between.** The person's name is at the end, but as "Frank's", in the possessive form. It is undone less (70.0% right after loop 4) and fades back faster (34.0% after loop 8).
- **As in Ouro-1.4B, the undoing fades with extra loops**, from 87.0 / 84.5% right after loop 4 to 68.5 / 69.5% after loop 8. It fades less than in Ouro-1.4B (39.5 / 47.0% after loop 8). The best loop is 4 here, not 5.

## Limits

- **One ordinary model only.** It is also smaller (1.5B) and trained on different data from Ouro. A failure to undo could come from Qwen's training rather than its lack of loops. A fair next check is an ordinary model that solves 2/0 almost perfectly, or a looped model run with one loop at a time on a model trained without loops.
- **Qwen's earlier layers are only a rough reading**, through the final norm and output layer. A logit-lens reading can miss what a layer holds. But Qwen's final answer has no order effect either, and that is its real answer.
- Runs were in bf16 on a Mac (MPS). Earlier checks found batching changes at most a few answers per cell.
