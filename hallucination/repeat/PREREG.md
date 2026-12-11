# Pre-registration: does "wrong question" hold on new facts?

Written 11 December 2026, after the [first run](../RESULTS.md) and before any run on these facts. Changes after this commit go in section 7.

## 1. Why

The first run found that about a quarter of wrong answers are fixed by a donor that cannot know the answer. Two things need a fresh test:

- **Does it hold?** The facts were famous, and 33 of the 75 testing pairs were birth cities.
- **Is the larger effect at layers 13-17 real?** We noticed it after looking, so it does not count yet. In the other half of the data it was much weaker.

We also add one new question: **can we see a mistake coming?** If the question inside the model is broken, its state may look unusual *before* it answers.

## 2. Facts

From [PopQA](https://huggingface.co/datasets/akariasai/PopQA), never run by us before. Seven kinds: author, director, composer, capital, birth city (as in the first run), and father and mother (new).

Left out: facts used in the first run, subjects that share a name with something else (PopQA's page title has a label such as "(film)"), subjects with two answers, and answers that appear in the question. At most 600 per kind, most-viewed first. At least 300 page views a month, or 100 for birth cities.

Six wordings each: the first run's wordings where possible. One birth-city wording that never worked is replaced, and capitals get wordings that suit regions as well as countries.

**Marking** is stricter than before, after the first run's hand check. Names are looked for in the first 8 words, not 5. Anything unclear is left out, such as the right surname with a different first name.

## 3. Method

As in the first run: one random pair per fact (right in one wording, hallucinated in another), at most 150 per kind. Into the wrong run, at the last token, we copy:

- **good question:** the average state of up to 40 other subjects of the same kind, in the right wording, that were answered right;
- **bad question:** the same subjects in the wrong wording;
- **same fact** in the right wording, and one **unrelated** right answer, as before.

**Question effect** = fixed by good question minus fixed by bad question, in points. 95% intervals from 10,000 bootstrap draws over facts. **The layers are fixed now:** 14 and 6, counting from 0. Nothing is chosen from the new data.

## 4. Tests

**Gate:** at least 100 pairs with enough donors (5 or more). If not, undecided.

| Test | Pass mark |
|---|---|
| **1. It holds (main)** | Layer 14: effect at least 15 points, interval above 0 |
| 2. The first run's layer holds too | Layer 6: effect at least 10 points, interval above 0 |
| 3. Later is stronger | Effect at 14 minus effect at 6: interval above 0 |
| 4. Same across kinds | Layer 14: effect at least 10 points in all but at most one of the kinds with 10 or more pairs (undecided with fewer than 3) |
| 5. Full answers agree | Layer 14, writing 12 tokens: right answers with good question minus with bad question at least 10 points, interval above 0 |
| 6. We can see it coming | In at least 60% of pairs the wrong run looks more unusual than the right run, interval above 50 |

**How unusual** a run looks: at layer 14 and the last token, the cosine distance from the average state of *other* right answers in the same kind and wording. Each distance is compared with those right answers' own distances (how many standard deviations above their mean), because wordings differ. It uses nothing from after the question. At least 10 right answers are needed, or the pair is left out of Test 6.

If Test 1 passes, the finding is worth writing up and trying on a second model. If it fails, we say that the first result did not hold.

## 5. Predictions

| # | Prediction | Confidence |
|---|---|---|
| 0 | The gate is met | 70% |
| 1 | It holds at layer 14 | 65% |
| 2 | It holds at layer 6 | 55% |
| 3 | Later is stronger | 55% |
| 4 | Same across kinds | 40% |
| 5 | Full answers agree | 60% |
| 6 | We can see it coming | 35% |

## 6. Limits we already know

- Same model, English only, and five of the seven kinds are not new.
- A "wrong question" verdict says where a mistake can be undone. Asking in the better wording would fix these answers too.
- PopQA may contain errors, and some answers marked wrong may be defensible. A sample will be checked by hand.
- Test 6 needs a pair of runs to compare. It is not yet a detector that works on a single answer.

## 7. Changes

None yet.
