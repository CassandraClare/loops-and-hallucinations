#!/bin/bash
# Run by the paste line, in ~/hallucination_second: check what we need is there, then submit the job. Nothing heavy runs on the head node.
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1
PY=$HOME/gender-gate/.ct_env/bin/python
[ -x "$PY" ] || { echo "STOP: the old environment is missing ($PY). Nothing submitted - tell Claude."; exit 1; }
for m in allenai--OLMo-2-1124-7B:6 google--gemma-2-2b:1 allenai--OLMo-2-0425-1B:1; do
  n=$(find -L "$HF_HOME/hub/models--${m%:*}/snapshots" -name '*.safetensors' 2>/dev/null | wc -l)
  [ "$n" -ge "${m#*:}" ] || { echo "STOP: ${m%:*} is missing or incomplete ($n files). Nothing submitted - tell Claude."; exit 1; }
done
echo "found the environment and all three models"
sbatch slurm/second.sbatch
