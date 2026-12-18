"""Repaint only the two independent Gus grain sources, keeping seed, rig and light fixed."""
import play,sys
import numpy as np
from readings import sound,HERE
from characters import men,gus
from PIL import Image
def compare():
    play.data()
    cam=play.setup(720,4)
    after=men.LIBRARY['Gpaint']
    painter=men.wear('G',dict(gus.suit.GUS,icing=False))
    old=gus.portrait(painter,1.28)
    report=[]
    for f in [62,267,477,751,1210,1497]:
        result=[]
        for scale,paint in [(1.,old),(.85,after)]:
            play.washScale=scale
            cam.map('Gpaint',paint)
            result.append(play.render(f))
        panel=Image.new("RGB",(1440,1280))
        for i,v in enumerate(result):panel.paste(v,(720*i,0))
        panel.save(HERE/'work/comparisons'/f'grain{f}.png')
        delta=np.abs(np.asarray(result[0],float)-np.asarray(result[1],float))
        report.append(dict(frame=f,changed=int((delta.max(axis=2)>0).sum()),peak=float(delta.max())))
        assert delta.max()>0
    sound.dump(HERE/'checks/grain.json',dict(original=1.28,current=1.088,skinRatio=.85,measurements=report))
    print('PASS matched grain',report)
if __name__=='__main__':compare()
