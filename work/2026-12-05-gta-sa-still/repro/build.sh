#!/usr/bin/env bash
# REPRO-1: the same chain, from source, into repro/. Compare with final.png afterwards.
set -euo pipefail
cd "$(dirname "$0")/.."
./build.sh repro/final.png
