import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import cv2 as cv
import moderngl as gl

import paint
import scene
from fx import grade
from model import A, Mesh, Path, Y, Z, norm, np, rad, root, sat

GL = Path(__file__).parent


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


def build(w):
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
    cv.setNumThreads(int(os.environ.get("CEDAR_THREADS", "6")))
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
        info = scene.animate(dynamic, t)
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
        program["mug"] = tuple(info["cup"])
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


def main():
    import tempfile

    from radio import track

    start = time.time()
    if len(sys.argv) > 1:
        # Frames are zero-based. The first argument is the render width.
        w = int(sys.argv[1])
        draw = build(w)
        (root / "proofs").mkdir(exist_ok=True)
        for f in map(int, sys.argv[2:]):
            img = draw(f / 30.0)
            cv.imwrite(str(root / "proofs" / f"{f}.png"), img[:, :, ::-1])
            print(f, round(time.time() - start, 2), flush=True)
        return
    draw = build(1080)
    target = root / "Cedar_Pass_7500.mp4"
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        wav = Path(tmp) / "radio.wav"
        track(wav)
        movie = Path(tmp) / "diner.mp4"
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "720x1280",
            "-framerate",
            "30",
            "-i",
            "pipe:0",
            "-i",
            str(wav),
            "-vf",
            "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_range",
            "tv",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "15",
            "-threads",
            "4",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=Cedar Pass",
            str(movie),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:

            def consume(f, job):
                img = cv.resize(draw.finish(job), (720, 1280), interpolation=cv.INTER_AREA)
                pipe.stdin.write(img.tobytes())
                if f % 30 == 0:
                    print(f, round(time.time() - start, 2), flush=True)

            with ThreadPoolExecutor(max_workers=1) as pool:
                pending = []
                for f in range(150):
                    job = draw.raw(f / 30.0)
                    pending.append(pool.submit(consume, f, job))
                    if len(pending) >= 2:
                        pending.pop(0).result()
                for future in pending:
                    future.result()
        if pipe.returncode:
            raise SystemExit(pipe.returncode)
        movie.replace(target)
    print(target, round(time.time() - start, 2), flush=True)


if __name__ == "__main__":
    main()
