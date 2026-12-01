import ast
from pathlib import Path

q = Path("/workspace/shorts/scripts/compile.py")
t = q.read_text()

# resolve props from the shelf index when building the spec
old = '''    spec = {
        "id": pid,'''
new = '''    shelf_rows = {}
    shelf_index = ROOT.parent / "assets" / "shelf" / "index.json"
    if shelf_index.exists():
        try:
            for row in json.loads(shelf_index.read_text()):
                if row.get("ok", True):
                    shelf_rows[row["id"]] = row
                    for tag in row.get("tags") or []:
                        shelf_rows.setdefault("tag:" + tag, row)
        except Exception:
            shelf_rows = {}

    def resolve_prop(entry):
        """A project.yaml prop (id, tag or dict) -> a spec prop with real size."""
        if isinstance(entry, str):
            pid, at = entry, [0, 0]
        elif isinstance(entry, dict):
            pid = entry.get("id") or entry.get("tag") or entry.get("name")
            at = entry.get("at") or [0, 0]
        else:
            return None
        row = shelf_rows.get(pid) or shelf_rows.get("tag:" + str(pid).lower())
        if not row:
            return None
        return {"id": row["id"], "glb": row.get("glb") or row.get("gltf"),
                "size_m": row.get("size_m"), "tags": row.get("tags") or [],
                "licence": row.get("licence"), "at": at,
                "height": (entry or {}).get("height") if isinstance(entry, dict) else None,
                "yaw": (entry or {}).get("yaw") if isinstance(entry, dict) else None}

    def scene_props(sc):
        raw = sc.get("props") or p.get("props") or []
        out = []
        for e in raw:
            r = resolve_prop(e)
            if r:
                out.append(r)
            else:
                print("STEP warn compile prop not on the shelf: %s" % (e,))
        return out

    spec = {
        "id": pid,'''
assert t.count(old) == 1
t = t.replace(old, new, 1)

old2 = '''             "props": (p.get("props") or []), "marks": sc.get("marks") or [],'''
new2 = '''             "props": scene_props(sc), "marks": sc.get("marks") or [],'''
assert t.count(old2) == 1
t = t.replace(old2, new2, 1)

# the film also needs the house fields at the top
old3 = '''        "look": {"runtime": profile, "res": profile_res},'''
new3 = '''        "look": {"runtime": profile, "res": profile_res},
        "rig": p.get("rig") or "studio",
        "kicker": p.get("kicker") or ("SHORT " + pid.split("-")[0]),
        "watermark": p.get("watermark") or "",'''
assert t.count(old3) == 1
t = t.replace(old3, new3, 1)

ast.parse(t)
q.write_text(t)
print("compile.py: spec props resolved from the shelf")
