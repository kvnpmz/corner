"""Small moving front, side and production views, using the live contact solver."""
import play as p
from PIL import Image,ImageDraw
from pathlib import Path
import subprocess as sp,sys
base=Path('out/part12/comparisons')
p.setup(180,0);p.data()
cases=[(21,78,'profiles','BH'),(116,156,'firstsit','MD'),(749,829,'switch','MQY'),(830,878,'scoop','BH'),(1160,1254,'run','MQ'),(1278,1331,'melt','MQ'),(1331,1472,'pivot','MQP')]
for lo,hi,k,cast in cases:
    out=base/(sys.argv[1]+'-'+k+'.mp4')
    step=8 if k in ['pivot','run'] else 6
    frames=list(range(lo,hi,step))
    if frames[-1]<hi-2:frames.append(hi-1)
    sheet=Image.new('RGB',(540*2,320*((len(frames)+1)//2)))
    with sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x320','-r',f'30/{step}','-i','-','-pix_fmt','yuv420p',out],stdin=sp.PIPE) as pipe:
        for i,f in enumerate(frames):
            mid=sum(p.curves[w][f][:3] for w in cast)/len(cast);mid[1]=1.06 if k!='profiles' else 1.503
            d=1.04 if k=='profiles' else 3.04
            hide=''.join(w for w in p.cast if w not in cast)
            row=Image.new('RGB',(540,320))
            for j,offset in enumerate([[0,.12,d],[d,.12,0],None]):
                row.paste(p.render(f,(mid+offset,mid,53) if offset else None,hide if offset else ''),(j*180,0))
            ImageDraw.Draw(row).text((5,5),str(f))
            sheet.paste(row,(540*(i%2),320*(i//2)));pipe.stdin.write(row.tobytes())
        pipe.stdin.close();assert pipe.wait()==0
    sheet.resize((756,sheet.height*7//10)).save(out.with_suffix('.jpg'),quality=92)
    print(k,flush=True)
