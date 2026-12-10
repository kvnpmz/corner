#!/usr/bin/env bash

set -euo pipefail
cd "$(dirname "$0")"
RAEA=/workspace/tools/raea-dist/raea/bin/raea

HSTYLE=short TUFTS=0 "$RAEA" blender run blend/hair.py blend/scalp.npz blend/hair.npz

(cd kit && HAIRMESH=../blend/hair.npz python3 hero.py lounge real)

"$RAEA" render edit.tsx -o out/raw.png --frame 0

python3 kit/finish6.py out/raw.png /tmp/lounge_fin.png 1 0.35 1
python3 kit/post.py /tmp/lounge_fin.png out/still.png 1
python3 kit/sheet.py
