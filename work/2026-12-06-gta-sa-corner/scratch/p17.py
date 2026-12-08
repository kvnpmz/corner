import sys
import numpy as np
sys.path.insert(0,'kit')
import cast, inspect
fn = cast.self_weights
code = fn.__code__
v = [0]
def tr(frame, event, arg):
    if frame.f_code is code and event == 'line':
        v[0] += 1
    return tr
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
sys.settrace(tr)
W, J = fig.weights(fig.V[:5])
sys.settrace(None)
print('lines run', v[0])
print(W[:5].round(2))
