"""Body: read the Polyfork GLB, cut its head off at the collar, decimate, scale to
1.80 m, join the MakeHuman head, tone-match the skin, bake a 256 atlas."""
import json
import struct
import numpy as np
import lib

NAME = "pilot"
GLB = NAME + ".glb"

# ---- minimal GLB reader (trimesh drops COLOR_0 on these files) --------------
raw = open(GLB, "rb").read()
jlen, = struct.unpack("<I", raw[12:16])
js = json.loads(raw[20:20 + jlen])
boff = 20 + jlen
blen, btype = struct.unpack("<I4s", raw[boff:boff + 8])
BIN = raw[boff + 8:boff + 8 + blen]
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

def acc(i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    dt = np.dtype(CT[a["componentType"]])
    n = NC[a["type"]]
    stride = bv.get("byteStride", 0)
    if stride and stride != dt.itemsize * n:
        out = np.zeros((a["count"], n), dt)
        for k in range(a["count"]):
            out[k] = np.frombuffer(BIN, dt, n, off + k * stride)
        return out
    return np.frombuffer(BIN, dt, a["count"] * n, off).reshape(a["count"], n)

meshes = []
for nd in js["nodes"]:
    if "mesh" not in nd:
        continue
    m = js["meshes"][nd["mesh"]]
    for p in m["primitives"]:
        V = acc(p["attributes"]["POSITION"]).astype(np.float64)
        C = acc(p["attributes"]["COLOR_0"])
        C = C[:, :3].astype(np.float64)
        if js["accessors"][p["attributes"]["COLOR_0"]]["componentType"] == 5126:
            C = C * 255.0
        C = C / 255.0
        idx = acc(p["indices"]).ravel().astype(np.int64) if "indices" in p else np.arange(len(V))
        meshes.append((nd.get("name", "?"), V, idx.reshape(-1, 3), C))

print("parts:", [(n, len(f)) for n, v, f, c in meshes])
print("total tris %d" % sum(len(f) for _, _, f, _ in meshes))

# ---- cut the head off above the collar -------------------------------------
COLLAR_Y = 1.3506          # collar rim of the jacket (from the GLB proportions)
CUT_Y = 1.4377             # top of the collar, above this the body's own head goes
kept, drop = [], 0
for nm, V, F, C in meshes:
    keep = V[F].mean(1)[:, 1] < CUT_Y
    drop += (~keep).sum()
    if keep.any():
        kept.append((nm, V, F[keep], C))
print("removed %d head/hair/hat tris, kept %d" % (drop, sum(len(k[2]) for k in kept)))

# merge, vertex colours carried per part
Vs, Fs, Cs, off = [], [], [], 0
for nm, V, F, C in kept:
    Vs.append(V); Fs.append(F + off); Cs.append(C); off += len(V)
V = np.vstack(Vs); F = np.vstack(Fs); C = np.vstack(Cs)
print("body after cut: %d tris" % len(F))

# ---- integral decimation to <=2400 ----------------------------------------
V, F, C = lib.decimate_colored(V, F, C, 2400)
print("decimated body: %d tris, %d verts" % (len(F), len(V)))

# ---- scale to 1.80 m -------------------------------------------------------
H0 = 1.6975                      # the GLB's own crown height, before the cut
S = 1.80 / H0
V = V * S
print("body scaled by %.4f -> %.3f m tall" % (S, V[:, 1].max()))
COLLAR_TOP = 1.4377 * S
NECK_HALF = 0.0670 * S

# ---- skin tone: sample the body's neck ------------------------------------
h = np.load("out/head.npz")
HP, HF, HUV = h["verts"], np.array(h["tris"]), h["uvs"]
yl = float(h["yeye"])
EYE_Y = 1.6795
CHIN_Y = EYE_Y - yl
OFF = np.array([0.0, CHIN_Y, 0.0])

neck = V[(V[:, 1] > COLLAR_TOP - 0.02) & (V[:, 1] < COLLAR_TOP + 0.03) &
         (np.abs(V[:, 0]) < 0.05) & (np.abs(V[:, 2]) < 0.09)]
print("body neck samples: %d" % len(neck))

# skin mask: warm, mid-luminance vertex colours
R, G, B = C[:, 0], C[:, 1], C[:, 2]
lum = C.mean(1)
sat = C.max(1) - C.min(1)
skin = (R > G + 0.03) & (G > B + 0.02) & (sat > 0.10) & (lum > 0.25) & (lum < 0.95)
print("body skin verts: %d / %d" % (skin.sum(), len(C)))
body_skin = np.median(C[skin], 0) * 255.0 if skin.any() else np.array([190., 140., 110.])
if len(neck):
    body_neck = np.median(np.array([C[np.argmin(np.linalg.norm(V - p, axis=1))] for p in neck]), 0) * 255
else:
    body_neck = body_skin

# head cheek: from the baked head map
from PIL import Image
ht = np.asarray(Image.open("out/head_tex.png").convert("RGB")).astype(float)
hh, ww = ht.shape[:2]
cheek = ht[int(0.42 * hh):int(0.60 * hh), int(0.28 * ww):int(0.48 * ww)]
head_skin = np.median(cheek.reshape(-1, 3), 0)
print("HEAD cheek  RGB %s" % np.round(head_skin).astype(int))
print("BODY neck   RGB %s" % np.round(body_neck).astype(int))
print("BODY skin   RGB %s" % np.round(body_skin).astype(int))

ratio = head_skin / np.maximum(body_neck, 1.0)
ratio = np.clip(ratio, 0.82, 1.18)
print("tint ratio  %s (clamped to 18%%)" % np.round(ratio, 3))
C2 = C.copy()
C2[skin] = np.clip(C[skin] * ratio, 0, 1)
after = np.median(C2[skin], 0) * 255
print("body skin after tint RGB %s   delta vs head %s levels" %
      (np.round(after).astype(int), np.round(np.abs(after - head_skin)).astype(int)))

# ---- place the head --------------------------------------------------------
HP_W = HP + OFF
head_bottom = HP_W[:, 1].min()
print("head bottom %.4f, collar top %.4f, overlap %.1f mm" %
      (head_bottom, COLLAR_TOP, (COLLAR_TOP - head_bottom) * 1000))
print("head is on the body axis; eye line %.4f m, crown %.4f m" %
      (EYE_Y, HP_W[:, 1].max()))

# ---- body atlas: one 5x5 cell per triangle, its own UVs --------------------
MAP = 256
CELL, PER = 5, MAP // 5
NB = len(F)
assert NB <= PER * PER, "too many triangles for 5 px cells"
UVB = np.zeros((len(V), 2))
tex = np.zeros((MAP, MAP, 3), np.float32)
corner = np.array([[0.18, 0.18], [0.82, 0.18], [0.5, 0.82]])
for t in range(NB):
    cx, cy = (t % PER) * CELL, (t // PER) * CELL
    UVB[F[t]] = (corner + np.array([cx, cy])) / MAP
    img = np.zeros((CELL, CELL, 3))
    for yy in range(CELL):
        for xx in range(CELL):
            u = (xx + 0.5) / CELL
            v = (yy + 0.5) / CELL
            # barycentric inside the cell's inscribed triangle
            w0 = np.clip(1 - u - v, 0, 1)
            img[yy, xx] = (w0 * C2[F[t, 0]] + u * C2[F[t, 1]] + v * C2[F[t, 2]])
    tex[cy:cy + CELL, cx:cx + CELL] = img * 255.0
print("body atlas: %d cells of %dpx in 256x256" % (NB, CELL))

np.savez("out/body.npz", verts=V, tris=F, cols=C2, uvs=UVB, skin=skin,
         head_verts=HP_W, head_tris=HF, head_uvs=HUV,
         body_skin=body_skin, body_neck=body_neck, head_skin=head_skin,
         tint=ratio, collar=COLLAR_TOP, eye=EYE_Y, height=1.80)
np.save("out/body_tex.npy", tex)
Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)).save("out/body_tex.png")
print("saved out/body.npz + out/body_tex.png")
