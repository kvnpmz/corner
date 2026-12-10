#!/usr/bin/env bash
# Destiny: female scalp -> long hair -> posed glbs (sit_booth, stand_booth) -> turnaround renders.
set -euo pipefail
cd "$(dirname "$0")"
RAEA=/workspace/tools/raea-dist/raea/bin/raea
source ./look.env
(cd kit && SCALP=../blend/scalp.npz python3 hero.py rest real)
"$RAEA" blender run blend/hair.py blend/scalp.npz blend/hair.npz
for p in ${POSES_TO_BUILD:-stand_booth sit_booth}; do
  (cd kit && HAIRMESH=../blend/hair.npz python3 hero.py "$p" real)
done
