#!/bin/bash
# Run by the paste line, in ~/loops: check what we need is there, then submit the job. Nothing heavy runs on the head node.
PY=$HOME/gender-gate/.ct_env/bin/python
[ -x "$PY" ] || { echo "STOP: the old environment is missing ($PY). Nothing submitted - tell Claude."; exit 1; }
mkdir -p data/a1 logs
echo "found the environment; submitting"
sbatch words_or_loops/cluster/loops.sbatch
