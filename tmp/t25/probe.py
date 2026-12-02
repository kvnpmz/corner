import cv2, numpy as np, sys, json
img=cv2.imread(sys.argv[1]); h,w=img.shape[:2]
rgb=img[:,:,::-1].astype(np.int16)
r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
# cyan: g,b high, r lower
cyan=((b>150)&(g>140)&(b.astype(int)-r>50)).astype(np.uint8)*255
ys,xs=np.nonzero(cyan)
print('cyan px',len(xs), 'bbox', (xs.min()/w,ys.min()/h,xs.max()/w,ys.max()/h) if len(xs) else None)
print('cyan mean rgb', rgb[cyan>0].mean(axis=0) if len(xs) else None)
# blue region
blue=((b>120)&(b.astype(int)-r>60)).astype(np.uint8)*255
print('blue share', blue.mean()/255)
# rows profile of classes per 8-row band
for j in range(0,h,80):
    band=img[j:j+80].reshape(-1,3)[:,::-1].mean(axis=0)
    print('band',j, 'rgb', [int(x) for x in band])
# hough on cyan
lines=cv2.HoughLinesP(cv2.dilate(cyan,np.ones((3,3),np.uint8)),1,np.pi/720,threshold=30,minLineLength=40,maxLineGap=8)
print('lines',0 if lines is None else len(lines))
if lines is not None:
    ang=[]
    for l in lines[:,0]:
        x0,y0,x1,y1=l; a=np.degrees(np.arctan2(y1-y0,x1-x0)); ang.append(((a+90)%180)-90)
    ang=np.array(ang)
    print('angle hist', np.histogram(ang,bins=[-90,-60,-30,-15,-5,5,15,30,60,90])[0])
    print('angle percentiles',np.percentile(ang,[5,25,50,75,95]))
