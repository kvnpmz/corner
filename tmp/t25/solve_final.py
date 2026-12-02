import cv2, numpy as np, json
IMG='tmp/t25/ref_2.15.png'
img=cv2.imread(IMG); h,w=img.shape[:2]
crop=img[:int(0.22*h)]
g=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
lines=cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD).detect(g)[0]
A=[];B=[]
for l in lines[:,0]:
    x0,y0,x1,y1=l; L=np.hypot(x1-x0,y1-y0)
    if L<45: continue
    a=np.degrees(np.arctan2(y1-y0,x1-x0))
    if a<-90: a+=180
    if a>90: a-=180
    p=np.array([x0,y0,1.]); q=np.array([x1,y1,1.])
    if -4<=a<=20: A.append((p,q))
    elif -55<=a<-4: B.append((p,q))
def fitvp(fam,thr=3.0):
    M=np.array([np.cross(p,q) for p,q in fam]); M/=np.linalg.norm(M[:,:2],axis=1,keepdims=True)
    best=None
    for _ in range(600):
        idx=np.random.choice(len(M),4,replace=False)
        _,_,Vt=np.linalg.svd(M[idx]); v=Vt[-1]/Vt[-1][2]
        if not(-30000<v[0]<30000): continue
        res=np.abs(M@v); score=(res<thr).sum()
        if best is None or score>best[0]: best=(score,v)
    score,v=best
    M2=M[np.abs(M@v)<thr]
    _,_,Vt=np.linalg.svd(M2); v=Vt[-1]/Vt[-1][2]
    res=np.abs(M2@v)
    return v,float(np.sqrt((res**2).mean())),len(M2),len(fam)
np.random.seed(1)
va,ra,na,ta=fitvp(A); vb,rb,nb,tb=fitvp(B)
cx,cy=w/2.,h/2.
u1=np.array([va[0]-cx,va[1]-cy]); u2=np.array([vb[0]-cx,vb[1]-cy])
f2=-(u1@u2); f=float(np.sqrt(f2))
n1=np.array([u1[0],u1[1],f]); n1/=np.linalg.norm(n1)
n2=np.array([u2[0],u2[1],f]); n2/=np.linalg.norm(n2)
n3=np.cross(n1,n2); n3/=np.linalg.norm(n3)
# columns are world-axis directions in camera coords; flip so camera up ends +Z
Rcw=np.column_stack([n1,n2,n3])
Rwc=Rcw.T
if Rwc[2,1]<0:  # camera up world z negative -> flip world up axis
    n3=-n3; Rcw=np.column_stack([n1,n2,n3]); Rwc=Rcw.T
# also ensure right-handed
if np.linalg.det(Rwc)<0:
    n1=-n1; Rcw=np.column_stack([n1,n2,n3]); Rwc=Rcw.T
fwd=-Rwc[:,2]
yaw=float(np.degrees(np.arctan2(fwd[0],-fwd[1])))
pitch=float(np.degrees(np.arcsin(fwd[2])))
# roll from camera right's z
roll=float(np.degrees(np.arcsin(np.clip(-Rwc[2,0],-1,1))))
print('f_px %.2f lens %.2fmm vfov %.2f'%(f,f*36/1280,np.degrees(2*np.arctan(cy/f))))
print('vpA(%.1f,%.1f) rms %.2f n%d/%d'%(va[0],va[1],ra,na,ta))
print('vpB(%.1f,%.1f) rms %.2f n%d/%d'%(vb[0],vb[1],rb,nb,tb))
print('fwd',np.round(fwd,4),'yaw %.2f pitch %.2f roll %.2f'%(yaw,pitch,roll))
print('Rwc=',np.round(Rwc,5).tolist())
json.dump({'image':IMG,'size':[w,h],'f_px':f,'lens_mm':float(f*36/1280),
 'vpA':[float(x) for x in va],'vpB':[float(x) for x in vb],'rmsA':ra,'rmsB':rb,'nA':na,'nB':nb,
 'yaw':yaw,'pitch':pitch,'roll':roll,'forward':[float(x) for x in fwd],'Rwc':[[float(x) for x in r] for r in Rwc],
 'method':'two orthogonal VP families from cyan lattice (horizontal plane); f^2=-(u1.u2); principal point centre'},open('tmp/t25/camera_solve.json','w'),indent=1)
