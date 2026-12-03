#!/bin/sh
# t100 handoff: copy the regenerated 1212-frame render to the project and verify.
#
# PREPARED, NOT RUN in t100 (no publish; nothing is written under /workspace).
# Usage: sh tmp/t100/handoff.sh [DEST]
set -eu
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
SRC="$ROOT/tmp/t100/proj/frames"
DEST=${1:-/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/frames}
MAN="$ROOT/tmp/t100/manifest.json"

test -f "$MAN" || { echo "HANDOFF fail missing manifest: $MAN" >&2; exit 1; }
test -d "$SRC" || { echo "HANDOFF fail missing source: $SRC" >&2; exit 1; }

echo "HANDOFF copy $SRC -> $DEST"
mkdir -p "$DEST"
cp -a "$SRC"/f_*.png "$SRC"/frames.json "$SRC"/render.json "$DEST"/

/workspace/venv/bin/python - "$MAN" "$DEST" <<'PY'
import hashlib, json, sys
from pathlib import Path

man = json.loads(Path(sys.argv[1]).read_text())
dest = Path(sys.argv[2])


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


names = sorted(p.name for p in dest.glob("f_*.png"))
expected = ["f_%05d.png" % i for i in range(1212)]
missing = [n for n in expected if n not in set(names)]
extra = [n for n in names if n not in set(expected)]
bad_size = [(f["name"], (dest / f["name"]).stat().st_size, f["bytes"])
            for f in man["files"]
            if (dest / f["name"]).is_file() and f["bytes"] != (dest / f["name"]).stat().st_size]
bad_sha = [(f["name"], sha256(dest / f["name"]), f["sha256"])
           for f in man["spot_sha"]
           if sha256(dest / f["name"]) != f["sha256"]]
total = sum((dest / n).stat().st_size for n in names)
ok = (not missing and not extra and not bad_size and not bad_sha
      and total == man["total_bytes"] and len(names) == man["count"])
print("HANDOFF verify count=%d missing=%d extra=%d bad_size=%d bad_sha=%d "
      "bytes=%d/%d %s"
      % (len(names), len(missing), len(extra), len(bad_size), len(bad_sha),
         total, man["total_bytes"], "ok" if ok else "FAIL"))
if not ok:
    print("  missing", missing[:5], "extra", extra[:5],
          "bad_size", bad_size[:3], "bad_sha", bad_sha[:3])
    raise SystemExit(1)
PY
echo "HANDOFF done $DEST"
