#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
o=out/part16
v=$o/verification
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
export TMPDIR="$PWD/$o/tmp" XDG_CACHE_HOME="$PWD/$o/tmp/cache"
python3 -B part16/storage.py
mkdir -p "$v" "$TMPDIR" "$o"/{comparisons,early,detail} audio/part16 media/{cast_part16,part16}
run(){ sh part16/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("MGCF")'
case ${1:-candidate} in
voices|approve) run part16/readings.py "$1" ;;
prep) run part16/prepare.py; run audio/mix_part16.py; run part16/gates.py ;;
fit|turn|clip) shift; run part16/proof.py "$@" ;;
models)
  run part16/export.py
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part16/validate_assets.py ;;
review)
  run part16/listen.py "$o/candidate.mp4"
  for script in boundary opening performance_review eye_review sightlines captions_check; do
    if [[ $script == captions_check ]]; then run "part16/$script.py"; else run "part16/$script.py" "$o/candidate.mp4"; fi
  done ;;
workprint|look)
  mode=$1
  if [[ $mode == workprint ]]; then
    dest=$o/early/night
    movie=$dest/workprint.mp4
    flags=(--draft)
  else
    dest=$v/night/look
    movie=$dest/night.mp4
    flags=()
  fi
  test ! -e "$movie"
  run part16/table_render.py "$mode"
  run engine/check.py part16 "$movie" "${flags[@]}" --dest "$dest/checks"
  run part16/listen.py "$movie" ;;
candidate)
  test ! -f out/part16.mp4
  run part16/table_render.py candidate
  run engine/check.py part16 "$o/candidate.mp4" --dest "$o/candidate"
  run part16/listen.py "$o/candidate.mp4"
  sha256sum "$o/candidate.mp4" > "$o/candidate.sha256"
  sha256sum -c "$o/candidate.sha256" ;;
*) echo "Expected voices, approve, prep, fit, models, workprint, look, candidate or review." >&2; exit 2 ;;
esac
