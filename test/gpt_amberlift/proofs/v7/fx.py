from model import *
from scene import action
import cv2 as cv
from functools import lru_cache
@lru_cache(None)
def falloff(h,w):
 y,x=np.mgrid[0:h,0:w]
 return (1-.20*((x/w-.49)**2+(y/h-.48)**2)**1.24*3.35).astype('f')[:,:,None]
def steam(a,t,proj,info):
 # Advect the two wisps from past rim positions, then diffuse them on a coarse grid.
 m=np.zeros((480,270),np.float32)
 for j in range(2):
  path=[]
  for u in np.arange(0.,1,.018):
   age=u*.76
   p=action(t-age)
   w=p['cup']+p['cr']@[.007-.021*j,.101,.0]
   now=info['cup']+info['cr']@[.007-.021*j,.101,.0]
   w=mix(w,now,.78)
   x=.008*sin(t*5+u*13+j*.46)+.016*sin(t*4.2-u*10+j*.51)
   w+=[(x-.016*u)*(.4+u),u*.232,.013*sin(t*4+u*18)]
   q=proj(w)*[270,480]
   path.append(q)
   if len(path)>1:
    alpha=(.54-j*.24)*(1-u**1.4)*ease(u*14)*(.85+.14*sin(27*u+t*7.) )
    alpha*=1-.74*info['up']**4
    cv.line(m,tuple(np.int32(path[-2])),tuple(np.int32(q)),alpha,2+int(u*4))
 m=cv.GaussianBlur(m,(0,0),1.38)+cv.GaussianBlur(m,(0,0),4.7)*.4
 return cv.resize(m,(a.shape[1],a.shape[0]))[:,:,None]
def grade(a,t,proj,info):
 h,w=a.shape[:2]
 a=mix(a,np.float32([1.,.885,.737]),steam(a,t,proj,info))
 # Diffusion, shoulder rolloff, edge falloff.
 glow=cv.resize(np.maximum(0,a-.62),(180,320),interpolation=cv.INTER_AREA)
 emission=cv.GaussianBlur(glow,(0,0),4.4)*.41+cv.GaussianBlur(glow,(0,0),15)*.68
 a+=cv.resize(emission,(w,h))
 a*=falloff(h,w)
 lum=cv.cvtColor(a,cv.COLOR_RGB2GRAY)
 a=.895*a+.105*lum[:,:,None]
 a=(a-.35)*1.066+.344+np.float32([.001,-.002,.012])
 a=np.minimum(a,.83)+.181*(1-np.exp(-np.maximum(a-.83,0.)*6.6))
 a=cv.GaussianBlur(a,(0,0),.79*w/720)
 grain=Rng(900+int(t*12)).standard_normal((640,360),dtype='f')
 a+=cv.resize(grain,(w,h))[:,:,None]*.007
 return np.uint8(sat(a)*255+.5)
