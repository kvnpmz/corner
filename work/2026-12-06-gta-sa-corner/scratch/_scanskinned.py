
import sys, glob, json, struct, os
def scan(p):
    try:
        raw=open(p,'rb').read(2000000)
        if raw[:4]!=b'glTF': return None
        jlen=struct.unpack('<I',raw[12:16])[0]
        js=json.loads(raw[20:20+jlen])
        sk=js.get('skins',[]); an=js.get('animations',[])
        if not sk: return None
        return dict(skins=len(sk), anims=[a.get('name') for a in an], njoints=len(sk[0].get('joints',[])),
                    gen=js.get('asset',{}).get('generator',''))
    except Exception as e:
        return ('ERR',str(e)[:60])
roots=sys.argv[1:]
n=0
for r in roots:
    for p in glob.glob(r+'/**/*.glb', recursive=True):
        s=scan(p)
        if s: print(p, s); n+=1
print('skinned glbs found:', n)
