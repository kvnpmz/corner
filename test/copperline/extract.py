"""One-time import of the CC0 source meshes and scanned material swatches."""

from pathlib import Path
import numpy as np
from PIL import Image
from collections import defaultdict

base = Path("/workspace/tools")
mh = base / "makehuman/makehuman/data"
v = []
t = []
groups = defaultdict(list)
for line in (mh / "3dobjs/base.obj").read_text().splitlines():
    r = line.split()
    if not r:
        continue
    if r[0] == "v":
        v.append(list(map(float, r[1:4])))
    if r[0] == "vt":
        t.append(list(map(float, r[1:3])))
    if r[0] == "g":
        g = r[1]
    if r[0] == "f":
        groups[g].append([[int(a) - 1 for a in pair.split("/")[:2]] for pair in r[1:]])
p = np.array(v)


def target(name):
    d = np.loadtxt(mh / "targets" / (name + ".target"))
    delta = np.zeros_like(p)
    delta[d[:, 0].astype(int)] = d[:, 1:]
    return delta


sculpt = {
    "macrodetails/caucasian-male-young": 0.82,
    "macrodetails/caucasian-male-old": 0.10,
    "macrodetails/african-male-young": 0.08,
    "macrodetails/universal-male-young-maxmuscle-averageweight": 0.58,
    "head/head-square": 0.55,
    "head/head-age-incr": 0.13,
    "chin/chin-width-incr": 0.64,
    "chin/chin-prominent-incr": 0.5,
    "chin/chin-height-decr": 0.22,
    "nose/nose-hump-incr": 0.24,
    "nose/nose-width2-incr": 0.22,
    "mouth/mouth-scale-horiz-incr": 0.20,
    "mouth/mouth-angles-up": 0.12,
    "nose/nose-point-down": 0.16,
}
for s in "lr":
    sculpt.update({f"cheek/{s}-cheek-bones-incr": 0.4, f"eyes/{s}-eye-bag-incr": 0.23})
for k, w in sculpt.items():
    p += w * target(k)
E = p[np.array(groups["helper-l-eye"])[:, :, 0].ravel()]
o = (E.min(0) + E.max(0)) / 2
eye = np.array([abs(o[0]) * 0.1, 0, 0.07])
p = 0.1 * (p - [0, o[1], o[2] - 0.70])
q = np.array(groups["body"])
q = q[p[q[..., 0], 1].mean(1) > -0.162]
ix, ind = np.unique(q[..., 0], return_inverse=True)


def shape(*names):
    return sum(target("expression/units/caucasian/" + k)[ix] for k in names) * 0.1


uv = np.array(t)[q[..., 1]] * [1, -1] + [0, 1]
np.savez_compressed(
    "source/renzo.npz",
    base=p[ix],
    eye=eye,
    uv=uv,
    faces=ind.reshape(-1, 4),
    smile=shape("mouth-corner-puller") + 0.4 * shape("mouth-upward-retraction"),
    close=shape("eye-left-closure", "eye-right-closure"),
    squint=shape("eye-left-slit", "eye-right-slit"),
    brow=shape("eyebrows-left-up") + 0.63 * shape("eyebrows-right-up"),
    inner=shape("eyebrows-left-inner-up", "eyebrows-right-inner-up"),
)
im = Image.open(next((base / "makehuman-assets/x/skins").glob("*/*diffuse.png"))).convert("RGB")
im.resize((1024, 1024), Image.Resampling.LANCZOS).save("source/skin.png")
for path in (base / "textures-cc0").glob("*.jpg"):
    if path.stem in ["brushed_concrete", "weathered_plank_siding", "white_stucco", "cotton_jersey"]:
        Image.open(path).convert("L").resize((512, 512), Image.Resampling.LANCZOS).save(
            "source/" + path.stem + ".png"
        )
print(eye, np.ptp(E, axis=0) * 0.05, len(ix), uv.min((0, 1)), uv.max((0, 1)))
for y in range(120, -161, -5):
    h = p[ix][abs(p[ix, 1] * 1000 - y) < 2.5] * 1000
    if len(h):
        print(y, h[np.argmax(h[:, 2])].round(1), h[np.argmax(h[:, 0])].round(1))
