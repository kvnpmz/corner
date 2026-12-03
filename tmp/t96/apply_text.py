import json
from pathlib import Path
P = Path("shorts/projects/2026-12-01/008-blue-soldier-hunts")
TEXT = [
 ("c01", "everyone goes down into a bunker like this one, single file."),
 ("c02", "inside"),
 ("c03", "the enemy is inside, way in, down below."),
 ("c04", "the steps."),
 ("c05", "so you creep down, rifle pointed right at the door."),
 ("c06", "inside the door, nothing."),
 ("c07", "he's inside this little slit, aimed right down the stairs. you can't see him from here, but he sees every single step you take."),
 ("c08", "two metres of concrete, and he can wait all day."),
 ("c09", "so"),
 ("c10", "you get in from the top. that's the way."),
 ("c11", "you don't take the steps, you climb onto the roof."),
 ("c12", "that slit only looks down the stairs, so it can't see you up here on the roof at all."),
 ("c13", "right"),
 ("c14", "so he dies on the steps, and the bunker goes quiet"),
]
SPEED = {"c09": 1.55, "c13": 1.55}
MUTE = {"c02"}

# project.yaml: replace the Nth "  text: " line
lines = (P / "project.yaml").read_text().splitlines(keepends=True)
idx = [i for i, l in enumerate(lines) if l.startswith("  text: ")]
assert len(idx) == len(TEXT), (len(idx), len(TEXT))
for i, (cid, text) in zip(idx, TEXT):
    lines[i] = "  text: " + text + "\n"
(P / "project.yaml").write_text("".join(lines))

# story.json: text + uniformly spread words (same formula as compile.py)
story = json.loads((P / "story.json").read_text())
byid = {cid: text for cid, text in TEXT}
for sc in story["scenes"]:
    text = byid[sc["id"]]
    sc["text"] = text
    start, d = float(sc["start"]), float(sc["dur"])
    w = text.split()
    sc["words"] = [{"word": x,
                    "start": round(start + d * j / max(len(w), 1), 3),
                    "end": round(start + d * (j + 1) / max(len(w), 1), 3)}
                   for j, x in enumerate(w)]
(P / "story.json").write_text(json.dumps(story, indent=1))

# clauses.json: text only, keep id/scene/shot/ref bounds; add mute/speed
cl = json.loads((P / "clauses.json").read_text())
for c in cl["clauses"]:
    c["text"] = byid[c["id"]]
    if c["id"] in SPEED:
        c["speed"] = SPEED[c["id"]]
    if c["id"] in MUTE:
        c["mute"] = True
(P / "clauses.json").write_text(json.dumps(cl, indent=1))
print("done", len(TEXT))
