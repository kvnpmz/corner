#!/usr/bin/env bash
# Bake the posed characters with the approved look (look.env). Poses: sit_car stand_door sit_booth stand_booth
set -euo pipefail
cd "$(dirname "$0")"
source ./look.env
for p in ${POSES_TO_BUILD:-sit_booth stand_booth}; do
  (cd kit && HAIRMESH=../blend/hair.npz python3 hero.py "$p" real)
done
