# Results: is it the order of the words?

11 December 2026. Ouro-1.4B, 200 new questions per cell, rules fixed in [PREREG.md](PREREG.md). All three predictions held.

**In short:**
- **Order decides.** A wrong step that names the box first is followed about 30% of the time after loop 4. One that names the person first is followed 73 to 98%.
- **After loop 2 there is no difference:** all six wordings are followed at least 97% of the time. Loops 3 and 4 make the difference.

## Wrong step: how often it is followed, and how often the model is right (percent)

| Wrong step | | Loop 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **Name first** | | | | | |
| Frank has box C. | follows | 86.0 | 99.0 | 99.5 | **97.5** |
| | right | 8.0 | 0.5 | 0.5 | 2.5 |
| Frank owns box C. | follows | 85.0 | 99.0 | 93.0 | **78.5** |
| | right | 9.0 | 0.5 | 6.5 | 20.5 |
| Frank is the owner of box C. | follows | 86.5 | 99.0 | 96.0 | **72.5** |
| | right | 7.5 | 0.5 | 4.0 | 27.0 |
| **Box first** | | | | | |
| Box C is Frank's. | follows | 90.0 | 97.5 | 81.5 | **34.5** |
| | right | 5.5 | 2.0 | 18.5 | 63.5 |
| Box C belongs to Frank. | follows | 89.5 | 97.0 | 66.5 | **31.5** |
| | right | 5.0 | 2.5 | 33.0 | 67.0 |
| Box C is owned by Frank. | follows | 91.5 | 97.5 | 67.5 | **29.5** |
| | right | 4.5 | 2.0 | 31.0 | 69.5 |

Right steps: at least 99% right after loop 2 and 100% after loops 3 and 4, in all six wordings.

## Verdicts and predictions

| # | Prediction | Result | |
|---|---|---|---|
| 1 | Order decides (55%) | least followed name-first 72.5, most followed box-first 34.5 | yes |
| 2 | Later loops undo box-first mistakes (65%) | right answers up 61.5, 64.5 and 67.5 points from loop 2 to 4 | yes |
| 3 | Right steps at 95% or more (80%) | lowest 100.0 | yes |

## Looked at afterwards (not predicted)

- **It goes one way:** over the three box-first wordings, 388 of 600 answers go from the mistake to right between loops 2 and 4, and 1 goes back.
- **Order is not the whole story:** among name-first wordings, the exact wording of the facts ("has") is followed most.

## Be careful

- Box first also puts the box a word or two **further from the end**. Distance and order are not separated here.
- The facts are always name first, so this may be "same order as the facts" rather than "name first". The [wording test](../wording/RESULTS.md) suggests not, but only with one wording.
- **We still do not know whether this is about looping.** That needs an ordinary model.

**Update, same day:** run to eight loops, the undoing [peaks at loop 5 and fades slowly](RESULTS_extra.md).
