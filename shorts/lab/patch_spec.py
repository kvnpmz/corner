import ast
from pathlib import Path

# 1. frames.py: copy the house kit into the project before a raea render
p = Path("/workspace/shorts/scripts/frames.py")
s = p.read_text()
old = '''    cmd = [RAA_BIN, "render", str(comp), "-o", str(raw),'''
new = '''    kit_src = Path("/workspace/shorts/kit")
    kit_dst = proj / "scene" / "kit"
    if kit_src.exists():
        shutil.rmtree(kit_dst, ignore_errors=True)
        shutil.copytree(kit_src, kit_dst)
    cmd = [RAA_BIN, "render", str(comp), "-o", str(raw),'''
assert s.count(old) == 1
s = s.replace(old, new, 1)
if "import shutil" not in s:
    s = s.replace("import json, os, subprocess, sys, time, urllib.request",
                  "import json, os, shutil, subprocess, sys, time, urllib.request", 1)
ast.parse(s)
p.write_text(s)
print("frames.py: kit copy")

# 2. compile.py: write scene/spec.json (the shot plan c reads)
q = Path("/workspace/shorts/scripts/compile.py")
t = q.read_text()
old2 = '''    (proj / "look.json").write_text(json.dumps(look, indent=1))'''
new2 = '''    spec = {
        "id": pid,
        "format": {"width": fmt["width"], "height": fmt["height"],
                   "fps": fmt["fps"], "dur": round(t, 3)},
        "look": {"runtime": profile, "res": profile_res},
        "scenes": [
            {"id": sc["id"], "t0": sc["start"], "t1": round(sc["start"] + sc["dur"], 3),
             "shot": sc.get("shot"), "text": sc.get("text"),
             "visual_prompt": sc.get("visual_prompt"),
             "props": (p.get("props") or []), "marks": sc.get("marks") or [],
             "camera": sc.get("cam") or {},
             "words": [{"word": w["word"], "start": w["start"], "end": w["end"]}
                       for w in sc.get("words") or []]}
            for sc in story],
    }
    (proj / "scene").mkdir(exist_ok=True)
    (proj / "scene" / "spec.json").write_text(json.dumps(spec, indent=1))
    (proj / "look.json").write_text(json.dumps(look, indent=1))'''
assert t.count(old2) == 1
t = t.replace(old2, new2, 1)
ast.parse(t)
q.write_text(t)
print("compile.py: scene/spec.json")
