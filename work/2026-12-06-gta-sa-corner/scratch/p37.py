import numpy as np
import inspect, sys
sys.path.insert(0,'kit')
import cast_export as CE
lines = inspect.getsource(CE.skin_world).splitlines()
out = []
for k, l in enumerate(lines, 1):
    out.append(l)
    if l.strip() == '    M = np.array(D)' or l.strip().startswith('    P = prim["P"]'):
        out.append('    print("    [dbg-in] M[1,1,3]", M[1][1,3], file=__import__("sys").stderr)')
    if 'return out' in l and k > 20:
        out.append('    print("    [dbg-out]", float(np.min(out[:, 1])) if out.ndim == 2 else out.ndim, file=__import__("sys").stderr)')
src = '\n'.join(out)
open('/tmp/skin_dbg.txt','w').write(src)
print('ok')
