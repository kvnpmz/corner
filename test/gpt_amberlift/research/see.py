import cv2 as c,numpy as np,glob,os,sys
files=sum([sorted(glob.glob('/workspace/ref/profiles/'+d+'/*.mp4')) for d in ('fragtoons','proudly.jobless')],[])
def sheet(file,name,times=None,w=180,n=8):
 cap=c.VideoCapture(file);fps=cap.get(5); count=int(cap.get(7))
 if times is None: times=np.arange(0,count/fps-.03,.5)
 frames=[]; h=round(w*16/9)
 for t in times:
  f=round(t*fps)
  while cap.get(1)<f: 
   if not cap.grab():break
  ok,im=cap.read()
  if not ok:break
  im=c.resize(im,(w,h),interpolation=c.INTER_AREA)
  c.putText(im,str(round(t,2)),(4,18),0,.5,(0,255,255),1,c.LINE_AA)
  frames.append(im)
 while len(frames)%n:frames.append(np.zeros_like(frames[-1]))
 c.imwrite(name+'.jpg',np.vstack([np.hstack(frames[i:i+n]) for i in range(0,len(frames),n)]),[1,94])
if __name__=='__main__':
 for i,f in enumerate(files):sheet(f,'research/r'+str(i))
