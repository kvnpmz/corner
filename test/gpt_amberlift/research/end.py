from see import *
v=c.VideoCapture("Cedar_Pass.mp4")
prev=None;df=[]
ims=[]
for i in range(150):
 ok,a=v.read();assert ok
 if i in [3,25,45,65,96,103,114,132,149]:
  c.imwrite('research/end%d.png'%i,a)
  ims.append(c.resize(a,(288,512),interpolation=c.INTER_AREA))
 if prev is not None:df.append(c.absdiff(prev,a).mean())
 prev=a
print('Adjacent deltas',np.min(df),np.max(df),'peak',np.argmax(df))
print('motion',np.round([np.mean(df[i:i+10]) for i in range(0,149,10)],2))
c.imwrite('research/result.jpg',np.vstack([np.hstack(ims[i:i+3])for i in range(0,9,3)]),[1,96])
