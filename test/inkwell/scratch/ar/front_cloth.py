"""Front ortho of the rest body + casualsuit03 (MakeHuman dm), 1 cm grid."""
import sys
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, cv2, moderngl
import character as C, mh, uvgl
C.CLOTH = mh.ASSETS / "clothes/male_casualsuit03/male_casualsuit03.mhclo"
ch = C.Character()
pr = ch.cloth
cp = pr.fit(ch.rest)
x0, x1, y0, y1 = -2.6, 2.6, 4.8, 9.2
S = 170
W, H = int((x1 - x0) * S), int((y1 - y0) * S)
ctx = uvgl.ctx()
def tex_of(path):
    im = cv2.imread(str(path))[::-1, :, ::-1].copy()
    t = ctx.texture((im.shape[1], im.shape[0]), 3, im.tobytes()); t.build_mipmaps(); return t
prog = ctx.program(vertex_shader="""#version 330
uniform vec4 win; in vec3 p; in vec2 uv; in vec3 n; out vec2 vuv; out vec3 vn;
void main(){ vuv = uv; vn = n; gl_Position = vec4((p.x - win.x) / (win.y - win.x) * 2 - 1, (p.y - win.z) / (win.w - win.z) * 2 - 1, -p.z / 5.0, 1); }""",
fragment_shader="""#version 330
uniform sampler2D t; in vec2 vuv; in vec3 vn; out vec4 o;
void main(){ vec3 c = texture(t, vuv).rgb; float k = 0.55 + 0.45 * max(dot(normalize(vn), normalize(vec3(-0.3, 0.4, 1.0))), 0.0); o = vec4(c * k, 1); }""")
prog['win'].value = (x0, x1, y0, y1)
fbo = ctx.framebuffer(color_attachments=[ctx.texture((W, H), 4)], depth_attachment=ctx.depth_texture((W, H)))
fbo.use(); fbo.clear(0.2, 0.2, 0.2, 1); ctx.enable(moderngl.DEPTH_TEST)
def draw(pos, fv, ft, vt, tex):
    fv = uvgl.quads_to_tris(np.array([f + [f[-1]] * (4 - len(f)) for f in fv]) if isinstance(fv, list) else fv)
    ft = uvgl.quads_to_tris(np.array([f + [f[-1]] * (4 - len(f)) for f in ft]) if isinstance(ft, list) else ft)
    tp = pos[fv]; tu = vt[ft]
    n = np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    data = np.concatenate([tp, tu, np.repeat(n[:, None], 3, 1)], -1).reshape(-1, 8).astype('f4')
    vbo = ctx.buffer(data.tobytes()); vao = ctx.vertex_array(prog, [(vbo, '3f 2f 3f', 'p', 'uv', 'n')])
    tex.use(0); vao.render()
draw(ch.rest, ch.fv, ch.ft, ch.vt, tex_of('build/tex/skin_albedo.png'))
draw(cp, pr.fv, pr.ft, pr.vt, tex_of(mh.ASSETS / 'clothes/male_casualsuit03/male_casualsuit03_diffuse.png'))
img = np.frombuffer(fbo.read(components=3), np.uint8).reshape(H, W, 3)[::-1, :, ::-1].copy()
for i in range(int(x0 * 10), int(x1 * 10) + 1):
    if i % 2: continue
    X = int((i / 10 - x0) * S); cv2.line(img, (X, 0), (X, H), (0, 200, 200) if i % 10 == 0 else (0, 90, 90), 1)
    if i % 10 == 0: cv2.putText(img, f'{i/10:.0f}', (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
for j in range(int(y0 * 10), int(y1 * 10) + 1):
    if j % 2: continue
    Y = int((y1 - j / 10) * S); cv2.line(img, (0, Y), (W, Y), (0, 200, 200) if j % 10 == 0 else (0, 90, 90), 1)
    if j % 10 == 0: cv2.putText(img, f'{j/10:.0f}', (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
cv2.imwrite('scratch/ar/front_cloth.png', img)
print(img.shape)
