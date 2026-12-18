# Study B: hallucination layers

**Question:** when a model gets a fact wrong, did it ask itself the wrong question, or look up the wrong thing?

| File | What it is |
|---|---|
| [PREREG.md](PREREG.md) | The plan and predictions, written before any run |
| [LITERATURE.md](LITERATURE.md) | What is already published |
| [FEASIBILITY.md](FEASIBILITY.md) | The note that started this study |
| `items.py` | 885 facts of 10 kinds, 6 wordings each |
| `core.py` | Marks answers, builds pairs and scores the tests (no model needed) |
| `test_core.py` | Tests for both: `python3 test_core.py` |
| `run_swap.py` | The swaps on Gemma-2-2B; `--selftest` checks the code on a tiny random model |
| `start.sh`, `slurm/hall.sbatch` | Checks, then the cluster job |
| `make_paste.py` | Packs the files into `paste.sh`, which a person pastes on the cluster |

**Status:** first run done, see [RESULTS.md](RESULTS.md).
