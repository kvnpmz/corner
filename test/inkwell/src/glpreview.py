"""Fast moderngl preview of character parts (posing checks without a Blender slot).

usage: python glpreview.py NPZ OUT.png [camx camy camz tx ty tz lens] [--table]
Blender coordinates and the same vertical 36 mm sensor convention as bl_util.camera.
"""
import sys

import cv2
import moderngl
import numpy as np

import kitchen_dims as KD


def look(eye, target, up=(0, 0, 1)):
    eye, target, up = map(np.asarray, (eye, target, up))
    f = target - eye
    f = f / np.linalg.norm(f)
    s = np.cross(f, up)
    s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = s, u, -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m


def persp(lens, aspect, near=0.02, far=50):
    fovy = 2 * np.arctan(18 / lens)
    t = 1 / np.tan(fovy / 2)
    return np.array([[t / aspect, 0, 0, 0], [0, t, 0, 0], [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)],
                     [0, 0, -1, 0]])


def tris(pos, faces):
    out = []
    for f in faces:
        f = list(f)
        while len(f) > 3 and f[-1] == f[-2]:
            f.pop()
        for i in range(1, len(f) - 1):
            out.append([f[0], f[i], f[i + 1]])
    return pos[np.array(out)]


def box_tris(c, s):
    c, s = np.asarray(c), np.asarray(s) / 2
    v = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * s + c
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([[v[a], v[b], v[cc]] for a, b, cc, d in q for a, b, cc in ((a, b, cc), (a, cc, d))])


def render(npz, out, cam=(0.55, -1.65, 0.62, -0.05, 0.0, 0.55, 40), size=(540, 960), table=True, show=None):
    d = np.load(npz)
    names = sorted({k.split(".")[0] for k in d.files})
    colors = {"body": (0.85, 0.62, 0.48), "eyes": (0.9, 0.9, 0.9), "cloth": (0.35, 0.40, 0.25)}
    groups = []
    for n in names:
        if show and n not in show:
            continue
        if n.endswith("_hi") and n.replace("_hi", "_lo") in names and n.startswith(("body", "eyes")):
            continue
        t = tris(d[f"{n}.pos"], d[f"{n}.faces"])
        groups.append((t, colors[n.split("_")[0]]))
    if table:
        groups.append((box_tris((0, KD.TY, KD.T - 0.02), (1.05, 0.78, 0.04)), (0.45, 0.30, 0.18)))
        groups.append((box_tris((0, 0.10, -0.018), (0.44, 0.42, 0.035)), (0.30, 0.2, 0.12)))
        groups.append((box_tris((0, 0.31, 0.25), (0.44, 0.04, 0.5)), (0.30, 0.2, 0.12)))
        groups.append((box_tris((0.0, -0.42, KD.T + 0.05), (0.08, 0.08, 0.1)), (0.7, 0.72, 0.68)))
    ctx = moderngl.create_standalone_context(backend="egl")
    prog = ctx.program(
        vertex_shader="""#version 330
uniform mat4 mvp; in vec3 p; in vec3 n; in vec3 c; out vec3 vn; out vec3 vc;
void main(){ vn = n; vc = c; gl_Position = mvp * vec4(p, 1.0); }""",
        fragment_shader="""#version 330
in vec3 vn; in vec3 vc; out vec4 o;
void main(){ vec3 n = normalize(vn); if (!gl_FrontFacing) n = -n;
 float k = max(dot(n, normalize(vec3(-0.8, -0.4, 0.5))), 0.0);
 float f = max(dot(n, normalize(vec3(0.6, -0.6, 0.2))), 0.0);
 o = vec4(vc * (0.25 + 0.8 * k + 0.25 * f), 1.0); }""")
    data = []
    for t, col in groups:
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        nn = np.repeat(n[:, None], 3, 1)
        cc = np.broadcast_to(np.array(col, np.float32), t.shape)
        data.append(np.concatenate([t, nn, cc], -1).reshape(-1, 9))
    data = np.concatenate(data).astype("f4")
    vbo = ctx.buffer(data.tobytes())
    vao = ctx.vertex_array(prog, [(vbo, "3f 3f 3f", "p", "n", "c")])
    w, h = size
    fbo = ctx.simple_framebuffer((w, h), samples=4)
    rb = ctx.simple_framebuffer((w, h))
    fbo.use()
    fbo.clear(0.55, 0.5, 0.45, 1.0)
    ctx.enable(moderngl.DEPTH_TEST)
    eye, tgt, lens = cam[:3], cam[3:6], cam[6]
    mvp = persp(lens, w / h) @ look(eye, tgt)
    prog["mvp"].write(mvp.T.astype("f4").tobytes())
    vao.render()
    ctx.copy_framebuffer(rb, fbo)
    img = np.frombuffer(rb.read(components=3), np.uint8).reshape(h, w, 3)[::-1]
    cv2.imwrite(out, img[..., ::-1])


if __name__ == "__main__":
    a = sys.argv
    cam = tuple(float(x) for x in a[3:10]) if len(a) >= 10 else (0.55, -1.65, 0.62, -0.05, 0.0, 0.55, 40)
    render(a[1], a[2], cam, table="--table" in a)
