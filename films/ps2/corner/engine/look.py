"""The painted look: painted light, contact shading and the finishing pass, all on the graphics card.

Moved from the Afterrain V4 study.  A frame is drawn in three steps:

  light    `light.glsl` paints every surface from its small maps and gives it the painted
           light of its material class.  It also records the normal and distance of each pixel.
  contact  `contact.glsl` darkens where nearby surfaces close in on each other.
  finish   `finish.glsl` adds the glow, edge falloff, desaturation, lift, soft focus and the
           highlight shoulder, with optional reduction to delivery size.

The study ran the finishing pass on the processor.  Here it is a chain of small shader stages,
so a frame never leaves the card until it is eight bits and finished.

Nothing happens at import.  A `Look` makes its own EGL context unless it is handed one.
"""

import ctypes
from pathlib import Path

import moderngl as gl
import numpy as np

import art
from model import A, Y, norm, rad

HERE = Path(__file__).resolve().parent
CELLS = (144, 256)
CLEAR = (0.21, 0.24, 0.35)
TILES = {(1080, 1920): (30, 10), (720, 1280): (32, 8)}
GL_RENDERBUFFER = 0x8D41
GL_DEPTH24_STENCIL8 = 0x88F0
GL_FRAMEBUFFER = 0x8D40
GL_DEPTH_STENCIL_ATTACHMENT = 0x821A
GL_FRAMEBUFFER_COMPLETE = 0x8CD5
GL_STENCIL_TEST = 0x0B90
GL_STENCIL_BUFFER_BIT = 0x400
GL_ALWAYS = 0x0207
GL_KEEP = 0x1E00
GL_REPLACE = 0x1E01
GL_EQUAL = 0x0202
GL_ZERO = 0
GL_SAMPLE_POSITION = 0x8E50
GL_SAMPLE_SHADING = 0x8C36

VERTEX = """#version 330
in vec3 P,N,C;in vec2 T;in float S;
out vec3 pos,nor,col;out vec2 uv;out float tag;
uniform mat4 vp;
void main(){pos=P;nor=N;col=C;uv=T;tag=S;gl_Position=vp*vec4(P,1);}
"""
CENTROID = VERTEX.replace("out ", "centroid out ")
NOTHING = "#version 330\nvoid main(){}\n"
LAYOUT = "3f 3f 2f 3f 1f"
PLANE = """#version 330
out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
"""
RESOLVE = """#version 330
uniform sampler2DMS colour,surface;
uniform int samples;
layout(location=0)out vec4 result;
layout(location=1)out float distance0;
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy);
    vec4 c=vec4(0.);
    for(int i=0;i<samples;i++)c+=texelFetch(colour,p,i);
    result=c/float(samples);
    distance0=texelFetch(surface,p,0).w;
}
"""


def view(eye, aim, fovy, ratio, up=Y, near=0.06, far=110):
    """View-projection matrix and the three rays the contact pass rebuilds positions from."""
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


def gaussian(sigma):
    """Half of the Gaussian kernel a blur of this sigma uses on float images, centre first."""
    radius = (int(round(sigma * 8 + 1)) | 1) // 2
    k = np.exp(-0.5 * (np.arange(-radius, radius + 1) / sigma) ** 2)
    half = np.zeros(64, "f")
    half[: radius + 1] = (k / k.sum())[radius:]
    return half, radius


class Look:
    """Render targets, programs and maps for one frame size.

    width    width of the lit frame; the height is 16:9 upright.
    deliver  width of the delivered frame, reduced on the card; None keeps the lit size.
    samples  multisampling of the light step.  0 is the study's own configuration.
    episode  GLSL for the episode's own materials (see `light.glsl`), with the names of any
             samplers it declares in `samplers`.
    tiled    use the Iris Xe fast path with four samples at a size listed in TILES. One
             workgroup grades 40 x 30 pixels plus a five-pixel border at 1080 x 1920, or
             40 x 32 plus a four-pixel border at 720 x 1280, enough for both blur passes.
             TILES holds, per lit size, the rows a workgroup writes and the rows each
             invocation takes.
    once     V6 lighting for 4x MSAA. Interpolate at a covered point (centroid) so thin
             triangles can shade the pixel even when they miss its centre. Average painted
             maps at the four sample offsets using UV derivatives. Coverage, depth and
             stencil stay per sample. Leave off for the original study and draft paths.
    """

    def __init__(self, width, deliver=None, samples=0, episode=None, samplers=(), ctx=None, *,
                 tiled=False, once=False):
        self.w, self.h = w, h = width, width * 16 // 9
        self.ctx = ctx = ctx or gl.create_standalone_context(backend="egl")
        self.samples = samples
        if once and samples != 4:
            raise ValueError("V6 lighting requires four MSAA samples")
        self.once = once
        self.taps = 4 if once else 1
        if once and (ctx.version_code >= 400 or "GL_ARB_sample_shading" in ctx.extensions):
            ctx.disable_direct(GL_SAMPLE_SHADING)
        self.paint = ctx.texture((w, h), 4, dtype="f2")
        self.depth = ctx.texture((w, h), 1 if samples else 4, dtype="f4")
        self.depth.filter = gl.NEAREST, gl.NEAREST
        self.depth.repeat_x = self.depth.repeat_y = False
        self.fbo = ctx.framebuffer([self.paint, self.depth], None if samples else ctx.depth_renderbuffer((w, h)))
        self.lit = ctx.texture((w, h), 4, dtype="f2")
        self.out = ctx.framebuffer(self.lit)
        self.many = self.first = None
        if samples:
            self.spread = [ctx.texture((w, h), 4, samples=samples, dtype=d) for d in ("f2", "f4")]
            self.many = ctx.framebuffer(self.spread)
            self._stencil(samples)
        vertex = CENTROID if self.once else VERTEX
        light = (HERE / "light.glsl").read_text()
        if self.once:
            # Keep these constants at shader compile time for repeatable map filtering.
            spots = ",".join(f"vec2({x},{y})" for x, y in self.offsets)
            light = light.replace("#version 330", f"#version 330\n#define ONCE\n#define SPOTS {spots}", 1)
        if episode:
            assert light.count("// EPISODE\n") == 1
            light = light.replace("// EPISODE\n", "#define EPISODE\n" + episode + "\n")
        self.shader = ctx.program(vertex_shader=vertex, fragment_shader=light)
        self.tiled = (tiled and samples == 4 and (w, h) in TILES
                      and ctx.version_code >= 430 and "Iris" in ctx.info["GL_RENDERER"]
                      and "Xe" in ctx.info["GL_RENDERER"])
        self.shaders = [self.shader]
        # The compact variant uses gl_SampleID, which forces sample shading.
        if self.tiled and not once:
            compact = light.replace("#version 330", "#version 430\n#define COMPACT_SURFACE", 1)
            self.shaders.append(ctx.program(vertex_shader=vertex, fragment_shader=compact))
        self.units = dict(tex=0, portrait=1, cloth=4, skin=5)
        for i, name in enumerate(samplers):
            self.units[name] = 6 + i
        for shader in self.shaders:
            for name, unit in self.units.items():
                if name in shader:
                    shader[name] = unit
        self.atlas = {}
        source = (HERE / "contact.glsl").read_text()
        defines = "#define MSAA\n" if samples else ""
        self.contact = ctx.program(vertex_shader=PLANE, fragment_shader="#version 330\n" + defines + source)
        if samples:
            self.contact["surface"] = 0
        self.contact["src"] = 2
        self.contact["geo"] = 3
        self.plane = ctx.vertex_array(self.contact, [])
        if samples:
            self.first = ctx.program(vertex_shader=vertex, fragment_shader=NOTHING)
            self.resolve = ctx.program(vertex_shader=PLANE, fragment_shader=RESOLVE)
            self.resolve["colour"] = 2
            self.resolve["surface"] = 3
            self.resolve["samples"] = samples
            self.merge = ctx.vertex_array(self.resolve, [])
            self.reach = ctx.program(vertex_shader=PLANE, fragment_shader="#version 330\n#define STEPS\n" + source)
            self.reach["taps"] = 36
            self.steps = ctx.texture((36, 1), 4, dtype="f4")
            self.steps.filter = gl.NEAREST, gl.NEAREST
            self.row = ctx.framebuffer(self.steps), ctx.vertex_array(self.reach, [])
            self.spare = 6 + len(samplers)
            self.contact["steps"] = self.spare
        self._finishing(deliver)
        self.clock = None


    def _stencil(self, samples):
        """Give the multisampled target 24-bit depth with a stencil plane. ModernGL has no call for it."""
        g = self.gl = ctypes.CDLL("libGL.so.1")
        store = ctypes.c_uint()
        g.glGenRenderbuffers(1, ctypes.byref(store))
        g.glBindRenderbuffer(GL_RENDERBUFFER, store)
        g.glRenderbufferStorageMultisample(GL_RENDERBUFFER, samples, GL_DEPTH24_STENCIL8, self.w, self.h)
        self.many.use()
        g.glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_STENCIL_ATTACHMENT, GL_RENDERBUFFER, store)
        assert g.glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE and self.ctx.error == "GL_NO_ERROR"
        self.many.depth_mask = True
        if self.once:
            # Query the bound MSAA framebuffer. Sample positions can vary across drivers.
            spot = (ctypes.c_float * 2)()
            offsets = []
            for i in range(samples):
                g.glGetMultisamplefv(GL_SAMPLE_POSITION, i, spot)
                offsets.append((spot[0] - 0.5, spot[1] - 0.5))
            self.offsets = offsets
        self.fbo.use()
        g.glDeleteRenderbuffers(1, ctypes.byref(store))

    def _settle(self, batches, vp):
        """Lay down the depth of every batch without shading, then let colour through once.

        Mark only samples that pass LESS, so clear depth (the far plane) stays empty.
        The first fragment at the winning depth consumes the mark. That preserves the
        original draw order on depth ties, including ties within one batch.
        """
        g, many = self.gl, self.many
        self.ctx.enable_direct(GL_STENCIL_TEST)
        g.glStencilMask(0xFF)
        g.glClearStencil(0)
        g.glClear(GL_STENCIL_BUFFER_BIT)
        g.glStencilFunc(GL_ALWAYS, 1, 0xFF)
        g.glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE)
        many.color_mask = ((False,) * 4,) * 2
        self.first["vp"].write(vp)
        for layer, draws in batches:
            for name, vao, buf in draws:
                vao.extra.render()
        many.color_mask = ((True,) * 4,) * 2
        many.depth_mask = False
        self.ctx.depth_func = "=="
        g.glStencilFunc(GL_EQUAL, 1, 0xFF)
        g.glStencilOp(GL_KEEP, GL_KEEP, GL_ZERO)

    def _settled(self):
        self.ctx.disable_direct(GL_STENCIL_TEST)
        self.ctx.depth_func = "<"
        self.many.depth_mask = True


    def _finishing(self, deliver):
        ctx, (w, h) = self.ctx, (self.w, self.h)
        source = (HERE / "finish.glsl").read_text()
        self.stage = []
        for k in range(7):
            if self.tiled and k in (3, 4, 5):
                self.stage.append(None)
                continue
            program = ctx.program(vertex_shader=PLANE, fragment_shader=f"#version 330\n#define STAGE {k}\n" + source)
            program["src"] = 2
            if "full" in program:
                program["full"] = (w, h)
            self.stage.append((program, ctx.vertex_array(program, [])))

        def target(size, dtype, count=1):
            textures = [ctx.texture(size, 4, dtype=dtype) for _ in range(count)]
            for t in textures:
                t.filter = gl.NEAREST, gl.NEAREST
                t.repeat_x = t.repeat_y = False
            return ctx.framebuffer(textures), textures

        self.bright = target(CELLS, "f4")
        self.across = target(CELLS, "f4", 2)
        self.glow = target(CELLS, "f4")
        self.grade = None if self.tiled else target((w, h), "f4")
        self.soft = None if self.tiled else target((w, h), "f4")
        self.final = target((w, h), "f1")
        narrow, wide = gaussian(3), gaussian(11)
        for k in (1, 2):
            program = self.stage[k][0]
            program["narrow"].write(narrow[0].tobytes())
            program["wide"].write(wide[0].tobytes())
            program["reach"] = (narrow[1], wide[1])
        self.stage[2][0]["other"] = 3
        focus = gaussian(w / 720 * 0.82)
        if self.tiled:
            rows, local = TILES[w, h]
            reach = focus[1]
            assert w % 40 == h % rows == rows % local == (rows + 2 * reach) % local == 0
            assert (rows + 2 * reach) * (40 + 2 * reach) * 16 <= 32768
            sizes = f"#define ROWS {rows}\n#define LOCAL {local}\n#define REACH {reach}\n"
            self.tile = ctx.compute_shader("#version 430\n#define STAGE 3\n#define TILE\n" + sizes + source)
            self.tile["src"], self.tile["glow"], self.tile["full"] = 2, 3, (w, h)
            self.tile["kernel"].write(focus[0][: reach + 1])
            self.tile["radius"] = reach
            self.groups = w // 40, h // rows
        else:
            self.stage[3][0]["glow"] = 3
            for k in (4, 5):
                self.stage[k][0]["kernel"].write(focus[0].tobytes())
                self.stage[k][0]["radius"] = focus[1]
        self.small = None
        if deliver and deliver != w:
            self.small = target((deliver, deliver * 16 // 9), "f1")
            self.stage[6][0]["small"] = (deliver, deliver * 16 // 9)

    def finish(self):
        """Run the finishing stages on the lit frame."""
        self.ctx.disable(gl.DEPTH_TEST)
        self._pass(0, self.bright, [self.lit])
        self._pass(1, self.across, self.bright[1])
        self._pass(2, self.glow, self.across[1])
        if self.tiled:
            self.lit.use(2)
            self.glow[1][0].use(3)
            self.final[1][0].bind_to_image(0, read=False, write=True)
            self.tile.run(*self.groups)
            self.ctx.memory_barrier(gl.TEXTURE_FETCH_BARRIER_BIT | gl.FRAMEBUFFER_BARRIER_BIT
                                    | gl.TEXTURE_UPDATE_BARRIER_BIT)
        else:
            self._pass(3, self.grade, [self.lit, self.glow[1][0]])
            self._pass(4, self.soft, self.grade[1])
            self._pass(5, self.final, self.soft[1])
        if self.small:
            self._pass(6, self.small, self.final[1])

    def _pass(self, index, target, inputs):
        target[0].use()
        for unit, texture in enumerate(inputs, 2):
            texture.use(unit)
        self.stage[index][1].render(vertices=3)


    def map(self, name, image):
        """Store a processed map (float, top row first) the way the study uploaded its own."""
        data = art.pixels(image)
        self._store(name, self.ctx.texture(image.shape[1::-1], 3, data.tobytes()), (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR))

    def plain(self, name, image, smooth=True):
        """Store eight-bit RGB (top row first) as it is, for a shader that reads it with texture()."""
        data = np.ascontiguousarray(np.asarray(image, dtype=np.uint8)[::-1])
        kind = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR) if smooth else (gl.NEAREST, gl.NEAREST)
        self._store(name, self.ctx.texture(data.shape[1::-1], 3, data.tobytes()), kind)

    def _store(self, name, texture, kind):
        if kind[0] == gl.LINEAR_MIPMAP_LINEAR:
            texture.build_mipmaps()
        texture.filter = kind
        if name in self.atlas:
            self.atlas.pop(name).release()
        self.atlas[name] = texture

    def maps(self, library):
        for name, image in library.items():
            self.map(name, image)

    def upload(self, packed, *, compact=False):
        """Only opt in for materials verified with the sample-zero surface shader."""
        shader = self.shaders[-1] if compact else self.shader
        result = []
        for name, v in packed.items():
            buf = self.ctx.buffer(np.ascontiguousarray(v, dtype="f"))
            vao = self.ctx.vertex_array(shader, [(buf, LAYOUT, "P", "N", "T", "C", "S")])
            if self.first:
                vao.extra = self.ctx.vertex_array(self.first, [(buf, "3f 36x", "P")])
            result.append((name, vao, buf))
        return result

    @staticmethod
    def release(draws):
        for name, vao, buf in draws:
            if vao.extra:
                vao.extra.release()
            vao.release()
            buf.release()

    def set(self, values):
        for name, value in (values or {}).items():
            for shader in self.shaders:
                if name in shader:
                    shader[name] = tuple(value) if np.ndim(value) else value


    def render(self, layers, camera, common=None, clear=CLEAR, *, readback=None):
        """Draw one finished frame.

        layers  dicts drawn in order.  `draws` holds uploaded arrays or `mesh` a packed mesh for
                this frame only; `uniforms` are set before the layer is drawn; `bind` names the
                map behind each sampler other than `tex`.
        camera  eye, aim and vertical field of view in degrees.
        common  uniforms for the whole frame.
        Returns eight-bit RGB, top row first, at delivery size. With a readback buffer,
        enqueue native RGBA bottom row first instead. The caller owns the buffer.
        """
        ctx = self.ctx
        tick = self._tick()
        eye, aim = A(camera[0], dtype=float), A(camera[1], dtype=float)
        m, rays = view(eye, aim, *camera[2:], self.w / self.h)
        vp = m.T.astype("f").tobytes()
        target = self.many or self.fbo
        ctx.enable(gl.DEPTH_TEST)
        target.use()
        target.clear(*clear)
        fresh, batches = [], []
        for layer in layers:
            new = self.upload(layer["mesh"]) if "mesh" in layer else []
            fresh.extend(new)
            batches.append((layer, list(layer.get("draws", [])) + new))
        try:
            if self.first:
                self._settle(batches, vp)
            for shader in self.shaders:
                shader["vp"].write(vp)
                shader["eye"] = tuple(eye)
            self.set(common)
            for layer, draws in batches:
                self.set(layer.get("uniforms"))
                for sampler, name in layer.get("bind", {}).items():
                    self.atlas[name].use(self.units[sampler])
                for name, vao, buf in draws:
                    self.atlas[name].use(0)
                    vao.render()
        finally:
            if self.first:
                self._settled()
            self.release(fresh)
            ctx.disable(gl.DEPTH_TEST)
        if self.many:
            self.fbo.use()
            self.spread[0].use(2)
            self.spread[1].use(3)
            self.merge.render(vertices=3)
            self.spread[1].use(0)
            row, plane = self.row
            row.use()
            for k, r in zip(["dx", "dy"], rays):
                self.reach[k] = tuple(r)
            plane.render(vertices=3)
            self.steps.use(self.spare)
        self.out.use()
        for k, r in zip(["dx", "dy", "front"], rays):
            self.contact[k] = tuple(r)
        self.paint.use(2)
        self.depth.use(3)
        self.plane.render(vertices=3)
        tick("light")
        self.finish()
        tick("finish")
        target = self.small or self.final
        if readback is None:
            frame = self.read(target)
        else:
            target[0].read_into(readback, components=4, alignment=4)
            frame = None
        tick("read")
        return frame

    def read(self, target):
        fbo, (texture,) = target
        w, h = texture.size
        return np.frombuffer(fbo.read(components=3, alignment=1), np.uint8).reshape(h, w, 3)[::-1]

    def full(self):
        """The finished frame of the last render before reduction."""
        return self.read(self.final)

    def raw(self):
        """The lit frame of the last render as float RGB, top row first, before finishing."""
        data = self.out.read(components=3, dtype="f4", alignment=1)
        return np.frombuffer(data, dtype="f").reshape(self.h, self.w, 3)[::-1]

    def load(self, raw):
        """Replace the lit frame with float RGB (top row first), to finish a frame made elsewhere."""
        rgba = np.ones((self.h, self.w, 4), "f2")
        rgba[:, :, :3] = raw[::-1]
        self.lit.write(rgba.tobytes())

    def time(self, on=True):
        """Collect seconds per step in `clock`; each step then waits for the card to finish it."""
        self.clock = {} if on else None

    def _tick(self):
        if self.clock is None:
            return lambda name: None
        from time import perf_counter

        self.ctx.finish()
        last = [perf_counter()]

        def tick(name):
            self.ctx.finish()
            now = perf_counter()
            self.clock[name] = self.clock.get(name, 0.0) + now - last[0]
            last[0] = now

        return tick
