import play
from play import *
from pathlib import Path
from cut import dump
root=Path('media/cast_part5')
def export(b,name):
 wr=glb.Writer();prims=[];cnt=0
 for (t,m),(verts,faces,total) in b.parts.items():
  x=np.concatenate(verts);indices=np.concatenate(faces).reshape(-1,3)
  uniq,inv=np.unique(indices.ravel(),return_inverse=True)
  x=x[uniq];indices=inv.reshape(-1,3)
  normal=unit(x[:,3:6]);normal[np.linalg.norm(normal,axis=1)<.8]=[0,1,0]
  texid=None
  if t:
   tex=textures[t];im=Image.frombytes('RGBA',tex.size,tex.read());buf=io.BytesIO()
   im.save(buf,format='PNG');texid=wr.add_texture(buf.getvalue(),t)
  mi=wr.material((t or 'color')+'_'+str(m),[1]*4,texid)
  if t.endswith('print'):wr.js['materials'][mi].update(alphaMode='MASK')
  col=np.clip(x[:,8:],0,1)**2.2
  prims.append(dict(P=x[:,:3],N=normal,UV=x[:,6:8],C=np.c_[col,np.ones(len(col))],IDX=indices,MAT=mi))
  cnt+=len(indices)
 index=wr.mesh(name,prims);wr.js['nodes']=[dict(name=name,mesh=index)];wr.js['scenes'][0]['nodes']=[0]
 for key in ['skins','animations']:del wr.js[key]
 path=root/(name+'.glb');wr.save(path)
 j,g=glb.read(path);assert sum(j['accessors'][p['indices']]['count']//3 for p in j['meshes'][0]['primitives'])==cnt
 print(name,cnt);return cnt
play.cast={w:Actor(w) for w in 'MGD'}
counts={}
for w,frame,name in [('M',137,'marv'),('G',112,'gus'),('D',23,'destiny'),('M',743,'marv_dinner')]:
 b=Batch();player(b,w,frame)
 counts[name]=export(b,name)
b=Batch();ring(b,A([0.,0.,0.]),rot());counts['ring']=export(b,'ring')
dump(root/'triangles.json',counts)
data=dict(fps=30,columns='x y z torsoXYZ headXYZ jaw smile blink brow gazeX gazeY fricative sway',curves={w:[] for w in 'MGD'})
for f in range(B['frames']):
 for w in data['curves']:
  H,br,R,a=act(w,stage_time(f))
  data['curves'][w].append(np.r_[H,Rot.from_matrix(br).as_euler('xyz',degrees=True),Rot.from_matrix(R).as_euler('xyz',degrees=True),*a].round(5).tolist())
dump('part5/animation.json',data)
