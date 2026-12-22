"""Meatball. Metres in the locked kitchen lane, +X downrange."""
import numpy as np
from model import A, X, Y, Z, rx, ry, rz, mix, ease, norm, col

FUR="ff9137"
BAR="a73f19"
CREAM="fff2c9"
INK="321b18"

def mask(m, swivel=0):
    m.ball([0,0,0],[.085,.074,.073],FUR,sides=16)
    m.ball([0,-.038,.048],[.044,.023,.026],CREAM)
    for s in [-1,1]:
        with m.at([s*.049,.042,-.008],rz(18*swivel)@rx(-15*swivel)@ry(s*12+111*swivel)@rz(-s*(20-8*swivel))@rx(-6)):
            # Rolled, triangular pinnae, with recessed pink cups
            tip=A([[-.037,0,.032],[.037,0,.032],[s*.009,.088,-.005],[0,.009,-.035]])
            m.mesh(tip,[[0,1,2],[1,3,2],[3,0,2],[3,1,0]],np.zeros((4,2)),FUR)
            m.mesh(tip[:3]*.71+[0,.011,.009],[[0,1,2]],np.zeros((3,2)),"d05c46")
            m.tube([tip[0],tip[2],tip[1]],[.005,.001,.006],"ffba65",sides=5)
        m.ball([s*.019,-.021,.063],[.031,.024,.019],CREAM)
        with m.at([.033*s,.01,.066],ry(s*19)):
            m.ball([0,0,0],[.016,.018,.007],INK)
            m.ball([0,0,.003],[.013,.015,.006],"96c45b")
            m.ball([0,0,.008],[.006,.013,.003],"201918",sides=8)
            m.ball([-.004,.006,.011],.0036,"fffef1",sides=6)
        for j in (-1,1):
            m.tube([[s*.077,-.001+j*.007,.028],[s*.068,-.007+j*.007,.044],[s*.051,-.013+j*.007,.059]],[.003,.005,.001],BAR,sides=5)
            m.tube([[s*.025,-.022,.082],[s*.066,-.022+.011*j,.083],[s*.112,-.027+.018*j,.068]],[.0016,.0012,.0003],CREAM,sides=4)
        m.tube([[0,-.014,.081],[0,-.026,.081],[s*.012,-.032,.079],[s*.019,-.029,.078]],[.0018,.0013,.001,.0003],INK,sides=4)
    for j in (-1,0,1):
        m.tube([[j*.026,.065,.024],[j*.022,.054,.046],[j*.017,.038,.061],[j*.014,.021+.009*abs(j),.071]],[.004,.006,.005,.0004],BAR,sides=5)
    m.ball([0,-.011,.083],[.012,.008,.006],"a5433b",sides=8)

def s(t,a,b):
    return ease((t-a)/(b-a))

def track(t):
    # The shoulder has six frames to run in above the planted wrist.
    x=.078-.055*max(0,13-t)+.0275*max(0,3-abs(13-t))**2/3 if t<10 else .078-.055*max(0,16-t)**2/12
    air=max(0,1-((t-8)/3.7)**2)
    sit=s(t,10,17)
    catch=s(t,8,11)*(1-s(t,11,15))
    shoulder=A([x,.165+.041*air+.059*s(t,12,17)-.042*catch,0])
    hip=A([x-.225+.067*s(t,10,15)+.068*s(t,1,4)*(1-s(t,5,9)),
           .149+.072*max(0,1-((t-9)/4.2)**2)-.061*s(t,11,16),0])
    head=shoulder+[.075-.02*s(t,11,16),.046+.037*s(t,11,16),.002]
    feet=[]
    for side in (-1,1):
        u=t-(side+1)*.5
        front=A([min(.132,.132+.057*(u-11)+.078*s(u,3,7)*(1-s(u,8,11)))-.011*side,
                 .017+.097*s(u,2,6)*(1-s(u,8,11))+.044*(1-s(u,0,2)),.048*side])
        # Anchored through the push, then swing the hocks under the rump.
        rear=A([-.446-.303*(1-s(u,0,5))+.427*s(u,9,14)-.012*side,.017+.102*s(u,5,9)*(1-s(u,9,14))+.063*s(u,0,2)*(1-s(u,2,5)),.073*side])
        feet.append((front,rear))
    return hip,shoulder,head,feet

def cat(m,t,swivel=0,face=None):
    hip,shoulder,head,feet=track(t)
    sit=s(t,10,17)
    settle=s(t,14,17)*(1-s(t,17,22))
    with m.at(head,ry(82-40*s(t,10,18) if face is None else face)@rx(8+4*s(t,13,18))):
        mask(m,swivel)
    # A continuous spine. Paint stripes onto the changing section of the back.
    axis=norm(shoulder-hip)
    up=np.cross(Z,axis)
    a=np.linspace(0,np.pi*2,16,endpoint=False)
    sections=[]
    for h,r in [(-.088,0),(-.076,.059),(-.036,.096),(0,.104),(.04,.109),(.085,.108),(.13,.101),(.17,.094),(.21,.089),(.25,.068),(.283,0)]:
        point=mix(hip,shoulder,h/.22)
        if h<0:point=hip+X*h
        if h>.22:point=shoulder+X*(h-.22)
        swell=np.sin(np.pi*np.clip(h/.22,0,1))
        point=point-Y*swell*(.014+.011*settle)
        ring=point+r*(np.cos(a)[:,None]*up+np.sin(a)[:,None]*Z*(1+.07*settle))
        ring[:,1]=np.maximum(.004,ring[:,1])
        sections.append(ring)
    m.rings(A(sections),FUR,soft=.72)
    for j in (2,3,4,5,6,7):
        q=A(sections[j])[[13,14,15,0,1,2,3]]
        m.tube(q,[.001,.006,.01,.011,.009,.006,.001],BAR,sides=5,ref=X)
    m.tube([shoulder-.072*Y+.025*X,shoulder+.035*X,head-.028*Y],[.059,.072,.056],CREAM,sides=12)
    for side,(fore,hind) in zip((-1,1),feet):
        j=side*Z
        for isfront,p,root in [(True,fore,shoulder),(False,hind,hip)]:
            r=root+j*(.05 if isfront else .069)
            elbow=mix(r,p,.49)+X*(-.036 if isfront else .037)+Y*(.013 if not isfront else 0)
            wrist=p-X*.015+Y*.018
            if not isfront:
                m.ball(mix(r,elbow,.4),[.067,.07,.048],FUR)
                m.tube([r,elbow,wrist-.038*X+.019*Y,wrist],[.044,.038,.023,.018],FUR)
            else:
                m.tube([r,elbow,wrist],[.041,.029,.019],FUR)
            m.tube([wrist+.006*Y,p],[.02,.017],CREAM)
            m.ball(p,[.034,.017,.023],CREAM,sides=10)
    curl=s(t,15,29)
    tip=hip+[-.061,.005,0]
    out=A([tip+[-.043*i,.011*i+.035*np.sin(.63*i-.31*t),.009*i] for i in range(9)])
    tucked=A([tip,[-.19,.09,.015],[-.206,.059,.068],[-.191,.035,.117],[-.15,.024,.148],[-.095,.023,.164],[-.042,.023,.16],[.005,.023,.148],[.043,.023,.119]])
    path=mix(out,tucked,curl)
    path[:,1]=np.maximum(.023,path[:,1])
    for i,c in enumerate([FUR,BAR,FUR,BAR,FUR,BAR,FUR,CREAM]):
        m.tube(path[i:i+2],[.025-.0009*i,.025-.0009*(i+1)],c,ref=Y)
        m.ball(path[i+1],.025-.0009*(i+1),c,sides=8)
