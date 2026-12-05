#!/usr/bin/env bash
# Rebuild the workspace-local rea-video install. Idempotent.
set -euo pipefail

ROOT=/workspace/tools/rea-video
SRC="$ROOT/src"
VENV="$ROOT/venv"
PIN=966fe40a3ca22bb15d3fab7935f0e24727163e20

mkdir -p "$ROOT"
if [[ ! -d "$SRC/.git" ]]; then
  git clone --quiet https://github.com/JuneYaooo/rea-video "$SRC"
fi
git -C "$SRC" checkout --quiet "$PIN"
if [[ ! -x "$VENV/bin/python" ]]; then
  uv venv --python 3.12 "$VENV"
fi
cd "$SRC"
uv pip install --python "$VENV/bin/python" '.[ocr]'
