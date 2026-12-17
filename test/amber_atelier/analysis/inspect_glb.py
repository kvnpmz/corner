import sys, io, json
sys.path.insert(0, '/workspace/films/ps2/corner/part12/frozen/engine')
sys.path.insert(0, '/workspace/films/ps2/corner/kit')
import glb, numpy as np
from PIL import Image
for w in ['marv','gus','destiny']:
    j, b = glb.read(f'/workspace/films/ps2/corner/media/cast_sh2/{w}.glb')
    print('===', w, 'nodes:', len(j['nodes']), 'meshes', len(j.get('meshes',[])))
    for n in j['nodes']:
        if 'mesh' in n and n['name'].startswith('hero_'):
            p = j['meshes'][n['mesh']]['primitives'][0]
            a = p['attributes']
            pos = glb.accessor(j,b,a['POSITION'])
            uv = glb.accessor(j,b,a['TEXCOORD_0'])
            ind = glb.accessor(j,b,p['indices']).reshape(-1,3)
            m = j['materials'][p['material']]
            t = m.get('emissiveTexture') or m['pbrMetallicRoughness']['baseColorTexture']
            v = j['bufferViews'][j['images'][j['textures'][t['index']]['source']]['bufferView']]
            im = Image.open(io.BytesIO(b[v['byteOffset']:v['byteOffset']+v['byteLength']]))
            print(n['name'], 'verts',len(pos),'tris',len(ind),'uv',uv.min(0).round(3),uv.max(0).round(3),'img',im.size,im.mode,'bbox',pos.min(0).round(3),pos.max(0).round(3))
            if n['name']=='hero_0':
                im.convert('RGB').save(f'/workspace/test/amber_atelier/analysis/{w}_base.png')
                np.savez(f'/workspace/test/amber_atelier/analysis/{w}_head.npz', pos=pos, uv=uv, ind=ind)
    print('animations:', [(a['name'], len(a['channels'])) for a in j.get('animations',[])])
    print('joints:', [j['nodes'][i]['name'] for i in j['skins'][0]['joints']][:20])
