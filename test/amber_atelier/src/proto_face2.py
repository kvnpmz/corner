import os, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src')]
import numpy as np
from PIL import Image
import stage
from stage import Batch, register, Screen, camera, rot, A
from players import Actor, bell, smooth
from art_face import paint_eyes, paint_face

OUT = root / 'out' / 'proto'
W = int(os.environ.get('W', '540'))
screen = Screen(W, W * 16 // 9, 4)
focus = stage.Focus(screen)
LOOK = dict(
    skin=[214, 152, 108], mid=9.0, eye_x=29.0, eye_y=815.0,
    lip=[172, 88, 72], stubble=0.9, brow=[56, 33, 21], brow2=[126, 80, 46], brow_w=1.18, dabs=140,
)
fp = OUT / 'face_M2.png'
if not fp.exists() or os.environ.get('REPAINT'):
    Image.fromarray(paint_face('M', LOOK, 1024, block=3, seed=5)).save(fp)
actor = Actor('M')
register('M0', Image.open(fp))
register('M2', paint_eyes((128, 84, 44)))
register('M3', paint_eyes((128, 84, 44)))
actor.lip = A([0.66, 0.28, 0.24])

# ---- sculpt the head ----
p = actor.r.geo[0][0].copy()
x, y, z = p.T
ax = np.abs(x)
midx = 0.009
u = x - midx
# overall face proportions (wider, squarer, fuller)
face = smooth((y - 0.675) / 0.03) * smooth((0.925 - y) / 0.03)
# widen jaw & cheek
u2 = u * (1 + 0.075 * bell((y - 0.742) / 0.045)) + np.sign(u) * 0.006 * bell((y - 0.716) / 0.032) * smooth((ax - 0.02) / 0.03)
# brow ridge
z2 = z + 0.0045 * bell((y - 0.842) / 0.016) * bell((ax - 0.026) / 0.030) * face
# cheek volume
z2 += 0.0035 * bell((y - 0.783) / 0.018) * bell((ax - 0.045) / 0.020) * face
u2 += np.sign(u) * 0.0025 * bell((y - 0.785) / 0.02) * bell((ax - 0.048) / 0.022) * face
# eye sockets deeper
z2 -= 0.0025 * bell((y - 0.816) / 0.014) * bell((ax - 0.030) / 0.022) * face
# nose: bigger, projecting, wider wings
z2 += 0.011 * bell((y - 0.790) / 0.026) * bell(u / 0.014) * face
z2 += 0.010 * bell((y - 0.778) / 0.014) * bell(u / 0.011) * face
u2 += np.sign(u) * 0.0035 * bell((y - 0.771) / 0.010) * bell((ax - 0.011) / 0.009) * face
# chin forward & square
z2 += 0.006 * bell((y - 0.716) / 0.017) * bell(u / 0.022) * face
u2 += np.sign(u) * 0.004 * bell((y - 0.712) / 0.020) * bell((ax - 0.022) / 0.020) * face
# ears bigger & protruding
ear = smooth((ax - 0.070) / 0.012) * smooth((y - 0.735) / 0.02) * smooth((0.825 - y) / 0.02)
u2 += np.sign(u) * 0.007 * ear
# thicker neck
neck = smooth((0.705 - y) / 0.02) * smooth((y - 0.60) / 0.05)
u2 = midx + (u2 - midx) * (1 + 0.14 * neck)
z2 = z2 * (1 + 0.10 * neck)
p2 = np.stack([midx + u2, y, z2], 1)
# open the eye aperture: expand lid rim vertically around each eye and recess the rim slightly
eye_centres = [(0.038, 0.815), (-0.020, 0.818)]
for cx, cy in eye_centres:
    dxy = np.hypot((p2[:, 0] - cx), (p2[:, 1] - cy))
    near = np.exp(-(dxy / 0.022) ** 4) * smooth((p2[:, 2] - 0.095) / 0.015)
    p2[:, 1] += np.sign(p2[:, 1] - cy) * 0.0042 * near
    p2[:, 0] += np.sign(p2[:, 0] - cx) * 0.0018 * near
    p2[:, 2] -= 0.0005 * near
actor.r.geo[0] = (p2, *actor.r.geo[0][1:])
# eyeballs stay inside the socket, scaled a touch
for k in (2, 3):
    pp, *rest = actor.r.geo[k]
    ct = pp.mean(0)
    actor.r.geo[k] = (ct + (pp - ct) * 1.03 + [0.0, -0.0005, 0.0008], *rest)

def render(name, H, yaw, pitch, jaw=0.0, smile=0.0, blink=0.0, brow=0.0, gaze=(0, 0), fov=30, dist=0.80, warm=0.6, amb=(0.36, 0.35, 0.46), key=(0.86, 0.66, 0.42), cam_yaw=0.0):
    b = Batch()
    Q = rot(pitch, yaw, 0)
    actor.head(b, H, Q, jaw, smile, blink, brow, gaze, 0.0, 0.0, 0.0, 0.0)
    stage.direction = (0.55, 0.75, 0.85)
    stage.ambient = amb
    stage.keycolor = key
    stage.warmth = warm
    r = rot(0, cam_yaw)
    eye = A(H) + r @ [0.0, 0.045, 0.0] + r @ [0, 0.02, dist]
    aim = A(H) + [0, 0.035, 0.0]
    stage.shadow.cast([b], aim)
    screen.start()
    camera(eye, aim, fov)
    b.draw()
    pic = screen.read()
    b.release()
    pic.save(OUT / (name + '.png'))

H = A([0.0, 1.56, 0.0])
render('s1_front', H, 0, 0, smile=0.35, brow=0.3)
render('s2_34', H, 26, 2, smile=0.6, jaw=0.2, brow=0.5, gaze=(6, 0))
render('s3_close', H, -14, -3, smile=1.0, jaw=0.45, blink=0.25, brow=0.8, gaze=(-8, 2), dist=0.60)
print('done')
