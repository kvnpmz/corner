import cv2, numpy as np, json, sys
img=cv2.imread(sys.argv[1]); h,w=img.shape[:2]
top=float(sys.argv[2]) if len(sys.argv)>2 else 0.22
crop=img[:int(top*h)]
g=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
lsd=cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
lines=lsd.detect(g)[0]
A=[];B=[]
for l in lines[:,0]:
    x0,y0,x1,y1=l; L=np.hypot(x1-x0,y1-y0)
    if L<45: continue
    a=np.degrees(np.arctan2(y1-y0,x1-x0))
    if a<-90: a+=180
    if a>90: a-=180
    p=np.array([x0,y0,1.]); q=np.array([x1,y1,1.])
    if -4<=a<=20: A.append((L,p,q,a))
    elif -55<=a<-4: B.append((L,p,q,a))
def fitvp(fam):
    fam=list(fam); best=None
    for _ in range(400):
        if len(fam)<6: break
        idx=np.random.choice(len(fam),min(4,len(fam)),replace=False)
        M=np.array([np.cross(fam[i][1],fam[i][2]) for i in idx])
        M=M/np.linalg.norm(M[:,:2],axis=1,keepdims=True)
        _,_,Vt=np.linalg.svd(M); v=Vt[-1]
        if abs(v[2])<1e-9: continue
        v=v/v[2]
        if not (-20000<v[0]<20000 and -20000<v[1]<20000): continue
        M2=np.array([np.cross(f[1],f[2]) for f in fam])
        M2=M2/np.linalg.norm(M2[:,:2],axis=1,keepdims=True)
        res=np.abs(M2@v)
        inl=res<3.0
        score=inl.sum()
        if best is None or score>best[0]: best=(score,v,res)
    score,v,res=best
    M=np.array([np.cross(f[1],f[2]) for f in fam if np.abs(np.cross(f[1],f[2])@v)/np.linalg.norm(np.cross(f[1],f[2])[:2])<3.0])
    M=M/np.linalg.norm(M[:,:2],axis=1,keepdims=True)
    _,_,Vt=np.linalg.svd(M); v=Vt[-1]
    if abs(v[2])>1e-9: v=v/v[2]
    res=np.abs(M@v)
    return v,float(np.sqrt((res**2).mean())),len(M),score,len(fam)
np.random.seed(0)
va,ra,na,sa,ta=fitvp(A); vb,rb,nb,sb,tb=fitvp(B)
print('A segs %d/%d vp(%.1f,%.1f) rms %.2f'%(na,ta,va[0],va[1],ra))
print('B segs %d/%d vp(%.1f,%.1f) rms %.2f'%(nb,tb,vb[0],vb[1],rb))
cx,cy=w/2.,h/2.
u1=np.array([va[0]-cx,va[1]-cy]); u2=np.array([vb[0]-cx,vb[1]-cy])
f2=-(u1@u2); print('f2',f2)
if f2>0:
    f=np.sqrt(f2)
    d1=np.array([u1[0],u1[1],f]); d1/=np.linalg.norm(d1)
    d2=np.array([u2[0],u2[1],f]); d2/=np.linalg.norm(d2)
    ry=np.cross(d2,d1); ry/=np.linalg.norm(ry)
    R=np.column_stack([d1,ry,d2])
    fwd=-R[:,2]
    # roll: angle of camera x-axis projected
    roll=np.degrees(np.arctan2(R[1,0],R[0,0]))
    yaw=np.degrees(np.arctan2(fwd[0],-fwd[1]))
    pitch=np.degrees(np.arcsin(fwd[2]))
    print('f_px %.2f lens36 %.2f fov_v %.2f'%(f,f*36/1280,np.degrees(2*np.arctan(640/f))))
    print('forward',np.round(fwd,4),'yaw',round(yaw,2),'pitch',round(pitch,2),'roll',round(roll,2))
    print('R',np.round(R,4))
    json.dump({'f_px':float(f),'lens_mm':float(f*36/1280),'vpA':va.tolist(),'vpB':vb.tolist(),
      'rmsA':ra,'rmsB':rb,'nA':na,'nB':nb,'yaw':float(yaw),'pitch':float(pitch),'roll':float(roll),
      'fwd':fwd.tolist()},open('tmp/t25/solve.json','w'),indent=1)
