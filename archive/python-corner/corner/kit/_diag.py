import sys, os, json, numpy as np
sys.path.insert(0, 'kit')
import glb

for p in ['library/set.glb', 'library/car.glb']:
    js, b = glb.read(p)
    bad = []
    for mi, m in enumerate(js['meshes']):
        for pi, pr in enumerate(m['primitives']):
            A = pr['attributes']
            counts = {k: js['accessors'][v]['count'] for k, v in A.items()}
            if len(set(counts.values())) != 1:
                bad.append((m.get('name'), pr, counts))
    print(p, 'meshes', len(js['meshes']), 'bad', len(bad))
    for x in bad[:3]:
        print('  ', x)
