#!/usr/bin/env bash
# Default build: both encoders plus bounded local argument analysis, no paid APIs.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${ATLAS_ARGUMENTS:-true}" == "false" ]]; then
  exec python scripts/build_atlas.py
fi
if [[ -n "${ATLAS_ARGUMENT_MODEL:-}" && "$ATLAS_ARGUMENT_MODEL" != gguf ]]; then
  # Optional explicit Ollama mode; user is responsible for running Ollama locally.
  exec python scripts/build_atlas.py
fi
if [[ "$(uname -s)-$(uname -m)" != Linux-x86_64 ]]; then
  echo "Automatic llama.cpp bootstrap supports Linux x86_64; use ATLAS_ARGUMENTS=false or a local Ollama model on other platforms." >&2
  exit 1
fi
cache="${ATLAS_LLAMA_CACHE:-$HOME/.cache/cartography-llama}"
mkdir -p "$cache"
download() {
  local url="$1" dest="$2" checksum="$3"
  if [[ -f "$dest" ]] && echo "$checksum  $dest" | sha256sum -c --status; then return; fi
  rm -f "$dest.part"
  curl -fLsS --retry 2 --connect-timeout 20 --max-time 600 "$url" -o "$dest.part"
  echo "$checksum  $dest.part" | sha256sum -c -
  mv "$dest.part" "$dest"
}
download 'https://github.com/ggml-org/llama.cpp/releases/download/b5435/llama-b5435-bin-ubuntu-x64.zip' "$cache/llama.zip" 'a312a0ed1d902c592c8ed889579a7905e875ec7e3e1f2370317392b074d12444'
download 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf' "$cache/qwen.gguf" '6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'
unzip -oq "$cache/llama.zip" -d "$cache/bin"
bin="$cache/bin/build/bin"
log=$(mktemp)
LD_LIBRARY_PATH="$bin${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" "$bin/llama-server" -m "$cache/qwen.gguf" --alias atlas-qwen-1.5b-q4km --host 127.0.0.1 --port 8094 -c 2048 -t 4 -tb 4 -ngl 0 -np 1 >"$log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; rm -f "$log"' EXIT
for ((i=0;i<90;i++)); do
  if ! kill -0 "$pid" 2>/dev/null; then cat "$log" >&2; exit 1; fi
  if curl -fsS --max-time 2 http://127.0.0.1:8094/health >/dev/null 2>&1; then break; fi
  sleep 1
done
if ! curl -fsS --max-time 2 http://127.0.0.1:8094/health >/dev/null; then cat "$log" >&2; exit 1; fi
python scripts/build_atlas.py --argument-model gguf --argument-limit "${ATLAS_ARGUMENT_LIMIT:-8}"
