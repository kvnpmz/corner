#!/usr/bin/env bash
# Copy the baked Part 3 poses into media/part3. Destiny is built at Marv's eye height (BODYSCALE) and
# scaled back down here by 0.92 about her feet so she stands a little shorter than the men.
set -euo pipefail
cd "$(dirname "$0")/.."
O=media/part3; C=characters
for c in marv gus; do for p in sit_booth stand_booth; do cp $C/$c/media/hero_$p.glb $O/${c}_$p.glb; done; done
cp $C/gus/media/hero_sit_booth_x1.glb $O/extra1_sit_booth.glb
cp $C/marv/media/hero_sit_booth_x2.glb $O/extra2_sit_booth.glb
python3 -W ignore - <<'PY'
import trimesh, numpy as np
for src, dst in (("characters/destiny/media/hero_stand_booth.glb", "media/part3/destiny_stand_booth.glb"),
                 ("characters/destiny/media/hero_sit_booth.glb", "media/part3/destiny_sit_booth.glb"),
                 ("characters/destiny/media/hero_stand_booth_x3.glb", "media/part3/dancer_stand_booth.glb")):
    s = trimesh.load(src)
    lo = s.bounds[0][1]
    T = np.eye(4); T[:3, :3] *= 0.92; T[1, 3] = lo * (1 - 0.92)   # scale about the lowest point
    s.apply_transform(T); s.export(dst)
    print(dst, np.round(s.bounds, 3).tolist())
PY
