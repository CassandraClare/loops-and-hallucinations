# Are hallucinations stereotypes about facts?

When a model gets a person's birth country wrong, is it guessing from how the name sounds? [The plan and predictions](PREREG.md) were written before any run.

| File | What it is |
|---|---|
| `names.py` | Real people with their birth country, and invented names of the same style |
| `score.py`, `test_score.py` | Scoring and its tests: `python3 test_score.py` (no model needed) |
| `run.py` | The test on Gemma-2-2B; `--selftest` checks the code on a tiny random model |
| `start.sh`, `slurm/names.sbatch`, `make_paste.py`, `paste.sh` | The cluster job, and the block a person pastes to start it |

**Status:** first run undecided, see [RESULTS.md](RESULTS.md).
