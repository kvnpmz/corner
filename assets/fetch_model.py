#!/usr/bin/env python3
"""Download CC0 models from Poly Haven as glTF into /workspace/assets/<id>/.

Usage: python3 assets/fetch_model.py ArmChair_01 potted_plant_04
Find ids with: curl -s -A 'goose/1.0' 'https://api.polyhaven.com/assets?t=models'
Resolution: 1k (small, fast). Edit RES for 2k or 4k.
"""
import json
import pathlib
import sys
import urllib.request

UA = {"User-Agent": "goose-demo/1.0"}
RES = "1k"
ROOT = pathlib.Path("/workspace/assets")


def get(url: str) -> bytes:
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


def fetch(asset_id: str) -> None:
    files = json.loads(get(f"https://api.polyhaven.com/files/{asset_id}"))
    node = files.get("gltf", {}).get(RES, {}).get("gltf")
    if not node:
        print(asset_id, "no gltf at", RES)
        return
    out_dir = ROOT / asset_id
    out_dir.mkdir(parents=True, exist_ok=True)
    for rel, meta in node.get("include", {}).items():
        dest = out_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            dest.write_bytes(get(meta["url"]))
    target = out_dir / f"{asset_id}.gltf"
    target.write_bytes(get(node["url"]))
    size = sum(f.stat().st_size for f in out_dir.rglob("*")) / 1e6
    print(asset_id, "ok", round(size, 2), "MB", "->", target)


if __name__ == "__main__":
    for a in (sys.argv[1:] or ["ArmChair_01"]):
        fetch(a)
