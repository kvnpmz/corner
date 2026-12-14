#!/usr/bin/env bash
set -euo pipefail
export PATH=/workspace/venv/bin:$PATH
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=part9/core:part9:part5/lib:part9/runtime
unset OLD_CAST LIGHT PALE LABEL
python3 -B part9/storage.py
mkdir -p out/part9/verification out/part9/comparisons audio/part9 media/cast_part9 part9/storyboard media/part9
for cmd in ffmpeg ffprobe python3; do command -v "$cmd" >/dev/null; done
if ! python3 -c 'import numpy,scipy,PIL,moderngl,glcontext' 2>/dev/null; then
  uv pip install --offline --target part9/core/lib --python "$(command -v python3)" -r part9/requirements.txt
  export PYTHONPATH="$PYTHONPATH:part9/core/lib"
fi
export PYTHONDONTWRITEBYTECODE=1
mode="${1:-review}"
shift || true
case "$mode" in
 voices|approve) exec python3 part9/cut.py "$mode";;

 verify) python3 part9/prepare.py verify; python3 part9/gates.py; python3 part9/captions_check.py; exec python3 part9/core/check.py part9 out/part9.mp4;;
 deliver) exec python3 part9/deliver.py "$@";;
 pack) exec python3 part9/package.py "$@";;
 review|workprint|preview|turn|clip|fit|prep|promote) ;;
 *) echo 'review | workprint | preview [frames] | clip first end | turn | fit | voices | approve | prep | promote | verify | pack out/name.zip | deliver' >&2; exit 2;;
esac
gate(){
 local file="out/part9/verification/$1.log"
 shift
 local checker=out/part9/checker/tools/video_check.py
 if [[ "$PWD" == /workspace/films/ps2/corner ]] && cmp -s "$checker" /workspace/tools/video_check.py; then checker=/workspace/tools/video_check.py; fi
 python3 "$checker" part9 --root "$PWD" --force "$@" | tee "$file"
 grep -q '^PASS part9 ' "$file"
}
if [[ $mode != promote ]]; then
if [[ "$mode" = review && -e out/part9.mp4 ]]; then echo "Keep approved Part 9 separate from candidate renders." >&2; exit 1; fi
python3 part9/prepare.py inputs
python3 part9/cut.py
python3 audio/mix_part9.py
case "$mode" in
 turn|clip|workprint) gate normal; gate deep --deep; python3 part9/gates.py;;
esac
case "$mode" in
 turn) exec python3 part9/turn.py;;
 preview) exec python3 part9/play.py "$@";;
 clip) test "$#" -eq 2; exec python3 part9/print.py out/part9/clip.mp4 360 0 "$@";;
 fit) exec python3 part9/fit.py;;
 prep) exit 0;;
 workprint)
  python3 part9/print.py out/part9/review.mp4 360 0
  exec python3 part9/core/check.py part9 out/part9/review.mp4 --draft --dest out/part9/review;;
esac
gate normal
gate deep --deep
python3 part9/gates.py
python3 part9/export.py
if [[ -x /workspace/tools/blender/current/blender ]]; then
 /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part9/validate_assets.py >out/part9/blender.log 2>&1
fi
rm -f out/part9/candidate.sha256
python3 part9/assemble.py
python3 part9/core/check.py part9 out/part9/candidate.mp4 --dest out/part9/candidate
sha256sum out/part9/candidate.mp4 >out/part9/candidate.sha256
exit 0
else
 test ! -e out/part9.mp4
 cmp out/part9/candidate.sha256 <(sha256sum out/part9/candidate.mp4)
 sha256sum -c out/part9/candidate.sha256
 python3 part9/core/check.py part9 out/part9/candidate.mp4 --dest out/part9/candidate
fi
cmp out/part9/candidate.sha256 <(sha256sum out/part9/candidate.mp4)
mv -n out/part9/candidate.mp4 out/part9.mp4
test ! -e out/part9/candidate.mp4
mv out/part9/candidate/contact_sheet.jpg out/part9/contact_sheet.jpg
mv out/part9/candidate/* out/part9/verification/
rmdir out/part9/candidate
sed -i 's@out/part9/candidate.mp4@out/part9.mp4@g' out/part9/verification/checks.json out/part9/verification/streams.json
python3 part9/plates.py --captions
python3 part9/captions_check.py
python3 part9/prepare.py record
