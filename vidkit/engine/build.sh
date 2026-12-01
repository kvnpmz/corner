#!/usr/bin/env bash
# vidkit one-command build.
#   build.sh <project_dir> [--target 30] [--skip-vo] [--still]
# audio first (the voice sets the clock), stills + fast gates, then frames + full gates.
set -euo pipefail
PROJ="${1:?usage: build.sh <project_dir> [--target s] [--skip-vo] [--still]}"
shift || true
TARGET=; SKIP_VO=0; STILL=0
while [ $# -gt 0 ]; do
  case "$1" in
    --target) TARGET="$2"; shift 2;;
    --skip-vo) SKIP_VO=1; shift;;
    --still) STILL=1; shift;;
    *) echo "unknown arg $1"; exit 2;;
  esac
done
PROJ="$(cd "$PROJ" && pwd)"
PY=/workspace/venv/bin/python
ENGINE=/workspace/vidkit/engine
SLUG=$($PY -c "import json,sys;print(json.load(open('$PROJ/script.json')).get('slug','$(basename "$PROJ")'))")
FPS=$($PY -c "import json;print(json.load(open('$PROJ/script.json')).get('fps',30))")

[ -f "$PROJ/timeline.json" ] || { echo "no timeline.json — run make_vo first"; SKIP_VO=0; }
if [ "$SKIP_VO" = "0" ] || [ ! -f "$PROJ/timeline.json" ]; then
  $PY "$ENGINE/make_vo.py" "$PROJ" ${TARGET:-}
fi
$PY "$ENGINE/mix.py" "$PROJ"

$PY "$ENGINE/stills.py" "$PROJ" >/dev/null
node "$ENGINE/audit.mjs" "http://127.0.0.1:8123/$(realpath --relative-to=/workspace "$PROJ")/index.html" "$PROJ/audit.json"
$PY "$ENGINE/check.py" "$PROJ" --stills

if [ "$STILL" = "1" ]; then echo "still-only run: look at $PROJ/stills"; exit 0; fi

N=$($PY -c "import json;t=json.load(open('$PROJ/timeline.json'));print(round(t['total']*t['fps']))")
rm -rf "$PROJ/frames"; mkdir -p "$PROJ/frames"
IMG=jpg node "$ENGINE/shoot.mjs" "http://127.0.0.1:8123/$(realpath --relative-to=/workspace "$PROJ")/index.html" \
  "$PROJ/frames" "$N" "$FPS" 0 1080 1920
mkdir -p "$PROJ/out"
ffmpeg -y -v error -framerate "$FPS" -i "$PROJ/frames/f_%05d.jpg" -i "$PROJ/vo/mix.wav" \
  -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -shortest "$PROJ/out/$SLUG.mp4"
$PY "$ENGINE/check.py" "$PROJ"
echo "done: $PROJ/out/$SLUG.mp4"
