#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
o=out/part12
v=$o/verification
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
export TMPDIR="$PWD/$o/tmp" XDG_CACHE_HOME="$PWD/$o/tmp/cache"
python3 -B part12/storage.py
mkdir -p "$v" "$TMPDIR" "$o"/{comparisons,early,detail} audio/part12 media/{cast_part12,part12}
core=engine
run(){ sh part12/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("XTHYQ")'
gate(){
  local checker=out/part12/checker/tools/video_check.py
  if [[ "$PWD" == /workspace/films/ps2/corner ]];then
    cmp "$checker" /workspace/tools/video_check.py
    checker=/workspace/tools/video_check.py
  fi
  local log="$v/$1.log"
  shift
  XDG_CACHE_HOME="$TMPDIR/cache-$log" python3 "$checker" part12 --root "$PWD" "$@" --force | tee "$log"
  grep -q '^PASS part12 ' "$log"
}
prep(){
  run part12/cut.py
  run audio/mix_part12.py
  run part12/plates.py --captions
  run part12/prepare.py
  run part12/gates.py
  run part12/gaps.py
  run part12/captions_check.py
}
case ${1:-candidate} in
voices) run part12/cut.py voices; run part12/audition.py | tee "$v/pitches.txt" ;;
approve) run part12/cut.py approve ;;
prep) prep ;;
turn|fit) run part12/study.py "$1";;
clip) run part12/print.py "$o/clip-$2-$3.mp4" 360 0 "$2" "$3";;
workprint)
  test ! -f "$o/early/workprint.mp4"
  prep; gate normal & first=$!; gate deep --deep; wait "$first"
  run part12/print.py "$o/early/workprint.mp4" 360 0
  run "$core/check.py" part12 "$o/early/workprint.mp4" --draft --dest "$o/early/checks";;
models)
  run part12/export.py | tee "$v/models.log"
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part12/validate_assets.py >"$o/blender.log" 2>&1 ;;
candidate)
  test ! -e out/part12.mp4
  prep
  gate normal & first=$!
  gate deep --deep
  wait "$first"
  run part12/test_preflight.py -v >"$v/unit.log" 2>&1
  run part12/test_registry.py >"$v/test_registry.log" 2>&1 & registry=$!
  run part12/smoke.py >"$v/smoke.log" & cast=$!
  run part12/exhaustive.py >"$v/exhaustive.log" 2>&1 & blocking=$!
  wait "$registry"
  wait "$cast"
  wait "$blocking"
  cat "$v/exhaustive.log"
  bash build_part12.sh fit >"$v/fit.log" 2>&1 & fit=$!
  bash build_part12.sh turn >"$v/turn.log" 2>&1 & turn=$!
  bash build_part12.sh models
  wait "$fit"
  wait "$turn"
  run -c 'from prepare import engine_files;from sound import dump;dump("out/part12/verification/candidate-engine.json",engine_files())'
  rm -f "$o/candidate.sha256"
  run part12/print.py "$o/candidate.mp4" 720 4
  sha256sum "$o/candidate.mp4" >"$o/candidate.sha256"
  run "$core/check.py" part12 "$o/candidate.mp4" --dest "$o/candidate" >"$v/engine-check.log" 2>&1 & picture=$!
  run part12/inspect_edit.py "$o/candidate.mp4" >"$v/inspect.log" 2>&1 & edit=$!
  run part12/eye_review.py >"$v/eye-review.log" 2>&1 & eyes=$!
  run part12/performance_review.py "$o/candidate.mp4" >"$v/reads.log" 2>&1 & reads=$!
  run part12/opening.py "$o/candidate.mp4" >"$v/open.log" 2>&1
  run part12/captions_check.py
  wait "$picture"
  wait "$edit"
  wait "$reads"
  wait "$eyes"
  run part12/sightlines.py | tee "$v/sightlines.log"
  run part12/plates.py
  run -c 'from prepare import engine_files,json;assert engine_files()==json.load(open("out/part12/verification/candidate-engine.json"))'
  sha256sum "$o/candidate.mp4" >"$o/candidate.sha256"
  sha256sum -c "$o/candidate.sha256";;
*) echo "Part 12 review only" >&2;exit 2;;
esac
