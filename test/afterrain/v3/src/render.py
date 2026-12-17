"""Perspective pass and video output. World units in metres."""

import os
import subprocess
import sys
import time

import cv2 as cv
import moderngl as gl

import actor
import art
import deck
from model import A, Mesh, Path, Y, norm, np, rad, root, sat


def view(eye, aim, fovy, ratio, up=Y, near=0.06, far=110):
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


def build(w):
    h = w * 16 // 9
    ctx = gl.create_standalone_context(backend="egl")
    shader = ctx.program(
        vertex_shader="""#version 330
    in vec3 P,N,C;in vec2 T;in float S;
    out vec3 pos,nor,col;out vec2 uv;out float tag;
    uniform mat4 vp;
    void main(){pos=P;nor=N;col=C;uv=T;tag=S;gl_Position=vp*vec4(P,1);}
    """,
        fragment_shader=Path(__file__).with_name("light.glsl").read_text(),
    )
    shader["tex"] = 0
    shader["portrait"] = 1
    shader["cloth"] = 4
    shader["skin"] = 5
    atlas = {}
    for name, im in art.library().items():
        pixels = np.uint8(sat(im[::-1] * 0.5) * 255 + 0.5)
        tex = ctx.texture(im.shape[1::-1], 3, pixels.tobytes())
        tex.build_mipmaps()
        tex.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
        atlas[name] = tex
    atlas["paint"].use(1)
    atlas["sleeve"].use(4)
    atlas["flesh"].use(5)
    contact = ctx.program(
        vertex_shader="""#version 330
    out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
    """,
        fragment_shader=Path(__file__).with_name("contact.glsl").read_text(),
    )
    contact["src"] = 2
    contact["geo"] = 3
    plane = ctx.vertex_array(contact, [])
    paint = ctx.texture((w, h), 4, dtype="f2")
    depth = ctx.texture((w, h), 4, dtype="f4")
    depth.filter = gl.NEAREST, gl.NEAREST
    depth.repeat_x = depth.repeat_y = False
    fbo = ctx.framebuffer([paint, depth], ctx.depth_renderbuffer((w, h)))
    out = ctx.framebuffer(ctx.texture((w, h), 4, dtype="f2"))

    def upload(mesh):
        result = []
        for name, v in mesh.pack().items():
            buf = ctx.buffer(v)
            vao = ctx.vertex_array(shader, [(buf, "3f 3f 2f 3f 1f", "P", "N", "T", "C", "S")])
            result.append((name, vao, buf))
        return result

    fixed = Mesh()
    deck.make(fixed)
    geo = upload(fixed)

    def frame(f, mode=0):
        t = f / 30
        camera = deck.camera(t)
        eye = camera[0]
        m, rays = view(*camera, w / h)
        dynamic = Mesh()
        actor.draw(dynamic, t)
        deck.move(dynamic, t)
        animated = upload(dynamic)
        ctx.enable(gl.DEPTH_TEST)
        fbo.use()
        fbo.clear(0.21, 0.24, 0.35)
        shader["vp"].write(m.T.astype("f").tobytes())
        shader["eye"] = tuple(eye)
        if "time" in shader:
            shader["time"] = t
        shader["mode"] = mode
        for name, vao, buf in geo + animated:
            if mode in (1, 3):
                name = {"sleeve": "twill", "shell": "twill", "locks": "curl"}.get(name, name)
            atlas[name].use(0)
            vao.render()
        out.use()
        ctx.disable(gl.DEPTH_TEST)
        for k, r in zip(["dx", "dy", "front"], rays):
            contact[k] = tuple(r)
        paint.use(2)
        depth.use(3)
        plane.render(vertices=3)
        raw = (
            np.frombuffer(out.read(components=3, dtype="f4", alignment=1), dtype="f")
            .reshape(h, w, 3)[::-1]
            .copy()
        )
        for name, vao, buf in animated:
            vao.release()
            buf.release()
        return finish(raw, f)

    return frame


def finish(a, f):
    h, w = a.shape[:2]
    bright = cv.resize(np.maximum(a - 0.71, 0), (144, 256), interpolation=cv.INTER_AREA)
    glow = 0.38 * cv.GaussianBlur(bright, (0, 0), 3) + 0.61 * cv.GaussianBlur(bright, (0, 0), 11)
    a += cv.resize(glow, (w, h))
    yy, xx = np.mgrid[:256, :144].astype("f")
    edge = 1 - 0.176 * ((xx / 144 - 0.489) ** 2 + (yy / 256 - 0.48) ** 2) * 2.22
    a *= cv.resize(edge, (w, h))[:, :, None]
    a = 0.836 * a + 0.164 * cv.cvtColor(a, cv.COLOR_RGB2GRAY)[:, :, None]
    a = a * 0.957 + np.float32([0.012, 0.008, 0.015])
    a = cv.GaussianBlur(a, (0, 0), w / 720 * 0.82)
    a = np.minimum(a, 0.87) + 0.13 * (1 - np.exp(-7.7 * np.maximum(0, a - 0.87)))
    return np.uint8(sat(a) * 255 + 0.5)


def main():
    start = time.monotonic()
    proof = root / "proof"
    proof.mkdir(exist_ok=True)
    if sys.argv[1:]:
        render = build(int(sys.argv[1]))
        mode = int(os.getenv("MODE", "0"))
        for f in map(int, sys.argv[2:]):
            im = render(f, mode)
            cv.imwrite(str(proof / f"{mode}_{f}.png"), im[:, :, ::-1])
        return
    render = build(1080)
    name = proof / "silent.mp4"
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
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
        "14",
        "-threads",
        "4",
        "-movflags",
        "+faststart",
        str(name),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for f in range(180):
            frame = cv.resize(render(f), (720, 1280), interpolation=cv.INTER_AREA)
            pipe.stdin.write(frame.tobytes())
            if f % 30 == 0:
                print(f, round(time.monotonic() - start, 2), flush=True)
    if pipe.returncode:
        raise SystemExit(pipe.returncode)
    dest = "Stella_v3_Close.mp4" if os.getenv("CLOSE") else "Stella_v3.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(name),
            "-i",
            str(root / "data/Harbour.m4a"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(root.parent / dest),
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
