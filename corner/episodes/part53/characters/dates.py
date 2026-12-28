"""Two profiles in the same studio. Red car coat and brass hearts for Svetlana."""
import numpy as np
from model import A, mix, ry, rz, rx
from ensemble import men, women
from ensemble.women import pose, build, DESIGN
from ensemble.bones import SIDES

men.SEED.update(C=5301,F=5302)

def paint(key):
    mat=women.paint(key)
    hair=men.LIBRARY[key+"locks"]
    if key=="C":
        men.LIBRARY[key+"locks"]=np.mean(hair,axis=2,keepdims=True)*[3.18,2.4,1.73]
    return mat

def cast(key,materials):
    actor=women.cast(key,materials)
    actor.design.update(crown=None,tie=None,ring=False,band=dict(actor.design["band"],colour="a9142a" if key=="C" else "185cd3"))
    return actor

def dress(m,man,p):
    red=man.key=="C"
    hair=man.key+"locks"
    cloth,edge,lapel=("e72230","93182b","ff3b38") if red else ("185ae7","112978","2888ed")
    with m.at(p["H"],p["R"]["head"]):
        if red:
            m.ball([.014,.105,-.094],[.08,.074,.074],"ffedc7",hair,12,.76,3)
            m.tube([[-.055,.125,-.064],[.013,.146,-.035],[.067,.119,-.058]],.012,edge,"rib",8,.6,8)
        for s in (-1,1):
            if not red:
                m.ball([s*.054,-.035,-.065],[.061,.151,.087],"edc8d6",hair,11,.74,3)
            for j in range(4):
                y=j*.009
                m.tube([[-.028,.111+y,.059],[.028*s,.095+y,.085],[.062*s,.074+y,.079],
                        [.083*s,.049+y,.046],[.085*s,.019+y,-.006],[.068*s,.043+y,-.079]],
                       [.011,.015,.015,.015,.017,.009],"ffefcc" if j%2 else "ebc8a4",hair,7,.56,3)
            m.tube([[.031*s,.115,.067],[.061*s,.079,.081],[.078*s,.028,.065],
                    [.074*s,-.022,.068],[.086*s,-.074,.062],[.073*s,-.104,.051]],
                   [.021,.018,.01,.007,.006,.001] if red else [.031,.03,.031,.032,.035,.029],
                   "ffdda0",hair,8,.64,3)
            m.tube([[s*.087,-.038,.019],[s*.091,-.068,.029]],.003,"f2ac50","metal",6,.5,8)
            m.ball([s*.091,-.072,.03],[.01,.012,.01],"fff5cd","metal",7,.65,8)
        if not red:
            for s in (-1,1):
                pts=[[s*.041+.035*np.cos(t),-.01+.026*np.sin(t),.106-s*.008*np.cos(t)] for t in np.linspace(0,2*np.pi,21)]
                m.tube(pts,.0035,"341541","elm",6,.6,8)
            m.tube([[-.007,-.011,.113],[0,-.008,.119],[.007,-.011,.113]],.003,"54214c","elm",6,.6,8)
    S,C,P,R=p["S"],p["C"],p["P"],p["R"]
    with m.at(S,C):
        man._band.draw(m)
    hip=P["root"]+R["root"]@[0,0,.04]
    a=np.arange(20)*np.pi/10
    def hoop(o,r,w,h):
        return o+np.stack([w*np.sin(a),a*0,h*np.cos(a)],1)@r.T
    mid=mix(hip,S,.52)+C@[0,0,.024]
    stride=min(1.,abs(P["lowerleg01.L"][2]-P["lowerleg01.R"][2])/.31) if 1344<=p["frame"]<=1408 else 0.
    m.rings(A([hoop(hip-R["root"]@[0,.131-.022*stride,-.019*stride],R["root"],.23+.02*stride,.167+.044*stride),
               hoop(hip,R["root"],.204,.166),hoop(mid,C,.163,.134),
               hoop(S+C@[0,-.127,.046],C,.192,.126),hoop(S+C@[0,-.026,.049],C,.21,.113),
               hoop(S+C@[0,.035,.041],C,.158,.099),hoop(S+C@[0,.049,.036],C,.07,.072)]),
               cloth,"cloth",.72,8,(2,2))
    with m.at(S,C):
        m.lathe([0,0,.041],[(.018,.113,.093),(.066,.105,.082),(.109,.118,.103)],edge,"rib",18,.56,8)
        for s in [-1,1]:
            m.quad([[s*.066,.089,.139],[s*.171,.028,.067],[s*.1,-.053,.158],[0,-.193,.183]],lapel,"cloth",spec=8)
            m.quad([[s*.171,.028,.068],[s*.14,-.098,.137],[0,-.193,.181],[s*.105,-.052,.157]],edge,"cloth",spec=8)
            for y in [-.148,-.218]:
                m.ball([s*.047,y,.172 if y>-.2 else .157],[.012,.012,.007],"ffbf60","metal",7,.66,8)
    for s,side in SIDES:
        sh,el,w,k,foot=[P[j+"."+side] for j in ("upperarm01","lowerarm01","wrist","lowerleg01","foot")]
        m.tube([sh-.045*s*C[:,0],sh,mix(sh,el,.25),el,mix(el,w,.5),w],
               [.065,.077,.067,.054,.052,.043],cloth,"cloth",10,.71,8)
        m.tube([mix(el,w,.87),w],.046,edge,"rib",9,.56,8)
        m.tube([P["upperleg01."+side],k,mix(k,foot,.48),foot],[.082,.061,.057,.034],"281d38","cloth",9,.6,8)
        with m.at(foot,R["foot."+side]):
            m.ball([0,-.045,.059],[.054,.047,.128],"271629","elm",9,.53,8)
            m.ball([0,-.01,-.014],[.055,.048,.062],"331626","elm",8,.52,8)
