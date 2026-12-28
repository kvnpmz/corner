"""Command centre, mirrored terminals, and the one local hardware fault."""
import numpy as np
from model import Mesh, A, ry, rx, rz, mix
from motion import ease, pulse
from directions import when
import lettering,profiles,play
import blocking as b

PANEL="242137"
CHROME="787798"
def maps():
    d=profiles.maps()
    page=lettering.Page(560,860,"fff4d5")
    page.draw.rectangle((30,26,530,121),"#321c36")
    page.fit("PENTAGON",(58,44,501,102),"fff6dd")
    page.fit("CLICK LOG    /    M.   01",(70,149,490,186),"37152f")
    for j in range(11):
        y=214+55*j
        page.draw.line((38,y,517,y),fill="#744454",width=2)
        page.text("%02d"%(j+1),99,y+27,"542d43",31)
        page.text("MEET NOW",309,y+26,"be163c",39)
    for x in (15,545):
        for y in range(32,860,36):page.draw.ellipse((x-7,y-7,x+7,y+7),fill="#827285")
    d["log"]=page.grain(412)
    for k,s,w in [("dept","PENTAGON   /   OPERATIONS",1380),("war","WAR ROOM",740),("badge","ACCESS",480),("sec","SECURE   01",640),("exit","EXIT",440)]:
        d[k]=lettering.sign(s,w,132,"261d35","ffe6ac",border="b58d70").grain(23)
    return d

def terminal(m):
    m.box([0,0,-.029],[.592,.461,.05],PANEL,"metal")
    m.box([0,0,-.007],[.57,.436,.013],"544760","metal")
    m.box([0,-.194,-.034],[.049,.143,.054],"5d5770","metal")
    m.box([0,-.262,-.012],[.24,.018,.137],"514961","metal")
    m.box([.24,-.218,.001],[.015,.004,.003],"ff9f92",spec=-1)
    m.box([0,.017,-.067],[.29,.212,.033],"323142","metal")
    for j in range(9):
        m.box([0,.061-j*.012,-.086],[.232,.006,.004],"110f1c","metal")
    lettering.hang(m,"sec",.143,.032,[0,-.073,-.085],back=True)

def seat(m):
    m.box([0,.397,0],[.472,.082,.434],"4b2842","cloth")
    m.box([0,.659,-.244],[.437,.518,.062],"38213b","rib",rot=rx(-8))
    m.box([0,.669,-.241],[.47,.478,.084],"61344a","cloth",rot=rx(-8))
    m.tube([[0,.081,0],[0,.39,0]],.052,"676385","metal")
    for s in range(5):
        with m.at([0,0,0],ry(s*72)):
            m.box([0,.064,.122],[.04,.035,.26],"4a4055","metal")
            m.ball([0,.03,.24],.033,PANEL,sides=6)

def keys(m):
    m.box([.235,.761,.464],[.378,.021,.148],"242034","metal")
    for j in range(4):
        for i in range(13):
            if not j and 4<i<10:continue
            m.box([.068+i*.027+(.067 if (not j and i==4) else 0),.775,.414+j*.034],
                  [.157 if (not j and i==4) else .023,.013,.029],"ac9ca9" if i not in (0,12) else "88718f","rib")
    m.box([.006,.753,.46],[.136,.004,.209],"553452","cloth")
    m.ball([.005,.775,.456],[.038,.025,.062],"e5cabc","grain")
    m.box([.005,.799,.48],[.003,.001,.04],PANEL)
    m.ball([.005,.80,.475],[.005,.004,.012],"9a5371","rib")
    m.tube([[.013,.757,.509],[.017,.761,.603],[-.034,.757,.671],[-.041,.762,.785],[.03,.776,.97]],.0034,PANEL)
    for x in [.56,.72,.87]:
        m.box([x,.753,.99],[.11,.006,.156],"e4c195","grain",rot=ry(4))

ROWS=[(x,z,h) for h,z in enumerate([-1.46,-2.92,-4.38]) for x in [-3.21,-1.92,-.64,.64,1.92,3.21]]

def room():
    m=Mesh()
    # Plain return behind the end station. Looking across this desk, the sight line meets no other terminal.
    m.box([1.59,1.93,-.242],[.08,3.86,2.17],"7c6579","plaster")
    for z in (-1.266,.771):
        m.box([1.537,1.92,z],[.034,3.84,.059],"46364d","metal")
    m.box([0,2.66,-6.293],[20,9,.36],"554561","plaster")
    m.box([0,-.051,0],[18,.102,18],"43324d","elm")
    for x in (-5.02,5.02):
        m.box([x,2.98,0],[.09,7,13],"766379","plaster")
        for z in range(-6,6):
            m.box([x*.982,2.88,z],[.182,6,.064],"473553","metal")
    m.box([0,3.61,-6.079],[4.13,3.136,.142],"100f1e","metal")
    m.box([0,3.61,-6.036],[3.936,2.99,.066],"7a4c64","metal")
    for y in [1.958,5.255,5.98]:
        m.box([0,y,-6.01],[10,.102,.214],CHROME,"metal")
        m.box([0,y-.044,-5.898],[10,.016,.011],"fa567e",spec=-1)
    lettering.hang(m,"dept",3.39,.351,[0,5.624,-5.982],spec=-1)
    for side in (-1,1):
        for i in range(5):
            x=side*(2.24+i*.59)
            m.box([x,3.264,-6.018],[.48,5.28,.195],"322847","metal")
            m.box([x-.213,3.45,-5.896],[.027,4.73,.037],"b63967",spec=-1)
            for j in range(15):
                m.box([x,1.663+.264*j,-5.903],[.278,.135,.078],"484260","rib")
                m.box([x+.009,1.663+.264*j,-5.86],[.067,.014,.019],"e67282" if j%4 else "f7b576",spec=-1)
    for h,z in enumerate((-1.46,-2.92,-4.38)):
        m.box([0,.476+h*.187,z],[8.6,.89,.658],"3f3658","metal")
        m.box([0,.935+h*.187,z],[8.62,.047,.74],"ae6c86","elm")
        m.box([0,.897+h*.187,z+.328],[8.58,.025,.021],"f85285",spec=-1)
        for y in (.235,.543):
            m.box([0,y+h*.187,z+.339],[8.55,.021,.041],"211930")
    for x,z,h in ROWS:
        with m.at([x,1.227+h*.187,z-.058]):terminal(m)
        m.box([x,.976+h*.187,z+.197],[.435,.027,.16],PANEL,"metal")
        m.box([x,.896+h*.187,z+.58],[.462,.314,.085],"231f35","cloth")
    m.box([.203,.715,.731],[1.53,.07,.842],"845274","elm")
    m.box([.245,.658,1.099],[1.397,.052,.086],PANEL,"metal")
    m.box([.245,.682,1.155],[1.38,.009,.004],"d94c7c",spec=-1)
    for x in (-.365,.852):
        m.box([x,.348,.76],[.132,.686,.62],PANEL,"metal")
    with m.at([.34,0,0],ry(-8)):seat(m)
    with m.at(b.MON,ry(180)):terminal(m)
    keys(m)
    return m

def paper(f):
    u=ease(f,751,780)
    # A long narrow fanfold. The finger travels down the front, not through the page.
    return A([-.125,1.228-.267*u,.365-.154*u]),ry(157)@rx(-61+54*u)@rz(4-12*u)

def list_y(f):
    return .093-.206*ease(f,447,510)

def draw_paper(m,f):
    at,R=paper(f)
    with m.at(at,R):
        m.box([0,0,-.002],[.229,.352,.003],"f9dcae","grain")
        lettering.hang(m,"log",.229,.352,spec=-1)
        for j in range(11):
            m.box([.016,.076-.018*j,-.004],[.112,.004,.001],"bb968b","grain")
        m.box([0,.115,-.004],[.178,.023,.001],"cf9e87","grain")

def pointer(m,x,y,scale=.001):
    with m.at([x,y,.003]):
        for d,col,z in [(1,"2c1227",0),(.72,"fff9e5",.0003)]:
            pts=A([[0,0,0],[0,-46,0],[14,-35,0],[37,-35,0]])*scale*d+[.002*(1-d)*10,-.006*(1-d)*6,z]
            m.quad(pts,col,spec=-1)
            m.box([.019*scale*1000,-.04*scale*1000,z],[12*scale*d,26*scale,.00017],col,spec=-1,rot=rz(26))
def damage(m):
    with m.at([.55*550/1200,.55*402/1200,.0004]):
        for i in range(11):
            a=i*32.72
            r=.015+np.sin(i*11)*.005
            with m.at([0,0,0],rz(a)):
                m.box([0,r*.5,.0002],[.0008,r,.0002],"402635",spec=-1)
        m.ball([0,0,.0003],[.012,.012,.0006],"56303e",sides=10,spec=-1)
        m.ball([.0002,.0003,.0009],[.0104,.0104,.0006],"fff1cb",sides=8,spec=-1)
        m.ball([-.0005,-.0005,.0014],[.0096,.0097,.0006],"0b0812",sides=9,spec=-1)

def ad(m,f,w=3.84):
    lettering.hang(m,"ad"+b.profile(f),w,w*.75,spec=-1)
    if f>=1669:
        with m.at([0,-.264*w,.0007]):
            if f<1706 and f%14<9:m.box([-.352*w,0,0],[.007*w,.061*w,.0005],"301124",spec=-1)
            for i,t in enumerate(b.KEYS):
                if f>=t:
                    r=.031*w*(1+.124*pulse(f,t,2))
                    m.ball([w*(i-3.5)*.091,0,0],[r,r,.0005],"2d1127",sides=12,spec=-1)
def screens(m,f):
    with m.at([0,3.61,-6]):ad(m,f)
    for x,z,h in ROWS:
        with m.at([x,1.227+h*.187,z-.058]):ad(m,f,.55)
    with m.at(b.MON,ry(180)):
        ad(m,f,.55)
        if f<623 or f>=710:
            damage(m)
            with m.at([.252,.184,-.055]):
                m.ball([0,0,0],[.016,.016,.003],"cba491","metal",8)
                m.ball([0,0,-.002],[.012,.012,.003],"100b19","grain",7)
        if f<664 or f>=713:
            u=ease(f,637,641)
            v=ease(f,1660,1689)
            point=A([.246,.178]) + (1-u)*A([-.014,-.019])
            if f>=712 or f<623:point=mix([.245,.178],[.068,-.143],v)
            pointer(m,*point,(.00107 if f>=1650 else .00065)*(1-.19*pulse(f,642,1.55)))
    if play.cut[f]["id"]=="mouse":
        m.box([-.01,.795,.483],[.022,.006,.033],"eec4ad","cloth")
    if "G" in play.cut[f]["visible"] and f<1550:draw_paper(m,f)
