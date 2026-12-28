"""Small enamel can, Boston fern, speakerphone and hotel hanger."""
from functools import lru_cache
import numpy as np
from model import A,Mesh,rx,ry,rz
import lettering
from motion import ease,pulse,mix,keys
from apartment import KNOB

TIP=A([0.,-.065,.345])
BASE=A([-.078,.952,1.77])
POT=A([-.37,.685,-.114])

def maps():
    card=lettering.Page(640,690,"ffeab8")
    d=card.draw
    for inset,w in [(14,6),(25,2)]:
        d.rectangle((inset,inset,640-inset,690-inset),outline="#a05c39",width=w)
    for x in (218,269,320,371,422):
        d.polygon([(x,58),(x+7,71),(x+23,73),(x+11,85),(x+14,101),(x,94),(x-14,101),(x-11,85),(x-23,73),(x-7,71)],fill="#b17029")
    card.fit("DO",(97,133,543,273),"722431",serif=True)
    card.fit("NOT",(51,311,589,431),"722431",serif=True)
    card.fit("DISTURB",(45,477,595,577),"722431",serif=True)
    d.line((155,609,485,609),fill="#a35b39",width=5)
    d.polygon([(292,610),(320,594),(348,610),(320,626)],fill="#a35b39")
    out={"hotel":card.grain(3)}
    for j in [0,1]:
        page=lettering.Page(450,900,"0f3441" if not j else "0b5149")
        page.fit("MARV",(21,34,429,138),"fff7d0")
        pen=page.draw
        for i in range(-7,8):
            r=16+(i*i*913%37)
            pen.line((225+23*i,222-r,225+23*i,222+r),fill="#69fbbc",width=10)
        pen.ellipse((135,326,315,506),fill="#faf1cf" if j else "#308c82")
        colour="#0a5158"
        pen.polygon([(170,398),(192,398),(221,375),(221,461),(192,438),(170,438)],fill=colour)
        for rad in [24,42]:
            pen.arc((210-rad,418-rad,210+rad,418+rad),-54,54,fill=colour,width=8)
        pen.rounded_rectangle((119,690,331,790),50,fill="#ef4338")
        pen.arc((171,725,279,786),185,355,fill="#fff9f5",width=14)
        out["marv"+str(j)]=page.grain(2)
    return out

def phone(m,on):
    m.box([0,0,0],[.091,.18,.014],"161724","metal",4)
    m.box([0,.001,.006],[.089,.178,.005],"31394b","metal")
    m.box([.046,.023,0],[.003,.032,.006],"daa469","metal")
    m.box([-.024,.064,.009],[.032,.033,.006],"28303b","metal")
    for i in [-1,1]:
        m.ball([-.024,.064+.007*i,.012],[.006,.006,.002],"081322","grain")
    lettering.hang(m,"marv"+str(int(on)),.085,.169,[0,.001,-.00745],back=True,spec=-1)

def enamel(m):
    # The grip is the origin. The spout touches the door at TIP.
    green="219861"
    m.tube([[0,h,0] for h in [-.224,-.22,-.082,-.07]],[.093,.104,.101,.088],green,"metal",18,.67)
    for h,r,c in [(-.22,.106,"0b503d"),(-.211,.106,"ffd65e"),(-.085,.103,"ffe19a"),(-.077,.1,"145541")]:
        m.tube([[0,h,0],[0,h+.006,0]],r,c,"metal",18,.64)
    m.tube([[0,-.071,0],[0,-.067,0]],.064,"0d3240","grain",14)
    m.tube([[0,-.075,-.081],[0,-.028,-.083],[0,0,-.066],[0,0,.067],[0,-.023,.084],[0,-.079,.081]],.012,"1b754f","metal",10,.6)
    m.tube([[0,0,-.057],[0,0,.057]],.013,"ecc161","metal",10,.8)
    m.tube([[0,-.186,.071],[0,-.17,.127],[0,-.065,.321]],[.042,.033,.012],"33ae72","metal",12,.67)
    m.tube([[0,-.068,.312],[0,-.065,.339]],[.012,.029],"ffcd72","metal",12,.45,62)
    m.tube([[0,-.065,.337],TIP],.029,"db9937","metal",12,.6,62)
    for j in range(8):
        t=j*2*np.pi/8
        m.ball([.019*np.cos(t),-.065+.019*np.sin(t),.345],[.0024,.0024,.0003],"5e3b2a",sides=5)
    for s in [-1,1]:
        with m.at([s*.102,-.145,0],ry(90*s)):
            for angle in range(0,360,60):
                with m.at(rot=rz(angle)):
                    m.ball([0,.02,0],[.009,.016,.002],"fff0af","grain",7,.3,64)
            m.ball([0,0,.002],[.012,.012,.003],"ef9a30","grain",8,.3,64)

def frond(m,a,h,w,n=8,shade=0,drop=0,fold=0):
    with m.at([0,.212,0],ry(a)):
        def stem(r):
            upright=A([.009+w*(.26*r+.74*r*r),h*(2*r-r*r)-drop*r**4,.017*np.sin(r*3.14)])
            if not fold:return upright
            # Bend over the lip before dropping down the outside of the pot.
            rim=A([.009+.178*(1-(1-min(1.,r/.91))**2.1),.123*np.sin(2.9*r)-.207*r**3,.01*np.sin(r*3.14)])
            rim[0]-=.041*ease(r,.62,.95)
            return mix(upright,rim,fold)
        pts=[stem(t) for t in np.linspace(0,1,10)]
        m.tube(pts,np.linspace(.004,.001,10),"8eb439","elm",5,.3,64)
        for j in range(n):
            t=.14+.81*j/n
            reach=.074*(.49+.51*np.sin(t*3.3))*(1-.26*t)
            for s in [-1,1]:
                b=stem(t+.012*s)
                d=stem(t+.108)-b
                end=b+d+[.009,-.008,s*reach]
                v=(b+end)*.5+[0,.009,0]
                u=d*.385
                for i,c in [(-1,["317541","2c7f50","589935"][shade]),(1,["92c53c","61ae3f","b2d854"][shade])]:
                    m.quad([b,v+i*u,end,v],c,"grain",(.42,.42),spec=64)

@lru_cache(maxsize=1)
def fern():
    m=Mesh()
    m.tube([[0,h,0] for h in [0,.014,.185,.211]],[.093,.103,.138,.138],"ce5c32","plaster",18,.48)
    for h,rad,c,l in [(.01,.102,"973929",.015),(.159,.136,"87392c",.014),(.174,.148,"eb7540",.047),(.211,.15,"ffaf59",.009),(.115,.127,"ffe092",.009),(.096,.123,"ffc55a",.006)]:
        m.tube([[0,h,0],[0,h+l,0]],rad,c,"plaster",18,.44)
    m.tube([[0,.219,0],[0,.222,0]],.134,"392329","grain",18)
    for j in range(16):
        with m.at(rot=ry(22.5*j)):
            m.box([0,.072,.117],[.019,.019,.003],"ffce7d","plaster",4,rot=rz(45)@rx(8))
    for i in range(11):
        frond(m,11+i*137.508,.116+.036*(i%5),.27-.015*i,9-i//4,i%3,.16 if i<4 else .052)
    return m.pack()

def insert(m,packed):
    for name,part in packed.items():
        v=part.copy()
        v[:,:3]=part[:,:3]@m.rot.T+m.pos
        v[:,3:6]=part[:,3:6]@m.rot.T
        m.batches[name].append(v)

def plant(m,wind=0,trapped=0):
    insert(m,fern())
    with m.at([0,.22,0],rz(wind)):
        with m.at([0,-.22,0]):
            frond(m,-72+13*trapped,.093,.23,8,2,.038,trapped)
            frond(m,172,.273,.126,8,0,.01)

@lru_cache(maxsize=1)
def can():
    m=Mesh()
    enamel(m)
    return m.pack()

def hand(m,key,target,direction,side="R",shape="pinch",point="pinch",palm=(0,0,-1)):
    """An insert, wrist out of shot. Solve the hand on the same skeleton as its owner."""
    import play
    from ensemble import hands,perform
    r=perform.row(x=0,y=.96,z=0,seat=0)
    p=perform.pose(r,0)
    arm=hands.touching(side,[0,0,0],[0,-1,0],direction,palm,shape,point)
    offset=arm["wrist"].copy()
    arm["wrist"]=A([-.21,1.28,.23])
    p=hands.repose(p,{side:arm})
    wrist=target+offset
    def crop(s,q):
        if s!=side:q[:]=[0,-4,0]
    p["touch"]=crop
    with m.at(wrist-p["P"]["wrist."+side]):
        play.cast[key].hands(m,p)
    return wrist

def hanger(m,t):
    # Slip the crook down behind the brass, let its weight pull it vertical.
    u=ease(t,1,16)
    down=ease(t,16,24)
    put=KNOB+A([.293*(1-u),.102-.127*down,.09*(1-u)-.027*ease(t,10,18)])
    angle=-22*(1-u)+12*(u-down)+8*np.sin(.34*(t-24))*np.exp(-max(t-24,0)*.132)*down
    R=rz(angle)
    with m.at(put,R):
        m.box([0,-.153,0],[.182,.196,.004],"ffebbc","grain",3,64)
        lettering.hang(m,"hotel",.182,.196,[0,-.153,.003],spec=64)
        m.box([.066,.002,0],[.05,.119,.004],"ffebbc","grain",3,64)
        m.box([0,-.042,0],[.182,.028,.004],"ffebbc","grain",3,64)
        def at(theta,r):
            return [r*np.cos(theta),.024+r*np.sin(theta),.0001]
        steps=np.linspace(-.32,3.56,16)
        for a,b in zip(steps,steps[1:]):
            m.quad([at(a,.047),at(a,.081),at(b,.081),at(b,.047)],"ffebbc","grain",(.1,.23),spec=64)
    if t<39:
        away=ease(t,24,38)
        grasp=put+R@[.077,-.047,.007]+A([.34*away,.023*away,.056*away])
        w=hand(m,"M",grasp,[-1,.18,-.24])
        m.tube([w,w+[.09,-.02,.024],w+[.27,-.05,0]],[.034,.041,.046],"e3a672","grain",10,.72)
        m.tube([w+[.025,0,.007],w+[.082,-.015,.02],w+[.255,-.06,.006]],[.064,.073,.086],"faf1da","cloth",13,.63,64,tile=(2,2))
        m.tube([w+[.028,0,.007],w+[.044,-.004,.011]],.068,"fff9eb","cloth",13,.66,64)

def seat(m,t):
    for y,c in [(-.305,"693435"),(-.154,"ab4741"),(-.041,"b45242")]:
        m.box([0,y,0],[.411,.145 if y<-.1 else .077,.438],c,"cloth",3)
        for edge in [-1,1]:
            m.tube([[-.203,y+edge*.061,.22],[.204,y+edge*.061,.22]],.006,"dda051","cloth",6)
    slide=ease(t,-15,17)
    release=ease(t,27,38)
    bounce=pulse(t,19,3)
    plant(m,11*pulse(t,39,5)-4*pulse(t,46,4),1-release)
    # The belt folds around the pot. Its webbing has a pale stitching line.
    hook=A([.226,.002,-.026])
    buckle=mix([-.27,.30,.205],hook,slide)+A([0,-.013*bounce,.079*np.sin(np.pi*slide)])
    path=[[-.36,.429,-.233],[-.335,.344,.028],mix([-.32,.351,.077],[-.122,.194,.123],slide),
          mix([-.283,.313,.188],[-.041,.152,.172],slide),mix([-.274,.304,.213],[.111,.108,.176],slide),
          mix([-.275,.304,.213],[.153,.073,.125],slide),buckle]
    for a,b in zip(path,path[1:]):
        for off,w,c in [(0,.029,"1a182b"),(.023,.001,"b49177"),(-.023,.001,"8b7974")]:
            e=A([.43,.90,0])
            n=A([0,0,.001 if off else 0])
            m.quad([a+(off-w)*e+n,b+(off-w)*e+n,b+(off+w)*e+n,a+(off+w)*e+n],c,"cloth",(.5,1),spec=64)
    m.box(hook,[.063,.08,.06],"471f28","metal",3)
    m.box(hook+[0,.008,.031],[.043,.042,.01],"fa3927","metal",3,64)
    m.box(buckle+[0,.034,0],[.049,.041,.028],"c7b99e","metal")
    if t<49:
        tip=mix(buckle+[.013,.046,.032],[.059,.141,.171],ease(t,18,26))
        tip+=A([.061*release+.36*ease(t,38,48),.147*release, .026*release])
        w=hand(m,"G",tip,[-1,-.31,-.15],shape="pinch",palm=[.18,-.7,-.81])
        m.tube([w,w+[.048,.006,.005],w+[.076,.014,.009]],[.031,.035,.036],"a76143","grain",10,.7)
        m.tube([w+[.046,.006,.005],w+[.104,.019,.011],w+[.35,.074,.028]],[.041,.052,.06],"f4eee8","grain",12,.68,64)
