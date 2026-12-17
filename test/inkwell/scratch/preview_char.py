import sys, json
sys.path.insert(0, '/workspace/test/inkwell/src')
import bpy
import bl_util as U
scn = U.reset()
meta = json.load(open(U.BUILD / 'char/bust.json'))
obs = U.load_char(U.BUILD / 'char/bust.npz')
skin = U.image('/workspace/test/inkwell/assets/mh/skins/middleage_caucasian_male/middleage_lightskinned_male_diffuse.png')
eye = U.image('/workspace/test/inkwell/assets/mh/eyes/materials/brown_eye.png')
cloth = U.image(meta['textures']['cloth'])
ms = U.principled('skin', skin, rough=0.5, sss=0.0)
for k in ('body_hi', 'body_lo'): U.assign(obs[k], ms)
for k in ('eyes_hi', 'eyes_lo'): U.assign(obs[k], U.principled('eye', eye, rough=0.2))
U.assign(obs['cloth_hi'], U.principled('cloth', cloth, rough=0.8))
U.assign(obs['hair_hi'], U.principled('hair', None, color=(0.08, 0.05, 0.035, 1), rough=0.6))
U.assign(obs['hair_lo'], U.principled('hair', None, color=(0.08, 0.05, 0.035, 1), rough=0.6))
U.world_color((0.6, 0.6, 0.62), 0.6)
U.area_light('key', (-0.6, -1.0, 1.9), (0, 0, 1.6), size=0.8, energy=120)
import math
head = obs['body_hi'].data.vertices
zs = [v.co.z for v in head]
top = max(zs)
print('top z', top)
U.cycles(scn, samples=24, w=540, h=720)
for tag, show in (('hi', ('body_hi','eyes_hi','cloth_hi','hair_hi')), ('lo', ('body_lo','eyes_lo','cloth_hi','hair_lo'))):
    for k, o in obs.items(): o.hide_render = k not in show
    for view, loc in (('front', (0, -0.9, top-0.12)), ('three', (-0.55, -0.7, top-0.1)), ('side', (-0.9, 0.0, top-0.12))):
        U.camera(loc, (0, 0, top - 0.13), lens=60)
        U.render(f'/workspace/test/inkwell/scratch/prev_{tag}_{view}.png')
