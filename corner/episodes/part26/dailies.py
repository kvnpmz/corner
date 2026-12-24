"""Small contact sheets of performances and cuts. Use only under the episode runner."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
import numpy as np
import subprocess
HERE=Path(__file__).parent
def show(width,cols,frames,key,movie=''):
    paths=HERE/'work'
    paths.mkdir(exist_ok=True)
    if not movie:
        import play,subtitles
        play.data()
        play.setup(width,0)
        caption=subtitles.load(HERE)
    else:
        import cv2
        stream=cv2.VideoCapture(movie)
        last=-1
    height=width*16//9
    sheet=Image.new("RGB",(cols*width,((len(frames)+cols-1)//cols)*(height+18)))
    d=ImageDraw.Draw(sheet)
    for j,f in enumerate(frames):
        if movie:
            if f<last+1 or f>last+55:
                stream.set(cv2.CAP_PROP_POS_FRAMES,f)
            else:
                for _ in range(f-last-1):
                    stream.grab()
            ok,v=stream.read()
            assert ok,f
            pic=Image.fromarray(v[:,:,::-1]).resize((width,height),Image.Resampling.LANCZOS)
            last=f
        else:
            pic=play.render(f)
            pic=caption.burn(pic,f)
        x,y=(j%cols)*width,(j//cols)*(height+18)
        sheet.paste(pic,(x,y))
        d.text((x+4,y+height+1),str(f),fill="white")
    sheet.save(paths/(key+'.jpg'),quality=93)

if __name__=='__main__':
    key,w,n,frames,*movie=sys.argv[1:]
    show(int(w),int(n),[f for v in frames.split(',') for f in (range(*map(int,v.split(':'))) if ':' in v else [int(v)])],key,*movie)
