#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
o=out/part11
v=$o/verification
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
export TMPDIR="$PWD/$o/tmp" XDG_CACHE_HOME="$PWD/$o/tmp/cache"
python3 -B part11/storage.py
mkdir -p "$v" "$TMPDIR" "$o"/{comparisons,early,detail} audio/part11 media/{cast_part11,part11}
core=engine
run(){ sh part11/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)=={"X","T"}'
gate(){
  local checker=out/part11/checker/tools/video_check.py
  if [[ "$PWD" == /workspace/films/ps2/corner ]];then
    cmp "$checker" /workspace/tools/video_check.py
    checker=/workspace/tools/video_check.py
  fi
  local log="$v/$1.log"
  shift
  python3 "$checker" part11 --root "$PWD" "$@" --force | tee "$log"
  grep -q '^PASS part11 ' "$log"
}
prep(){
  run part11/cut.py
  run audio/mix_part11.py
  run part11/plates.py --captions
  run part11/prepare.py
  run part11/gates.py
  run part11/captions_check.py
}
case ${1:-candidate} in
voices) run part11/cut.py voices; run part11/audition.py | tee "$v/pitches.txt" ;;
approve) run part11/cut.py approve ;;
prep) prep ;;
turn|fit) run part11/study.py "$1";;
clip) run part11/print.py "$o/clip-$2-$3.mp4" 360 0 "$2" "$3";;
workprint)
  test ! -f "$o/early/workprint.mp4"
  prep; gate normal; gate deep --deep
  run part11/print.py "$o/early/workprint.mp4" 360 0
  run "$core/check.py" part11 "$o/early/workprint.mp4" --draft --dest "$o/early/checks";;
models)
  run part11/export.py | tee "$v/models.log"
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part11/validate_assets.py >"$o/blender.log" 2>&1 ;;
candidate)
  test ! -e out/part11.mp4
  prep
  gate normal
  gate deep --deep
  run part11/test_preflight.py -v >"$v/unit.log" 2>&1
  run part11/smoke.py >"$v/smoke.log"
  run part11/exhaustive.py | tee "$v/exhaustive.log"
  bash build_part11.sh models
  run -c 'from prepare import engine_files;from sound import dump;dump("out/part11/verification/candidate-engine.json",engine_files())'
  rm -f "$o/candidate.sha256"
  run part11/print.py "$o/candidate.mp4" 720 4
  sha256sum "$o/candidate.mp4" >"$o/candidate.sha256"
  run "$core/check.py" part11 "$o/candidate.mp4" --dest "$o/candidate"
  run part11/inspect_edit.py "$o/candidate.mp4"
  run part11/eye_review.py
  run part11/sightlines.py
  run part11/performance_review.py "$o/candidate.mp4"
  run part11/opening.py "$o/candidate.mp4"
  run part11/plates.py
  run -c 'from prepare import engine_files,json;assert engine_files()==json.load(open("out/part11/verification/candidate-engine.json"))'
  sha256sum "$o/candidate.mp4" >"$o/candidate.sha256"
  sha256sum -c "$o/candidate.sha256";;
*) echo "Part 11 review only" >&2;exit 2;;
esac
