from see import *
for file in files:
 cap=c.VideoCapture(file);fps=cap.get(5);prev=None;d=[];drift=[]
 while True:
  ok,im=cap.read()
  if not ok:break
  g=c.cvtColor(c.resize(im,(360,640),interpolation=c.INTER_AREA),c.COLOR_BGR2GRAY)
  if prev is not None:
   d.append(c.absdiff(g,prev).mean());pt=c.goodFeaturesToTrack(prev,130,0.03,12);pts,st,_=c.calcOpticalFlowPyrLK(prev,g,pt,None)
   mat,inl=c.estimateAffinePartial2D(pt,pts,ransacReprojThreshold=1.)
   if mat is not None:drift.append([*(mat@np.array([180,320,1])-[180,320]),mat[0,0]-1])
  prev=g
 print(file,'diff pct',np.percentile(d,[10,50,90]),'cuts',np.where(np.array(d)>15)[0]/fps)
 print('motion per half second x,y,zoom',np.round(np.array([np.sum(drift[i:i+int(fps/2)],axis=0)for i in range(0,min(int(fps*8),len(drift)),int(fps/2))]),3))
