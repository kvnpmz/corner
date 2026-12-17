import time,numpy as np,cv2 as cv
import scene,render,model
m=render.build(1080)
base=scene.animate
low=hasattr(scene,'character')
scene.snow=lambda *args:None
def stage(mesh,t):
 a=base(mesh,t)
 for i in range(1,count):
  actor=model.Mesh(compact=True) if low else model.Mesh()
  ti=(t+.47*i)%5
  with actor.at([(-1 if i%2 else 1)*.45*((i+1)//2),0,-.22*(i%2)]):
   if low:scene.character(actor,ti,scene.action(ti))
   else:base(actor,ti)
  for k,batch in actor.pack().items():mesh.batches[k].append(batch)
 return a
scene.animate=stage
render.camera=lambda t:(np.array([-.5,.51,2.87]),np.array([-.10,.26,.12]),52.)
alltimes={}
for count in [1,3,6,3,1]:
 t0=time.perf_counter()
 for i in range(9):
  cv.resize(m(i/9+1),(720,1280),interpolation=cv.INTER_AREA)
  if i==0:t0=time.perf_counter()
 alltimes.setdefault(count,[]).append((time.perf_counter()-t0)/8)
print(low,alltimes,flush=True)
