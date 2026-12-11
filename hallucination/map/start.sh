#!/bin/bash
# Run by the paste line, in ~/hallucination_map: check what we need is there, then submit the job. Nothing heavy runs on the head node.
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1
PY=$HOME/gender-gate/.ct_env/bin/python
[ -x "$PY" ] || { echo "STOP: the old environment is missing ($PY). Nothing submitted - tell Claude."; exit 1; }
ls "$HF_HOME"/hub/models--google--gemma-2-2b/snapshots/*/*.safetensors > /dev/null 2>&1 || { echo "STOP: Gemma-2-2B is missing. Nothing submitted - tell Claude."; exit 1; }
echo "found the environment and the model"
n=$(find -L "$HF_HOME"/hub/models--google--gemma-scope-2b-pt-transcoders/snapshots -name '*.npz' 2>/dev/null | wc -l)
c=$(ls "$HF_HOME"/hub/models--mntss--gemma-scope-transcoders/snapshots/*/config.yaml 2>/dev/null | wc -l)
if [ "$n" -ge 26 ] && [ "$c" -ge 1 ]; then echo "found the circuit-tracing files ($n)"; else echo "NOTE: circuit-tracing files look incomplete ($n of 26, config $c). Submitting anyway: the averages do not need them. Tell Claude."; fi
sbatch slurm/map.sbatch
