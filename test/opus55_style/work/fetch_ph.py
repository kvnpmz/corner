"""Download CC0 Poly Haven assets (textures: diffuse/rough/normal 1k jpg;
models: glTF 1k with its includes) into DEST/<id>/.

usage: python -I fetch_ph.py DEST tex:ID [tex:ID ...] model:ID [...]
"""
import json
import os
import sys
import urllib.request

UA = {"User-Agent": "asset-fetch/1.0"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = get(url)
    with open(path, "wb") as f:
        f.write(data)


def fetch_texture(dest, aid, res="1k"):
    files = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
    out = os.path.join(dest, aid)
    got = []
    for key in ("Diffuse", "Rough", "nor_gl", "AO"):
        if key in files and res in files[key]:
            fmt = "jpg" if "jpg" in files[key][res] else next(iter(files[key][res]))
            url = files[key][res][fmt]["url"]
            p = os.path.join(out, f"{key}.{fmt}")
            save(url, p)
            got.append(key)
    return got


def fetch_model(dest, aid, res="1k"):
    files = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
    g = files["gltf"][res]["gltf"]
    out = os.path.join(dest, aid)
    save(g["url"], os.path.join(out, os.path.basename(g["url"])))
    for rel, meta in g.get("include", {}).items():
        save(meta["url"], os.path.join(out, rel))
    return os.path.basename(g["url"])


def main():
    dest = sys.argv[1]
    for spec in sys.argv[2:]:
        kind, aid = spec.split(":", 1)
        try:
            if kind == "tex":
                print(aid, fetch_texture(dest, aid))
            else:
                print(aid, fetch_model(dest, aid))
        except Exception as e:  # keep going on one bad asset
            print(aid, "FAILED", e)


if __name__ == "__main__":
    main()
