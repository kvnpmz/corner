
import sys, glob, json, struct, io
import numpy as np
def scan(p):
    try:
        raw=open(p,'rb').read()
        if raw[:4]!=b'glTF': return None
        jlen=struct.unpack('<I',raw[12:16])[0]
        js=json.loads(raw[20:20+jlen]); off=20+jlen
        blen=struct.unpack('<I',raw[off:off+4])[0]; B=raw[off+8:off+8+blen]
        if not js.get('skins'): return None
        res=[]
        for sk in js['skins']:
            a=js['accessors'][sk['inverseBindMatrices']]; bv=js['bufferViews'][a['bufferView']]
            o=bv.get('byteOffset',0)+a.get('byteOffset',0)
            M=np.frombuffer(B,np.float32,a['count']*16,o).reshape(-1,4,4)
            ident=sum(1 for m in M if np.allclose(m,np.eye(4),atol=1e-5))
            res.append('%d/%d identity'%(ident,len(M)))
        return '; '.join(res)
    except Exception as e:
        return 'ERR '+str(e)[:50]
for r in sys.argv[1:]:
    for p in sorted(glob.glob(r+'/**/*.glb', recursive=True)):
        s=scan(p)
        if s: print('%-88s %s'%(p,s))
