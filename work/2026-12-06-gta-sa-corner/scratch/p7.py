
import sys
import numpy as np
sys.path.insert(0,'kit')
import cast, inspect
src = inspect.getsource(cast.Figure.weights)
src = src.replace('for vi, p in enumerate(V):', 'for vi, p in enumerate(V[:3]):')
src = '\n'.join(l[4:] if l.startswith('    ') else l for l in src.splitlines())
ns = dict(np=np, BONES=cast.BONES)
exec(src, ns)
fig = cast.Figure(name='carl', height=1.82, build='average', skin='dark', shirt='#39434D', trousers='#2C3540', hair='#1E1611', shoe='#241F1A', seed=3)
fig.assemble()
W, J = ns['weights'](fig, fig.V)
print(W[:3].round(2), J[:3])
