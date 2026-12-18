#!/bin/bash
#SBATCH --job-name=loops
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=Teaching
#SBATCH --time=10:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --gres=gpu:nvidia_rtx_a6000:1
# Study A: real-facts test and freeze test (words_or_loops/realfacts/PREREG.md, mechanism/PREREG.md, frozen 18 Dec 2026).
# Downloads three models (pinned versions, checksums checked): Ouro-1.4B 2.9 GB, Ouro-2.6B 5.3 GB, Qwen2.5-1.5B 3.1 GB. No training.
set -u
cd "$HOME/loops"
PY=$HOME/gender-gate/.ct_env/bin/python; export PYTHONUTF8=1
echo "== start $(date) on $(hostname)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
$PY -c "import torch, safetensors, tokenizers; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())" || { echo "FAILED imports"; exit 1; }
get() {  # repo revision folder sha256-of-weights md5-config md5-tokenizer
  mkdir -p "hf/$3"
  for f in config.json tokenizer.json model.safetensors; do
    [ -s "hf/$3/$f" ] || curl -sfL --retry 3 -o "hf/$3/$f.part" "https://huggingface.co/$1/resolve/$2/$f" && { [ -s "hf/$3/$f" ] || mv "hf/$3/$f.part" "hf/$3/$f"; }
  done
  echo "$4  hf/$3/model.safetensors" | sha256sum -c --quiet && echo "$5  hf/$3/config.json" | md5sum -c --quiet && echo "$6  hf/$3/tokenizer.json" | md5sum -c --quiet && echo "ok $3"
}
get ByteDance/Ouro-1.4B 574fa66cb8bf5abdc979642d01cf2b79b16bfab1 ouro-1.4b 58872a72616c736595b8b7662079c5b12c5a162ec16eae94f21c348dfa9885af 997f5e93a9739657e4ef333a8736aacf 5473993dd92e266357a2c67fd01b8faf || { echo "FAILED download ouro-1.4b"; exit 1; }
get ByteDance/Ouro-2.6B 1ed04250da1a9936042725d302e81c8fa2ab5abd ouro-2.6b 2fdf9805a3510b7dc82959a2db4872ef767a5bdc55520c6a1b54fc3e463c1bba 9b1e15f28ed91c66c54255c37af0f0dd 5473993dd92e266357a2c67fd01b8faf || { echo "FAILED download ouro-2.6b"; exit 1; }
get Qwen/Qwen2.5-1.5B 8faed761d45a263340a0528343f099c05c9a4323 qwen2.5-1.5b a961db72e75d52b18e6b0c9d379e51a26973b233385e0e127fdda7d648aec796 7af14217f1d38bee6b06a1aac9909d41 3f99a313c3754208a7f3acfccadc53cd || { echo "FAILED download qwen"; exit 1; }
cd words_or_loops
$PY -W ignore realfacts/items_real.py | head -1 || exit 1
$PY -W ignore mechanism/check.py ../hf/ouro-1.4b || { echo "FAILED check"; exit 1; }
ok=1
run() { echo "== $* $(date)"; $PY -W ignore "$@" || { echo "FAILED $*"; ok=0; }; }
run realfacts/run.py ../hf/qwen2.5-1.5b ../data/a1/real_qwen.json 200 18120
run realfacts/run.py ../hf/ouro-1.4b ../data/a1/real_ouro14.json 200 18120
run realfacts/run.py ../hf/ouro-2.6b ../data/a1/real_ouro26.json 200 18120
run mechanism/run.py ../hf/ouro-1.4b ../data/a1/mech_ouro14.json 200 18121
run mechanism/run.py ../hf/ouro-2.6b ../data/a1/mech_ouro26.json 200 18121
cd .. && tar czf results_loops.tgz data/a1/real_qwen.json data/a1/real_ouro14.json data/a1/real_ouro26.json data/a1/mech_ouro14.json data/a1/mech_ouro26.json && md5sum results_loops.tgz
echo "== done $(date) ok=$ok"
