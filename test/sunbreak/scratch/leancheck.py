import sys; sys.path.insert(0, 'src')
import numpy as np
import body as bodymod, pose as posemod
B = bodymod.Body()
p = posemod.performance(37 / 30)
L1 = np.linalg.norm(B.head['lowerarm01.L'] - B.head['upperarm01.L'])
print('L1', round(L1, 3))
for lean, cl in [(24, 9), (18, 7), (14, 6), (10, 5)]:
    R, P, world, origin = posemod.solve(B, p, dict(lean=lean, chest_lean=cl))
    out = []
    for s, side in [(1, 'L'), (-1, 'R')]:
        S = P[f'upperarm01.{side}']
        E = P[f'lowerarm01.{side}']
        out.append(f"{side}: sh={np.round(S,3)} el={np.round(E,3)} |target-S|={np.linalg.norm(posemod.ELBOW[s]-S):.3f}")
    print(lean, cl, 'neck', np.round(P['neck01'], 3), 'spine01', np.round(P['spine01'], 3))
    print('   ', out[0]); print('   ', out[1])
