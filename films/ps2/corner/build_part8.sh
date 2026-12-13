#!/usr/bin/env bash
set -euo pipefail
export PATH=/workspace/venv/bin:$PATH
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=part8/core:part8:part5/lib
unset OLD_CAST LIGHT PALE LABEL
python3 -B part8/storage.py
mkdir -p out/part8/verification out/part8/comparisons audio/part8 media/cast_part8 part8/storyboard media/part8
for cmd in ffmpeg ffprobe python3; do command -v "$cmd" >/dev/null; done
if ! python3 -c 'import numpy,scipy,PIL,moderngl,glcontext' 2>/dev/null; then
  uv pip install --offline --target part8/core/lib --python "$(command -v python3)" -r part8/requirements.txt
  export PYTHONPATH="$PYTHONPATH:part8/core/lib"
fi
export PYTHONDONTWRITEBYTECODE=1
mode="${1:-review}"
shift || true
case "$mode" in
 voices|approve) exec python3 part8/cut.py "$mode";;
 turn) exec python3 part8/turn.py;;
 verify) python3 part8/prepare.py verify; python3 part8/gates.py; python3 part8/captions_check.py; exec python3 part8/core/check.py part8 out/part8.mp4;;
 deliver) exec python3 part8/deliver.py "$@";;
 pack) exec python3 part8/package.py "$@";;
 review|workprint|preview|clip|fit|prep|promote) ;;
 *) echo 'review | workprint | preview [frames] | clip first end | turn | fit | voices | approve | prep | promote | verify | pack out/name.zip | deliver' >&2; exit 2;;
esac
gate(){
 local file="out/part8/verification/$1.log"
 shift
 local checker=out/part8/checker/tools/video_check.py
 if [[ "$PWD" == /workspace/films/ps2/corner ]] && cmp -s "$checker" /workspace/tools/video_check.py; then checker=/workspace/tools/video_check.py; fi
 python3 "$checker" part8 --root "$PWD" --force "$@" | tee "$file"
 grep -q '^PASS part8 ' "$file"
}
if [[ $mode != promote ]]; then
python3 part8/prepare.py inputs
python3 part8/cut.py
python3 audio/mix_part8.py
case "$mode" in
 preview) exec python3 part8/play.py "$@";;
 clip) test "$#" -eq 2; exec python3 part8/print.py out/part8/clip.mp4 360 0 "$@";;
 fit) exec python3 part8/fit.py;;
 prep) exit 0;;
 workprint)
  gate normal
  python3 part8/print.py out/part8/review.mp4 360 0
  exec python3 part8/core/check.py part8 out/part8/review.mp4 --draft --dest out/part8/review;;
esac
gate normal
gate deep --deep
python3 part8/gates.py
python3 part8/export.py
if [[ -x /workspace/tools/blender/current/blender ]]; then
 /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part8/validate_assets.py >out/part8/blender.log 2>&1
fi
python3 part8/print.py out/part8/candidate.mp4 720 4
python3 part8/core/check.py part8 out/part8/candidate.mp4 --dest out/part8/candidate
sha256sum out/part8/candidate.mp4 >out/part8/candidate.sha256
exit 0
else
 sha256sum -c out/part8/candidate.sha256
 python3 part8/core/check.py part8 out/part8/candidate.mp4 --dest out/part8/candidate
fi
mv -f out/part8/candidate.mp4 out/part8.mp4
mv out/part8/candidate/contact_sheet.jpg out/part8/contact_sheet.jpg
mv out/part8/candidate/* out/part8/verification/
rmdir out/part8/candidate
sed -i 's@out/part8/candidate.mp4@out/part8.mp4@g' out/part8/verification/checks.json out/part8/verification/streams.json
python3 part8/plates.py --captions
python3 part8/captions_check.py
python3 part8/prepare.py record
