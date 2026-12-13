#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=part7/core:part7:part5/lib
unset OLD_CAST LIGHT PALE LABEL
mkdir -p out/part7/verification out/part7/comparisons audio/part7 media/cast_part7 part7/storyboard
for cmd in ffmpeg ffprobe python3; do command -v "$cmd" >/dev/null; done
if ! python3 -c 'import numpy,scipy,PIL,moderngl,glcontext' 2>/dev/null; then
  uv pip install --target part7/core/lib --python "$(command -v python3)" -r part7/requirements.txt
  export PYTHONPATH="$PYTHONPATH:part7/core/lib"
fi
export PYTHONDONTWRITEBYTECODE=1
mode="${1:-master}"
shift || true
case "$mode" in
 voices|approve) exec python3 part7/cut.py "$mode";;
 turn) LIGHT=0 PYTHONPATH=shared:part5/lib python3 part7/turn.py neutral6; LIGHT=0 python3 part7/turn.py neutral; python3 part7/turn.py faces; PYTHONPATH=shared:part7:part5/lib python3 part7/turnmotion.py turn6; exec python3 part7/turnmotion.py turn7;;
 verify) python3 part7/prepare.py verify; python3 part7/gates.py; exec python3 part7/core/check.py part7 out/part7.mp4;;
 pack) exec python3 part7/package.py "$@";;
 master|workprint|preview|clip|fit|prep) ;;
 *) echo 'master | workprint | preview [frames] | clip first end | turn | fit | voices | approve | prep | verify | pack path.zip' >&2; exit 2;;
esac
python3 part7/prepare.py inputs
python3 part7/cut.py
python3 audio/mix_part7.py
case "$mode" in
 preview) exec python3 part7/play.py "$@";;
 clip) test "$#" -eq 2; exec python3 part7/print.py out/part7/clip.mp4 360 0 "$@";;
 fit) python3 part7/fit.py finalfit; exec python3 part7/contacts.py finalcontacts;;
 prep) exit 0;;
 workprint)
  python3 part7/print.py out/part7/review.mp4 360 0
  exec python3 part7/core/check.py part7 out/part7/review.mp4 --draft --dest out/part7/review;;
esac
python3 part7/gates.py
python3 part7/export.py
if [[ -x /workspace/tools/blender/current/blender ]]; then
 /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part7/validate_assets.py >out/part7/blender.log 2>&1
fi
python3 part7/print.py out/part7/candidate.mp4 720 4
python3 part7/core/check.py part7 out/part7/candidate.mp4 --dest out/part7/candidate
mv -f out/part7/candidate.mp4 out/part7.mp4
mv out/part7/candidate/contact_sheet.jpg out/part7/contact_sheet.jpg
mv out/part7/candidate/* out/part7/verification/
rmdir out/part7/candidate
sed -i 's@out/part7/candidate.mp4@out/part7.mp4@g' out/part7/verification/checks.json out/part7/verification/streams.json
python3 part7/plates.py --captions
python3 part7/prepare.py record
