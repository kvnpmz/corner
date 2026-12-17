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
study=$o
case ${1:-} in
  look|workprint|review)
    if [[ $# -eq 2 && $2 =~ ^[a-zA-Z_][a-zA-Z_0-9]*$ ]]; then
      study=$v/$2
    elif [[ $# -ne 1 ]]; then
      echo "Expected an optional study name" >&2
      exit 2
    fi ;;
esac
run(){ sh part15/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("MG")'
case ${1:-} in
benchmark) shift; run part15/benchmark.py "$@" ;;
voices|approve) run part15/readings.py "$1" ;;
prep) mkdir -p "$o/look"; run part15/prepare.py; run audio/mix_part15.py; run part15/gates.py ;;
fit|turn) run part15/closeups.py "${2:-check}" ;;
models)
  run part15/export.py
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part15/validate_assets.py ;;
review)
  for script in opening performance_review eye_review sightlines; do
    run "part15/$script.py" "$study/look/table.mp4"
  done
  run part15/captions_check.py "$study/look/table.srt" ;;
workprint|look)
  if [[ $1 == workprint ]]; then
    dest=$study/early
    movie=$dest/workprint.mp4
    flags=(--draft)
  else
    dest=$study/look
    movie=$dest/table.mp4
    flags=()
  fi
  test ! -e "$movie"
  run part15/table_render.py "$@"
  run engine/check.py part15 "$movie" "${flags[@]}" --dest "$dest/checks"
  run part15/listen.py "$movie" ;;
*) echo "Only Part 15 look prep is active. Choose voices, approve, prep, fit, models, workprint, look, benchmark or review." >&2; exit 2 ;;
esac
