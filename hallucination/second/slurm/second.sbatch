#!/bin/bash
#SBATCH --job-name=second
#SBATCH --output=%x_%j.out
#SBATCH --partition=Teaching
#SBATCH --time=05:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=64G
#SBATCH --gres=gpu:nvidia_rtx_a6000:1
# Study B (second/PREREG.md): does the misread question hold on other models? Swaps on OLMo-2-7B, OLMo-2-1B and Gemma-2-2B. No training, no downloads. 64 GB because OLMo-2-7B takes 29 GB to load.
set -u
cd "$HOME/hallucination_second"
PY=$HOME/gender-gate/.ct_env/bin/python
export HF_HOME="$HOME/gender-gate/hf" HF_HUB_OFFLINE=1 PYTHONUTF8=1
md5sum run.py second.py; echo "== start $(date)"
$PY -W ignore run.py --selftest --out selftest > selftest.log 2>&1 || { tail -20 selftest.log; echo "FAILED selftest"; exit 1; }
echo "== selftest ok, full run"
ok=1
for m in allenai/OLMo-2-1124-7B google/gemma-2-2b allenai/OLMo-2-0425-1B; do
  echo "== $m $(date)"
  $PY -W ignore run.py --model $m --out results/$(basename $m) || { echo "FAILED $m"; ok=0; }
done
echo "== done $(date) ok=$ok"
