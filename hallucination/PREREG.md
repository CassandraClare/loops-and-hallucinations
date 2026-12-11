# Pre-registration: wrong question or wrong lookup?

Written 11 December 2026, before any run. Changes after this commit go in section 9, with the date and reason.

## 1. Question

When Gemma-2-2B gets a fact wrong in one wording but right in another, is the mistake

- a **wrong question**: the state at the last word asks for the wrong thing, although the fact is within reach, or
- a **wrong lookup**: the question is fine, but the fact itself is not found?

And is the answer the same for different kinds of fact?

**Why not the starting idea?** The plan was to swap a layer from the right wording into the wrong one. That is mostly published ([LITERATURE.md](LITERATURE.md)). It also cannot answer our question, because a donor that got the fact right may simply bring the answer with it. We keep it as Test 1 and add a donor that cannot know the answer.

## 2. Items

- 885 facts of 10 kinds, 6 wordings each (`items.py`). All facts are written from memory by Claude, and leave out cases with more than one fair answer.
- **Choosing half:** capital, university city, author, composer, element.
- **Testing half:** US state capital, birth city, country of a city, film director, painter.
- The split was fixed by hand before any run, so each half has both places and people.
- Plain completion prompts, greedy answers, up to 12 tokens.

**Right:** the answer matches the fact or an accepted alias. **Hallucination:** a wrong answer of the right type (a city for a city question). **Anything else:** a formatting failure, left out.

**A pair** is one fact with one right wording and one hallucinated wording, drawn at random (seed 0) when there is a choice. One pair per fact, at most 40 per kind. Pairs whose right and wrong answers start with the same token are dropped.

## 3. Donors

We copy a donor's state at the last token, after layer L, into the wrong run. The donors are:

| Donor | Brings the question? | Brings the answer? |
|---|---|---|
| **Same fact**, right wording | yes | yes |
| **Good question**: other subjects, same kind, right wording, answered right; average of their states | yes | no |
| **Bad question** (key control): the same other subjects, in the wrong wording; average | no | no |
| **Unrelated**: one right answer of another kind | a different question | no |

"Other subjects" never share the right or the wrong answer of the pair. At least 5 are needed, or the pair leaves Test 2. Single (not averaged) donors, three per pair, are a check.

## 4. Measures

- **Fixed (%)**: pairs where the top next token becomes the right one.
- **Gap closed (%)**: how much of logit(right) - logit(wrong) moves from the wrong run to the right run.
- **Question effect** = fixed by *good question* minus fixed by *bad question*, in points.
- 95% intervals from 10,000 bootstrap draws over facts.

## 5. Tests

**Gate.** At least 100 pairs, and at least 40 in the testing half. If not, stop and report that it cannot be decided.

**Test 1: which layers?** Copy what a layer *adds* at the last token (not the whole state) from the same-fact donor. Pick the 3 best layers on the choosing half. On the testing half: gap closed by those 3 together, against 20 random sets of 3.
- **Pass:** at least 50% closed, and at least 25 points above random.

**Test 2 (main): question or lookup?** On the choosing half, pick the layer with the largest question effect. On the testing half, at that layer:

| Verdict | Rule |
|---|---|
| **Wrong question** | effect at least 15 points, and its interval is above 0 |
| **Wrong lookup** | the effect's interval is below 15 at every layer (changed, see section 9) |
| **Unclear** | anything else |

We **go on** with the project if Test 2 gives either of the first two verdicts.

**Test 3: the same across kinds?** At the layer from Test 2, the question effect is above 0 in at least 4 of the 5 testing kinds. Kinds with fewer than 5 pairs are not counted; if fewer than 4 kinds are left, Test 3 is undecided.

## 6. Controls and checks

- **Never-right facts** (wrong in all six wordings): the good question should not fix these. If it does, the model knew something that no wording got out.
- **Right-to-right:** put the same-fact state from one right wording into another right wording. How often does it break the answer?
- **Harm:** put the good question into answers that were already right. How often does it break them?
- **Subject swap:** copy the state at the subject's last token instead of the last token of the prompt, as a look at the lookup side.
- **Full answers:** at the chosen layer, write out 12 tokens and mark the text, so a "fix" is not just a first token.
- **Code checks in the job:** a run given its own state back must not change; every layer's hook must fire once; the whole last-layer state must carry the donor's answer across.

## 7. Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | The gate is met | 60% |
| 2 | Test 1 passes | 40% |
| 3 | Test 2 says wrong question | 40% |
| 3b | Test 2 says wrong lookup | 20% |
| 4 | The best question layer is between 8 and 18 (counting from 0) | 65% |
| 5 | The good question fixes at most 5% of never-right facts | 70% |
| 6 | The good question breaks at most 10% of right answers | 45% |
| 7 | Test 3 passes | 45% |

## 8. Limits we already know

- One small model, English only.
- Facts written from memory may contain mistakes. Any wrong one found later will be listed.
- A pair's right wording may be luck, such as guessing the biggest city. The good-question donor is the main guard, because luck cannot travel through other subjects.
- An average state may be one the model never reaches by itself. This is why single donors are reported too.
- A "wrong question" verdict says where the mistake can be undone, not that it is a practical fix. Asking in the better wording would do the same.

## 9. Changes

All before any run:

- **11 Dec, "wrong lookup" rule.** It used to ask for an interval below 15 at the chosen layer, with the same-fact donor fixing at least 30% there. If the effect is zero everywhere, the chosen layer is arbitrary, so that rule could not be judged. It now asks for a small effect at *every* layer, which is stricter. A test with made-up results found this.
- **11 Dec, what "wrong lookup" can claim.** We only change the last token. A question damaged somewhere else, such as at the words "capital of", would also look like a wrong lookup. We will say so if that is the verdict.
- **11 Dec, number of facts.** 885, not about 600.
