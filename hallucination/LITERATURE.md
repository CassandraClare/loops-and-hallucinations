# Has the starting design been published?

Checked 11 December 2026. Small search: five web searches and eight arXiv abstract searches, newest first. I read abstracts only, so a paper that does not mention these ideas in its abstract would have been missed.

**Verdict: the starting design is mostly taken. We use a sharper question instead, which I did not find published.**

## The starting design

Ask the same fact in two wordings, one answered right and one wrong. Swap one layer from right to wrong. See which layer fixes the answer.

| Paper | What it already did | What it leaves |
|---|---|---|
| [2604.01639](https://arxiv.org/abs/2604.01639) Fragile Reasoning | The same swap between two wordings, on maths problems. One model could be fixed at specific layers (43 of 60); two could not (3 and 0 of 60) | Facts |
| [2604.15400](https://arxiv.org/abs/2604.15400) Trajectory Commitment | Right-to-wrong swaps at every layer for hallucinations: 33% fixed, 88% broken the other way | Uses one prompt sampled several times, not two wordings |
| [2403.18167](https://arxiv.org/abs/2403.18167) Non-Factual Hallucinations | Two causes: the early layers lack the fact, or late attention picks the wrong one | Does not compare wordings of one fact |
| [2605.30913](https://arxiv.org/abs/2605.30913) Prompt PerturbAItions | Wording and tone change answers; feature graphs differ | No swaps in the abstract |

It also has a flaw that 2604.01639 shares, as far as the abstract shows. **A donor that got the fact right already carries the answer.** If copying it fixes the wrong run, we may only have pasted the answer in. That does not show where the mistake was made.

## The sharper question

> When the model gets a fact wrong, did it **ask itself the wrong question**, or **look up the wrong thing**?

To tell them apart, take the donor from a **different subject**. To fix "the seat of government of Kenya is in" (answered wrong), copy the state from "The capital of *Peru* is" (answered right). That donor knows the question is "capital of", but it carries *Lima*, not *Nairobi*. If Kenya's answer turns into *Nairobi*, the fact was in reach all along and only the question was broken.

The key control is a donor of the same other subject in the **wrong** wording. It changes the state just as much but brings no better question.

## Closest papers to the sharper question

| Paper | What it did | Difference |
|---|---|---|
| [2406.13184](https://arxiv.org/abs/2406.13184) Relational Concepts | The last token's state holds the relation, and can be moved to another subject | Not about wrong answers. **We borrow this tool** |
| [2410.14387](https://arxiv.org/abs/2410.14387) Multilingual Facts | Patches the last token between subjects, relations and languages | Our summary comes from a search result. About languages, not errors |
| [2602.14080](https://arxiv.org/abs/2602.14080) Empty Shelves or Lost Keys? | Many errors are facts the model has but cannot reach | Behaviour only, no look inside. **We would be the inside view** |
| [2606.21345](https://arxiv.org/abs/2606.21345) Redundant Retrieval | Facts can be reached by several different sets of layers | Warns us: one "hallucination layer" is unlikely |

[2605.12922](https://arxiv.org/abs/2605.12922) is a warning too. A search summary says its random swaps fixed nearly the same cases as its real ones. I did not find that line in the abstract, but it is why we need the wrong-wording control.

Not used: [2605.22902](https://arxiv.org/abs/2605.22902), withdrawn.
