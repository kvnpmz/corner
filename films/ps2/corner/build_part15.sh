#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
o=out/part15
v=$o/verification
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
export TMPDIR="$PWD/$o/tmp" XDG_CACHE_HOME="$PWD/$o/tmp/cache"
python3 -B part15/storage.py
mkdir -p "$v" "$TMPDIR" "$o"/{comparisons,early,detail} audio/part15 media/{cast_part15,part15}
run(){ sh part15/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("MGO")'
case ${1:-candidate} in
voices|approve) run part15/readings.py "$1" ;;
prep) run part15/prepare.py; run audio/mix_part15.py; run part15/gates.py ;;
fit|turn|clip) shift; run part15/proof.py "$@" ;;
models)
  run part15/export.py
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part15/validate_assets.py ;;
review)
  run part15/listen.py "$o/candidate.mp4"
  for script in opening performance_review eye_review sightlines captions_check; do
    if [[ $script == captions_check ]]; then run "part15/$script.py"; else run "part15/$script.py" "$o/candidate.mp4"; fi
  done ;;
workprint|look)
  mode=$1
  if [[ $mode == workprint ]]; then
    dest=$o/early/channel
    movie=$dest/workprint.mp4
    flags=(--draft)
  else
    dest=$v/channel/look
    movie=$dest/channel.mp4
    flags=()
  fi
  test ! -e "$movie"
  run part15/table_render.py "$mode"
  run engine/check.py part15 "$movie" "${flags[@]}" --dest "$dest/checks"
  run part15/listen.py "$movie" ;;
candidate)
  test ! -f out/part15.mp4
  run part15/table_render.py candidate
  run engine/check.py part15 "$o/candidate.mp4" --dest "$o/candidate"
  run part15/listen.py "$o/candidate.mp4"
  sha256sum "$o/candidate.mp4" > "$o/candidate.sha256"
  sha256sum -c "$o/candidate.sha256" ;;
*) echo "Expected voices, approve, prep, fit, models, workprint, look, candidate or review." >&2; exit 2 ;;
esac
