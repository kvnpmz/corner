import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, glview, body as bm, wardrobe as wd
B = bm.Body(); W = wd.Wardrobe(B)
cols = {1:(0.85,0.7,0.6), 3:(0.6,0.25,0.15), 4:(0.75,0.45,0.2), 5:(0.9,0.75,0.55)}
def parts():
    jac = B.rest + W.offset
    out = []
    for k,c in cols.items():
        F = W.parts[k]
        out.append((jac if k in (3,4) else B.rest, glview.quads_to_tris(F), c))
    out.append((W.tn_rest, glview.quads_to_tris(W.tn_faces), (0.2,0.2,0.5)))
    out.append((W.col_rest, glview.quads_to_tris(W.col_faces), (0.35,0.2,0.1)))
    return out
pp = parts()
imgs = [glview.render(pp, [0,-0.12,0.9],[0,-0.2,0],30,size=(360,400)),
        glview.render(pp, [0.9,-0.1,0.0],[0,-0.2,-0.03],30,size=(360,400)),
        glview.render(pp, [0.5,0.25,0.7],[0,-0.2,0],30,size=(360,400)),
        glview.render(pp, [-0.3,0.6,-0.6],[0,-0.2,0],30,size=(360,400))]
glview.save(sys.argv[1] if len(sys.argv)>1 else 'scratch/neckcheck.png', imgs, ['front','side','3q','back-top'])
print('tube r rows', np.round(W.tn_r[:,0],3), np.round(W.tn_r[:,8],3))
