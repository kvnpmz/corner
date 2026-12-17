"""OpenGL stage for the gouache look test: one painted pass + contact/ink pass
and a small film-style finish in numpy/OpenCV.
"""
from pathlib import Path
import os
import time

import cv2 as cv
import moderngl as gl
import numpy as np

import actor
import art_actor
import art_world
import set as scene
from model import A, Mesh, Y, norm, np, rad, sat, X, Z

SRC = Path(__file__).resolve().parent
CLAMP = {"wall", "sky", "head", "steam", "snowdot", "wood", "runner", "curtain", "fire", "flame", "lampglass"}


def view(eye, aim, fovy, ratio, up=Y, near=0.06, far=45):
    z = norm(eye - aim)
    x = norm(np.cross(up, z))
    y = np.cross(z, x)
    m = np.eye(4)
    m[:3, :3] = A([x, y, z])
    m[:3, 3] = -m[:3, :3] @ eye
    s = np.tan(rad(fovy / 2))
    pr = A([
        [1 / (s * ratio), 0, 0, 0],
        [0, 1 / s, 0, 0],
        [0, 0, -(far + near) / (far - near), -2 * near * far / (far - near)],
        [0, 0, -1, 0],
    ])
    return pr @ m, (x * 2 * s * ratio, y * 2 * s, -z)


def finish_frame(a, f, width=720, ink_soften=1.0):
    h, w = a.shape[:2]
    sc = w / 720.0
    # bloom / halation from bright painted sources
    hi = np.maximum(a - 0.58, 0.0)
    small = cv.resize(hi, (w // 4, h // 4), interpolation=cv.INTER_AREA)
    g1 = cv.GaussianBlur(small, (0, 0), max(0.6, 2.1 * sc))
    g2 = cv.GaussianBlur(small, (0, 0), max(1.0, 7.5 * sc))
    glow = 0.55 * cv.resize(g1, (w, h), interpolation=cv.INTER_LINEAR) + 0.45 * cv.resize(g2, (w, h),
                                                                                       interpolation=cv.INTER_LINEAR)
    a = a + glow * np.float32([1.0, 0.68, 0.36]) * 0.72
    # diffuse halation
    soft = cv.GaussianBlur(a, (0, 0), 2.4 * sc)
    a = 0.94 * a + 0.06 * soft
    # exposure, hue-preserving highlight roll-off
    a = a * 1.09
    mx = a.max(2, keepdims=True)
    rolled = np.where(mx > 0.54, 0.54 + (mx - 0.54) / (1.0 + (mx - 0.54) * 2.1), mx)
    a = a * (rolled / np.maximum(mx, 1e-5))
    # saturation, split tone
    lum = (a * np.float32([0.2126, 0.7152, 0.0722])).sum(2, keepdims=True)
    a = lum + (a - lum) * 1.08
    l2 = np.clip((lum - 0.17) / 0.42, 0, 1)
    a *= np.float32([0.89, 0.91, 1.06]) * (1 - l2) + np.float32([1.05, 1.0, 0.89]) * l2
    # warm matte floor and gentle vignette
    a = a * 0.96 + np.float32([0.016, 0.009, 0.015])
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    v = 1.0 - 0.19 * (((xx / w - 0.5) * 1.9) ** 2 + ((yy / h - 0.46) * 1.7) ** 2)
    a *= np.clip(v, 0.50, 1.12)[..., None]
    out = cv.resize(a, (width, width * 16 // 9), interpolation=cv.INTER_AREA)
    # the references carry a soft upscaled / compressed finish: ease down and back up
    hw = width * 3 // 4
    small = cv.resize(out, (hw, hw * 16 // 9), interpolation=cv.INTER_AREA)
    out = cv.resize(small, (width, width * 16 // 9), interpolation=cv.INTER_LANCZOS4)
    blur = cv.GaussianBlur(out, (0, 0), 1.2)
    out = out + 0.18 * (out - blur)
    rng = np.random.default_rng(9000 + f)
    out = out + rng.standard_normal(out.shape[:2] + (1,)).astype(np.float32) * 0.005
    out = np.clip(out, 0, 1)
    return np.uint8(sat(out) * 255 + 0.5)


def build(w, art=None):
    h = w * 16 // 9
    ctx = gl.create_standalone_context(backend="egl")
    shader = ctx.program(
        vertex_shader="""#version 330
    in vec3 P, N, C; in vec2 T; in float S;
    out vec3 pos, nor, col; out vec2 uv; out float tag;
    uniform mat4 vp;
    void main(){ pos=P; nor=N; col=C; uv=T; tag=S; gl_Position=vp*vec4(P,1); }
    """,
        fragment_shader=(SRC / "light.glsl").read_text(),
    )
    shader["tex"] = 0
    atlas = {}
    if art is None:
        cache = SRC.parent / ".cache" / "art.npz"
        if cache.exists() and not os.getenv("REPAINT"):
            art = dict(np.load(cache))
        else:
            art = art_world.make()
            art.update(art_actor.make())
            cache.parent.mkdir(exist_ok=True)
            np.savez(cache, **art)
    for name, im in art.items():
        pixels = np.uint8(sat(im[::-1] * 0.5) * 255 + 0.5)
        tex = ctx.texture(im.shape[1::-1], 3, pixels.tobytes())
        tex.build_mipmaps()
        tex.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
        if name in CLAMP:
            tex.repeat_x = tex.repeat_y = False
        atlas[name] = tex
    finish = ctx.program(
        vertex_shader="""#version 330
    out vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2, gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0.,1.); }
    """,
        fragment_shader=(SRC / "finish.glsl").read_text(),
    )
    finish["src"] = 2
    finish["geo"] = 3
    plane = ctx.vertex_array(finish, [])
    paint = ctx.texture((w, h), 4, dtype="f2")
    geot = ctx.texture((w, h), 4, dtype="f4")
    geot.filter = gl.NEAREST, gl.NEAREST
    geot.repeat_x = geot.repeat_y = False
    fbo = ctx.framebuffer([paint, geot], ctx.depth_renderbuffer((w, h)))
    out = ctx.framebuffer(ctx.texture((w, h), 4, dtype="f2"))

    def upload(mesh):
        result = []
        for name, v in mesh.pack().items():
            buf = ctx.buffer(v)
            vao = ctx.vertex_array(shader, [(buf, "3f 3f 2f 3f 1f", "P", "N", "T", "C", "S")])
            result.append((name, vao, buf))
        return result

    fixed = Mesh()
    scene.make(fixed)
    geo_batches = upload(fixed)

    lamp_pos = (0.235, 0.205, -0.115)
    fire_pos = (-0.335, 0.25, -0.69)

    def frame(f, ink=1.0, post=True):
        t = f / 30.0
        eye, aim, fov = scene.camera(t)
        if os.getenv("CLOSE"):
            eye = A([-0.035, 0.565, 0.520])
            aim = A([-0.052, 0.556, -0.288])
            fov = 26.0
        m, rays = view(eye, aim, fov, w / h)
        dynamic = Mesh()
        actor.draw(dynamic, t)
        scene.animate(dynamic, t, eye)
        animated = upload(dynamic)
        ctx.enable(gl.DEPTH_TEST)
        fbo.use()
        fbo.clear(0.025, 0.018, 0.03)
        shader["vp"].write(m.T.astype("f").tobytes())
        shader["eye"] = tuple(eye)
        shader["lamp"] = lamp_pos
        shader["time"] = t
        shader["flick"] = 0.82 + 0.18 * np.sin(t * 2.7) * np.sin(t * 1.31 + 0.4) + 0.06 * np.sin(t * 7.1)
        batches = geo_batches + animated
        for name, vao, buf in batches:
            if name == "steam":
                continue
            atlas[name].use(0)
            vao.render()
        ctx.enable(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE
        ctx.depth_mask = False
        for name, vao, buf in batches:
            if name != "steam":
                continue
            atlas[name].use(0)
            vao.render()
        ctx.depth_mask = True
        ctx.disable(gl.BLEND)
        out.use()
        ctx.disable(gl.DEPTH_TEST)
        for k, r in zip(["dx", "dy", "front"], rays):
            finish[k] = tuple(r)
        paint.use(2)
        geot.use(3)
        finish["ink"] = ink
        plane.render(vertices=3)
        raw = (
            np.frombuffer(out.read(components=3, dtype="f4", alignment=1), dtype="f")
            .reshape(h, w, 3)[::-1]
            .copy()
        )
        for name, vao, buf in animated:
            vao.release()
            buf.release()
        if post:
            return finish_frame(raw, f, 720 if w >= 720 else w)
        return raw

    return frame
