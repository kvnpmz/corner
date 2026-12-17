"""Review finished paint on matched portraits, then inspect stressful seated poses around each collar."""
import sys
import numpy as np
from PIL import Image
import play,room
from characters import perform
from model import A, ry
from readings import OUT

def standard():
    rows = {}
    for k,s in zip("MG",(1,-1)):
        x = -.31*s
        rows[k] = perform.row(x=x,y=perform.ROOT,bx=7,by=10*s,hips=6*s,pitch=2,yaw=14*s,
                              lx=x+.17,rx=x-.17,ly=.801,ry=.801,lz=.43,rz=.43,smile=.15,brow=.2)
    return rows

def portraits(folder):
    rows = standard()
    for k in "MG":
        p = play.person(k,rows[k],0)[0]
        aim = p["H"]+[0,-.1,.03]
        r = p["R"]["head"]
        centre = p["H"]+r@[0,-.005,.084]
        for view,cam in dict(front=(aim+[0,.05,1.05],aim,30),
                             face=(centre+r@[0,0,.70],centre,25),
                             crown=(aim+[0,.54,.71],p["H"]+[0,.103,0],29)).items():
            Image.fromarray(play.draw(rows,0,cam)[0]).save(folder/f"{k}-{view}.png")

def inspect(folder):
    for k,frames in dict(M=[0,95,181,200,299], G=[0,52,129,217,249]).items():
        sheet = Image.new("RGB",(4*320, len(frames)*356))
        for i,f in enumerate(frames):
            rows = play.rows(f)
            p = play.person(k,rows[k],f)[0]
            target = p["S"]+[0,.092,0]+p["C"]@[0,0,.054]
            for j,angle in enumerate((0,65,-65,180)):
                cam = (target+p["C"]@ry(angle)@[0,.121,.87],target,49)
                im = Image.fromarray(play.draw(rows,f,cam,only=k,room_visible=False)[0])
                im.save(folder/f"{k}-{f:03}-{angle}.png")
                sheet.paste(im.crop((0,240,720,1041)).resize((320,356),Image.Resampling.LANCZOS),(j*320,i*356))
        sheet.save(folder/f"{k}-joins.jpg",quality=94)

if __name__=="__main__":
    folder=OUT/"detail"/sys.argv[1]
    folder.mkdir(exist_ok=True)
    play.setup()
    play.data()
    portraits(folder)
    if len(sys.argv)==2:
        inspect(folder)
    for f in [0,31,50,71,92,129,180,195,216,254,291]:
        play.render(f).save(folder/f"stage-{f:03}.png")
    print("PASS closeups",folder,play.scope.ctx.info["GL_RENDERER"])
