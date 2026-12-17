from see import *
vids=[p for p in sorted(glob.glob('/workspace/ref/profiles/*/*.mp4')+glob.glob('/workspace/ref/*.mp4')) if p not in files]
def strip(f,n,w):
 cap=c.VideoCapture(f);frames=[]
 for frac in np.arange(.05,1,1/n):
  cap.set(1,int(frac*cap.get(7)));ret,im=cap.read()
  if not ret:continue
  frames.append(c.resize(im,(w,int(w*16/9)),interpolation=c.INTER_AREA))
 return np.hstack(frames)
c.imwrite('research/extra.jpg',np.vstack([np.hstack([strip(f,3,122)for f in vids[i:i+3]]) for i in range(0,len(vids),3)]))
c.imwrite('research/recent.jpg',np.vstack([strip('/workspace/films/ps2/corner/out/part%d.mp4'%i,6,216) for i in (11,12)]))
