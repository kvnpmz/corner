import sys; sys.path.insert(0, 'src'); sys.path.insert(0, 'scratch')
import numpy as np, cv2 as cv
import body as bodymod, wardrobe as wardmod, glview
B = bodymod.Body(); W = wardmod.Wardrobe(B)
F = W.parts[wardmod.HEAD]
tris = glview.quads_to_tris(F)
s = W.jaw_s
c = np.zeros((len(s), 3))
c[:, 0] = np.clip(-s / 40, 0, 1)           # face side: red
c[:, 2] = np.clip(s / 40, 0, 1)            # neck side: blue
c[:, 1] = np.clip(1 - np.abs(s) / 6, 0, 1)  # boundary: green
c = 0.25 + 0.75 * c
p = B.unscaled
ims = []
for eye in [(0, -0.12, 0.6), (0.45, -0.15, 0.35), (0.6, -0.1, 0), (0.25, -0.45, 0.45)]:
    ims.append(glview.render([(p, tris, c)], eye, (0, -0.11, 0), 32, (360, 480)))
cv.imwrite('scratch/throatview.png', np.hstack(ims)[:, :, ::-1])
