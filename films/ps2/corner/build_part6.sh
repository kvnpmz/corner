#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=shared:part6:part5/lib
unset OLD_CAST LIGHT PALE LABEL
mkdir -p out/part6/verification out/part6/comparisons audio/part6 media/cast_part6 part6/storyboard
for cmd in ffmpeg ffprobe python3; do command -v "$cmd" >/dev/null; done
if ! python3 -c 'import numpy,scipy,PIL,moderngl,glcontext' 2>/dev/null; then
  uv pip install --target shared/lib --python "$(command -v python3)" -r part6/requirements.txt
  export PYTHONPATH="$PYTHONPATH:shared/lib"
fi
mode="${1:-master}"
shift || true
case "$mode" in
 voices|approve) exec python3 part6/cut.py "$mode";;
 turn) LIGHT=0 OLD_CAST=1 python3 part6/turn.py old; LIGHT=0 python3 part6/turn.py neutral; exec python3 part6/turn.py faces;;
 verify) python3 part6/prepare.py verify; exec python3 shared/check.py part6 out/part6.mp4;;
 pack) exec python3 part6/package.py "$@";;
 master|workprint|preview|clip|fit|prep) ;;
 *) echo 'master | workprint | preview [frames] | clip first end | turn | fit | voices | approve | prep | verify | pack path.zip' >&2; exit 2;;
esac
python3 part6/prepare.py inputs
python3 part6/cut.py
python3 audio/mix_part6.py
case "$mode" in
 preview) exec python3 part6/play.py "$@";;
 clip) test "$#" -eq 2; exec python3 part6/print.py out/part6/clip.mp4 360 0 "$@";;
 fit) exec python3 part6/fit.py finalfit;;
 prep) exit 0;;
 workprint)
  python3 part6/print.py out/part6/review.mp4 360 0
  exec python3 shared/check.py part6 out/part6/review.mp4 --draft --dest out/part6/review;;
esac
python3 part6/export.py
if [[ -x /workspace/tools/blender/current/blender ]]; then
 /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part6/validate_assets.py >out/part6/blender.log 2>&1
fi
python3 part6/print.py out/part6/candidate.mp4 720 4
python3 shared/check.py part6 out/part6/candidate.mp4 --dest out/part6/candidate
mv -f out/part6/candidate.mp4 out/part6.mp4
mv out/part6/candidate/contact_sheet.jpg out/part6/contact_sheet.jpg
mv out/part6/candidate/* out/part6/verification/
rmdir out/part6/candidate
sed -i 's@out/part6/candidate.mp4@out/part6.mp4@g' out/part6/verification/checks.json out/part6/verification/streams.json
python3 part6/prepare.py record
