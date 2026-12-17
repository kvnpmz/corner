import cv2,numpy as np,subprocess as sp,json
from pathlib import Path
ref=Path('/workspace/ref')
audit={}
for f in [*sorted((ref/'profiles/cornfake_ai').glob('*.mp4')),*sorted(ref.glob('ps2*.mp4')),Path('out/part12.mp4')]:
 cap=cv2.VideoCapture(str(f));fps=cap.get(5);n=0;prev=None;motion=[]
 a=1254 if f.stem=='part12' else 0
 for _ in range(a):cap.grab()
 while True:
    ok,frame=cap.read()
    if not ok:break
    x=cv2.resize(frame,(90,160),interpolation=3).astype('f')
    if n:motion.append(float(np.abs(x-prev).mean()))
    prev=x;n+=1
 y=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-ss',str(a/fps),'-i',f,'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
 amp=np.sqrt((y[:len(y)//1600*1600].reshape(-1,1600)**2).mean(1))
 db=np.rint(20*np.log10(amp+1e-7)).astype(int)
 audit[f.name]=dict(first=a,frames=n,fps=fps,motion=motion,audio100ms=db.tolist(),samples16k=len(y))
 print(f.name,n, np.percentile(db,[10,50,90]),'dB',np.round(np.percentile(motion,[10,50,90]),1))
Path('out/part13/verification/references.json').write_text(json.dumps(audit))
