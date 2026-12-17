import cv2 as c,numpy as np
v=c.VideoCapture('../Cedar_Pass.mp4')
frames=[]
for i in range(150):
 ok,a=v.read()
 if i not in (0,12,65,99,119,149):continue
 b=c.imread('proofs/%d.png'%i)
 frames.append(np.hstack([q[257:562,168:425] for q in (a,b)]))
c.imwrite('proofs/check.jpg',np.vstack([np.hstack(frames[j:j+2]) for j in range(0,len(frames),2)]),[1,97])
