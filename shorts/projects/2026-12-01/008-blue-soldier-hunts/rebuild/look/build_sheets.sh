#!/bin/sh
# Per-shot generated-vs-reference contact sheets; reference thumbs are comparison only.
# Usage: build_sheets.sh <stills_dir> [look_dir]
set -eu
STILLS=${1:?stills dir required}
LOOK=${2:-shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/look}
REF=/workspace/shorts/ref/fs-ytP2dzZs/analysis/shots
mkdir -p "$LOOK/sheets"
for i in $(seq 1 14); do
  s=$(printf '%02d' "$i")
  f=$(printf '%05d' "$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['rows'][$i-1]['render_frame'])" "$LOOK/preflight_zero_render.json")")
  gen="$STILLS/f_$f.png"
  [ -f "$gen" ] || { echo "missing $gen" >&2; exit 3; }
  r=$(printf '%03d' "$i")
  convert "$REF/shot_$r.jpg" -resize 300x534 -background '#101010' -gravity center -extent 300x534 "/tmp/t6_ref_$s.png"
  convert "$gen" -resize 300x534 -background '#101010' -gravity center -extent 300x534 "/tmp/t6_gen_$s.png"
  montage -label "shot $s | frame $f" "/tmp/t6_gen_$s.png" -label "reference thumbnail (comparison only)" "/tmp/t6_ref_$s.png" \
    -tile 2x1 -geometry +8+8 -background '#181818' -fill white -pointsize 16 "$LOOK/sheets/shot_$s.jpg"
done
# Overview: generated still then its reference thumbnail for every shot, 4 pairs per row.
set --; for i in $(seq 1 14); do s=$(printf '%02d' "$i"); set -- "$@" "/tmp/t6_gen_$s.png" "/tmp/t6_ref_$s.png"; done
montage "$@" -tile 8x7 -geometry 180x320+4+4 -background '#181818' "$LOOK/overview.jpg"
echo "$LOOK/sheets/shot_01.jpg .. shot_14.jpg; $LOOK/overview.jpg"
