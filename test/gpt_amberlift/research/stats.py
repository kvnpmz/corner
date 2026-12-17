from see import *
vids=files+sys.argv[1:]
c.setNumThreads(1)
for k,f in enumerate(vids):
 cap=c.VideoCapture(f)
 deltas=[];gray=[];color=[];textures=[]
 last=None
 for i in range(min(165,int(cap.get(7)))):
  ok,im=cap.read()
  if not ok:break
  im=c.resize(im,(720,1280))
  g=c.cvtColor(im,c.COLOR_BGR2GRAY)
  if last is not None:deltas.append(c.absdiff(last,g).mean())
  if i%8==0:
   gray.append(np.percentile(g,[2,10,50,90,98]))
   color.append(im.mean((0,1))[::-1])
   textures.append([np.std(c.absdiff(g,c.GaussianBlur(g,(0,0),d))) for d in [.8,1.5,3,6,12]])
  last=g
 print(k,'RGB',np.mean(color,0).round(1),'luma',np.mean(gray,0).round(1),'freq',np.mean(textures,0).round(1),'motion',np.percentile(deltas,[10,50,90,99]).round(2))
