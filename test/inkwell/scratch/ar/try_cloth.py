import sys, json
sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np
import character as C, mh, anim, glpreview as G
out = '/workspace/test/inkwell/scratch/ar'
cam = json.load(open('/workspace/test/inkwell/build/char/camera.json'))
for suit in sys.argv[1:]:
    C.CLOTH = mh.ASSETS / f"clothes/{suit}/{suit}.mhclo"
    ch = C.Character()
    parts = ch.build(anim.merged(anim.DOWN))
    tris = {k: sum(len(set(r)) - 2 for r in v['faces']) for k, v in parts.items()}
    print(suit, tris)
    flat = {f"{k}.{kk}": vv for k, d in parts.items() for kk, vv in d.items() if k in ('body_lo', 'cloth_hi', 'eyes_lo')}
    np.savez(f'{out}/{suit}.npz', **flat)
    for key, f in (('start', cam['frames'][0]), ('end', cam['frames'][-1])):
        G.render(f'{out}/{suit}.npz', f'{out}/{suit}_{key}.png', tuple(f['loc']) + tuple(f['target']) + (f['lens'],), table=True)
