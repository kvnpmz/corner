"""Optionally freeze a single full-body V4 pose for mesh inspection."""

import io
import json
import struct
import sys
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image

import actor
import art
import cabin
import deck
from model import Mesh, norm, root, sat

# One tile per triangle. The diagonal is mirrored into the unused half
# so filtering along the edge stays on the same patch of paint.
TILE, COLUMNS = 28, 88
SIZE = TILE * COLUMNS


def bake(parts, frame, pose):
    ctx = gl.create_standalone_context(backend="egl")
    program = ctx.program(
        vertex_shader="""#version 330
        in vec3 P,N,C; in vec2 T,st; in float S;
        out vec3 pos,nor,col; out vec2 uv; out float tag;
        void main(){
            pos=P; nor=N; col=C; uv=T; tag=S;
            gl_Position=vec4(2.*st-1.,0.,1.);
        }""",
        fragment_shader=Path(__file__).with_name("light.glsl").read_text(),
    )
    t = frame / 30
    cam = deck.camera(t) if pose["rail"] else cabin.camera(t, pose)
    program["eye"] = tuple(cam[0])
    program["anchor"] = tuple(pose["S"])
    program["cabin"] = 0 if pose["rail"] else 2
    program["speech"] = pose["talk"]
    program["time"] = frame / 30
    program["mode"] = 0
    program["tex"] = 0
    textures = {}
    for name, im in art.library().items():
        if name in parts or name in ("paint", "sleeve"):
            pixels = np.uint8(sat(im[::-1] * 0.5) * 255 + 0.5)
            tex = ctx.texture(im.shape[1::-1], 3, pixels.tobytes())
            tex.build_mipmaps()
            tex.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
            textures[name] = tex
    for i, (uniform, name) in enumerate(
        [("portrait", "paint"), ("cloth", "sleeve"), ("skin", "flesh")], 1
    ):
        program[uniform] = i
        textures[name].use(i)
    target = ctx.simple_framebuffer((SIZE, SIZE), components=4)
    target.use()
    target.clear()
    points = np.concatenate(list(parts.values()))
    assert len(points) == 7500 * 3
    k = np.arange(len(points) // 3)
    origin = np.stack([k % COLUMNS, k // COLUMNS], axis=1) * TILE
    # Leave a small margin around each triangle against subpixel rounding.
    corners = np.array([[0, 0], [1, 0], [0, 1]])
    coords = origin[:, None, :] + 1.5 + (TILE - 3) * corners
    coords = (coords.reshape(-1, 2) / SIZE).astype("f")
    # Render one extra pixel past each edge with the same affine interpolant.
    tri = points.reshape(-1, 3, 12)
    expanded = tri + (tri - tri.mean(axis=1, keepdims=True)) * (4 / (TILE - 3))
    st = (origin[:, None, :] + 1.5 - 4 / 3 + (TILE + 1) * corners) / SIZE
    buf = ctx.buffer(np.column_stack([expanded.reshape(-1, 12), st.reshape(-1, 2)]).astype("f"))
    vao = ctx.vertex_array(program, [(buf, "3f 3f 2f 3f 1f 2f", "P", "N", "T", "C", "S", "st")])
    start = 0
    for name, v in parts.items():
        textures[name].use(0)
        vao.render(first=start, vertices=len(v))
        start += len(v)
    # Row zero on the texture matches v=0 in glTF.
    pixels = np.frombuffer(target.read(components=3, alignment=1), np.uint8).copy()
    tiles = pixels.reshape(COLUMNS, TILE, COLUMNS, TILE, 3)
    i, j = np.triu_indices(TILE, 1)
    tiles[:, j, :, TILE - 1 - i] = tiles[:, i, :, TILE - 1 - j]
    png = io.BytesIO()
    Image.fromarray(pixels.reshape(SIZE, SIZE, 3)).save(png, "PNG")
    ctx.release()
    return points, coords, png.getvalue()


def export(frame=82, studio=True):
    mesh = Mesh()
    pose = actor.draw(mesh, frame / 30, studio)
    v, uv, png = bake(mesh.pack(), frame, pose)
    binary, views, accessors = bytearray(), [], []

    def store(b):
        views.append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(b)})
        binary.extend(b)
        binary.extend(bytes(-len(binary) % 4))
        return len(views) - 1

    def attribute(a):
        a = a.astype("<f4")
        accessors.append(
            {
                "bufferView": store(a.tobytes()),
                "componentType": 5126,
                "count": len(a),
                "type": f"VEC{a.shape[1]}",
                "min": a.min(0).tolist(),
                "max": a.max(0).tolist(),
            }
        )
        return len(accessors) - 1

    attrs = {
        "POSITION": attribute(v[:, :3]),
        "NORMAL": attribute(norm(v[:, 3:6])),
        "TEXCOORD_0": attribute(uv),
    }
    picture = store(png)
    name = f"Stella V4 · Frame {frame}"
    material = {
        "name": "Stella paint",
        "doubleSided": True,
        "extensions": {"KHR_materials_unlit": {}},
        "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0},
            "metallicFactor": 0,
            "roughnessFactor": 1,
        },
    }
    doc = {
        "asset": {"version": "2.0"},
        "extensionsUsed": ["KHR_materials_unlit"],
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": views,
        "accessors": accessors,
        "images": [{"bufferView": picture, "mimeType": "image/png"}],
        "samplers": [{"magFilter": 9729, "minFilter": 9729}],
        "textures": [{"source": 0, "sampler": 0}],
        "materials": [material],
        "meshes": [{"name": name, "primitives": [{"attributes": attrs, "material": 0}]}],
        "nodes": [{"name": name, "mesh": 0}],
        "scenes": [{"nodes": [0]}],
        "scene": 0,
    }
    meta = json.dumps(doc, separators=(",", ":")).encode()
    meta += b" " * (-len(meta) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(meta) + len(binary), len(meta), b"JSON")
    dest = root / "Stella_v4_pose.glb"
    dest.write_bytes(header + meta + struct.pack("<I4s", len(binary), b"BIN\0") + binary)
    print(dest, len(v) // 3, "triangles")


if __name__ == "__main__":
    export(int(sys.argv[1]) if len(sys.argv) > 1 else 82, "ferry" not in sys.argv)
