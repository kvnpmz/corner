"""Flat-shaded previews of an npz of parts from several cameras (Blender coords)."""
import sys
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, cv2, moderngl
import glpreview as G
COL = {"body": (0.85, 0.62, 0.48), "eyes": (0.95, 0.95, 0.95), "cloth": (0.62, 0.25, 0.14), "knit": (0.15, 0.18, 0.35)}

def render(npz, cams, out, size=(420, 560), suffix=None, wire=False):
    d = np.load(npz)
    names = sorted({k.split(".")[0] for k in d.files if k.endswith('.pos')})
    if suffix:
        names = [n for n in names if n.endswith(suffix)]
    ctx = moderngl.create_standalone_context(backend="egl")
    prog = ctx.program(vertex_shader="""#version 330
uniform mat4 mvp; in vec3 p; in vec3 n; in vec3 c; out vec3 vn; out vec3 vc;
void main(){ vn = n; vc = c; gl_Position = mvp * vec4(p, 1.0); }""",
        fragment_shader="""#version 330
in vec3 vn; in vec3 vc; out vec4 o;
void main(){ vec3 n = normalize(vn); if (!gl_FrontFacing) n = -n;
 float k = max(dot(n, normalize(vec3(-0.8, -0.4, 0.5))), 0.0);
 float f = max(dot(n, normalize(vec3(0.6, -0.6, 0.2))), 0.0);
 o = vec4(vc * (0.25 + 0.8 * k + 0.25 * f), 1.0); }""")
    data = []
    for nme in names:
        t = G.tris(d[f"{nme}.pos"], d[f"{nme}.faces"])
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        cc = np.broadcast_to(np.array(COL[nme.split('_')[0]], np.float32), t.shape)
        data.append(np.concatenate([t, np.repeat(n[:, None], 3, 1), cc], -1).reshape(-1, 9))
    data = np.concatenate(data).astype('f4')
    vbo = ctx.buffer(data.tobytes()); vao = ctx.vertex_array(prog, [(vbo, '3f 3f 3f', 'p', 'n', 'c')])
    w, h = size
    imgs = []
    for cam in cams:
        fbo = ctx.simple_framebuffer((w, h), samples=4); rb = ctx.simple_framebuffer((w, h))
        fbo.use(); fbo.clear(0.55, 0.5, 0.45, 1.0); ctx.enable(moderngl.DEPTH_TEST)
        mvp = G.persp(cam[6], w / h) @ G.look(cam[:3], cam[3:6])
        prog['mvp'].write(mvp.T.astype('f4').tobytes())
        if wire:
            ctx.wireframe = False; vao.render()
        else:
            vao.render()
        ctx.copy_framebuffer(rb, fbo)
        imgs.append(np.frombuffer(rb.read(components=3), np.uint8).reshape(h, w, 3)[::-1])
    cv2.imwrite(out, np.concatenate(imgs, 1)[..., ::-1])

if __name__ == '__main__':
    npz, out = sys.argv[1], sys.argv[2]
    suffix = sys.argv[3] if len(sys.argv) > 3 else None
    # rest pose: character stands at the origin facing -y, head ~1.7 m
    cams = [(0, -1.3, 0.75, 0, 0, 0.72, 50), (1.3, 0, 0.75, 0, 0, 0.72, 50), (0.9, -0.95, 0.8, 0, 0, 0.72, 50), (-0.65, 0.95, 0.85, 0, 0, 0.75, 50)]
    render(npz, cams, out, suffix=suffix)
