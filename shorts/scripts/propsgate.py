#!/usr/bin/env python3
"""Check that shelf props named in visual_prompt reach spec.json and media/."""
import json, re, sys
from pathlib import Path

from frames import link_media

SHELF = Path("/workspace/assets/shelf/index.json")


def die(r):
    print("STEP fail propsgate " + r)
    sys.exit(1)


def main(proj: Path) -> int:
    spec_p = proj / "scene" / "spec.json"
    if not spec_p.exists():
        die("no scene/spec.json")
    if not SHELF.exists():
        die("no shelf index")
    link_media(proj, spec_p)
    spec = json.loads(spec_p.read_text())
    shelf = json.loads(SHELF.read_text())
    ids = {str(r.get("id", "")).lower() for r in shelf if r.get("ok", True)}
    bad, checked = [], 0
    for sc in spec.get("scenes") or []:
        named = set(re.findall(r"[a-z0-9_]+", str(sc.get("visual_prompt") or "").lower())) & ids
        got = {str(p.get("id", "")).lower() for p in (sc.get("props") or [])}
        for pid in sorted(named):
            checked += 1
            row = next((r for r in shelf if str(r.get("id", "")).lower() == pid), None)
            if pid not in got:
                bad.append("%s missing %s in spec props" % (sc.get("id"), pid))
                continue
            glb = str((row or {}).get("glb") or (row or {}).get("gltf") or "").split("/")[-1]
            if not glb or not (proj / "media" / pid / glb).is_file():
                bad.append("%s missing media/%s/%s" % (sc.get("id"), pid, glb))
    if bad:
        die("; ".join(bad[:4]))
    print("STEP ok propsgate %d prop checks" % checked)
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
