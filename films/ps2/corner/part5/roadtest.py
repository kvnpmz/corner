from block import *
s=Screen(304,540,4);scene=street();auto=Batch()
setpiece(auto,'part4/car_cut_uv');setpiece(auto,'part4/car_door_w_uv')
im=Image.new('RGB',(1216,1080))
for i,(c,t) in enumerate([([-3,1.4,-5],[0,1,0]),([2.6,1,5],[0,.9,0]),([0,1.6,4.3],[0,1,0]),([0,1.1,1],[-3,1,-1]),([0,1.1,1],[4,1,1]),([0,1.1,1],[0,1.5,-8]),([-.4,1.3,-.5],[-3,1.4,1]),([0,1,1],[-3,1,0])]):
 s.start();camera(c,t,54);scene.draw((3.86,0,121 if i<4 else 34))
 if i<3:auto.draw()
 im.paste(s.read(),(i%4*304,i//4*540))
im.save('part5/evidence/road.jpg')
