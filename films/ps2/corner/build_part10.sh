#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
o=out/part10
v=$o/verification
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL
export TMPDIR="$PWD/$o/tmp" XDG_CACHE_HOME="$PWD/$o/tmp/cache"
python3 -B part10/storage.py
mkdir -p "$v" "$TMPDIR" "$o"/{comparisons,early,detail} audio/part10 media/{cast_part10,part10}
core=engine
if test -e part10/frozen || test -e input-manifest.json || test -e out/part10.mp4; then core=part10/frozen/engine; fi
run(){ sh part10/run "$@"; }
run -c 'import roster'
gate(){
  local checker=out/part10/checker/tools/video_check.py
  if [[ "$PWD" == /workspace/films/ps2/corner ]];then
    cmp "$checker" /workspace/tools/video_check.py
    checker=/workspace/tools/video_check.py
  fi
  local log="$v/$1.log"
  shift
  python3 "$checker" part10 --root "$PWD" --force "$@" | tee "$log"
  grep -q '^PASS part10 ' "$log"
}
prep(){
  run part10/cut.py
  run audio/mix_part10.py
  run part10/plates.py --captions
  run part10/prepare.py
  run part10/gates.py
  run part10/captions_check.py
}
case ${1:-candidate} in
promote)
  test "$#" -eq 1
  test ! -e out/part10.mp4
  sha256sum -c "$o/candidate.sha256"
  sha256sum "$o/candidate.mp4"
  run part10/release.py promote
  run part10/release.py record ;;
verify)
  test "$#" -eq 1
  run part10/release.py validate
  run part10/release.py protect &
  history=$!
  gate release/normal
  gate release/deep --deep
  wait "$history"
  run part10/gates.py
  run part10/captions_check.py
  run part10/render_proof.py frozen
  run "$core/check.py" part10 out/part10.mp4
  run part10/opening.py out/part10.mp4
  run part10/performance_review.py out/part10.mp4
  run part10/eye_review.py
  run part10/sightlines.py
  run part10/release.py final ;;
pack) test "$#" -eq 2; run part10/package.py "$2" ;;
deliver) test "$#" -eq 1; run part10/deliver.py ;;
voices) run part10/cut.py voices; run part10/audition.py | tee "$v/pitches.txt" ;;
approve) run part10/cut.py approve ;;
prep) prep ;;
turn|fit) run part10/study.py "$1";;
clip) run part10/print.py "$o/clip-$2-$3.mp4" 360 0 "$2" "$3";;
workprint)
  test ! -f "$o/early/workprint.mp4"
  prep; gate normal; gate deep --deep
  run part10/print.py "$o/early/workprint.mp4" 360 0
  run "$core/check.py" part10 "$o/early/workprint.mp4" --draft --dest "$o/early/checks";;
models)
  run part10/export.py | tee "$v/models.log"
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part10/validate_assets.py >"$o/blender.log" 2>&1 ;;
candidate)
  test ! -e out/part10.mp4
  prep
  gate normal
  gate deep --deep
  run part10/test_preflight.py -v >"$v/unit.log" 2>&1
  run part10/smoke.py >"$v/smoke.log"
  run part10/exhaustive.py | tee "$v/exhaustive.log"
  bash build_part10.sh models
  run -c 'from prepare import engine_files;from sound import dump;dump("out/part10/verification/candidate-engine.json",engine_files())'
  rm -f "$o/candidate.sha256"
  run part10/print.py "$o/candidate.mp4" 720 4
  run "$core/check.py" part10 "$o/candidate.mp4" --dest "$o/candidate"
  run part10/inspect_edit.py "$o/candidate.mp4"
  run part10/eye_review.py
  run part10/sightlines.py
  run part10/performance_review.py "$o/candidate.mp4"
  run part10/opening.py "$o/candidate.mp4"
  run -c 'from prepare import engine_files,json;assert engine_files()==json.load(open("out/part10/verification/candidate-engine.json"))'
  sha256sum "$o/candidate.mp4" >"$o/candidate.sha256"
  sha256sum -c "$o/candidate.sha256";;
*) echo 'Use voices, approve, prep, clip, turn, fit, models, workprint, candidate, promote, verify, pack or deliver.' >&2;exit 2;;
esac
