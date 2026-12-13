#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p audio/part5 audio/vo/part5 out/part5/verification out/part5/comparisons media/cast_part5 part5/evidence part5/storyboard
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=part5/lib:part5
unset PALE LIGHT LABEL
if ! python -c 'import moderngl,glcontext,numpy,scipy,PIL' 2>/dev/null; then
  uv pip install --target part5/lib --python "$(command -v python)" -r part5/requirements.txt
fi
exec > >(tee out/part5/build.log) 2>&1
python part5/cut.py gen
python part5/cut.py
python audio/mix_part5.py
python part5/print.py out/part5.mp4 720 4
python part5/export.py
python part5/review.py out/part5.mp4 master
python part5/verify.py
python part5/compare.py
python part5/handoffs.py
if [[ -x /workspace/tools/blender/current/blender ]]; then
  /workspace/tools/blender/current/blender -b --factory-startup --python-exit-code 1 --python part5/validate_assets.py > out/part5/verification/blender.log 2>&1
fi
