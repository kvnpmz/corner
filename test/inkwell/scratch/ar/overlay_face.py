"""Overlay the rest head (front ortho, scaled to the portrait's eye distance) on the portrait."""
import sys, json
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, cv2, moderngl
import character as C, mh, uvgl
extra = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
out = sys.argv[2] if len(sys.argv) > 2 else 'scratch/ar/overlay.png'
C.SHAPE = {**C.SHAPE, **extra}
ch = C.Character()
p = ch.rest
e = (ch.eye_l[0] - ch.eye_r[0]); ye = ch.eye_l[1]
s = 168 / e            # px per dm
cx, cy = 324, 230
fv = uvgl.quads_to_tris(ch.fv); ft = uvgl.quads_to_tris(ch.ft)
tp = p[fv]; tu = ch.vt[ft]
W = H = 627
ctx = uvgl.ctx()
im = cv2.imread('build/tex/skin_albedo.png')[::-1, :, ::-1].copy()
tex = ctx.texture((im.shape[1], im.shape[0]), 3, im.tobytes()); tex.build_mipmaps()
prog = ctx.program(vertex_shader="""#version 330
uniform vec4 m; in vec3 p; in vec2 uv; in vec3 n; out vec2 vuv; out vec3 vn;
void main(){ vuv = uv; vn = n; vec2 q = vec2(m.z + p.x * m.x, m.w - (p.y - m.y) * m.x);
 gl_Position = vec4(q.x / 627.0 * 2 - 1, 1 - q.y / 627.0 * 2, -p.z / 5.0, 1); }""",
fragment_shader="""#version 330
uniform sampler2D t; in vec2 vuv; in vec3 vn; out vec4 o;
void main(){ vec3 c = texture(t, vuv).rgb; float k = 0.45 + 0.55 * max(dot(normalize(vn), normalize(vec3(-0.3, 0.4, 1.0))), 0.0); o = vec4(c * k, 1); }""")
prog['m'].value = (s, ye, cx, cy)
n = np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
data = np.concatenate([tp, tu, np.repeat(n[:, None], 3, 1)], -1).reshape(-1, 8).astype('f4')
vbo = ctx.buffer(data.tobytes()); vao = ctx.vertex_array(prog, [(vbo, '3f 2f 3f', 'p', 'uv', 'n')])
fbo = ctx.framebuffer(color_attachments=[ctx.texture((W, H), 4)], depth_attachment=ctx.depth_texture((W, H)))
fbo.use(); fbo.clear(0, 0, 0, 0); ctx.enable(moderngl.DEPTH_TEST); tex.use(0); vao.render()
img = np.frombuffer(fbo.read(components=4), np.uint8).reshape(H, W, 4)[::-1, :, [2, 1, 0, 3]].copy()
por = cv2.imread('scratch/ar/portrait.png')
a = (img[..., 3:4] > 0) * 0.5
blend = (por * (1 - a) + img[..., :3] * a).astype(np.uint8)
side = np.concatenate([por, blend, img[..., :3]], 1)
cv2.imwrite(out, side)
print('eye dist dm', e, 'px/dm', s)
