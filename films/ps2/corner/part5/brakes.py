import play
from play import *
setup(315,4)
s=shots[21];s['setup']='brake';s['vFov']=46
out=Image.new('RGB',(1260,1120))
for i,cam in enumerate([[-1.7,1.013,-5.86],[1.92,.85,-5.79],[.96,.87,-5.24],[2.85,1.106,-4.71]]):
 for j,f in enumerate([1199,1221]):
  s['cam']=cam;s['target']=[0,1.101,-.85]
  out.paste(render(f),(315*i,j*560))
out.save('part5/evidence/brake.jpg',quality=92)
