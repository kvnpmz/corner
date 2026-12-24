"""Woven marks in the cloth UVs. The names are satin stitch over ivory wool."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def lettering(text, w, h, serif=False):
    face="library/cast/DejaVuSerif-Bold.ttf" if serif else "engine/fonts/Inter-Bold.ttf"
    font=ImageFont.truetype(face,148)
    x,y,r,b=font.getbbox(text)
    layer=Image.new("L",(r-x,b-y))
    ImageDraw.Draw(layer).text((-x,-y),text,font=font,fill=255)
    return np.asarray(layer.resize((w,h),Image.Resampling.LANCZOS))/255.

def jersey():
    im=np.zeros((768,768))
    im[228:316,140:628]=lettering("no plans",488,88)
    im[337:443,211:557]=lettering("today",346,106)
    # Small six point crystals on either side of today.
    y,x=np.mgrid[:768,:768]
    for xc in (166,602):
        for a in np.arange(3)*np.pi/3:
            u,v=(x-xc)*np.cos(a)+(y-378)*np.sin(a),(y-378)*np.cos(a)-(x-xc)*np.sin(a)
            im[(abs(u)<4)&(abs(v)<31)]=1
    return np.repeat(im[:,:,None],3,axis=-1)

def nameband(two=True):
    h,w=512,1024
    y,x=np.mgrid[:h,:w]
    m=np.zeros((h,w))
    if two:
        m[55:196,323:701]=lettering("MY",378,141,True)
        m[238:440,40:984]=lettering("HOOKER",944,202,True)
    else:
        m[149:354,32:992]=lettering("MY HOOKER",960,205,True)
    rib=np.sin(.55*x+.75*np.sin(.43*y)+.006*y)
    wool=.96+.055*rib+.036*np.sin(.91*y+np.cos(.6*x))+.026*np.sin(.21*x)
    silk=.93+.16*np.sin(1.05*y+.48*x)+.1*np.sin(.176*x+.48*y)
    c=wool[:,:,None]*[1.,.865,.65]
    c*=(1.-.47*np.roll(m,[7,2],(0,1)))[:,:,None]
    c=c*(1-m[:,:,None])+(m*silk)[:,:,None]*[.628,.018,.072]
    c+=np.maximum(m-np.roll(m,[4,2],(0,1)),0)[:,:,None]*[.29,.2,.09]
    return c
