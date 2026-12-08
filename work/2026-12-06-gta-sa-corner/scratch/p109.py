import sys
sys.path.insert(0, 'kit')
import numpy as np
import animate as A
import cast_rig as R

k0 = A.sit_key(0, 0, 0)
print('sit_key hips', k0['hips'], 'chest', k0.get('chest'), 'neck', k0.get('neck'), 'head', k0.get('head'))
w0 = A.seated_world({**k0, 'hips': (0, 0, 0), 'spine': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0)})
h0 = w0[R.NAMES.index('head')][1, 3]
for lean, torso in ((2, 14), (8, 20), (14, 26), (20, 30), (26, 36)):
    k = A.sit_key(0, 0, 0)
    k['hips'] = (lean, 0, 0)
    k['spine'] = (torso * 0.4, 0, 0)
    k['chest'] = (torso * 0.6, 0, 0)
    k['neck'] = (-2, 0, 0)
    k['head'] = (-torso * 0.8, 0, 0)
    w = A.seated_world(k)
    hd = w[R.NAMES.index('head')][1, 3]
    print('lean %d torso %d: head joint y %.3f (crown +0.236 above joint at these angles? ~%.3f)'
          % (lean, torso, hd, hd + 0.30))
