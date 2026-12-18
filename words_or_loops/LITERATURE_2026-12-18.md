# Literature check, 18 December 2026

What we asked: has anyone already shown that a looped model believes a wrong written step and then undoes it in later loops, depending on how the step is worded? Is there anything that could help us?

**Answer: no one has published this.** No paper we found puts a wrong written step into a looped model's prompt and follows the answer from loop to loop. None varies the wording or the order of names, and none compares this with an ordinary model. Two new papers help.

## Most useful

| Paper | What it shows | Use for us |
|---|---|---|
| [Cross-Loop Query Handoff](https://arxiv.org/abs/2610.34639) (Mu, Wang, Oct 2026; our task comes from it) | On true facts, the attention *query* in later loops looks up the bridge box again. Freezing queries at their loop-1 values removes the gain from extra loops. | **A ready mechanism to test.** If box-first mistakes are undone because loops 3-4 look the box up again, freezing queries after loop 2 should stop the undoing. Their bridge-or-answer swap check is a model for ours. |
| [Looped Transformers Share One Feature Space and Repair Removed Features](https://arxiv.org/abs/2612.21288) (Li, Ge, Qian, Qiu, 14 Dec 2026) | If a concept is removed at loop 1, only 23% of the removal is left after loop 2 in Ouro, against 83% in SmolLM2 (an ordinary model). The model's MLPs write it back. Qwen2.5-1.5B is one of their controls. | Independent support that looped models repair things and ordinary ones do not, which matches our Qwen result. Theirs repairs changes made inside the model; ours repairs mistakes written in the text, and only some of them. |

## Worth citing

- [Monitoring latent reasoning in looped language models](https://arxiv.org/abs/2610.18127) (Olszowiec et al., Oct 2026): measures for each loop (top-1 flips, the loop where the answer settles); base Ouro is best at loops 3-4 and worse after. No wrong text in the prompt.
- [Operational Proto-Introspection in Looped LMs](https://arxiv.org/abs/2607.18553) (Kirin, v4 Nov 2026): whether an answer will be right can be read from inside the model better than from confidence. Compares with one ordinary model, with mixed training as a confound. Cite v4.
- [Loop as a Bridge](https://arxiv.org/abs/2601.10242): concepts injected into Ouro are recognised only in the last loop.
- Mistakes planted in chain-of-thought are usually carried forward by ordinary models ([SEED attack](https://arxiv.org/abs/2412.11934); [Prompt injection as role confusion](https://role-confusion.github.io/); [Mapping faithful reasoning](https://arxiv.org/abs/2510.22362)). This is the safety angle: a looped model partly undoes planted steps, but only some wordings.
- [Competition of Mechanisms](https://arxiv.org/abs/2402.11655) (Ortu et al., ACL 2024): in an ordinary model, a fact from memory and a wrong fact from the prompt compete, and where the wrong one sits in the sentence matters.
- Reversal curse ([2309.12288](https://arxiv.org/abs/2309.12288)): models fail to learn a fact backwards in training, but reverse facts in the prompt easily. So "box-first sentences are just harder to read" is unlikely to explain our result on its own.
- Known from before (not part of this search): "Overthinking the truth" (Halawi et al., 2023) uses a logit lens to show a model is right in early layers and then copies wrong examples in later ones. Our result runs the other way: wrong first, then undone.

## What this changes

- We are not scooped. The closest paper uses our task with true facts only.
- The weakest point was "no explanation". Mu and Wang give a mechanism we can test on the Mac with Ouro-1.4B and 2.6B, with no downloads: freeze the attention queries after loop 2 and see whether box-first mistakes are still undone, then see which line the last position attends to in loops 3-4 (the true fact or the wrong step).
- Real facts are still needed before any claim beyond made-up boxes.
