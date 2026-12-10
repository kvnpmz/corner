#!/usr/bin/env bash

set -euo pipefail
cd "$(dirname "$0")"
RAEA=/workspace/tools/raea-dist/raea/bin/raea

export SKINMUL="0.92,0.84,0.76"
export SKINSAT="1.0"
export HAIRCOL="#3a2c20"
export TEECOL="#3a3a3f"
export PRINTMUL="1.0"

for p in sit_car stand_door; do
  (cd kit && HAIRMESH=../blend/hair.npz python3 hero.py "$p" real)
  "$RAEA" render "pose_$p.tsx" -o "out/pose_$p.png" --frame 0
done
