# Loops and hallucinations

Two studies of what happens inside a language model before it answers.

| Study | Question | Folder |
|---|---|---|
| **A. Words or loops** | When a looped model's written step and hidden step disagree, which one does the answer follow? | `words_or_loops/` |
| **B. Hallucination layers** | When a model gets a fact wrong, which layers make the mistake, and is the pattern the same across kinds of fact? | `hallucination/` |

## How we work
- Findings go on the issue board, misses included.
- Each prediction is committed before the run that tests it.
- Each study works on its own branch, in its own folder, and merges through a pull request.
- No model weights, data dumps, passwords or account names in this repo.
- University cluster jobs are submitted by a person, never by an AI agent.
