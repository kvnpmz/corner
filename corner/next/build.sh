#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
o=next
v=$o/checks
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
export TMPDIR="$PWD/$o/work/tmp" XDG_CACHE_HOME="$PWD/$o/work/tmp/cache"
python3 -B next/storage.py
mkdir -p "$v" "$TMPDIR" "$o/work"/{comparisons,early,detail} next/audio next/media
run(){ sh next/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("MG")'
case ${1:-candidate} in
voices|approve) run next/readings.py "$1" ;;
prep) run next/prepare.py; run next/mix.py; run next/gates.py ;;
fit|turn|clip) shift; run next/proof.py "$@" ;;
models)
  run next/export.py
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python next/validate_assets.py ;;
review)
  run next/listen.py "$o/candidate.mp4"
  for script in boundary opening performance_review eye_review sightlines captions_check; do
    if [[ $script == captions_check ]]; then run "next/$script.py"; else run "next/$script.py" "$o/candidate.mp4"; fi
  done ;;
workprint|look)
  mode=$1
  if [[ $mode == workprint ]]; then
    dest=$o/work/early/night
    movie=$dest/workprint.mp4
    flags=(--draft)
  else
    dest=$o/work/look
    movie=$dest/night.mp4
    flags=()
  fi
  test ! -e "$movie"
  run next/table_render.py "$mode"
  run engine/check.py next "$movie" "${flags[@]}" --dest "$dest/checks"
  run next/listen.py "$movie" ;;
candidate)
  test ! -f films/part17.mp4
  run next/table_render.py candidate
  run engine/check.py next "$o/candidate.mp4" --dest "$v"
  run next/listen.py "$o/candidate.mp4"
  sha256sum "$o/candidate.mp4" > "$o/candidate.sha256"
  sha256sum -c "$o/candidate.sha256" ;;
*) echo "Expected voices, approve, prep, fit, models, workprint, look, candidate or review." >&2; exit 2 ;;
esac
