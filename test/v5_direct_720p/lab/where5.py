"""Where a V5 frame's time goes, and what shading each pixel once would change.

Usage, through lab/run v5 NAME ../lab/where5.py @ MODE [V5_FRAMES]:
    MODE v5      the V5 copy as it is.  Keeps its 300 frames in frames.rgb.
    MODE pixel   the light pass runs once per pixel instead of once per sample.  Coverage stays
                 four samples.  GL_SAMPLE_SHADING is switched off and the room shader's
                 sample-zero test is removed from a private copy of light.glsl, because any use
                 of gl_SampleID makes a shader run per sample.  V5_FRAMES names a frames.rgb
                 from a v5 run, and every frame is compared with it.
    MODE centroid  as pixel, with the light shader's inputs taken at a covered point of the
                 pixel (centroid) instead of its centre, which can lie outside a thin triangle.
    MODE taps18  V5's per-sample light pass, with contact shading taking every other one of
                 its 36 taps.
    MODE copy    whichever copy this runs in, as it stands (used on v6/).  Keeps its frames in
                 frames.rgb and compares them with V5_FRAMES.

Meshes are prepared first.  The frame loop is timed three times as the movie runs it, drawing
with packed RGB readback, with the card's busy time taken from this process's DRM client
record.  The first loop starts rested, the later ones are at the sustained power limit.  One
more loop puts a GL timer query around each pass, and five frames count fragment shader runs.
"""
import ctypes
import json
import os
import shutil
import sys
import tempfile
from contextlib import ExitStack, contextmanager
from pathlib import Path
from time import perf_counter as now
from time import process_time

import numpy as np
from PIL import Image

import benchmark as b
import look
import table_render as t
from storage import output
from table_render import play, sound

name, mode = sys.argv[1], sys.argv[2]
assert name.isidentifier() and mode in ("v5", "pixel", "centroid", "taps18", "copy")
dest = output(t.OUT / "verification" / Path.cwd().name / name)
dest.mkdir(parents=True)
n, W, H = 300, 720, 1280
SHEET = (23, 106, 162, 243, 295)
before = t.sources()
if mode == "v5":
    audit = json.loads((t.OUT / "verification/v5/a_fast_r2/result.json").read_text())["frames"]
t.verify()
t.packed.mesh_type()
play.make_cast(reuse_maps=True)
with ExitStack() as stack:
    copies = []
    for f, layers, common in t._scenes(stack, 3, n):
        for layer in layers:
            layer["mesh"] = {k: v.copy() for k, v in layer["mesh"].items()}
        copies.append((f, layers, common))


def card_ns():
    """Render-engine nanoseconds of this process's DRM clients."""
    clients = {}
    for fd in Path("/proc/self/fd").iterdir():
        try:
            if not os.readlink(fd).startswith("/dev/dri/"):
                continue
            text = (Path("/proc/self/fdinfo") / fd.name).read_text()
        except OSError:
            continue
        rows = dict(line.split(":", 1) for line in text.splitlines() if ":" in line)
        if "drm-client-id" in rows:
            clients[int(rows["drm-client-id"])] = int(rows.get("drm-engine-render", "0 ns").split()[0])
    return sum(clients.values())


def scenes():
    return ((f, list(layers), common) for f, layers, common in copies)


def movie_loop(s):
    wall, cpu, card = now(), process_time(), card_ns()
    images = [im for f, im in t.images(s, scenes(), 3, packed_rgb=True)]
    s.ctx.finish()
    row = dict(wall=now() - wall, cpu=process_time() - cpu, card=(card_ns() - card) / 1e9)
    assert len(images) == n and s.ctx.error == "GL_NO_ERROR"
    return row, images


def passes(s):
    """Card seconds per pass over the 300 frames, in the order Look.render runs them."""
    ctx, A, gl = s.ctx, look.A, look.gl
    query = ctx.query(time=True)
    total = {}

    @contextmanager
    def span(key):
        with query:
            yield
        total[key] = total.get(key, 0) + query.elapsed

    buf = ctx.buffer(reserve=4 * W * H)
    for f, layers, common in scenes():
        layers.append(dict(draws=play.fixed))
        camera = play.lenses[f]
        eye, aim = A(camera[0], dtype=float), A(camera[1], dtype=float)
        m, rays = look.view(eye, aim, *camera[2:], s.w / s.h)
        vp = m.T.astype("f").tobytes()
        ctx.enable(gl.DEPTH_TEST)
        s.many.use()
        with span("clear"):
            s.many.clear(*look.CLEAR)
        fresh, batches = [], []
        with span("upload"):
            for layer in layers:
                new = s.upload(layer["mesh"]) if "mesh" in layer else []
                fresh.extend(new)
                batches.append((layer, list(layer.get("draws", [])) + new))
        try:
            with span("depth"):
                s._settle(batches, vp)
            with span("shade"):
                for shader in s.shaders:
                    shader["vp"].write(vp)
                    shader["eye"] = tuple(eye)
                s.set(common)
                for layer, draws in batches:
                    s.set(layer.get("uniforms"))
                    for sampler, key in layer.get("bind", {}).items():
                        s.atlas[key].use(s.units[sampler])
                    for key, vao, _ in draws:
                        s.atlas[key].use(0)
                        vao.render()
        finally:
            s._settled()
            s.release(fresh)
            ctx.disable(gl.DEPTH_TEST)
        with span("resolve"):
            s.fbo.use()
            s.spread[0].use(2)
            s.spread[1].use(3)
            s.merge.render(vertices=3)
        s.spread[1].use(0)
        row, plane = s.row
        with span("contact"):
            row.use()
            for k, r in zip(["dx", "dy"], rays):
                s.reach[k] = tuple(r)
            plane.render(vertices=3)
            s.steps.use(s.spare)
            s.out.use()
            for k, r in zip(["dx", "dy", "front"], rays):
                s.contact[k] = tuple(r)
            s.paint.use(2)
            s.depth.use(3)
            s.plane.render(vertices=3)
        with span("glow"):
            s._pass(0, s.bright, [s.lit])
            s._pass(1, s.across, s.bright[1])
            s._pass(2, s.glow, s.across[1])
        with span("grade focus shoulder"):
            s.lit.use(2)
            s.glow[1][0].use(3)
            s.final[1][0].bind_to_image(0, read=False, write=True)
            s.tile.run(*s.groups)
            ctx.memory_barrier(gl.TEXTURE_FETCH_BARRIER_BIT | gl.FRAMEBUFFER_BARRIER_BIT
                               | gl.TEXTURE_UPDATE_BARRIER_BIT)
        with span("read"):
            s.final[0].read_into(buf, components=4, alignment=4)
    ctx.finish()
    buf.release()
    assert ctx.error == "GL_NO_ERROR"
    return {k: v / 1e9 for k, v in total.items()}


def shaded(s, frames=(0, 75, 150, 225, 299)):
    """Fragment shader runs in one whole frame, every pass included."""
    g = ctypes.CDLL("libGL.so.1")
    g.glBeginQuery.argtypes = (ctypes.c_uint, ctypes.c_uint)
    g.glEndQuery.argtypes = (ctypes.c_uint,)
    g.glGetQueryObjectui64v.argtypes = (ctypes.c_uint, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint64))
    ident = ctypes.c_uint()
    g.glGenQueries(1, ctypes.byref(ident))
    buf = s.ctx.buffer(reserve=4 * W * H)
    counts = {}
    for f in frames:
        _, layers, common = copies[f]
        g.glBeginQuery(0x82F4, ident.value)
        s.render(list(layers) + [dict(draws=play.fixed)], play.lenses[f], common, readback=buf)
        g.glEndQuery(0x82F4)
        value = ctypes.c_uint64()
        g.glGetQueryObjectui64v(ident.value, 0x8866, ctypes.byref(value))
        counts[f] = value.value
    g.glDeleteQueries(1, ctypes.byref(ident))
    buf.release()
    assert s.ctx.error == "GL_NO_ERROR"
    return counts


def once_per_pixel():
    folder = Path(tempfile.mkdtemp(dir=dest))
    for path in look.HERE.glob("*.glsl"):
        shutil.copy(path, folder)
    light = (folder / "light.glsl").read_text()
    old = ("#ifdef COMPACT_SURFACE\n    geom=gl_SampleID==0 ? vec4(n,length(eye-pos)) : vec4(0.);\n"
           "#else\n    geom=vec4(n,length(eye-pos));\n#endif\n")
    assert light.count(old) == 1 and light.count("gl_SampleID") == 1
    if mode != "taps18":
        light = light.replace(old, "    geom=vec4(n,length(eye-pos));\n")
    else:
        contact = (folder / "contact.glsl").read_text()
        loop = "for(int i=0;i<36;i++){"
        assert contact.count(loop) == 1
        (folder / "contact.glsl").write_text(contact.replace(loop, "for(int i=0;i<36;i+=2){"))
    vertex = look.VERTEX
    if mode == "centroid":
        ins = "in vec3 pos,nor,col;\nin vec2 uv;\nin float tag;\n"
        outs = "out vec3 pos,nor,col;out vec2 uv;out float tag;\n"
        assert light.count(ins) == 1 and vertex.count(outs) == 1
        light = light.replace(ins, "centroid in vec3 pos,nor,col;\ncentroid in vec2 uv;\ncentroid in float tag;\n")
        look.VERTEX = vertex.replace(outs, "centroid out vec3 pos,nor,col;centroid out vec2 uv;centroid out float tag;\n")
    (folder / "light.glsl").write_text(light)
    home, look.HERE = look.HERE, folder
    try:
        s = play.open_stage(720, 4)
    finally:
        look.HERE, look.VERTEX = home, vertex
        shutil.rmtree(folder)
    if mode != "taps18":
        s.ctx.disable_direct(play.GL_SAMPLE_SHADING)
    return s


def array(image):
    return np.frombuffer(image.tobytes(), np.uint8).reshape(H, W, 3)


def compare(images, reference):
    """Each frame against the V5 frame, and a sheet of the places that differ most."""
    ref = np.memmap(reference, np.uint8, "r", shape=(n, H, W, 3))
    square, over, top, tiles = 0.0, np.zeros(3), 0, []
    specks, speckled = 0, []
    per_frame = []
    for i, image in enumerate(images):
        a, c = ref[i].astype(np.int16), array(image).astype(np.int16)
        d = np.abs(c - a)
        sq = float((d.astype(np.float64) ** 2).sum())
        square += sq
        per_frame.append(10 * np.log10(255 ** 2 / max(sq / d.size, 1e-12)))
        over += [(d > k).mean() for k in (2, 8, 16)]
        top = max(top, int(d.max()))
        wild = int((d.max(2) > 48).sum())
        specks += wild
        if wild:
            speckled.append(i)
        if i in SHEET:
            box = 160
            total = d.sum(2).astype(np.float64).cumsum(0).cumsum(1)
            total = np.pad(total, ((1, 0), (1, 0)))
            windows = total[box:, box:] - total[:-box, box:] - total[box:, :-box] + total[:-box, :-box]
            y, x = np.unravel_index(windows.argmax(), windows.shape)
            cut = np.s_[y:y + box, x:x + box]
            row = [a[cut], c[cut], np.minimum(d[cut] * 16, 255)]
            tiles.append(np.concatenate([np.kron(p.astype(np.uint8), np.ones((3, 3, 1), np.uint8)) for p in row], 1))
            Image.fromarray(np.concatenate([a, c], 1).astype(np.uint8)).save(dest / f"pair_{i:03d}.png")
    Image.fromarray(np.concatenate(tiles, 0)).save(dest / "most_different.png")
    return dict(psnr=10 * np.log10(255 ** 2 / (square / (n * H * W * 3))),
                psnr_worst_frame=float(min(per_frame)), worst_frame=int(np.argmin(per_frame)),
                share_over_2_8_16=list(over / n), largest=top, pixels_over_48=specks,
                frames_with_pixels_over_48=len(speckled), first_such_frames=speckled[:12])


record = dict(mode=mode, frames=n)
s = play.open_stage(720, 4) if mode in ("v5", "copy") else once_per_pixel()
assert s.tiled and (s.w, s.h) == (W, H) and s.samples == 4 and s.ctx.error == "GL_NO_ERROR"
gl = ctypes.CDLL("libGL.so.1")
gl.glIsEnabled.restype = ctypes.c_ubyte
record["sample_shading"] = bool(gl.glIsEnabled(play.GL_SAMPLE_SHADING))
loops = []
for trial in range(3):
    row, images = movie_loop(s)
    loops.append(row)
    if trial == 0:
        if mode == "v5":
            for i, im in enumerate(images):
                assert b.sha(im.tobytes()) == audit[i]["rgb"]
        if mode in ("v5", "copy"):
            with open(dest / "frames.rgb", "wb") as handle:
                for im in images:
                    handle.write(im.tobytes())
        if mode != "v5":
            record["against_v5"] = compare(images, sys.argv[3])
    del images
record["movie_loops"] = loops
card = card_ns()
record["card_seconds_per_pass"] = passes(s)
record["card_seconds_in_that_loop"] = (card_ns() - card) / 1e9
record["fragment_shader_runs"] = shaded(s)
record["device"] = s.ctx.info["GL_RENDERER"]
print(json.dumps(record))
assert t.sources() == before
sound.dump(dest / "where.json", record)
