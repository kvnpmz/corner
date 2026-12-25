"""The two No Plans Today shirts from Part 28."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def lettering(text, w, h):
    face="engine/fonts/Inter-Bold.ttf"
    font=ImageFont.truetype(face,148)
    x,y,r,b=font.getbbox(text)
    layer=Image.new("L",(r-x,b-y))
    ImageDraw.Draw(layer).text((-x,-y),text,font=font,fill=255)
    return np.asarray(layer.resize((w,h),Image.Resampling.LANCZOS))/255.

def jersey():
    im=np.zeros((768,768))
    im[294:364,189:579]=lettering("no plans",390,70)
    im[381:466,246:522]=lettering("today",276,85)
    # Small six point crystals on either side of today.
    y,x=np.mgrid[:768,:768]
    for xc in (210,558):
        for a in np.arange(3)*np.pi/3:
            u,v=(x-xc)*np.cos(a)+(y-414)*np.sin(a),(y-414)*np.cos(a)-(x-xc)*np.sin(a)
            im[(abs(u)<3.5)&(abs(v)<25)]=1
    return np.repeat(im[:,:,None],3,axis=-1)
