import cv2, numpy as np, json, sys
img=cv2.imread(sys.argv[1]); h,w=img.shape[:2]
top=float(sys.argv[2]) if len(sys.argv)>2 else 0.16
crop=img[:int(top*h)]
g=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY); g=cv2.GaussianBlur(g,(3,3),0)
e=cv2.Canny(g,30,90)
lines=cv2.HoughLinesP(e,1,np.pi/1440,threshold=18,minLineLength=25,maxLineGap=6)
segs=[]
for x0,y0,x1,y1 in lines[:,0]:
    L=np.hypot(x1-x0,y1-y0)
    if L<25: continue
    a=np.degrees(np.arctan2(y1-y0,x1-x0))
    segs.append((L,a,np.array([x0,y0,1.]),np.array([x1,y1,1.])))
print('segments',len(segs))
# two families by angle sign-ish threshold near -2 deg
famA=[s for s in segs if s[1]>-3]   # horizontal-ish (rows)
famB=[s for s in segs if s[1]<=-3]  # vertical-ish (columns)
def vp(fam):
    M=[]
    for L,a,p,q in fam:
        l=np.cross(p,q); l/=np.linalg.norm(l[:2]); M.append(l)
    M=np.array(M)
    _,_,Vt=np.linalg.svd(M)
    v=Vt[-1]; v/=v[2]
    res=np.abs(M@v)
    return v, float(np.sqrt((res**2).mean())), len(fam)
va,ra,na=vp(famA); vb,rb,nb=vp(famB)
print('A n=%d vp=(%.2f,%.2f) rms=%.3fpx'%(na,va[0],va[1],ra))
print('B n=%d vp=(%.2f,%.2f) rms=%.3fpx'%(nb,vb[0],vb[1],rb))
cx,cy=w/2.,h/2.
u1=np.array([va[0]-cx,va[1]-cy]); u2=np.array([vb[0]-cx,vb[1]-cy])
print('u1.u2',u1@u2)
f2=-(u1@u2); print('f^2',f2,'f_px',np.sqrt(f2) if f2>0 else None)
if f2>0:
    f=np.sqrt(f2)
    # rays
    dx=np.array([va[0]-cx,va[1]-cy,f]); dy=np.array([vb[0]-cx,vb[1]-cy,f])
    dx/=np.linalg.norm(dx); dy/=np.linalg.norm(dy)
    print('dot rays',dx@dy)
    # choose signs so both point forward (z>0 here by construction if f>0)
    # world: X along family A (horizontal), Z along family B (vertical)
    R=np.column_stack([dx, np.cross(dy,dx), dy])  # tentative
    # Ensure orthonormal right-handed
    ry=np.cross(dy,dx); ry/=np.linalg.norm(ry)
    R=np.column_stack([dx,ry,dy])
    print('R\n',np.round(R,4))
    fwd=-R[:,2]
    yaw=np.degrees(np.arctan2(fwd[0],-fwd[1])); pitch=np.degrees(np.arcsin(np.clip(fwd[2],-1,1)))
    print('forward',fwd,'yaw(deg from -Y)',yaw,'pitch(deg)',pitch)
    print('fov_vertical_deg',np.degrees(2*np.arctan(h/2/f)),'fov_horiz',np.degrees(2*np.arctan(w/2/f)))
    json.dump({'f_px':f,'lens_mm_36':f/ max(w,h)*36.0,'vpA':va.tolist(),'vpB':vb.tolist(),
               'rmsA':ra,'rmsB':rb,'nA':na,'nB':nb,'yaw':yaw,'pitch':pitch},open('tmp/t25/solve.json','w'),indent=1)
