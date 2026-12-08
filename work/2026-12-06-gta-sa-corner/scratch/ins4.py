import sys
import collections
import numpy as np
sys.path.insert(0, 'kit')
import glb

for f in sys.argv[1:] or ('carl_Walk0', 'carl_Walk12', 'carl'):
    d, blob = glb.read('media/cast/%s.glb' % f)
    print('=====', f)
    print('scenes', d.get('scenes'), 'nodes', len(d['nodes']), 'skins', len(d.get('skins', [])))
    for i, n in enumerate(d['nodes'][:4]):
        print(' node', i, {k: v for k, v in n.items() if k != 'translation'})
    m = d['meshes'][0]
    acc = d['accessors']
    print(' mesh prims', len(m['primitives']))
    for pi, p in enumerate(m['primitives']):
        A = p['attributes']
        P = acc[A['POSITION']]
        Pv = glb.accessor(d, blob, A['POSITION'])
        line = '  prim %d count %d min %s max %s' % (pi, P['count'], np.round(P.get('min', []), 3), np.round(P.get('max', []), 3))
        if 'JOINTS_0' in A:
            J = glb.accessor(d, blob, A['JOINTS_0'])
            W = glb.accessor(d, blob, A['WEIGHTS_0'])
            line += ' joints %s w0 mean %s' % (collections.Counter(J[:, 0].tolist()).most_common(4), np.round(W[:, 0].mean(), 2))
        print(line)
