import os, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src')]
import numpy as np
from PIL import Image
import stage
from stage import Batch, register, Screen, camera, rot, A
from players import Actor
from art_face import paint_face, paint_eyes

OUT = root / 'out' / 'proto'
OUT.mkdir(parents=True, exist_ok=True)
W = int(os.environ.get('W', '540'))
screen = Screen(W, W * 16 // 9, 4)
focus = Focus = stage.Focus(screen)

t0 = time.time()
LOOK = dict(
    skin=[225, 162, 112], mid=9.0, eye_x=29.0, eye_y=815.0,
    lip=[178, 96, 78], stubble=0.85, brow=[58, 34, 22], brow2=[128, 82, 48], brow_w=1.15, dabs=140,
)
face = paint_face('M', LOOK, 1024, block=3, seed=5)
print('face painted', time.time() - t0)
face_pil = Image.fromarray(face)
face_pil.save(OUT / 'face_M.png')
register('M2', paint_eyes((128, 84, 44)))
register('M3', paint_eyes((128, 84, 44)))
actor = Actor('M')
actor.lip = A([0.72, 0.36, 0.30])
register('M0', face_pil)

def render(name, H, yaw, pitch, jaw=0.0, smile=0.0, blink=0.0, brow=0.0, gaze=(0, 0), fov=30, dist=0.82, warm=0.5, amb=(0.40, 0.39, 0.48), key=(0.80, 0.62, 0.42)):
    b = Batch()
    Q = rot(pitch, yaw, 0)
    actor.head(b, H, Q, jaw, smile, blink, brow, gaze, 0.0, 0.0, 0.0, 0.0)
    stage.direction = (0.55, 0.75, 0.85)
    stage.ambient = amb
    stage.keycolor = key
    stage.warmth = warm
    eye = A(H) + rot(0, yaw) @ [0.0, 0.035, 0.0] + rot(0, yaw) @ [0, 0.025, dist]
    aim = A(H) + [0, 0.035, 0.0]
    stage.shadow.cast([b], aim)
    screen.start()
    camera(eye, aim, fov)
    b.draw()
    pic = screen.read()
    b.release()
    pic.save(OUT / (name + '.png'))

H = A([0.0, 1.56, 0.0])
render('m1_front', H, 0, 0, smile=0.35, brow=0.3)
render('m2_34', H, 28, 2, smile=0.6, jaw=0.25, brow=0.5, gaze=(6, 0))
render('m3_close', H, -18, -3, smile=1.0, jaw=0.5, blink=0.35, brow=0.8, gaze=(-8, 2), dist=0.62)
print('done', time.time() - t0)
