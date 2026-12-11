#!/bin/bash
#SBATCH --job-name=hall
#SBATCH --output=%x_%j.out
#SBATCH --partition=Teaching
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=30G
#SBATCH --gres=gpu:nvidia_rtx_a6000:1
# Study B (PREREG.md): wrong question or wrong lookup? Swaps on plain Gemma-2-2B. No training, no downloads. A code test on a tiny model, a short smoke run, then the full run.
set -u
cd "$HOME/hallucination"
PY=$HOME/gender-gate/.ct_env/bin/python
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1
md5sum run_swap.py core.py items.py; echo "== start $(date)"
$PY -W ignore run_swap.py --selftest --out selftest || { echo "FAILED selftest"; exit 1; }
echo "== selftest ok, smoke run"
$PY -W ignore run_swap.py --out results_smoke --smoke || { echo "FAILED smoke"; exit 1; }
echo "== smoke ok, full run"
$PY -W ignore run_swap.py --out results || { echo "FAILED"; exit 1; }
echo "== done $(date) ok=1"
