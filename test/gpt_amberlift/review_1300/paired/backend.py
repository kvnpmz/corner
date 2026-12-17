import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import cv2 as cv
import moderngl as gl

import stage
from fx import grade
from model import A, Mesh, Path, Y, Z, norm, np, rad, root, sat

GL = Path(__file__).parent


def view(eye, aim, fovy, ratio, up=Y, near=0.03, far=240):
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


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


def build(w, environment, animate, camera, light):
    h = w * 16 // 9
    ctx = stage.ctx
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
    textures = stage.textures
    cv.setNumThreads(int(os.environ.get("CEDAR_THREADS", "6")))
    still = Mesh()
    environment(still)
    shade = ctx.depth_texture((1536, 1536))
    shade.repeat_x = False
    shade.repeat_y = False
    shf = ctx.framebuffer(depth_attachment=shade)
    raw = ctx.texture((w, h), 4, dtype="f2")
    geo = ctx.texture((w, h), 4, dtype="f4")
    geo.filter = (gl.NEAREST, gl.NEAREST)
    fb = ctx.framebuffer([raw, geo], ctx.depth_renderbuffer((w, h)))
    final = ctx.framebuffer(ctx.texture((w, h), 4, dtype="f2"))
    def matrix(prog, k, m):
        prog[k].write(m.T.astype("f").tobytes())

    program["map"] = 1
    program["tex"] = 0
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

    dyn = {"cap": 0, "buf": None, "main": None, "cast": None, "flat": None}

    def ensure_rows(rows):
        if rows <= dyn["cap"]:
            return
        cap = 1024
        while cap < rows:
            cap *= 2
        for key in ("main", "cast"):
            if dyn[key] is not None:
                dyn[key].release()
        if dyn["buf"] is not None:
            dyn["buf"].release()
        buf = ctx.buffer(reserve=cap * 48, dynamic=True)
        dyn["buf"] = buf
        dyn["main"] = ctx.vertex_array(program, [(buf, "3f 3f 2f 3f 1f", "P", "N", "T", "C", "S")])
        dyn["cast"] = ctx.vertex_array(shadow, [(buf, "3f 36x", "p")])
        dyn["flat"] = np.empty((cap, 12), np.float32)
        dyn["cap"] = cap

    def flatten(mesh):
        entries = []
        total = 0
        for name, parts in mesh.batches.items():
            start = total
            for part in parts:
                total += len(part)
            entries.append((name, start, total - start))
        if total:
            ensure_rows(total)
            flat = dyn["flat"]
            at = 0
            for parts in mesh.batches.values():
                for part in parts:
                    n = len(part)
                    flat[at : at + n] = part
                    at += n
        return entries, total

    fixed = upload(still)

    def frame(t):
        eye, aim, fov = camera(t)
        m, rays = view(eye, aim, fov, w / h)
        dynamic = Mesh()
        info = animate(dynamic, t)
        key,center=light(t)
        contact["focusDist"].value = float(np.linalg.norm(eye-aim))
        program["feet"].value=info["feet"]
        program["daylight"].value=float(t<116/30.)
        lamp,_=view(key,center,115,1,Z,.12,12.)
        matrix(program, "lamp", lamp)
        matrix(shadow, "mvp", lamp)
        program["key"] = tuple(key)
        entries, total = flatten(dynamic)
        if total:
            dyn["buf"].write(dyn["flat"][:total])
        ctx.enable(gl.DEPTH_TEST)
        shf.use()
        shf.clear()
        for tex, vao, cast, b in fixed:
            cast.render()
        if total:
            dyn["cast"].render(vertices=total)
        fb.use()
        fb.clear()
        matrix(program, "mvp", m)
        program["eye"] = tuple(eye)
        shade.use(1)
        for tex, vao, cast, b in fixed:
            tex.use(0)
            vao.render()
        for name, start, count in entries:
            textures[name].use(0)
            dyn["main"].render(vertices=count, first=start)
        ctx.disable(gl.DEPTH_TEST)
        final.use()
        raw.use(0)
        geo.use(1)
        for k, r in zip(["dx", "dy", "front"], rays):
            contact[k] = tuple(r)
        plane.render(vertices=3)
        a = np.frombuffer(final.read(components=3, dtype="f2"), dtype=np.float16).reshape(h, w, 3)[::-1].astype(
            np.float32
        )
        return a, t, m, info

    def finish(job):
        a, t, m, info = job
        return grade(a, t, lambda p: project(m, A(p)), info)

    def draw(t):
        return finish(frame(t))

    draw.raw = frame
    draw.finish = finish
    return draw


