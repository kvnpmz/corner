#!/usr/bin/env bash
# Final clip: 150 frames (5.0 s @ 30 fps) rendered at 75% (540x960), 20 spp
# + OIDN, graded and Lanczos-upscaled to 720x1280 by post.py, then encoded.
#
#   prep (once):  python prep_props_tex.py; python prep_marv_tex.py
#                 blender -b -P probe/neckline_field.py -- marvtex/neck_field.npz
#                 python prep_cloth_tex.py
set -euo pipefail
cd "$(dirname "$0")"
export BLENDER_MEM_WAIT_SECS=${BLENDER_MEM_WAIT_SECS:-3600}
mkdir -p seq_final png_final
/workspace/tools/blender/current/blender -b --factory-startup -P build_diner.py -- \
  --anim --spp 20 --pct 75 --out seq_final/f_ "$@"
/workspace/venv/bin/python post.py --seq seq_final png_final
./encode.sh png_final ../final/opus55_diner
