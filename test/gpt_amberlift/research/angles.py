import render as r
import cv2 as cv
from model import *
d=r.build(378)
cams=[([-.81,.474,1.61],[.022,.244,.18],53.5),([-.98,.54,1.47],[.052,.24,.15],53.5),([-.57,.468,1.55],[.041,.243,.19],53),([-.95,.35,1.57],[.04,.235,.14],52),([-.76,.42,1.48],[.055,.23,.14],52),([-.87,.61,1.38],[.048,.24,.14],54),([-.59,.508,1.64],[.051,.25,.152],53),([-.97,.41,1.32],[.062,.225,.16],56)]
for f in [1.,4.16]:
 imgs=[]
 for i,(e,a,deg) in enumerate(cams):
  r.camera=lambda t:(A(e)*[.957,1,.957],A(a),deg)
  img=d(f);cv.putText(img,str(i),(10,27),0,.9,(200,250,127),2);imgs.append(img)
 cv.imwrite('research/angles'+str(int(f))+'.jpg',np.vstack([np.hstack(imgs[:4]),np.hstack(imgs[4:])])[:,:,::-1])
