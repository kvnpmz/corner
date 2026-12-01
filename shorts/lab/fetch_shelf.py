#!/usr/bin/env python3
"""Fetch a small CC0 shelf from Poly Haven: one HDRI, a few ground textures."""
import json
import urllib.request
from pathlib import Path

A = Path("/workspace/assets")
ENV = A / "env"
TEX = A / "tex"
ENV.mkdir(parents=True, exist_ok=True)
TEX.mkdir(parents=True, exist_ok=True)

HDRIS = ["kloofendal_48d_partly_cloudy", "studio_small_08"]
MAPS = {"Diffuse": "diff", "nor_gl": "nor", "arm": "arm"}
TEXTURES = ["grass_medium_01", "dirt_floor_02", "concrete_wall_008", "rock_ground_02"]


UA = {'User-Agent': 'Mozilla/5.0 (compatible; shorts-shelf/1.0)'}


def open_url(url, timeout=30):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)


def get(url, dest: Path):
    if dest.exists() and dest.stat().st_size > 1000:
        return False
    with open_url(url) as r, open(dest, 'wb') as f:
        while True:
            chunk = r.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)
    return True


def files(asset):
    u = "https://api.polyhaven.com/files/" + asset
    try:
        with open_url(u, timeout=20) as r:
            return json.load(r)
    except Exception as e:
        print("miss", asset, e)
        return {}


for h in HDRIS:
    d = files(h)
    url = (((d.get("hdri") or {}).get("1k") or {}).get("hdr") or {}).get("url")
    if not url:
        continue
    dest = ENV / (h + "_1k.hdr")
    try:
        new = get(url, dest)
        print(("got  " if new else "have ") + dest.name, dest.stat().st_size)
    except Exception as e:
        print("fail", h, e)

for t in TEXTURES:
    d = files(t)
    if not d:
        continue
    out = TEX / t
    out.mkdir(parents=True, exist_ok=True)
    for key, tag in MAPS.items():
        node = ((d.get(key) or {}).get("1k") or {}).get("jpg") or {}
        url = node.get("url")
        if not url:
            continue
        dest = out / (t + "_" + tag + "_1k.jpg")
        try:
            new = get(url, dest)
            print(("got  " if new else "have ") + dest.name, dest.stat().st_size)
        except Exception as e:
            print("fail", t, tag, e)
