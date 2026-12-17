import os, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src'), str(root / 'kit')]
import numpy as np
import stage
from stage import Batch, Screen, camera, rot, A
from characters import get_actor, draw_head, draw_marv_body, draw_destiny_body

OUT = root / 'out' / 'proto'
W = int(os.environ.get('W', '540'))
screen = Screen(W, W * 16 // 9, 4)
focus = stage.Focus(screen)

stage.direction = (0.55, 0.75, 0.85)
stage.ambient = (0.36, 0.35, 0.46)
stage.keycolor = (0.86, 0.66, 0.42)
stage.warmth = 0.6

def render(name, build, eye, aim, fov):
    b = Batch()
    build(b)
    stage.shadow.cast([b], aim)
    screen.start()
    camera(eye, aim, fov)
    b.draw()
    pic = screen.read()
    b.release()
    pic.save(OUT / (name + '.png'))

def marv(b):
    actor = get_actor('M')
    H = A([0.0, 1.35, 0.0])
    R = rot(0, 14, 0)
    draw_marv_body(b, actor, H, R, pose=dict(
        L=([-0.205, -0.150, -0.005], [-0.34, -0.30, 0.06], [-0.26, -0.42, 0.22], rot(-25, 25, 0), 'loose'),
        R=([0.205, -0.150, -0.005], [0.35, -0.29, 0.07], [0.25, -0.41, 0.24], rot(-30, -30, 0), 'loose'),
    ))
    draw_head(b, actor, H, R, smile=0.55, brow=0.35, gaze=(-5, 0), jaw=0.12)

def destiny(b):
    actor = get_actor('D')
    H = A([0.0, 1.33, 0.0])
    R = rot(0, -14, 0)
    draw_destiny_body(b, actor, H, R, pose=dict(
        L=([-0.175, -0.155, -0.005], [-0.29, -0.29, 0.06], [-0.22, -0.36, 0.22], rot(-30, 30, 0), 'loose'),
        R=([0.175, -0.155, -0.005], [0.29, -0.27, 0.08], [0.17, -0.26, 0.28], rot(-40, -20, 0), 'loose'),
    ))
    draw_head(b, actor, H, R, smile=0.5, brow=0.3, gaze=(4, 0), jaw=0.10)

aim = A([0.0, 1.24, 0.0])
render('cast_M', marv, A([0.0, 1.36, 1.55]), aim + [0, 0.0, 0], 40)
render('cast_D', destiny, A([0.0, 1.36, 1.55]), aim + [0, 0.0, 0], 40)
print('done')
