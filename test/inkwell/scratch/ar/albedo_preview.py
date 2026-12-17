"""Unlit albedo preview of the display meshes from a camera (moderngl)."""
import sys, json
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, cv2, moderngl
import glpreview as G
TEX = {'body': 'build/ar/tex/skin_albedo.png', 'eyes': 'build/ar/tex/eye_albedo.png', 'cloth': 'build/ar/tex/cloth_albedo.png', 'knit': 'build/ar/tex/knit_albedo.png'}

def render(npz, cam, out, size=(540, 960), suffix='_lo', shade=0.0, tex=TEX):
    d = np.load(npz)
    ctx = moderngl.create_standalone_context(backend='egl')
    prog = ctx.program(vertex_shader="""#version 330
uniform mat4 mvp; in vec3 p; in vec2 uv; in vec3 n; out vec2 vuv; out vec3 vn;
void main(){ vuv = uv; vn = n; gl_Position = mvp * vec4(p, 1.0); }""",
    fragment_shader="""#version 330
uniform sampler2D t; uniform float shade; in vec2 vuv; in vec3 vn; out vec4 o;
void main(){ vec3 n = normalize(vn); if (!gl_FrontFacing) n = -n; float k = max(dot(n, normalize(vec3(-0.8, -0.4, 0.5))), 0.0);
 vec3 c = texture(t, vuv).rgb; o = vec4(c * mix(1.0, 0.35 + 0.9 * k, shade), 1.0); }""")
    w, h = size
    fbo = ctx.simple_framebuffer((w, h), samples=4); rb = ctx.simple_framebuffer((w, h))
    fbo.use(); fbo.clear(0.45, 0.42, 0.38, 1.0); ctx.enable(moderngl.DEPTH_TEST)
    mvp = G.persp(cam[6], w / h) @ G.look(cam[:3], cam[3:6])
    prog['mvp'].write(mvp.T.astype('f4').tobytes()); prog['shade'].value = shade
    for part, path in tex.items():
        key = part + suffix
        if f'{key}.pos' not in d.files: continue
        pos, faces, uv = d[f'{key}.pos'], d[f'{key}.faces'], d[f'{key}.uv']
        f3 = []
        u3 = []
        for fi, f in enumerate(faces):
            f = list(f); fu = list(range(len(f)))
            while len(f) > 3 and f[-1] == f[-2]:
                f.pop(); fu.pop()
            for i in range(1, len(f) - 1):
                f3.append([f[0], f[i], f[i + 1]]); u3.append([uv[fi][0], uv[fi][i], uv[fi][i + 1]])
        t = pos[np.array(f3)]; tu = np.array(u3)
        nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        data = np.concatenate([t, tu, np.repeat(nn[:, None], 3, 1)], -1).reshape(-1, 8).astype('f4')
        im = cv2.imread(path)[::-1, :, ::-1].copy()
        tx = ctx.texture((im.shape[1], im.shape[0]), 3, im.tobytes()); tx.build_mipmaps(); tx.use(0)
        vbo = ctx.buffer(data.tobytes()); vao = ctx.vertex_array(prog, [(vbo, '3f 2f 3f', 'p', 'uv', 'n')])
        vao.render()
    ctx.copy_framebuffer(rb, fbo)
    img = np.frombuffer(rb.read(components=3), np.uint8).reshape(h, w, 3)[::-1]
    cv2.imwrite(out, img[..., ::-1])

if __name__ == '__main__':
    cam = json.load(open('build/ar/char/camera.json'))
    c0, c1 = cam['frames'][0], cam['frames'][-1]
    render('build/ar/char/seated_down.npz', tuple(c0['loc']) + tuple(c0['target']) + (c0['lens'],), 'scratch/ar/alb_down.png')
    render('build/ar/char/seated_turn.npz', tuple(c1['loc']) + tuple(c1['target']) + (c1['lens'],), 'scratch/ar/alb_turn.png')
    # close-ups: face front and three-quarter (turn pose)
    d = np.load('build/ar/char/seated_turn.npz'); hp = d['body_lo.pos']; top = hp[hp[:, 2].argmax()]
    tgt = (top[0], top[1], top[2] - 0.12)
    render('build/ar/char/seated_turn.npz', (tgt[0] - 0.5, tgt[1] - 0.45, tgt[2] + 0.03) + tgt + (70,), 'scratch/ar/alb_face34.png', size=(540, 720))
    render('build/ar/char/seated_down.npz', (0.0, -0.75, 0.80, 0.0, -0.05, 0.62, 45), 'scratch/ar/alb_front.png', size=(540, 720))
