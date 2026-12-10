#!/usr/bin/env bash

set -euo pipefail
cd "$(dirname "$0")"
RAEA=/workspace/tools/raea-dist/raea/bin/raea

export SKINMUL="0.80,0.68,0.60"
export SKINSAT="0.45"
export HAIRCOL="#b98a3f"
export TEECOL="#e9e6de"
export PRINTMUL="0.20"

for p in sit_car stand_door; do
  (cd kit && HAIRMESH=../blend/hair.npz python3 hero.py "$p" real)
  "$RAEA" render "pose_$p.tsx" -o "out/pose_$p.png" --frame 0
done
