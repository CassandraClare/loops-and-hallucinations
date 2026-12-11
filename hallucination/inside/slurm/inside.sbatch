#!/bin/bash
#SBATCH --job-name=inside
#SBATCH --output=%x_%j.out
#SBATCH --partition=Teaching
#SBATCH --time=03:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=30G
#SBATCH --gres=gpu:nvidia_rtx_a6000:1
# Study B (inside/PREREG.md): asking again on the inside. Swaps on plain Gemma-2-2B. No training, no downloads. A code test on a tiny model, then the full run.
set -u
cd "$HOME/hallucination_inside"
PY=$HOME/gender-gate/.ct_env/bin/python
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1 PYTHONUTF8=1
md5sum run.py check.py; echo "== start $(date)"
$PY -W ignore run.py --selftest --out selftest || { echo "FAILED selftest"; exit 1; }
echo "== selftest ok (its numbers mean nothing), full run"
$PY -W ignore run.py --out results || { echo "FAILED"; exit 1; }
echo "== done $(date) ok=1"
