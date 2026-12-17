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
core=engine
run(){ sh part15/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("MG")'
case ${1:-} in
benchmark) shift; run part15/benchmark.py "$@" ;;
voices|approve) run part15/readings.py "$1" ;;
prep) run part15/prepare.py; run audio/mix_part15.py; run part15/gates.py ;;
fit|turn) run part15/closeups.py "${2:-check}" ;;
models)
  run part15/export.py
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part15/validate_assets.py ;;
review)
  for script in opening performance_review eye_review sightlines; do
    run "part15/$script.py" "$o/look/table.mp4"
  done
  run part15/captions_check.py ;;
workprint|look)
  if [[ $1 == workprint ]]; then
    dest=$o/early
    movie=$dest/workprint.mp4
    flags=(--draft)
  else
    dest=$o/look
    movie=$dest/table.mp4
    flags=()
  fi
  test ! -e "$movie"
  run part15/table_render.py "$1"
  run "$core/check.py" part15 "$movie" "${flags[@]}" --dest "$dest/checks"
  run part15/listen.py "$movie" ;;
*) echo "Only Part 15 look prep is active. Choose voices, approve, prep, fit, models, workprint, look, benchmark or review." >&2; exit 2 ;;
esac
