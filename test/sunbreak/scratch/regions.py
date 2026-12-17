import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, glview, body as bm, pose, wardrobe, deck
B = bm.Body(); Wd = wardrobe.Wardrobe(B)
colors = np.array([[0.2,0.2,0.2],[0.85,0.7,0.6],[0.15,0.15,0.4],[0.6,0.25,0.15],[0.75,0.45,0.2],[0.9,0.75,0.55]])
def parts(v, offset=True):
    out = []
    for k in range(1,6):
        F = Wd.parts[k]
        if not len(F): continue
        out.append((v, glview.quads_to_tris(F), colors[k]))
    return out
rest = B.rest + Wd.offset
imgs = [glview.render(parts(rest), [0,-0.1,1.6],[0,-0.35,0],40,size=(360,480)),
        glview.render(parts(rest), [1.6,-0.1,0.3],[0,-0.35,0],40,size=(360,480)),
        glview.render(parts(rest), [0.8,0.6,1.2],[0,-0.3,0],30,size=(360,480))]
p = pose.performance(1.23); R,P,w,o = pose.solve(B,p); v,rot = B.skin(R,P)
v2 = v + np.einsum('nij,nj->ni', rot, Wd.offset)
os.environ.pop('CLOSE',None); e,a,f = deck.camera(1.23)
imgs.append(glview.render(parts(v2), e,a,f,size=(270,480)))
os.environ['CLOSE']='1'; e,a,f = deck.camera(1.23)
imgs.append(glview.render(parts(v2), e,a,f,size=(270,480)))
glview.save('scratch/regions.png', imgs, ['front','side','3q','deck','close'])
print({k: len(Wd.parts[k]) for k in range(6)})
