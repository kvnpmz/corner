"""bake_atlas.py - give the Polyfork characters a 256x256 texture atlas, the way
body_build.py does: one cell per triangle, filled from the vertex colours, then quantised
to RGB565 with a 4x4 Bayer dither.

Why: the Polyfork GLBs are vertex-coloured with no UVs, and raea draws a glTF material
with a flat StandardMaterial when there is no base-colour map - the figure then reads as a
smooth-shaded mannequin.  A 256 atlas with 5x5 cells and a 5/6/5 dithered ramp is the
GTA:SA finish this brief asks for: colour as painted patches, the dither visible at 200 %.

Geometry is NOT touched: no vertex is moved, no triangle is added or removed, the skin and
the clips are copied through unchanged.  Only two things change in each GLB - the POSITION
accessors gain a TEXCOORD_0 sibling, and the single material gains a base_colour texture
(png embedded in the GLB's buffer) plus matte PBR factors.

usage: python3 bake_atlas.py            (writes media/pilot_stand.glb, media/pilot_step.glb,
                                         media/driver.glb, media/atlas-*.png)
"""
import json, struct
import numpy as np
from PIL import Image

MAP = 256
# A 5 px cell (body_build.py's, for 2 400 triangles) gives 51x51 = 2 601 cells, but these
# GLBs carry 3 231 and 3 375 triangles.  A 4 px cell gives 64x64 = 4 096, and a 4 px cell
# is exactly one period of the 4x4 Bayer dither, so every cell carries the full ramp.
CELL = 4
PER = MAP // CELL            # 64 cells a side -> 4096 triangles of capacity

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]],
                  np.float32) / 16.0


def read_glb(path):
    data = open(path, "rb").read()
    assert data[:4] == b"glTF", path
    jlen = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + jlen])
    off = 20 + jlen
    blen, _ = struct.unpack("<II", data[off:off + 8])
    return js, bytearray(data[off + 8:off + 8 + blen])


def acc(js, bin_, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
    stride = bv.get("byteStride") or nc * np.dtype(dt).itemsize
    if stride == nc * np.dtype(dt).itemsize:
        return np.frombuffer(bytes(bin_[o:o + a["count"] * stride]), dt).reshape(a["count"], nc)
    # interleaved: gather
    out = np.empty((a["count"], nc), dt)
    for k in range(a["count"]):
        out[k] = np.frombuffer(bytes(bin_[o + k * stride:o + k * stride + nc * 4]), dt)
    return out


def rgb565_bayer(img):
    """5/6/5 quantisation with a 4x4 ordered dither (lib.py's rgb565, same numbers)."""
    a = np.asarray(img, np.float32)
    h, w = a.shape[:2]
    t = (np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None] - 0.5)
    out = np.empty_like(a)
    for c, n in enumerate((32, 64, 32)):
        step = 255.0 / (n - 1)
        out[..., c] = np.round(np.clip(a[..., c] + t[..., 0] * step, 0, 255) / step) * step
    return np.clip(out, 0, 255)


def bake(src, dst, label):
    js, bin_ = read_glb(src)
    meshes = js["meshes"]

    # ---- lay every mesh's triangles into one atlas -----------------------------
    tex = np.zeros((MAP, MAP, 3), np.float32)
    uvs_per_mesh = []
    cell = 0
    for mi, m in enumerate(meshes):
        prim = m["primitives"][0]
        attrs = prim["attributes"]
        assert "COLOR_0" in attrs, f"{src}: mesh {mi} has no COLOR_0"
        P = acc(js, bin_, attrs["POSITION"])
        C = acc(js, bin_, attrs["COLOR_0"]).astype(np.float64)
        if C.shape[1] == 4:
            C = C[:, :3]
        if C.max() <= 1.001:
            C = C * 255.0
        F = acc(js, bin_, prim["indices"]).astype(np.int64).reshape(-1, 3)
        uv = np.zeros((len(P), 2), np.float32)
        corner = np.array([[0.18, 0.18], [0.82, 0.18], [0.5, 0.82]])
        for t in range(len(F)):
            if cell >= PER * PER:
                raise SystemExit("atlas full")
            cx, cy = (cell % PER) * CELL, (cell // PER) * CELL
            uv[F[t]] = (corner + np.array([cx, cy])) / MAP
            # the cell's 5x5 texels: barycentric inside its inscribed triangle
            block = np.zeros((CELL, CELL, 3))
            for yy in range(CELL):
                for xx in range(CELL):
                    u = (xx + 0.5) / CELL
                    v = (yy + 0.5) / CELL
                    w0 = np.clip(1 - u - v, 0, 1)
                    block[yy, xx] = (w0 * C[F[t, 0]] + u * C[F[t, 1]] + v * C[F[t, 2]])
            tex[cy:cy + CELL, cx:cx + CELL] = block
            cell += 1
        uvs_per_mesh.append((uv, prim))

    tex8 = rgb565_bayer(tex).astype(np.uint8)
    png = f"media/atlas-{label}.png"
    Image.fromarray(tex8).save(png)

    # ---- append TEXCOORD_0 to the buffer and point each primitive at it --------
    base = len(bin_)
    pad = (4 - (base % 4)) % 4
    bin_ += b"\x00" * pad
    base += pad
    for uv, prim in uvs_per_mesh:
        raw = np.ascontiguousarray(uv, np.float32).tobytes()
        off = len(bin_)
        bin_ += raw
        bin_ += b"\x00" * ((4 - (len(bin_) % 4)) % 4)
        js["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(raw),
                                  "target": 34962})
        js["accessors"].append({"bufferView": len(js["bufferViews"]) - 1,
                                "componentType": 5126, "count": len(uv), "type": "VEC2"})
        prim["attributes"]["TEXCOORD_0"] = len(js["accessors"]) - 1

    # ---- embed the atlas PNG and hang it on the single material ---------------
    pngbytes = open(png, "rb").read()
    off = len(bin_)
    bin_ += pngbytes
    bin_ += b"\x00" * ((4 - (len(bin_) % 4)) % 4)
    js["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(pngbytes)})
    js["images"] = [{"bufferView": len(js["bufferViews"]) - 1, "mimeType": "image/png",
                     "name": f"atlas-{label}"}]
    js["samplers"] = [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}]
    js["textures"] = [{"sampler": 0, "source": 0}]

    mat = js["materials"][0]
    mat["name"] = f"{label}-atlas"
    mat["pbrMetallicRoughness"] = {
        "baseColorTexture": {"index": 0},
        "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
        "metallicFactor": 0.0,          # matte: no metal
        "roughnessFactor": 1.0,         # chalk: no specular highlight
    }
    mat.pop("doubleSided", None)

    # ---- rebuild the glb -----------------------------------------------------
    js["buffers"] = [{"byteLength": len(bin_)}]
    jsbytes = json.dumps(js, separators=(",", ":")).encode()
    jsbytes += b" " * ((4 - (len(jsbytes) % 4)) % 4)   # glTF pads JSON with spaces
    total = 12 + 8 + len(jsbytes) + 8 + len(bin_)
    out = struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(jsbytes), 0x4E4F534A) + jsbytes
    out += struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_)
    open(dst, "wb").write(out)

    ntri = sum(len(acc(js, bin_, m["primitives"][0]["indices"])) // 3 for m in meshes)
    print(f"{dst}: {len(meshes)} meshes, {ntri} tris (unchanged), atlas {MAP}x{MAP} "
          f"({cell} cells of {CELL}px), {png}, {len(out)} bytes")


if __name__ == "__main__":
    bake("media/pilot_stand.glb", "media/pilot_stand.glb", "pilot")
    bake("media/pilot_step.glb", "media/pilot_step.glb", "pilot")
    bake("media/driver.glb", "media/driver.glb", "driver")
