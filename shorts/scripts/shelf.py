#!/usr/bin/env python3
"""CC0 asset shelf: fetch models from Poly Haven into assets/shelf, one folder each.

  shelf.py fetch --want chair,table,plant --limit 8
  shelf.py fetch --id ArmChair_01 Barrel_01
  shelf.py find "chair,wood"
  shelf.py index            # rebuild index.json from the folders

Every asset folder holds the glTF, its textures, meta.json (real size, tags, licence)
and LICENCE.txt. index.json is one row per asset and is what the agents search.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

SHELF = Path("/workspace/assets/shelf")
API = "https://api.polyhaven.com"
UA = {"User-Agent": "Mozilla/5.0 (compatible; shorts-shelf/1.0)"}


def die(r):
    print("STEP fail shelf " + r)
    sys.exit(1)


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def get_file(url, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return False
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read()
    dest.write_bytes(data)
    return True


def bbox(gltf_path: Path):
    """Real size in metres from the POSITION accessors (glTF is metres)."""
    g = json.loads(gltf_path.read_text())
    lo = [1e9] * 3
    hi = [-1e9] * 3
    tris = 0
    for mesh in g.get("meshes") or []:
        for prim in mesh.get("primitives") or []:
            acc = prim.get("attributes", {}).get("POSITION")
            if acc is None:
                continue
            a = g["accessors"][acc]
            mn, mx = a.get("min"), a.get("max")
            if mn and mx:
                for i in range(3):
                    lo[i] = min(lo[i], float(mn[i]))
                    hi[i] = max(hi[i], float(mx[i]))
            idx = prim.get("indices")
            if idx is not None:
                tris += int(g["accessors"][idx].get("count", 0)) // 3
    if lo[0] > 1e8:
        return None, tris
    return [round(hi[i] - lo[i], 3) for i in range(3)], tris


def to_glb(folder: Path, gltf: Path) -> Path:
    """One .glb with buffers and pictures inside: what raea's <Model> likes best."""
    import os
    import pygltflib
    glb = folder / (folder.name + ".glb")
    if glb.exists() and glb.stat().st_size > 0:
        return glb
    cwd = os.getcwd()
    try:
        os.chdir(folder)
        g = pygltflib.GLTF2().load(gltf.name)
        g.convert_images(pygltflib.ImageFormat.DATAURI)
        g.convert_buffers(pygltflib.BufferFormat.BINARYBLOB)
        g.save_binary(glb.name)
    finally:
        os.chdir(cwd)
    return glb


def valid(size, tris):
    """A usable prop: has triangles and a believable size in metres."""
    if not tris or not size:
        return False
    big = max(size)
    small = min(size)
    return 0.01 <= small and big <= 25.0


def tags_for(info, aid):
    t = set()
    for c in info.get("categories") or []:
        if not str(c).startswith("collection:"):
            t.add(str(c).lower())
    for w in re.findall(r"[a-z0-9]+", (info.get("name") or aid).lower()):
        if len(w) > 2:
            t.add(w)
    return sorted(t)


def fetch_one(aid: str) -> dict:
    info = get_json("%s/info/%s" % (API, aid))
    files = get_json("%s/files/%s" % (API, aid))
    node = ((files.get("gltf") or {}).get("1k") or {}).get("gltf")
    if not node:
        die("%s has no 1k glTF" % aid)
    out = SHELF / aid
    out.mkdir(parents=True, exist_ok=True)
    main = node.get("url")
    if not main:
        die("%s glTF has no url" % aid)
    name = Path(main).name
    get_file(main, out / name)
    for rel, meta in (node.get("include") or {}).items():
        get_file(meta["url"], out / rel)
    size, tris = bbox(out / name)
    try:
        glb = to_glb(out, out / name)
        glb_rel = str(glb.relative_to(SHELF))
    except Exception as e:
        glb_rel = ""
        print("  (no glb for %s: %s)" % (aid, e))
    row = {
        "id": aid,
        "name": info.get("name") or aid,
        "gltf": str((out / name).relative_to(SHELF)),
        "glb": glb_rel,
        "ok": bool(glb_rel) and valid(size, tris),
        "tags": tags_for(info, aid),
        "size_m": size,
        "triangles": tris,
        "licence": "CC0-1.0",
        "source": "polyhaven",
        "url": "https://polyhaven.com/a/" + aid,
    }
    (out / "meta.json").write_text(json.dumps(row, indent=1))
    (out / "LICENCE.txt").write_text(
        "CC0 1.0 Universal (public domain dedication)\n"
        "Source: https://polyhaven.com/a/%s\n" % aid)
    return row


def rebuild_index():
    rows = []
    for meta in sorted(SHELF.glob("*/meta.json")):
        try:
            rows.append(json.loads(meta.read_text()))
        except Exception:
            pass
    (SHELF / "index.json").write_text(json.dumps(rows, indent=1))
    return rows


def cmd_fetch(a):
    want = []
    ids = []
    limit = 40
    if "--limit" in a:
        limit = int(a[a.index("--limit") + 1])
    if "--want" in a:
        want = [w.strip().lower() for w in a[a.index("--want") + 1].split(",") if w.strip()]
    if "--id" in a:
        ids = [w.strip() for w in a[a.index("--id") + 1].split(",") if w.strip()]
    if not ids:
        if not want:
            die("give --want tags or --id names")
        cat = get_json(API + "/assets?t=models")
        scored = []
        for aid, info in cat.items():
            hay = " ".join([aid.lower(), (info.get("name") or "").lower(),
                            " ".join(str(c).lower() for c in info.get("categories") or [])])
            score = sum(1 for w in want if w in hay)
            if score:
                scored.append((score, aid))
        scored.sort(key=lambda x: (-x[0], x[1]))
        ids = [aid for _, aid in scored[:limit]]
    print("wanted %d: %s" % (len(ids), ", ".join(ids[:12]) + (" ..." if len(ids) > 12 else "")))
    rows = []
    for aid in ids:
        try:
            row = fetch_one(aid)
            rows.append(row)
            print("got  %-24s %-10s %7d tris  %s"
                  % (aid, "x".join(str(v) for v in (row["size_m"] or [0, 0, 0])),
                     row["triangles"], ",".join(row["tags"][:4])))
        except Exception as e:
            print("miss %-24s %s" % (aid, e))
    allrows = rebuild_index()
    print("shelf %d assets -> %s" % (len(allrows), SHELF / "index.json"))
    return 0


def cmd_find(a):
    q = " ".join(a[1:]).lower() if len(a) > 1 else ""
    rows = rebuild_index()
    hits = [r for r in rows if not q or any(w in " ".join(r["tags"]) for w in q.split())]
    for r in hits:
        print("%-26s %-10s %s" % (r["id"], "x".join(str(v) for v in (r["size_m"] or [0, 0, 0])),
                                  r["gltf"]))
    print("%d of %d match %r" % (len(hits), len(rows), q))
    return 0


def main() -> int:
    SHELF.mkdir(parents=True, exist_ok=True)
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 2
    if a[0] == "fetch":
        return cmd_fetch(a)
    if a[0] == "find":
        return cmd_find(a)
    if a[0] == "index":
        rows = rebuild_index()
        print("STEP ok shelf index %d assets" % len(rows))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
