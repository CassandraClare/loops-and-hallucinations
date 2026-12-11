#!/bin/bash
# Run by the paste line, in ~/hallucination: check what we need is there, test the code for about a minute, then submit the job.
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1
PY=$HOME/gender-gate/.ct_env/bin/python
[ -x "$PY" ] || { echo "STOP: the old environment is missing ($PY). Nothing submitted - tell Claude."; exit 1; }
ls "$HF_HOME"/hub/models--google--gemma-2-2b/snapshots/*/*.safetensors > /dev/null 2>&1 || { echo "STOP: Gemma-2-2B is missing. Nothing submitted - tell Claude."; exit 1; }
echo "found the environment and the model; testing the code (about a minute) ..."
$PY -W ignore run_swap.py --selftest --out selftest > selftest.log 2>&1 || { tail -25 selftest.log; echo "STOP: the code test failed. Nothing submitted - send Claude the lines above."; exit 1; }
tail -3 selftest.log; echo "code test ok"
sbatch slurm/hall.sbatch
