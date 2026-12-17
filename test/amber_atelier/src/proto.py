import os, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src')]
import numpy as np
from PIL import Image
import stage
from stage import Batch, register, textures, Screen, camera, Shadow, Focus, rot, A
from players import Actor

OUT = root / 'out' / 'proto'
OUT.mkdir(parents=True, exist_ok=True)

W = int(os.environ.get('W', '360'))
screen = Screen(W, W * 16 // 9, 4)
focus = Focus(screen)

actor = Actor('M')
print('actor built', actor.base, actor.hair[0].shape)

def render(name, H, yaw, pitch, jaw=0.0, smile=0.3, blink=0.0, brow=0.0, gaze=(0, 0), fov=32, dist=0.95, looks=(1, 1, 1)):
    b = Batch()
    R = rot(0, yaw, 0)
    Q = rot(pitch, yaw, 0)
    actor.head(b, H, Q, jaw, smile, blink, brow, gaze, 0.0, 0.0, 0.0, 0.0)
    stage.direction = (0.7, 0.8, 0.9)
    stage.ambient = (0.42, 0.40, 0.46)
    stage.keycolor = (0.72, 0.58, 0.42)
    stage.warmth = 0.4
    eye = A(H) + rot(0, yaw) @ [0.0, -0.05, 0.0] + rot(0, yaw) @ [0, 0.02, dist]
    aim = A(H) + [0, 0.02, 0.0]
    stage.shadow.cast([b], aim)
    screen.start()
    camera(eye, aim, fov)
    b.draw()
    pic = screen.read()
    b.release()
    pic.save(OUT / (name + '.png'))
    print(name, 'done', flush=True)

t0 = time.time()
H = A([0.0, 1.56, 0.0])
render('marv_front', H, 0, 0)
print('time', time.time() - t0)
