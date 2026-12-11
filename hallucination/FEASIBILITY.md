# Can circuit tracing show which layers are active when a model hallucinates? (11 Dec 2026)

Abstracts only, except 2609.32964 (read in part). Nothing run.

**Verdict:** possible with our Gemma-2-2B setup, but crowded, and one universal "hallucination layer" is unlikely. Use swaps, not circuit-tracer. Park behind words-or-loops.

## Already done
- 2403.18167: two causes: early-layer MLPs lack the fact; late-layer attention picks the wrong one.
- 2609.32964 (Commit-Abstain Circuit): 10 models, 3B-14B. Pushes to answer build up early; pushes to abstain come after about 80% depth, often too weak.
- 2411.14257: "do I know this entity?" directions that steer refusing or hallucinating.
- 2510.09312 (CRV): classifier on circuit-tracing graphs finds reasoning errors; signatures are highly domain-specific.
- 2605.22902: circuit graphs for hallucination in a vision model, AUC 0.68. **Latest arXiv version is withdrawn; do not rely on it.**

## Why a single pattern is unlikely
- 2604.19765: hallucination neurons score 0.783 within a domain, 0.563 in another (0.5 = chance).
- 2609.29781: detection repeats, but the neurons are not uniquely localised.
- 2609.14448: randomly chosen neurons do about as well at larger budgets.
- Against this: 2512.01797 and 2607.04029 report that signals do carry over in many cases.

## Design problems
- Raw activity is not evidence: later layers are larger anyway, and a hard question differs from an easy one in many ways.
- Same prompt, sampled right and wrong: the state before the answer is identical (2604.15400), so there is no layer difference to find at that point.
- Our circuit-tracer ablations moved the answer by about 0% (CT pilot, job 3768034). Swaps worked.

## Smallest fair test (if wanted)
Same fact, two wordings: the model gets one right and one wrong. Swap one layer's output at the final token from right to wrong; score how much of logit(right answer) - logit(wrong answer) closes. Choose layers on half the fact types, test on the other half. Controls: right-to-right wording, an unrelated fact, random layers.
- Go on if: at least 100 pairs; the 3 chosen layers close at least 50% of the gap on unseen fact types and beat 3 random layers by at least 25 points.
- My guess: 35% chance. Not checked whether this exact wording-pair design is published.

## Looped version
An arXiv abstract search for hallucination/factuality plus looped models returned 2 papers, neither on hallucination. 2607.18553 probes Ouro for correctness. Cheap add-on later: read Ouro's answer after each loop on memory questions and see whether wrong answers appear or disappear.
