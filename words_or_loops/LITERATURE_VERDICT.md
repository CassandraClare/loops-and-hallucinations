# Has anyone done "words against loops" already?

Checked 11 December 2026.

**Verdict: I found no study that makes the written step and the hidden step disagree inside a looped model. Go ahead, but the space is tight, and I could not read two of the three ICLR papers.**

## The three ICLR 2027 submissions

OpenReview showed a bot check, which I did not try to pass. The titles come from the reference list of [Cross-Loop Query Handoff](https://arxiv.org/abs/2610.34639).

| Id | Title | What I could read | Same as ours? |
|---|---|---|---|
| `vzsNgu6lFR` | When do stored facts become available in looped transformers? | Same title on arXiv as [2611.28808](https://arxiv.org/abs/2611.28808); read in part | No. It swaps the hidden bridge and the answer follows, in 79-99% of cases. But the models are small and trained from scratch, and nothing is written down |
| `ipTUVMFcAY` | Same head, different calls? Auditing functional role claims in looped transformers | Title, plus one sentence in Cross-Loop: a swapped head output in Ouro-2.6B can lose its effect one loop later | Looks like no, not confirmed |
| `mQUR2BQm7r` | What does another loop buy? Attention reallocation tracks the marginal value of test-time compute in looped transformers | Title, plus one sentence in Cross-Loop: freezing a loop's attention pattern hurts GSM8K | Looks like no, not confirmed |

**For you to do (5 minutes):** open [ipTUVMFcAY](https://openreview.net/forum?id=ipTUVMFcAY) and [mQUR2BQm7r](https://openreview.net/forum?id=mQUR2BQm7r) and read the abstracts. Look for any edit to the model's *written* reasoning.

## The wider search

I searched arXiv (newest first, up to 9 December), the 312 papers Semantic Scholar lists as citing Ouro, and the web. I read titles and abstracts, and parts of four papers. A study that never mentions loops or reasoning in its title or abstract would have been missed.

The closest papers that the handover does not list:

| Paper | What it does | Why it is not ours |
|---|---|---|
| [Jacobian lens](https://arxiv.org/abs/2609.01924) | Edits an answer into Ouro's loop 2. Only 18.7% of answers follow, because **later loops rebuild the state** | Nothing written. Changes our design, see below |
| [Can Latent Reasoning Drive LLM Outputs Without a Trace?](https://arxiv.org/abs/2611.31015) | Swaps show the hidden work finishing before the written reasoning, which plays no part | Not looped, and trained to hide it. **The closest in spirit** |
| [Bypassing the Rationale](https://arxiv.org/abs/2602.03994) | Swaps the hidden states of reasoning tokens | Not looped |
| [CoT-Interpretability Alignment](https://arxiv.org/abs/2609.38972) | Compares written reasoning with internal reasoning, including two-step questions | The abstract mentions no looped model and no forced disagreement |

## What this changes in our plan

1. **A swap in one loop may be undone by the next.** Two papers on Ouro found this, and `ipTUVMFcAY` seems to report it too. The plan now also tests a swap held in place through to loop 4.
2. **"Swapping the hidden bridge works" is not new on its own.** Our new part is the disagreement.
3. **Speed matters.** New looped-model papers are appearing almost every day.
