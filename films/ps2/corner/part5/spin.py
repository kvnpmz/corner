import play
from play import *
setup(224,4)
im=Image.new('RGB',(224*8,398*3))
for row,w in enumerate('MGD'):
 for i,(az,alt) in enumerate([(0,0),(40,0),(90,0),(180,0),(247,0),(310,0),(0,25),(0,-17)]):
  b=Batch();actor=play.cast[w];H=A([0.,1,0]);R=rot()
  actor.head(b,H+[0,.024,0],R, .63 if i==1 else 0,.73 if i in (1,6) else 0)
  torso(b,actor,H,R)
  shadow.cast(b,H);play.screen.start();camera(H+rot(-alt,az)@[0,0,.843],H+[0,.02,0],37)
  b.draw()
  im.paste(play.screen.read(),(224*i,row*398));b.release()
im.save('part5/evidence/'+sys.argv[1]+'.jpg',quality=95)
