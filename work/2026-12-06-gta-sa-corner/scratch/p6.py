
import sys
import numpy as np
sys.path.insert(0,'kit')
import cast
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
V1, F1, U1, M1 = fig.parts[0][0], fig.parts[0][1], fig.parts[0][2], 'skin'
fig.assemble()
W, J = fig.weights(fig.V)
print('nonzero args', np.nonzero(W)[0][:20])
print('sample', W[500].round(2), J[500])
print('W[0]', W[0].round(2), J[0])
