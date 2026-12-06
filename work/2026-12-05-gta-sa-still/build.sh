#!/usr/bin/env bash
# The whole chain, from source to final.png. Run from anywhere; it cd's to its own folder.
#   1. forma builds the hard-surface set and exports one set.glb (all parts, --scene)
#   2. raea builds the character, lights and HUD and renders the 800x600 engine frame
#   3. the frame is 2x lanczos-upscaled (the era's softness) and given the 10 % #FFD2A0 grade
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
