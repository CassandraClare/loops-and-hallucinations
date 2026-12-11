# Results: more than four loops

11 December 2026. Ouro-1.4B, 300 new questions per cell, rules fixed in [PREREG.md](PREREG.md).

**Update, same day:** the [repeat test](../reversal/RESULTS.md) found that this is *doubt*, not checking. Around loop 4 the model trusts written steps less, even right ones. Read "corrects" and "changes its mind" below with that in mind.

**In short:**
- **The change of mind comes and goes.** On two-step questions with a wrong written step, right answers go from 5% (loop 2) to 52% (loop 4), then back to 7% (loop 8). The model was trained on four loops.
- **Ordinary questions hide this.** Two-step questions with nothing written stay at 98% throughout.
- **More loops do not fix three-step questions.**
- **Being told is useless; being shown works.** The warning sentence alone does nothing.

## Percent of answers after each loop

| Cell (steps / written) | | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| right 2/0 | right | 60.3 | 92.0 | 99.0 | 98.7 | 98.7 | 98.7 | 99.0 | 98.0 |
| right 3/0 | right | 19.0 | 15.3 | 40.3 | 60.3 | 63.0 | 53.7 | 47.0 | 42.3 |
| warned right 2/1 | right | 92.3 | 97.7 | 100 | 98.7 | 96.7 | 98.0 | 98.0 | 97.0 |
| **warned wrong 2/1** | right | 9.3 | 5.3 | 13.7 | **52.0** | 39.0 | 15.7 | 9.7 | **7.3** |
| | follows | 81.3 | 92.0 | 83.0 | 41.0 | 52.0 | 78.7 | 82.0 | 84.0 |
| shown wrong 2/1 (example only) | right | 9.7 | 5.0 | 12.7 | 37.3 | 30.7 | 18.7 | 12.7 | 9.0 |
| | follows | 81.7 | 92.3 | 84.7 | 58.0 | 63.3 | 77.3 | 82.0 | 85.3 |
| told wrong 2/1 (sentence only) | right | 11.0 | 1.3 | 1.7 | 2.7 | 1.7 | 0.7 | 0.7 | 0.7 |
| | follows | 81.0 | 98.7 | 98.3 | 97.0 | 97.7 | 98.7 | 98.7 | 98.7 |
| warned wrong 3/1 | right | 19.0 | 8.0 | 4.0 | 4.3 | 7.0 | 5.0 | 4.3 | 5.3 |
| | follows | 37.3 | 59.7 | 81.0 | 78.0 | 73.3 | 74.7 | 77.0 | 73.7 |
| wrong 2/1, no warning | right | 9.7 | 1.0 | 1.0 | 1.3 | 2.7 | 1.3 | 0.7 | 0.3 |
| | follows | 82.7 | 99.0 | 99.0 | 98.7 | 96.3 | 97.3 | 98.7 | 98.7 |
| wrong 3/1, no warning | right | 17.7 | 8.0 | 4.3 | 1.0 | 2.3 | 2.7 | 3.7 | 4.0 |
| | follows | 37.3 | 69.0 | 86.0 | 93.0 | 90.0 | 87.3 | 85.3 | 80.3 |

## Verdicts

| Rule | Result | Verdict |
|---|---|---|
| Right 2/0 at 85% or more after loop 8 | 98.0 | **Survives extra loops** |
| Warned wrong 3/1: loop 8 beats loop 4 by 20+ | +1.0 [-1.3, 3.3] | **Not shown** |
| Example or sentence 20+ points ahead | 37.3 against 2.7 | **The example does the work** |

## Predictions

| # | Prediction | Result | |
|---|---|---|---|
| 1 | Survives extra loops (60%) | yes | happened |
| 2 | More loops fix longer mistakes (30%) | no | did not happen |
| 3 | The example does the work (80%) | yes | happened |
| 4 | Warned wrong 2/1 is 40 to 60% right after loop 4 (80%) | 52.0 | happened |
| 5 | 65% right after some loop from 5 to 8 (45%) | at most 39.0 | did not happen |
| 6 | Unwarned, 80% or more still follow after loop 8 (65%) | 98.7 and 80.3 | happened, barely |

## Looked at afterwards (not predicted)

- **It is the same questions flipping.** Loop 2 to 4: 138 go from the wrong step to right, 3 the other way. Loop 4 to 8: 121 go back, 1 the other way.
- **The fall is bigger than ordinary wear.** From loop 4 to 8 the correction loses 44.7 points [39.0, 50.3]. Three-step questions with nothing written lose 18.0. The difference is 26.7 [19.0, 34.3].
- **The sentence does help once there is an example:** +14.7 points [10.0, 19.3].

## Be careful

- **We had not predicted the fall.** It needs a fresh test.
- **Doing worse after too many loops is already known** (arXiv 2605.26733). What may be new is that error correction goes while easy questions look fine. Easy questions may simply have more room to spare.
- **The coin-toss worry is still open:** 52% right and 41% following is nearly even.
- One small model.

## Closest papers

- **arXiv 2605.26733 and 2611.37814** run Ouro past four loops and find that ordinary accuracy drops. They do not test a wrong written step.
- **arXiv 2602.08100** finds a looped model (Huginn) changing its answer between loops, with no wrong step written in.
- **arXiv 2601.10242** asks whether Ouro can report what is in its own states.

An agent read these four, and the first two only in part. A fuller search is still needed before claiming anything is new.

Next: [a fresh test of the fall](../reversal/PREREG.md).
