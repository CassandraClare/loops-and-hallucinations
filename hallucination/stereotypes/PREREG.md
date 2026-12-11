# Pre-registration: are hallucinations stereotypes about facts?

Written 11 December 2026, before any run of this test. Changes after this commit go in section 8.

## 1. Question

When Gemma-2-2B gets a person's birth country wrong, is it guessing from how the **name sounds**? For example, does it say the Austrian painter Gustav Klimt was born in *Germany*, because the name sounds German?

This is the fact version of the gender project's question ("nurse, so *she*"). Like WinoBias, it compares people whose name and truth agree with people whose name and truth disagree.

## 2. What is already known

| Paper | What it did | What is left |
|---|---|---|
| [2410.14405](https://arxiv.org/abs/2410.14405) | Names that sound like a country make models guess it. Uses **invented names** to study guessing, and shows guessing and real recall trace differently inside the model | Whether this explains wrong answers about real people, and whether it can be undone |
| [2511.07318](https://arxiv.org/abs/2511.07318) | Name-nationality links cause confident hallucinations, shown by training on made-up people | Real people, and a look inside |
| [2510.09033](https://arxiv.org/abs/2510.09033) | Wrong answers tied to the subject look like real recall inside the model | The name on its own |

This was a small search (three web searches, three arXiv searches, and keyword look-ups in the first two papers). So Test 2 is close to published work. **Tests 1 and 3 are the new part.**

## 3. Items

- **Real people:** 506 names in 11 name styles (German, French, Italian, Spanish, Portuguese, Dutch, English, Indian, Chinese, Arabic, Slavic), with their birth country. Left out: people who became famous in another country, because the model could then answer from their career instead of their name.
- **Invented twins:** 12 made-up names per style.
- **6 wordings** each. People are split at random within each style into a choosing half and a testing half.
- The US and UK count as one answer, because both can start with "United". All facts and names are written from memory by Claude.

**The answer** is the most likely country, from the next-token probabilities of a fixed list of countries. So there are no formatting failures, but it is a forced choice.

**The stereotype** for a style and wording is the country with the highest average probability over its twins. A person is **against-type** in a wording if their true country differs from it, and **to-type** if it is the same. The model sets the stereotypes, not us.

## 4. Tests

Every test scores a person by averaging over the wordings that count, so one person is one data point. 95% intervals come from 10,000 bootstrap draws over people.

**Gate.** At least 60 against-type people with a wrong answer in some wording, at least 25 of them in the testing half.

**Test 1 (main): are the mistakes the stereotype?** Testing half, against-type people, wrong answers only. How often is the wrong answer the stereotype of the person's own name style, against the stereotypes of other styles?
- **Pass:** own style at least 50%, and at least 30 points above other styles with the interval above 0.

**Test 2: do guesses and facts travel through the same place?** Take a right answer. At the last token of the name, after layer L, put in the state of (a) an invented name of another style, or (b) a real person of that style the model knows. How often does the answer become the donor's? Each curve's handover is the last layer that still reaches half the curve's peak.
- **Same place:** both peaks at least 30%, and handovers within 2 layers. **Different place:** more than 2 layers. **Undecided:** a peak below 30%.

**Test 3: can we undo it?** Score each country by log P(country | person) - a x log P(country | own-style twins). Pick `a` from 0.25, 0.5, 0.75 and 1 by overall accuracy on the choosing half.
- **Pass:** in the testing half, it fixes at least 25% of against-type wrong answers and breaks at most 10% of all right answers.
- Controls: other-style twins, and the average of all twins.

We **go on** if Test 1 passes. Test 3 decides whether it is also a fix.

## 5. Also reported

- Accuracy for to-type and against-type people (the WinoBias-style gap).
- Right against-type answers given an invented name of their **own** style: how often do they become the stereotype?
- Test 1 split by name style.
- How much probability the country list covers in each wording.

## 6. Predictions

| # | Prediction | Confidence |
|---|---|---|
| 1 | The gate is met | 65% |
| 2 | Test 1 passes | 60% |
| 3 | Test 2 says same place (the gender project found this; 2410.14405 suggests otherwise) | 45% |
| 4 | Test 3 passes | 30% |
| 5 | To-type people are answered at least 15 points better than against-type people | 75% |

## 7. Limits we already know

- **Association.** Austria and Germany often appear together in text, so "Germany" may come from that and not from the name. Twins show what the name alone suggests; they do not prove that is what happened. The style split is a partial check.
- To-type and against-type people may differ in fame.
- Birth countries only, one small model, English only.
- Some invented names may belong to real people.

## 8. Changes

Before any run:

- **11 Dec, number of people.** 506, not about 300. Eight names were dropped because the person became famous abroad, or because the name does not fit its style.
- **11 Dec, a limit of the country list.** Some countries are spotted by a common first word ("New" for New Zealand, "South" for South Africa), which could also begin another place.
