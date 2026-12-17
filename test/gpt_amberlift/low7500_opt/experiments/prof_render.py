import os
import sys
import time
from pathlib import Path

import numpy as np

ORIG = Path(os.environ.get("SRC_DIR", "/workspace/test/gpt_amberlift/low7500"))
sys.path.insert(0, str(ORIG / "src"))

import cv2 as cv
import moderngl as gl

import paint
import scene
from fx import grade
from model import A, Mesh, Path, Y, Z, norm, np, rad, root, sat

GL = ORIG / "src"


def view(eye, aim, fovy, ratio, up=Y, near=0.08, far=80):
    z = norm(eye - aim)
    x = norm(np.cross(up, z))
    y = np.cross(z, x)
    m = np.eye(4)
    m[:3, :3] = A([x, y, z])
    m[:3, 3] = -m[:3, :3] @ eye
    s = np.tan(rad(fovy / 2))
    pr = A(
        [
            [1 / (s * ratio), 0, 0, 0],
            [0, 1 / s, 0, 0],
            [0, 0, -(far + near) / (far - near), -2 * near * far / (far - near)],
            [0, 0, -1, 0],
        ]
    )
    return pr @ m, (x * 2 * s * ratio, y * 2 * s, -z)


def camera(t):
    s = t / 5
    return (
        A([-0.98, 0.544, 1.49]) + A([0.071, -0.011, -0.11]) * s,
        A([0.038 - 0.009 * s, 0.235 + 0.0032 * s, 0.156]),
        53.6,
    )


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


class T:
    def __init__(self):
        self.t = {}
        self.order = []

    def add(self, k, dt):
        if k not in self.t:
            self.t[k] = 0.0
            self.order.append(k)
        self.t[k] += dt

    def report(self, n):
        total = sum(self.t.values())
        for k in self.order:
            print(f"    {k:24s} {self.t[k] / n * 1000:8.3f}")
        print(f"    {'SUM':24s} {total / n * 1000:8.3f}")


def grade_profiled(a, t, proj, info, tm):
    # instrumented copy of fx.grade
    from model import Rng, ease, mix, sin
    from scene import action

    h, w = a.shape[:2]
    t0 = time.perf_counter()
    # --- steam ---
    m = np.zeros((480, 270), np.float32)
    for j in range(2):
        path = []
        for u in np.arange(0.0, 1, 0.018):
            age = u * 0.76
            p = action(t - age)
            wv = p["cup"] + p["cr"] @ [0.007 - 0.021 * j, 0.101, 0.0]
            now = info["cup"] + info["cr"] @ [0.007 - 0.021 * j, 0.101, 0.0]
            wv = mix(wv, now, 0.78)
            x = 0.008 * sin(t * 5 + u * 13 + j * 0.46) + 0.016 * sin(t * 4.2 - u * 10 + j * 0.51)
            wv += [(x - 0.016 * u) * (0.4 + u), u * 0.232, 0.013 * sin(t * 4 + u * 18)]
            q = proj(wv) * [270, 480]
            path.append(q)
            if len(path) > 1:
                alpha = (
                    (0.54 - j * 0.24)
                    * (1 - u**1.4)
                    * ease(u * 14)
                    * (0.85 + 0.14 * sin(27 * u + t * 7.0))
                )
                alpha *= 1 - 0.74 * info["up"] ** 4
                cv.line(m, tuple(np.int32(path[-2])), tuple(np.int32(q)), alpha, 2 + int(u * 4))
    m = cv.GaussianBlur(m, (0, 0), 1.38) + cv.GaussianBlur(m, (0, 0), 4.7) * 0.4
    steam = cv.resize(m, (a.shape[1], a.shape[0]))[:, :, None]
    tm.add("grade_steam", time.perf_counter() - t0)

    t0 = time.perf_counter()
    a = mix(a, np.float32([1.0, 0.885, 0.737]), steam)
    tm.add("grade_mix_steam", time.perf_counter() - t0)

    t0 = time.perf_counter()
    glow = cv.resize(np.maximum(0, a - 0.62), (180, 320), interpolation=cv.INTER_AREA)
    tm.add("grade_glow_resize", time.perf_counter() - t0)
    t0 = time.perf_counter()
    emission = cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
    tm.add("grade_glow_blur", time.perf_counter() - t0)
    t0 = time.perf_counter()
    a += cv.resize(emission, (w, h))
    tm.add("grade_glow_add", time.perf_counter() - t0)
    t0 = time.perf_counter()
    from fx import falloff

    a *= falloff(h, w)
    tm.add("grade_falloff", time.perf_counter() - t0)
    t0 = time.perf_counter()
    lum = cv.cvtColor(a, cv.COLOR_RGB2GRAY)
    tm.add("grade_lum", time.perf_counter() - t0)
    t0 = time.perf_counter()
    a = 0.906 * a + 0.094 * lum[:, :, None]
    a = (a - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012])
    a = np.minimum(a, 0.83) + 0.181 * (1 - np.exp(-np.maximum(a - 0.83, 0.0) * 6.6))
    tm.add("grade_tonemap", time.perf_counter() - t0)
    t0 = time.perf_counter()
    a = cv.GaussianBlur(a, (0, 0), 0.73 * w / 720)
    tm.add("grade_blur_full", time.perf_counter() - t0)
    t0 = time.perf_counter()
    grain = Rng(900 + int(t * 12)).standard_normal((640, 360), dtype="f")
    a += cv.resize(grain, (w, h))[:, :, None] * 0.0048
    tm.add("grade_grain", time.perf_counter() - t0)
    t0 = time.perf_counter()
    out = np.uint8(sat(a) * 255 + 0.5)
    tm.add("grade_quantize", time.perf_counter() - t0)
    return out


def build_ctx(w):
    h = w * 16 // 9
    ctx = gl.create_standalone_context(backend="egl")
    return ctx, h


def main():
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1080
    nframes = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    crowd = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    if crowd:
        # mimic proofs/crowd.py staging
        base = scene.animate
        scene.snow = lambda *args: None

        def stage(mesh, t):
            a = base(mesh, t)
            for i in range(1, crowd):
                actor = Mesh(compact=True)
                ti = (t + 0.47 * i) % 5
                with actor.at([(0.5 * (i % 4) - 0.75), 0.17 * (i // 4), -0.25 * (i // 4)]):
                    scene.character(actor, ti, scene.action(ti))
                for k, batch in actor.pack().items():
                    mesh.batches[k].append(batch)
            return a

        scene.animate = stage
        cam_override = (A([-0.5, 0.51, 2.87]), A([-0.10, 0.26, 0.12]), 52.0)
        cam_fn = lambda t: cam_override
    else:
        cam_fn = camera

    h = w * 16 // 9
    ctx = gl.create_standalone_context(backend="egl")
    program = ctx.program(
        vertex_shader="""#version 330
 in vec3 P,N,C;in vec2 T; in float S;
 out vec3 pos,normal,color;out vec2 uv;out float spec;
 uniform mat4 mvp;
 void main(){pos=P;normal=N;color=C;uv=T;spec=S;gl_Position=mvp*vec4(P,1.);}
 """,
        fragment_shader=(GL / "diffuse.glsl").read_text(),
    )
    shadow = ctx.program(
        vertex_shader="""#version 330
 in vec3 p; uniform mat4 mvp;void main(){gl_Position=mvp*vec4(p,1.);}
 """,
        fragment_shader="""#version 330
 void main(){}
 """,
    )
    contact = ctx.program(
        vertex_shader="""#version 330
 out vec2 uv;
 void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
 """,
        fragment_shader=(GL / "contact.glsl").read_text(),
    )
    plane = ctx.vertex_array(contact, [])
    textures = {}
    art = paint.make()
    still = Mesh()
    scene.environment(still, art)
    for name, a in art.items():
        rgb = np.uint8(sat(a[:, :, :3] * 0.5) * 255 + 0.5)
        if a.shape[2] == 4:
            rgb = np.dstack([rgb, np.uint8(a[:, :, 3] * 255)])
        tex = ctx.texture(a.shape[1::-1], rgb.shape[2], rgb[::-1].copy().tobytes())
        tex.build_mipmaps()
        tex.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        textures[name] = tex
    shade = ctx.depth_texture((1536, 1536))
    shade.repeat_x = False
    shade.repeat_y = False
    shf = ctx.framebuffer(depth_attachment=shade)
    raw = ctx.texture((w, h), 4, dtype="f2")
    geo = ctx.texture((w, h), 4, dtype="f4")
    geo.filter = (gl.NEAREST, gl.NEAREST)
    fb = ctx.framebuffer([raw, geo], ctx.depth_renderbuffer((w, h)))
    final = ctx.framebuffer(ctx.texture((w, h), 4, dtype="f2"))
    key = scene.key
    lamp, _ = view(key, A([0, 0.14, 0.15]), 112, 1, Z, 0.16, 4.0)

    def matrix(prog, k, m):
        prog[k].write(m.T.astype("f").tobytes())

    matrix(program, "lamp", lamp)
    matrix(shadow, "mvp", lamp)
    program["map"] = 1
    program["tex"] = 0
    program["key"] = tuple(key)
    contact["src"] = 0
    contact["geo"] = 1

    def upload(mesh):
        result = []
        for name, v in mesh.pack().items():
            buf = ctx.buffer(v)
            vao = ctx.vertex_array(program, [(buf, "3f 3f 2f 3f 1f", "P", "N", "T", "C", "S")])
            cast = ctx.vertex_array(shadow, [(buf, "3f 36x", "p")])
            result.append((textures[name], vao, cast, buf))
        return result

    fixed = upload(still)

    def draw(t, tm=None, sync=False, use_grade=True):
        if tm is None:
            tm = T()
        t0 = time.perf_counter()
        eye, aim, fov = cam_fn(t)
        m, rays = view(eye, aim, fov, w / h)
        tm.add("view", time.perf_counter() - t0)
        t0 = time.perf_counter()
        dynamic = Mesh()
        info = scene.animate(dynamic, t)
        tm.add("animate", time.perf_counter() - t0)
        t0 = time.perf_counter()
        moving = upload(dynamic)
        tm.add("upload_dynamic", time.perf_counter() - t0)
        t0 = time.perf_counter()
        ctx.enable(gl.DEPTH_TEST)
        shf.use()
        shf.clear()
        for tex, vao, cast, b in fixed + moving:
            cast.render()
        if sync:
            ctx.finish()
        tm.add("shadow_pass", time.perf_counter() - t0)
        t0 = time.perf_counter()
        fb.use()
        fb.clear()
        matrix(program, "mvp", m)
        program["eye"] = tuple(eye)
        program["mug"] = tuple(info["cup"])
        shade.use(1)
        for tex, vao, cast, b in fixed + moving:
            tex.use(0)
            vao.render()
        if sync:
            ctx.finish()
        tm.add("main_pass", time.perf_counter() - t0)
        t0 = time.perf_counter()
        ctx.disable(gl.DEPTH_TEST)
        final.use()
        raw.use(0)
        geo.use(1)
        for k, r in zip(["dx", "dy", "front"], rays):
            contact[k] = tuple(r)
        plane.render(vertices=3)
        if sync:
            ctx.finish()
        tm.add("contact_pass", time.perf_counter() - t0)
        t0 = time.perf_counter()
        a = np.frombuffer(final.read(components=3, dtype="f4"), dtype="f").reshape(h, w, 3)[::-1].copy()
        tm.add("readback", time.perf_counter() - t0)
        t0 = time.perf_counter()
        for tex, vao, cast, b in moving:
            vao.release()
            cast.release()
            b.release()
        tm.add("release_dynamic", time.perf_counter() - t0)
        if use_grade:
            t0 = time.perf_counter()
            out = grade(a, t, lambda p: project(m, A(p)), info)
            tm.add("grade_total", time.perf_counter() - t0)
        else:
            out = None
        return out

    # warmup
    draw(0.0, T())
    # measure no-sync (real)
    ft = T()
    t0 = time.perf_counter()
    for i in range(nframes):
        draw(i / 30.0, ft)
    total = time.perf_counter() - t0
    print(f"crowd={crowd} w={w} REAL draw {total / nframes * 1000:.2f} ms/frame")
    ft.report(nframes)
    # measure with sync
    st = T()
    t0 = time.perf_counter()
    for i in range(nframes):
        draw(i / 30.0, st, sync=True)
    total = time.perf_counter() - t0
    print(f"crowd={crowd} w={w} SYNCED draw {total / nframes * 1000:.2f} ms/frame")
    st.report(nframes)
    print("cv threads", cv.getNumThreads())


if __name__ == "__main__":
    main()
