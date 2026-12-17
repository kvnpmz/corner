"""Minimal headless geometry preview: shaded triangles from a few cameras."""
import numpy as np
import moderngl as gl
import cv2 as cv

_ctx = None


def ctx():
    global _ctx
    if _ctx is None:
        _ctx = gl.create_standalone_context(backend="egl")
    return _ctx


def look(eye, aim, fovy, ratio, up=(0, 1, 0), near=0.02, far=50):
    eye, aim, up = map(np.asarray, (eye, aim, up))
    z = eye - aim
    z = z / np.linalg.norm(z)
    x = np.cross(up, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    m = np.eye(4)
    m[:3, :3] = [x, y, z]
    m[:3, 3] = -m[:3, :3] @ eye
    s = np.tan(np.radians(fovy / 2))
    pr = np.array([[1 / (s * ratio), 0, 0, 0], [0, 1 / s, 0, 0],
                   [0, 0, -(far + near) / (far - near), -2 * near * far / (far - near)], [0, 0, -1, 0]])
    return pr @ m


def render(parts, eye, aim, fovy=30, size=(540, 960), bg=(0.18, 0.2, 0.24)):
    """parts: list of (positions Nx3, triangles Mx3, rgb) ; returns uint8 RGB image."""
    c = ctx()
    w, h = size
    prog = c.program(
        vertex_shader="""#version 330
        in vec3 P; in vec3 N; in vec3 C; uniform mat4 vp; out vec3 n; out vec3 col;
        void main(){ n=N; col=C; gl_Position=vp*vec4(P,1);}""",
        fragment_shader="""#version 330
        in vec3 n; in vec3 col; out vec4 o;
        void main(){ vec3 nn=normalize(n); if(!gl_FrontFacing) nn=-nn;
          float l=0.35+0.65*max(0.,dot(nn,normalize(vec3(-0.4,0.8,0.6))))+0.15*nn.y;
          o=vec4(col*l,1);}""")
    fbo = c.framebuffer(c.renderbuffer((w, h), 4), c.depth_renderbuffer((w, h)))
    fbo.use()
    c.enable(gl.DEPTH_TEST)
    fbo.clear(*bg)
    prog["vp"].write(look(eye, aim, fovy, w / h).T.astype("f4").tobytes())
    for p, f, rgb in parts:
        p = np.asarray(p, float)
        f = np.asarray(f, int)
        a, b, cc = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]
        fn = np.cross(b - a, cc - a)
        vn = np.zeros_like(p)
        for k in range(3):
            np.add.at(vn, f[:, k], fn)
        vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
        col = np.broadcast_to(np.asarray(rgb, float), p.shape) if np.ndim(rgb) == 1 else np.asarray(rgb)
        data = np.concatenate([p[f].reshape(-1, 3), vn[f].reshape(-1, 3), col[f].reshape(-1, 3)], 1).astype("f4")
        buf = c.buffer(data.tobytes())
        vao = c.vertex_array(prog, [(buf, "3f 3f 3f", "P", "N", "C")])
        vao.render()
        vao.release()
        buf.release()
    img = np.frombuffer(fbo.read(components=3), np.uint8).reshape(h, w, 3)[::-1]
    fbo.release()
    prog.release()
    return img.copy()


def save(path, imgs, labels=None):
    row = np.hstack(imgs)
    if labels:
        w = imgs[0].shape[1]
        for i, t in enumerate(labels):
            cv.putText(row, t, (8 + i * w, 28), cv.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
    cv.imwrite(str(path), row[:, :, ::-1])


def quads_to_tris(f):
    f = np.asarray(f)
    if f.shape[1] == 3:
        return f
    return np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
