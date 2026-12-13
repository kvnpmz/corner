import play
from play import *
setup(252,4)
out=Image.new('RGB',(1260,896))
for j in [0,1]:
 for i,x in enumerate([-.225,-.208,-.194,-.175,-.165]):
  f=492 if j==0 else 562;t='D' if j==0 else 'M'
  b=Batch();player(b,'M',f);player(b,'D',f)
  pivot=act(t,f)[0];other=act('M' if t=='D' else 'D',f)[0]
  cross=unit(np.cross(pivot-other,[0,1,0]))
  eye=other-.33*unit(pivot-other)+x*cross+[0,.00,0]
  target=pivot+[0,-.085,0]+cross*.039
  shadow.cast(b,pivot);play.screen.start();camera(eye,target,29)
  play.world.draw((3.86,0,121))
  if j==1:play.car.draw();play.lining.draw();play.driver.draw()
  b.draw();out.paste(play.screen.read(),(i*252,j*448));b.release()
out.save('part5/evidence/ots.jpg')
