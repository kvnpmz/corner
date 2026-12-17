"""Small moderngl helpers for painting in UV space.

raster(): draw triangles at their UV positions carrying per-corner values (fields, 3D positions).
transfer(): copy a texture from one UV layout into another (brows and lashes onto the skin).
Images follow the usual convention: row 0 is v = 1.
"""
import moderngl
import numpy as np

_ctx = None


def ctx():
    global _ctx
    if _ctx is None:
        _ctx = moderngl.create_standalone_context(backend="egl")
    return _ctx


def _fbo(size, comps=4):
    c = ctx()
    tex = c.texture((size, size), comps, dtype="f4")
    return c.framebuffer(color_attachments=[tex]), tex


def raster(uv_tris, val_tris, size, ss=1):
    """uv_tris (T,3,2), val_tris (T,3,C<=4) -> (size,size,C) float32."""
    c = ctx()
    C = val_tris.shape[-1]
    vals = np.zeros(val_tris.shape[:2] + (4,), np.float32)
    vals[..., :C] = val_tris
    vals[..., 3] = 1.0 if C < 4 else vals[..., 3]
    prog = c.program(
        vertex_shader="""#version 330
in vec2 uv; in vec4 val; out vec4 v;
void main(){ v = val; gl_Position = vec4(uv * 2.0 - 1.0, 0.0, 1.0); }""",
        fragment_shader="""#version 330
in vec4 v; out vec4 o; void main(){ o = v; }""")
    data = np.concatenate([uv_tris.reshape(-1, 2), vals.reshape(-1, 4)], 1).astype("f4")
    vbo = c.buffer(data.tobytes())
    vao = c.vertex_array(prog, [(vbo, "2f 4f", "uv", "val")])
    s = size * ss
    fbo, tex = _fbo(s)
    fbo.use()
    fbo.clear(0, 0, 0, 0)
    c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
    vao.render(moderngl.TRIANGLES)
    out = np.frombuffer(fbo.read(components=4, dtype="f4"), np.float32).reshape(s, s, 4)[::-1].copy()
    vbo.release(); vao.release(); fbo.release(); tex.release(); prog.release()
    if ss > 1:
        out = out.reshape(size, ss, size, ss, 4).mean((1, 3))
    if C < 4:
        cov = out[..., 3:4]
        out = np.concatenate([out[..., :C] / np.maximum(cov, 1e-6), cov], -1) if ss > 1 else out[..., : C + 1]
    return out


def transfer(src_rgba, src_uv_tris, dst_uv_tris, size):
    """Resample src (H,W,4 float) through matching triangles into a size x size image in dst layout."""
    c = ctx()
    h, w = src_rgba.shape[:2]
    stex = c.texture((w, h), 4, np.ascontiguousarray(src_rgba[::-1]).astype("f4").tobytes(), dtype="f4")
    stex.filter = (moderngl.LINEAR, moderngl.LINEAR)
    prog = c.program(
        vertex_shader="""#version 330
in vec2 duv; in vec2 suv; out vec2 s;
void main(){ s = suv; gl_Position = vec4(duv * 2.0 - 1.0, 0.0, 1.0); }""",
        fragment_shader="""#version 330
uniform sampler2D src; in vec2 s; out vec4 o; void main(){ o = texture(src, s); }""")
    data = np.concatenate([dst_uv_tris.reshape(-1, 2), src_uv_tris.reshape(-1, 2)], 1).astype("f4")
    vbo = c.buffer(data.tobytes())
    vao = c.vertex_array(prog, [(vbo, "2f 2f", "duv", "suv")])
    fbo, tex = _fbo(size)
    fbo.use()
    fbo.clear(0, 0, 0, 0)
    stex.use(0)
    c.enable(moderngl.BLEND)
    c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
    c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
    vao.render(moderngl.TRIANGLES)
    c.disable(moderngl.BLEND)
    out = np.frombuffer(fbo.read(components=4, dtype="f4"), np.float32).reshape(size, size, 4)[::-1].copy()
    vbo.release(); vao.release(); fbo.release(); tex.release(); prog.release(); stex.release()
    return out


def quads_to_tris(f):
    f = np.asarray(f)
    return np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]], 0)


def dilate(img, cov, iters=8):
    """Push colours outward past island borders so bilinear sampling never reaches black."""
    import cv2

    img = img.copy()
    m = (cov > 0.5).astype(np.float32)
    k = np.ones((3, 3), np.float32)
    for _ in range(iters):
        s = cv2.filter2D(img * m[..., None], -1, k)
        n = cv2.filter2D(m, -1, k)
        grow = (m < 0.5) & (n > 0)
        img[grow] = s[grow] / n[grow][:, None]
        m = np.maximum(m, grow.astype(np.float32))
    return img
