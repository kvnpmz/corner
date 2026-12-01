#!/usr/bin/env bash
# new.sh <name> [3d|2d]  — scaffold a project from a template.
# Creates /workspace/vidkit/projects/<name>/ with script.json, theme.json,
# scene.js, index.html. Then edit script.json + scene.js and run build.sh.
set -euo pipefail
NAME="${1:?usage: new.sh <project-name> [3d|2d]}"
KIND="${2:-3d}"
DEST="/workspace/vidkit/projects/$NAME"
[ -e "$DEST" ] && { echo "$DEST exists"; exit 1; }
mkdir -p "$DEST"
cp "/workspace/vidkit/templates/$KIND/index.html" "$DEST/"
cp "/workspace/vidkit/templates/$KIND/scene.js" "$DEST/"
cp "/workspace/vidkit/templates/$KIND/theme.json" "$DEST/"
/workspace/venv/bin/python - "$KIND" "$NAME" "$DEST" <<'PY'
import json, sys
kind, name, dest = sys.argv[1], sys.argv[2], sys.argv[3]
s = json.load(open(f"/workspace/vidkit/templates/{kind}/script.json"))
s["slug"] = name
json.dump(s, open(f"{dest}/script.json", "w"), indent=1)
print(f"scaffolded {dest} ({kind})")
PY
cat <<EOF

next:
  1. edit $DEST/script.json   — narration, caption cards, labels, readout
  2. edit $DEST/scene.js      — the subject (geometry, cameras/2d draw, presence)
  3. /workspace/vidkit/engine/build.sh $DEST --still   # stills + fast gates, ~30 s
  4. /workspace/vidkit/engine/build.sh $DEST           # full render + all gates
EOF
