import cv2,numpy as np,subprocess as sp,json
from pathlib import Path
ref=Path('/workspace/ref')
out=Path('out/part14/verification')
audit={}
for i,f in enumerate([*[ref/f'profiles/cornfake_ai/cornfake_ai - {s}.mp4' for s in ('Dg3MiBPyK3M','DgstsqTSXoO','Dg2YB_LIGn8')],*sorted(ref.glob('ps2_refstyle*.mp4')),Path('out/part13.mp4'),Path('out/part12.mp4')]):
 cap=cv2.VideoCapture(str(f));fps=cap.get(5);n=0;prev=None;motion=[]
 a,z={9:(1507,1794),10:(1209,1444)}.get(i,(0,int(cap.get(7))))
 cap.set(1,a)
 y=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-ss',str(a/fps),'-i',f,*(['-t',str((z-a)/fps)] if a else []),'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
 amp=np.sqrt((y[:len(y)//1600*1600].reshape(-1,1600)**2).mean(1))
 db=np.rint(20*np.log10(amp+1e-7)).astype(int)
 l,h={0:(7.7,9.3),1:(7.3,8.8),2:(5,6),7:(38,40)}.get(i,(0,z/fps))
 ids=(np.array([4,4.2,5.85,6,10.75,10.9])*fps if i==8 else np.linspace(max(a,l*fps),min(z-1,h*fps),12 if a else 6)).astype(int)
 strip=[]
 while a+n<z:
    ok,frame=cap.read()
    if not ok:break
    x=cv2.resize(frame,(108,192),interpolation=3).astype('f')
    if n:motion.append(float(np.abs(x-prev).mean()))
    prev=x
    if a+n in ids:strip.append(cv2.resize(frame,(150,round(150*frame.shape[0]/frame.shape[1])),interpolation=3))
    n+=1
 audit[f.name]=dict(first=a,frames=n,fps=fps,motion=motion,audio100ms=db.tolist(),samples16k=len(y))
 print(i,f.name,n, np.percentile(db,[10,50,90]),'dB',np.round(np.percentile(motion,[10,50,90]),1),flush=True)
 cv2.imwrite(str(out/f'ref{i}.jpg'),np.vstack([np.hstack(strip[j:j+6]) for j in range(0,len(strip),6)]))
 if i==9:
    cap.set(1,a);assert all(cap.read()[0] for _ in range(n))
    audit[f.name]['silentReplay']=n
(out/'references.json').write_text(json.dumps(audit))
