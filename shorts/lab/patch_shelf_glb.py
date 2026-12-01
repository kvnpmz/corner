import ast
from pathlib import Path

p = Path("/workspace/shorts/scripts/shelf.py")
s = p.read_text()

# --- convert to one .glb per asset, and do not ship a broken model silently ---
helper = '''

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
'''

anchor = '''def tags_for(info, aid):'''
assert s.count(anchor) == 1
s = s.replace(anchor, helper.strip("\n") + "\n\n\n" + anchor, 1)

# fetch_one: build the glb and record the flags
old = '''    size, tris = bbox(out / name)
    row = {
        "id": aid,
        "name": info.get("name") or aid,
        "gltf": str((out / name).relative_to(SHELF)),'''
new = '''    size, tris = bbox(out / name)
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
        "ok": bool(glb_rel) and valid(size, tris),'''
assert s.count(old) == 1
s = s.replace(old, new, 1)

ast.parse(s)
p.write_text(s)
print("shelf.py: glb + validation")
