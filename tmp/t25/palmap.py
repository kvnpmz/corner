import cv2,numpy as np,sys
img=cv2.imread(sys.argv[1]);h,w=img.shape[:2]
P={'T':(106,167,200),'W':(210,226,232),'G':(138,128,119),'B':(168,111,46),'C':(255,216,127),'D':(52,56,58),'R':(43,57,192),'K':(216,87,36)}
names=list(P); arr=np.array([P[k] for k in names],float)
cols=int(sys.argv[2]);rows=int(sys.argv[3])
for j in range(rows):
    line=''
    for i in range(cols):
        blk=img[int(j*h/rows):int((j+1)*h/rows),int(i*w/cols):int((i+1)*w/cols)].reshape(-1,3).mean(0)
        d=((arr-blk)**2).sum(1); line+=names[int(d.argmin())]
    print(line)
# also print mean color per coarse cell in a few bands
