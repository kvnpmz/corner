"""Front orthographic render of the rest head (MakeHuman dm) with the old skin map + 1 cm grid."""
import sys
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, cv2, moderngl
import character as C, mh, uvgl
ch = C.Character()
print('eye_l', ch.eye_l, 'eye_r', ch.eye_r)
p = ch.rest
fv = uvgl.quads_to_tris(ch.fv); ft = uvgl.quads_to_tris(ch.ft)
tri_p = p[fv]; tri_uv = ch.vt[ft]
x0, x1, y0, y1 = -1.1, 1.1, 6.6, 9.1   # dm window
S = 380  # px per dm
W, H = int((x1 - x0) * S), int((y1 - y0) * S)
ctx = uvgl.ctx()
tex_img = cv2.imread(sys.argv[1] if len(sys.argv) > 1 else 'build/tex/skin_albedo.png')[::-1, :, ::-1].copy()
tex = ctx.texture((tex_img.shape[1], tex_img.shape[0]), 3, tex_img.tobytes())
tex.build_mipmaps()
prog = ctx.program(vertex_shader="""#version 330
uniform vec4 win; in vec3 p; in vec2 uv; in vec3 n; out vec2 vuv; out vec3 vn;
void main(){ vuv = uv; vn = n; gl_Position = vec4((p.x - win.x) / (win.y - win.x) * 2 - 1, (p.y - win.z) / (win.w - win.z) * 2 - 1, -p.z / 5.0, 1); }""",
fragment_shader="""#version 330
uniform sampler2D t; in vec2 vuv; in vec3 vn; out vec4 o;
void main(){ vec3 c = texture(t, vuv).rgb; float k = 0.55 + 0.45 * max(dot(normalize(vn), normalize(vec3(-0.3, 0.4, 1.0))), 0.0); o = vec4(c * k, 1); }""")
n = np.cross(tri_p[:, 1] - tri_p[:, 0], tri_p[:, 2] - tri_p[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
data = np.concatenate([tri_p, tri_uv, np.repeat(n[:, None], 3, 1)], -1).reshape(-1, 8).astype('f4')
vbo = ctx.buffer(data.tobytes()); vao = ctx.vertex_array(prog, [(vbo, '3f 2f 3f', 'p', 'uv', 'n')])
prog['win'].value = (x0, x1, y0, y1)
fbo = ctx.framebuffer(color_attachments=[ctx.texture((W, H), 4)], depth_attachment=ctx.depth_texture((W, H)))
fbo.use(); fbo.clear(0.2, 0.2, 0.2, 1); ctx.enable(moderngl.DEPTH_TEST)
tex.use(0); vao.render()
img = np.frombuffer(fbo.read(components=3), np.uint8).reshape(H, W, 3)[::-1, :, ::-1].copy()
for i in range(int(x0 * 10), int(x1 * 10) + 1):
    X = int((i / 10 - x0) * S); cv2.line(img, (X, 0), (X, H), (0, 200, 200) if i % 5 == 0 else (0, 100, 100), 1)
    if i % 5 == 0: cv2.putText(img, f'{i/10:.1f}', (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
for j in range(int(y0 * 10), int(y1 * 10) + 1):
    Y = int((y1 - j / 10) * S); cv2.line(img, (0, Y), (W, Y), (0, 200, 200) if j % 5 == 0 else (0, 100, 100), 1)
    if j % 5 == 0: cv2.putText(img, f'{j/10:.1f}', (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
cv2.imwrite('scratch/ar/front_ortho.png', img)
