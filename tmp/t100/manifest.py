#!/usr/bin/env python3
"""Build the worktree-local handoff manifest for the regenerated 1212-frame render.

Writes tmp/t100/manifest.json with the exact frame directory, count, per-file
size, total bytes, sha256 spot checks (first/last, every 100th) and the pinned
build identity (renderer / GLB / params / scene / lookHash).  Spot checksums are
enough to prove a copied tree matches; pass --full-sha for every frame.

Usage: python tmp/t100/manifest.py [--full-sha]
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJ = ROOT / "tmp" / "t100" / "proj"
FRAMES = PROJ / "frames"
OUT = ROOT / "tmp" / "t100" / "manifest.json"
TOTAL = 1212
SIZE = (720, 1280)

PIN = {
    "renderer": "shorts/scripts/blender_render.py",
    "renderer_sha256": "55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94",
    "glb": "shorts/kit3d/out/soldier.glb",
    "glb_sha256": "715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a",
    "glb_bytes": 1529552,
    "params": "tmp/t93/params_t93.json",
    "params_sha256": "080cc1b8456f7ea23801310b08e3159548bf63a50bea2a4ac19fc22c58b59737",
    "scene": "tmp/t100/proj/scene/blender.json",
    "scene_sha256": "0b22a8eed28da22445fee400c4234a64d3edf3e7593d0358b8d6a89548010e36",
    "lookHash": "t94-7f47066812ad7b7bf28f8cd4",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    full = "--full-sha" in sys.argv
    pngs = sorted(FRAMES.glob("f_*.png"))
    names = [p.name for p in pngs]
    expected = ["f_%05d.png" % i for i in range(TOTAL)]
    missing = [n for n in expected if n not in set(names)]
    extra = [n for n in names if n not in set(expected)]
    spot = sorted({0, 1, TOTAL - 1} | {i for i in range(0, TOTAL, 100)})
    files = []
    for i, p in enumerate(pngs):
        row = {"name": p.name, "bytes": p.stat().st_size}
        if full or i in spot:
            row["sha256"] = sha256(p)
        files.append(row)

    # Canvas check on a few frames (no manifest without 720x1280).
    from PIL import Image

    sizes = [Image.open(str(FRAMES / expected[i])).size
             for i in (0, TOTAL // 2, TOTAL - 1)
             if (FRAMES / expected[i]).is_file()]

    # Blender writes Date/RenderTime tEXt chunks into every PNG, so file bytes
    # differ between runs even when the picture is identical.  Decoded RGB
    # pixel hashes are the run-independent identity, recorded for the spot set.
    import cv2

    for row in files:
        if "sha256" in row:
            im = cv2.imread(str(FRAMES / row["name"]), cv2.IMREAD_COLOR)
            row["pixel_sha256"] = hashlib.sha256(im.tobytes()).hexdigest()
    bad_sizes = [(i, s) for i, s in zip((0, TOTAL // 2, TOTAL - 1), sizes)
                 if s != SIZE]

    stamp = {}
    stamp_p = FRAMES / "frames.json"
    if stamp_p.is_file():
        stamp = json.loads(stamp_p.read_text())
    cp = {}
    cp_p = FRAMES / "render.json"
    if cp_p.is_file():
        cp = json.loads(cp_p.read_text())

    manifest = {
        "path": str(FRAMES),
        "count": len(pngs),
        "expected": TOTAL,
        "missing": missing[:20],
        "extra": extra[:20],
        "total_bytes": sum(p.stat().st_size for p in pngs),
        "naming": "f_%05d.png",
        "size": "%dx%d" % SIZE,
        "fps": 30,
        "canvas_check": ["%dx%d" % s for s in sizes],
        "spot_sha_every": 100,
        "spot_sha": [f for i, f in enumerate(files) if "sha256" in f],
        "files": files,
        "pinned": PIN,
        "frames_stamp": stamp,
        "checkpoint": cp,
    }
    OUT.write_text(json.dumps(manifest, indent=1))
    ok = (not missing and not extra and not bad_sizes
          and stamp.get("lookHash") == PIN["lookHash"]
          and stamp.get("count") == TOTAL)
    print("MANIFEST count=%d expected=%d missing=%d extra=%d bytes=%d path=%s"
          % (len(pngs), TOTAL, len(missing), len(extra),
             manifest["total_bytes"], FRAMES))
    print("MANIFEST canvas=%s lookHash=%s ok=%s"
          % (manifest["canvas_check"], stamp.get("lookHash"), ok))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
