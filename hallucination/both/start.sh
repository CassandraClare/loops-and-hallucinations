#!/bin/bash
# Run by the paste line, in ~/hallucination_both: check what we need is there, then submit the job. Nothing heavy runs on the head node.
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1
PY=$HOME/gender-gate/.ct_env/bin/python
[ -x "$PY" ] || { echo "STOP: the old environment is missing ($PY). Nothing submitted - tell Claude."; exit 1; }
for m in OLMo-2-1124-7B gemma-2-2b OLMo-2-0425-1B; do
  for f in answers.json results.json; do [ -s "$HOME/hallucination_second/results/$m/$f" ] || { echo "STOP: the earlier results for $m are missing. Nothing submitted - tell Claude."; exit 1; }; done
done
for m in allenai--OLMo-2-1124-7B:6 google--gemma-2-2b:1 allenai--OLMo-2-0425-1B:1; do
  n=$(find -L "$HF_HOME/hub/models--${m%:*}/snapshots" -name '*.safetensors' 2>/dev/null | wc -l)
  [ "$n" -ge "${m#*:}" ] || { echo "STOP: ${m%:*} is missing or incomplete ($n files). Nothing submitted - tell Claude."; exit 1; }
done
echo "found the environment, the models and the earlier results"
sbatch slurm/both.sbatch
