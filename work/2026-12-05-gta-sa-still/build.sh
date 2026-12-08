#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

FORMA=/workspace/tools/forma/target/release/forma
RAEA=/workspace/tools/raea-dist/raea/bin/raea
OUT=${1:-final.png}

mkdir -p media out crop stills pal light hud era repro

$FORMA eval --scene --out media/set.glb set.forma > out/forma.txt
$RAEA render edit.tsx -o out/raw.png --frame 0 > out/raea.txt 2>&1

convert out/raw.png -filter Lanczos -resize 200% -strip out/upscaled.png
python3 src/grade.py out/upscaled.png out/graded.png
convert out/graded.png -depth 8 -strip "PNG24:${OUT}"

identify -format '%f %wx%h %[channels] %[bit-depth]bit\n' "${OUT}"
