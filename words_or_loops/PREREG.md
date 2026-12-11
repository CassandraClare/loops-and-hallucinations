# Pre-registration: words or loops, small test

**Status: FROZEN, 11 December 2026, before any run.** The user asked for the work to start after seeing the draft, so the three choices in section 10 follow its recommendations. Later changes go in section 11 with a date and a reason.

## 1. Question

Ouro-1.4B answers a two-step question. It writes the middle step (the *bridge*) and may also work it out silently in its loops. **If the two disagree, which one does the answer follow?**

## 2. Model

`ByteDance/Ouro-1.4B`, the base model, at a pinned version. It always runs all 4 loops. Answers are read after loop 4 unless stated. No training.

## 3. Questions

The format is taken from the closest paper, so step 1 also checks that we can repeat its result.

```
Use only the facts in this scenario.
Box B contains red.
Box D contains blue.
Box C contains yellow.
Box A contains green.
Bob has box D.
Carol has box C.
Alice has box B.
David has box A.
Question: What color is in Bob's box?
Answer:
```

After "Answer:" there are three versions:

| Version | Text after "Answer:" | Used for |
|---|---|---|
| **Plain** | nothing | step 1 |
| **Filler** | `Bob has a box. The color in Bob's box is` | step 2, and the comparison in step 3 |
| **Written** | `Bob has box D. The color in Bob's box is` | step 3 |

- Filler and written should have the same number of tokens, so the model gets the same amount of computing. If they don't, I fix the wording before any run.
- The ending says "Bob's box", not "Box D contains". Ending on the box name would let the model copy a line from the facts, and the words would win trivially.
- The box letter counts as the model's own: we keep only questions where its top choice after "Answer: Bob has box" is the right letter.

**Every question has a twin** (the *donor*) about the same person, who has a different box there. The twin's four colours are all different from the original's. Each answer then tells us what the model followed:

| Answer is the colour of | Meaning |
|---|---|
| the box in the **facts** | it used the facts as given |
| the box in the **words** (edited in step 3) | it followed the words |
| the box in the **loops** (the twin's box) | it followed the swapped hidden bridge |
| the **spare** box | it followed line position: the spare box's colour sits on the line where the twin's answer is |
| a colour from the **twin** | the swap carried the answer, not the bridge |

In step 2 nothing is edited, so the "words" box is just a second spare.

**Scoring:** the model's highest-ranked of the 8 colours, each a single token. Chance is 12.5%.

**Three separate sets**, made with different random seeds: A (400 questions) for step 1; B (200) to choose where to swap; C (600) for all results in steps 2 and 3.

## 4. Steps and pass marks

All intervals are 95%, from 10,000 bootstrap resamples of questions.

### Step 0. Does the code work?

Each hook fires exactly 4 times. Putting a question's own state back changes no answer, and no colour's score by more than 0.001. **If not, fix it before going on.**

### Step 1. Does looping help? (Set A, plain)

Score two-step questions and the two matching one-step questions after each loop.

**Go on if** two-step accuracy rises by at least 10 points from loop 1 to loop 3, with the interval above 0, and by at least 10 points more than either one-step question.

### Step 2. Can we move the hidden bridge? (filler)

Replace one layer's output in the original with the same layer's output from its twin.

| Choice | Options |
|---|---|
| Where | **Before writing:** all tokens from the name in the question to "Answer:" |
| Layer | 8 of the 24: layers 3, 6, 9, ..., 24 |
| Loops | one loop only (1, 2, 3 or 4), or *held* from loop 1, 2 or 3 through to loop 4 |

That makes 56 options. Pick the one with the highest "loops" share on Set B, then test only that one on Set C.

**Why before writing:** the twin's state there cannot contain our edited words, and the words can still reach the answer. Replacing the state at the final position would wipe out part of what the words put there, which favours the loops.

**Filter for Set C:** keep questions where the filler version is right for both the original and its twin, and the model writes the right letter. If fewer than 300 remain, stop.

| "Loops" share on Set C | Decision |
|---|---|
| at least 50%, **and** shuffled twin at most 25% | go on |
| 35% to 50%, same shuffled rule | run step 3, but call it "weak swap" and make no strong claim |
| under 35%, or shuffled over 25% | stop and rethink |

The *shuffled twin* comes from an unrelated question whose box is not the twin's box.

*Backup:* if this fails, repeat once at the final position, one loop at a time (32 options: 8 layers x 4 loops). There we **add** the difference between twin and original, so the words are not wiped out. This is reported as a backup.

### Step 3. Words against loops (Set C, the main test)

| Arm | Words say | Hidden state | What it tells us |
|---|---|---|---|
| 1 | nothing (filler) | not swapped | starting accuracy |
| 2 | nothing (filler) | **swapped** | strength of the loops alone |
| 3 | right box | not swapped | accuracy when all agree; must be at least 80% |
| 4 | **edited box** | not swapped | strength of the words alone |
| 5 | right box | **swapped** | can the loops beat correct words? |
| **6** | **edited box** | **swapped to a different box** | **the clash: words against loops** |
| 7 | edited box | swapped to the **same** box | both push together: the most we can expect |

A raw count in arm 6 would be unfair, because an edit and a swap are not equally strong. So the main measure is **how much of its solo strength each side keeps**:

- Words keep = "words" share in arm 6 / "words" share in arm 4
- Loops keep = "loops" share in arm 6 / "loops" share in arm 2

| Result | Verdict |
|---|---|
| Words keep at least 80%, loops keep at most 50% | **Words lead** |
| Loops keep at least 80%, words keep at most 50% | **Loops lead** |
| Anything else | **Shared** |
| "Words" share in arm 4 under 25% | **Words ignored**, whatever arm 6 shows |

"Lead" also needs the interval for the difference (words keep minus loops keep) to exclude 0. Raw shares for all arms are always reported, and so is the result without the filter.

**Every verdict counts as a result.** Step 3 fails only if arm 3 is below 80%.

### Step 4. Natural questions

Not part of this test. Needs its own plan.

## 5. Controls

| Control | Expected |
|---|---|
| Own state put back | nothing changes |
| Shuffled twin | "loops" share at most 25% |
| Swap at an unrelated place (the words "Question: What color is in", before the name) | "loops" share at most 10% |
| Twin with the **same** box but other colours | still answers from the facts |
| Filler words | in arms 1 and 2 |
| One-step questions | in step 1 |

## 6. Secondary measures

Reported, but they cannot change the verdict:

1. Arms 4 and 6 read after loops 2 and 3. Do more loops make the model follow the words less?
2. Swap before writing, then see which letter the model writes. Do the loops decide what gets written?
3. How often the top-ranked word overall is one of the 8 colours.

## 7. Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | Step 1: two-step accuracy rises 25 to 45 points | 85% |
| 2 | One-step questions are at least 90% right at loop 1 | 85% |
| 3 | The best held swap beats the best one-loop swap by at least 10 points on Set B | 70% |
| 4 | Step 2 reaches 50% | **45%** |
| 5 | Step 2 reaches at least 35% | 65% |
| 6 | Arm 4: the answer follows the edited words at least 60% of the time | 75% |
| 7 | Arm 6: **words lead** | 60% |
| 8 | Arm 5: correct words cut the "loops" share by at least 15 points from arm 2 | 70% |
| 9 | "Words" share in arm 4 differs by less than 10 points between loops 2 and 4 | 55% |

Predictions 1 and 2 lean on the closest paper (+35.5 points; one-step at least 95%). Prediction 4 is cautious because that paper's swaps reached 45 to 49%, using attention queries in every layer. The rest are judgement.

## 8. What this cannot tell us

- **Only made-up questions, one model.** Ouro-2.6B was grown from the 1.4B model, so it would be a weak second check.
- **Nothing about looped against ordinary models.** That needs an ordinary model as a comparison.
- **The written bridge is also new text in the prompt.** "Words lead" could mean the model trusts the latest statement, not its own reasoning. A follow-up should put the same sentence before the question.
- **The answer can also come from re-reading the facts.** We count this, but cannot say whether it happened in the loops or just by looking back.
- **A swapped state may be one the model never reaches by itself.**

## 9. Cost

Under 35,000 short passes. I expect under 2 hours on one A6000, but have not measured it. Needs a 2.9 GB download, which I will ask about separately.

## 10. For you to approve

1. **The held swap** (not in the handover). I recommend yes: Ouro tends to undo a one-loop swap.
2. **The 35 to 50% middle zone** in step 2. I recommend yes: the 50% mark alone is close to the best the nearest paper reached.
3. **"How much each side keeps"** as the main measure. I recommend yes, for fairness.

## 11. Changes

**11 December 2026, before any run:**
1. *Unrelated-place control.* The draft used the prompt's first line. That line comes before anything that differs between a question and its twin, so swapping it could never change anything. It now uses the start of the question.
2. *Step 1 scoring* uses the four colours in the question (chance 25%), like the closest paper, so the numbers can be compared. Steps 2 and 3 use all eight.
3. *Where it runs.* On a Mac, at the model's own bf16 precision, with our own PyTorch version of Ouro (`ouro_lite.py`, from the authors' code at commit `574fa66`). Repeating the published step 1 numbers is the check that this version is right.
4. *Token lengths checked.* Every filler and written prompt is 82 tokens, as required.

**11 December 2026, before any run of steps 1 to 3 on full sets:**

5. *Blank lines.* A 50-question smoke test of step 1 failed its mark: after loop 1 our model was at chance even on one-step box questions, where the paper reports about 98%. The cause was the prompt, not our code. The paper's code puts a blank line after the first sentence and another before "Question:", and its printed example leaves them out. On 200 fresh questions (`replicate.py`):

| Right after loop 1 / loop 3 | Two-step | One-step, person | One-step, box |
|---|---|---|---|
| Published | 58.3 / 93.8 | 95.5 to 99.5 | 95.5 to 99.5 |
| Ours, with blank lines | 62.0 / 96.5 | 96.5 / 100.0 | 98.5 / 99.5 |
| Ours, without | 27.5 / 82.5 | 96.0 / 100.0 | 29.0 / 95.5 |

All steps now use blank lines. The smoke test used the first 50 scenes of Set A in the old format. **A caution this raises:** without blank lines the loops help one-step box questions just as much, so "loops help two-step questions in particular" depends on the prompt's layout.

**11 December 2026, after step 2 and before the backup:**

6. *Step 2 missed.* On Set B (179 of 200 kept), the best of the 56 swaps (layer 12, held through all four loops) gave the "loops" answer 12.8% of the time. The mark was 50%, and 35% for the middle zone. Predictions 4 (45%) and 5 (65%) look **wrong**. Set C was not spent on confirming this: 12.8% is the best of 56 tries, so a fresh set would almost surely be lower.
7. *A likely reason, and a flaw in my design.* The filler sentence says the person's name again ("Mary has a box. The color in Mary's box is"). The model can then redo the whole lookup after the place we swapped. Untested.
8. *The backup, exactly.* At the last token of the prompt ("is"), add (twin minus original) of one layer's output, in one loop, 8 layers x 4 loops, Set B, then one site on Set C. The difference always comes from the filler prompts, so it cannot contain edited words. The shuffled control adds another question's own twin-minus-original. Marks unchanged. The last layer of the last loop is a built-in check: it must give the twin's own colour.
9. *Guesses for the backup, before running.* At least 35%: 40% sure. At least 50%: 25% sure. Best place in layers 9 to 18: 60% sure.

**11 December 2026, after choosing the backup's place on Set B and before touching Set C:**

10. *Place chosen:* layer 15, loop 4, last token. "Loops" share on Set B: 44.1% (facts 11.7, words 12.3, **spare 31.8**, twin 0.0). The built-in check gave the twin's colour 100% of the time, as it must. If Set C agrees, step 3 is a "weak swap" test and makes no strong claim.
11. *Not really "the loops".* Changes in loops 1 to 3 do almost nothing (facts stay at 90% or more). So the last position looks the bridge up again in the last loop. Whatever step 3 finds is about **hidden state inside the final loop**, not something carried from loop to loop.
12. *Line position.* "Spare" is high because the twin's answer sits on the spare box's line. So the state seems to hold partly *which line* as well as *which box*. New, exploratory control: the **aligned twin**, where the twin's answer stays on the same line as in the original, so both agree. Guess: "loops" share at least 65%, 70% sure.
13. *A bias in arm 6.* Adding (twin minus original) removes the facts' box from the state, but not the edited words' box. That favours the words. New, exploratory arms 8 and 9: a filler question whose **facts** give the edited box, without and with the same swap. If arm 9 looks like arm 6, the words won only because of how we add, not because they are written. Guess: arm 6 gives the "words" answer at least 10 points more than arm 9, 50% sure.

The marks, the main measure and the verdict rule are unchanged.
