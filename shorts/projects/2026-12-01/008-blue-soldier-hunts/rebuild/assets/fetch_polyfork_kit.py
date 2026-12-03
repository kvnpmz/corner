#!/usr/bin/env python3
"""Fetch the 60 free GLB parts of the PolyFork world-war-ii kit.

Reproducible, offline-catalog-free step: the part list comes from the recorded
MCP get_kit response (source_meta/kit_world-war-ii-ba2289_parsed.json).  Only
curl is used; no Python HTTP stack, no installs.  Re-running is idempotent and
writes a stable sha256 index so the Blender assembly step is deterministic.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = "world-war-ii-ba2289"
META = HERE / "source_meta" / f"kit_{KIT}_parsed.json"
PARTS = HERE / "kit_parts"
INDEX = HERE / "source_meta" / "kit_parts_sha256.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    kit = json.loads(META.read_text())
    parts = sorted(kit["parts"], key=lambda p: p["id"])
    assert len(parts) == 60, f"expected 60 kit parts, got {len(parts)}"
    PARTS.mkdir(parents=True, exist_ok=True)
    old = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    index: dict[str, dict[str, object]] = {}
    for i, part in enumerate(parts, 1):
        aid = part["id"]
        url = f"https://polyfork.dev/cdn/{aid}.glb"
        path = PARTS / f"{aid}.glb"
        want = old.get(aid, {}).get("sha256")
        if path.exists() and (want is None or sha256(path) == want):
            digest = sha256(path)
        else:
            cmd = ["curl", "-fsSL", "--max-time", "60", "-o", str(path), url]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"FAIL {aid}: exit={result.returncode} {result.stderr.strip()}", file=sys.stderr)
                return result.returncode
            digest = sha256(path)
        size = path.stat().st_size
        if size < 1000:
            print(f"FAIL {aid}: suspiciously small GLB ({size} bytes)", file=sys.stderr)
            return 1
        index[aid] = {
            "sha256": digest,
            "bytes": size,
            "triangles_api": part.get("triangles"),
            "url": url,
            "placements_composed": part.get("n", 0),
        }
        print(f"{i:02d}/60 {aid} bytes={size} sha256={digest}")
    INDEX.write_text(json.dumps(index, indent=2, sort_keys=True) + "\n")
    print(f"OK 60/60 parts; index={INDEX.relative_to(HERE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
