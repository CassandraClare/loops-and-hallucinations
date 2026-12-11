#!/bin/bash
#SBATCH --job-name=map
#SBATCH --output=%x_%j.out
#SBATCH --partition=Teaching
#SBATCH --time=05:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=64G
#SBATCH --gres=gpu:nvidia_rtx_a6000:1
# Study B (map/PREREG.md): where right and made-up answers differ inside Gemma-2-2B, then circuit tracing. No training, no downloads. 64 GB because the gender project's circuit tracing used it.
set -u
cd "$HOME/hallucination_map"
PY=$HOME/gender-gate/.ct_env/bin/python
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1 PYTHONUTF8=1
md5sum run.py trace.py; echo "== start $(date)"
$PY -W ignore run.py --selftest --out selftest > selftest.log 2>&1 || { tail -20 selftest.log; echo "FAILED selftest"; exit 1; }
echo "== selftest ok, full run"
$PY -W ignore run.py --out results || { echo "FAILED part A"; exit 1; }
echo "== part A done $(date), circuit tracing next"
$PY -W ignore trace.py --out results 2>&1 || { echo "FAILED circuit tracing (part A is saved)"; exit 1; }
echo "== done $(date) ok=1"
