import json
from pathlib import Path

D = Path("/workspace/shorts/projects/2026-12-01/900-t2-raea")
story = json.loads((D / "story.json").read_text())
look = json.loads((D / "look.json").read_text())

# ship resolution
look["format"].update({"width": 720, "height": 1280, "fps": 30})
look["v2"] = True
look["res"] = "hd"
(D / "look.json").write_text(json.dumps(look, indent=1))

SHELF = json.loads(Path("/workspace/assets/shelf/index.json").read_text())
byid = {r["id"]: r for r in SHELF}


def prop(pid, at, height=None):
    r = byid[pid]
    d = {"id": r["id"], "glb": r["glb"], "size_m": r["size_m"],
         "tags": r.get("tags") or [], "licence": r.get("licence"), "at": at}
    if height:
        d["height"] = height
    return d


SHOTS = ["product", "macro", "top", "orbit", "macro", "top", "product", "macro"]
MARKS = [
    [{"kind": "ring", "at": [0.0, 0.0], "r": 0.5}],
    [{"kind": "ring", "at": [0.0, 0.0], "r": 0.22}],
    [{"kind": "bar", "from": [-0.7, 0.9], "to": [0.7, 0.9]}],
    [],
    [{"kind": "arrow", "from": [0.5, 0.05, 0.0], "to": [0.5, 1.1, 0.0]}],
    [{"kind": "bar", "from": [-0.9, 0.8], "to": [0.9, 0.8]}],
    [{"kind": "ring", "at": [0.35, 0.0], "r": 0.3}],
    [{"kind": "disc", "at": [0.0, 0.0], "r": 0.25}],
]

scenes = []
for i, sc in enumerate(story["scenes"]):
    t0, t1 = float(sc["start"]), float(sc["start"]) + float(sc["dur"])
    scenes.append({
        "id": sc["id"], "t0": round(t0, 3), "t1": round(t1, 3),
        "shot": SHOTS[i],
        "text": sc["text"],
        "words": [{"word": w["word"], "start": w["start"], "end": w["end"]}
                  for w in sc.get("words") or []],
        "props": [prop("potted_plant_01", [0.0, 0.0]),
                  prop("wooden_crate_01", [0.0, -0.75])],
        "marks": MARKS[i],
    })

spec = {
    "id": "900-t2-raea",
    "format": {"width": 720, "height": 1280, "fps": 30, "dur": round(float(story["dur"]), 3)},
    "rig": "studio",
    "kicker": "T2 PICTURE LANE",
    "watermark": "@studio",
    "scenes": scenes,
}
(D / "scene").mkdir(exist_ok=True)
(D / "scene" / "spec.json").write_text(json.dumps(spec, indent=1))
print("spec scenes=%d dur=%.3f" % (len(scenes), spec["format"]["dur"]))
