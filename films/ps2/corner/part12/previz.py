"""First volumetric board. World x runs from Dad to the cake."""
import numpy as np, cv2,subprocess as sp
from pathlib import Path
from math import sin,cos,pi
def ease(t,a,b):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)
def sketch(t,ang):
    im=np.full((288,180,3),(58,38,29),np.uint8)
    def pt(x,y,z):
        return (round(90+68*(cos(ang)*x-sin(ang)*z)),round(220-75*y+14*(z*cos(ang)+x*sin(ang))))
    def edge(p,q,c,w):cv2.line(im,pt(*p),pt(*q),c,w,16)
    def body(x,y,z,a,c,seat=0):
        hip=[x+.61*sin(a),y-.61*cos(a),z]
        edge(hip,[x,y,z],c,20)
        cv2.circle(im,pt(x,y+.04,z),8,(135,175,239),-1,16)
        for s in [-1,1]:
            knee=[hip[0]+s*.11+.42*sin(a),hip[1]-.43*cos(a),z+seat*.34]
            edge(hip,knee,c,10)
            edge(knee,[knee[0]+.13*sin(a),max(0,knee[1]-.44),knee[2]],c,9)
    teal=(111,81,39);pink=(113,39,192);cream=(221,241,252)
    if t<80:
        d=.33-.212*(ease(t,25,48)-ease(t,61,75))
        body(-d,1.55,0,-.17,cream);body(d,1.56,0,.17,(24,21,19))
        for s in [-1,1]:edge([-.23,1.34,.14*s],[d-.07,1.38,.074*s],(135,175,239),5)
    elif t<200:
        y=.25*(1-ease(t,117,131))
        edge([0,y,-.17],[0,1+y,-.17],pink,6);edge([0,y+.5,-.17],[0,.5+y,.24],cream,5)
        body(-.53,1.34+.23*ease(t,134,157),0,0,teal)
        body(0,1.52-.31*ease(t,133,156),.04,0,(125,145,13),ease(t,133,156))
    elif t<900:
        u=ease(t,770,805);v=ease(t,800,860)*pi
        body(.25*cos(v),1.57,.25*sin(v),0,teal)
        body(-.25-.8*u,1.53,.1+u,0,pink)
        body(-1+.75*u+.25*(1-cos(v)),1.65,-.25*sin(v),0,cream)
        edge([.25*cos(v),1.41,.2],[-.25,.98+.59*u,.27],teal,6)
    else:
        u=ease(t,1247,1272);v=ease(t,1370,1427);h=ease(t,1418,1440)
        x=.69*v
        for i in range(3):
            edge([1.32-.55*h*(i==1),.18+i*.31-.24*h*(i==0),0],[1.32-.55*h*(i==1),.45+i*.31,0],cream,53-11*i)
        body(x,1.57-.19*sin(pi*u)-.39*h,0,0,teal,.83*h)
        body(-3.2*(1-ease(t,1217,1267))-.42*u+1.74*v,1.65+.21*sin(pi*u)-.6*h,.36*u,-1.03*u*(1-h),cream,h)
        for s in [-1,1]:edge([x+.17*s,1.4-.39*h,0],[x+.26*s,1.18,.41],teal,7)
    return im
p=Path('out/part12/comparisons')
with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','540x288','-r','30','-i','-','-pix_fmt','yuv420p',p/'volumes.mp4'],stdin=sp.PIPE) as pipe:
    tiles=[]
    for a,b in [(21,78),(116,170),(745,885),(1210,1450)]:
        for t in range(a,b):
            im=np.hstack([sketch(t,k) for k in (0,pi/2,-.54)])
            pipe.stdin.write(im.tobytes())
            if t in (50,153,814,1293,1436):tiles.append(im)
    cv2.imwrite(str(p/'volumes.jpg'),np.vstack(tiles))
