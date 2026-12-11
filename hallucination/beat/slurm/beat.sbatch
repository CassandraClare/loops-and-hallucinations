#!/bin/bash
#SBATCH --job-name=beat
#SBATCH --output=%x_%j.out
#SBATCH --partition=Teaching
#SBATCH --time=03:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=30G
#SBATCH --gres=gpu:nvidia_rtx_a6000:1
# Study B (beat/PREREG.md): many signals on the old questions, and a sealed set for later. Plain Gemma-2-2B. No model training, no downloads. A code test on a tiny model, then the full run.
set -u
cd "$HOME/hallucination_beat"
PY=$HOME/gender-gate/.ct_env/bin/python
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1 PYTHONUTF8=1
md5sum run.py combine.py; echo "== start $(date)"
$PY -W ignore run.py --selftest --out selftest > selftest.log 2>&1 || { tail -20 selftest.log; echo "FAILED selftest"; exit 1; }
echo "== selftest ok, full run"
$PY -W ignore run.py --out results || { echo "FAILED"; exit 1; }
echo "== done $(date) ok=1"
