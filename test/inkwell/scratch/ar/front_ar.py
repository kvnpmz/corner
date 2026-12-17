"""Front ortho of the AR rest head (detailed body incl. hair shell) in portrait pixel units, 2x, with grid."""
import sys
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, cv2, moderngl, json
import uvgl
r = np.load('build/ar/char/rest.npz'); f = np.load('build/ar/char/fields.npz')
P = r['body_hi.pos'] / 0.1
p = np.stack([P[:, 0], P[:, 2], -P[:, 1]], -1)      # dm, MH axes
faces = uvgl.quads_to_tris(r['body_hi.faces']); uv = uvgl.quads_to_tris(np.arange(len(r['body_hi.faces']) * 4).reshape(-1, 4))
uvs = r['body_hi.uv'].reshape(-1, 2)[uv]
tp = p[faces]
el, er = f['eye_l'], f['eye_r']
s = 168 / (el[0] - er[0]); ye = el[1]
SC = 2
W = H = 627 * SC
ctx = uvgl.ctx()
im = cv2.imread(sys.argv[1] if len(sys.argv) > 1 else 'build/tex/skin_albedo.png')[::-1, :, ::-1].copy()
tex = ctx.texture((im.shape[1], im.shape[0]), 3, im.tobytes()); tex.build_mipmaps()
prog = ctx.program(vertex_shader="""#version 330
uniform vec4 m; in vec3 p; in vec2 uv; in vec3 n; out vec2 vuv; out vec3 vn;
void main(){ vuv = uv; vn = n; vec2 q = vec2(324.0 + p.x * m.x, 230.0 - (p.y - m.y) * m.x);
 gl_Position = vec4(q.x / 627.0 * 2 - 1, 1 - q.y / 627.0 * 2, -p.z / 5.0, 1); }""",
fragment_shader="""#version 330
uniform sampler2D t; in vec2 vuv; in vec3 vn; out vec4 o;
void main(){ vec3 c = texture(t, vuv).rgb; float k = 0.35 + 0.65 * max(dot(normalize(vn), normalize(vec3(-0.3, 0.5, 1.0))), 0.0); o = vec4(c * k, 1); }""")
prog['m'].value = (s, ye, 0, 0)
n = np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
data = np.concatenate([tp, uvs, np.repeat(n[:, None], 3, 1)], -1).reshape(-1, 8).astype('f4')
vbo = ctx.buffer(data.tobytes()); vao = ctx.vertex_array(prog, [(vbo, '3f 2f 3f', 'p', 'uv', 'n')])
fbo = ctx.framebuffer(color_attachments=[ctx.texture((W, H), 4)], depth_attachment=ctx.depth_texture((W, H)))
fbo.use(); fbo.clear(0.15, 0.15, 0.15, 1); ctx.enable(moderngl.DEPTH_TEST); tex.use(0); vao.render()
img = np.frombuffer(fbo.read(components=3), np.uint8).reshape(H, W, 3)[::-1, :, ::-1].copy()
cv2.imwrite('scratch/ar/front_ar_clean.png', img)
for x in range(0, 628, 10):
    X = x * SC; cv2.line(img, (X, 0), (X, H), (0, 220, 220) if x % 50 == 0 else (0, 110, 110), 1)
    if x % 50 == 0: cv2.putText(img, str(x), (X + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
for y in range(0, 628, 10):
    Y = y * SC; cv2.line(img, (0, Y), (W, Y), (0, 220, 220) if y % 50 == 0 else (0, 110, 110), 1)
    if y % 50 == 0: cv2.putText(img, str(y), (2, Y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
cv2.imwrite('scratch/ar/front_ar_grid.png', img)
json.dump({'s': float(s), 'ye': float(ye)}, open('scratch/ar/front_ar.json', 'w'))
# crops for reading
cv2.imwrite('scratch/ar/far_eyes.png', img[150 * SC:300 * SC, 150 * SC:500 * SC])
cv2.imwrite('scratch/ar/far_mouth.png', img[300 * SC:600 * SC, 150 * SC:500 * SC])
cv2.imwrite('scratch/ar/far_full.png', cv2.resize(img, (900, 900), interpolation=cv2.INTER_AREA))
print(s, ye)
