"""Contact proofs. No edits to compiled tracks."""
from PIL import Image,ImageDraw
import play,staging,sys
from pathlib import Path
HERE=Path(__file__).parent
def grid(name,images,cols):
    w,h=images[0][1].size
    page=Image.new('RGB',(cols*w,((len(images)+cols-1)//cols)*(h+18)))
    draw=ImageDraw.Draw(page)
    for i,(f,im) in enumerate(images):
        x,y=i%cols*w,i//cols*(h+18)
        page.paste(im,(x,y))
        draw.text((x+4,y+h+2),str(f))
    page.save(HERE/'checks'/(name+'.jpg'),quality=93)
if __name__=='__main__':
    play.data();play.make_cast(reuse_maps=True)
    scope=staging.stage(252,0)
    print(scope.ctx.info['GL_RENDERER'])
    frames=list(map(int,sys.argv[2:])) or [0,64,140,258,325,389,465,566,631,696,764,783,819,873,924,974,1041,1155,1248,1301,1390,1482,1530,1542,1556,1583,1616,1636]
    grid(sys.argv[1],[(f,play.render(f)) for f in frames],min(5,len(frames)))
