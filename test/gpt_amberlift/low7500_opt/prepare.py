"""Extract a small, portable CC0 head and surface library from the workspace."""

from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

out = Path("data")
root = Path("/workspace/tools")
mh = root / "makehuman/makehuman/data"
p = []
uv = []
groups = defaultdict(list)
for s in (mh / "3dobjs/base.obj").read_text().splitlines():
    a = s.split()
    if not a:
        continue
    if a[0] == "v":
        p.append([float(z) for z in a[1:4]])
    if a[0] == "vt":
        uv.append([float(z) for z in a[1:3]])
    if a[0] == "g":
        g = a[1]
    if a[0] == "f":
        groups[g].append([[int(z) - 1 for z in t.split("/")[:2]] for t in a[1:]])
p = np.array(p)
uv = np.array(uv)


def morph(name):
    m = np.zeros_like(p)
    d = np.loadtxt(mh / "targets" / (name + ".target"))
    m[d[:, 0].astype(int)] = d[:, 1:4]
    return m


for name, f in [
    ("macrodetails/caucasian-male-young", 0.73),
    ("macrodetails/caucasian-male-old", 0.17),
    ("macrodetails/asian-male-young", 0.1),
    ("head/head-square", 0.44),
    ("chin/chin-width-incr", 0.45),
    ("head/head-age-incr", 0.2),
    ("chin/chin-prominent-incr", 0.3),
    ("macrodetails/universal-male-young-maxmuscle-averageweight", 0.34),
]:
    p += f * morph(name)


def expr(*a):
    return sum(morph("expression/units/caucasian/" + n) for n in a)


blink = expr("eye-left-closure", "eye-right-closure")
smile = expr("mouth-corner-puller")
brow = expr("eyebrows-left-up", "eyebrows-right-up")
q = np.array(groups["body"])
eyes = np.array(groups["helper-l-eye"])[:, :, 0]
eye = p[eyes].reshape(-1, 3)
ctr = (eye.max(0) + eye.min(0)) / 2
p = (p - [0, ctr[1], ctr[2] - 0.70]) * 0.1
q = q[p[q[:, :, 0], 1].mean(1) > -0.236]
v, f = np.unique(q[:, :, 0], return_inverse=True)
f = f.reshape(-1, 4)
np.savez_compressed(
    out / "head_input.npz",
    p=p[v],
    blink=blink[v] * 0.1,
    smile=smile[v] * 0.1,
    brow=brow[v] * 0.1,
    eye=ctr * [0.1, 0, 0] + [0, 0, 0.07],
    f=f,
    uv=uv[q[:, :, 1]],
)
img = Image.open(next((root / "makehuman-assets/x/skins").glob("*/*diffuse.png"))).convert("RGB")
img.resize((768, 768), Image.Resampling.LANCZOS).save(out / "skin.png")
for name in ["weathered_plank_siding", "cotton_jersey", "brushed_concrete", "white_stucco"]:
    im = (
        Image.open(root / "textures-cc0" / (name + ".jpg"))
        .convert("L")
        .resize((512, 512), Image.Resampling.LANCZOS)
    )
    im.save(out / (name + ".png"))
