from play import *
import play
setup(304,4)
im=Image.new('RGB',(304*6,540*3))
for row,(w,f) in enumerate([('M',451),('G',1557),('D',9)]):
 for i,angle in enumerate([0,50,95,180,250,315]):
  b=Batch();player(b,w,f)
  H=act(w,f)[0]-[0,.59 if w!='D' else .688,0]
  shadow.cast(b,H);play.screen.start();camera(H+rot(-6,angle)@[0,0,2.82],H,42)
  b.draw();im.paste(play.screen.read(),(304*i,540*row));b.release()
im.save('part5/evidence/'+sys.argv[1]+'.jpg',quality=94)
