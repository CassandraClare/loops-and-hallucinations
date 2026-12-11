#!/bin/bash
# Run by the paste line, in ~/hallucination_versus: check what we need is there, then submit the job. Nothing heavy runs on the head node.
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1
PY=$HOME/gender-gate/.ct_env/bin/python
[ -x "$PY" ] || { echo "STOP: the old environment is missing ($PY). Nothing submitted - tell Claude."; exit 1; }
ls "$HF_HOME"/hub/models--google--gemma-2-2b/snapshots/*/*.safetensors > /dev/null 2>&1 || { echo "STOP: Gemma-2-2B is missing. Nothing submitted - tell Claude."; exit 1; }
echo "found the environment and the model"
sbatch slurm/versus.sbatch
