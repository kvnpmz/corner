"""The diplomatic gallery and the four ringside doctors."""
from math import sin, cos, pi
import numpy as np
from model import A,ry,rx,rz,norm
from motion import ease as e,pulse,mix
import play

CREAM='faf3e2'
NAVY='1d2b3d'
INK='172232'
MASK='7bb5af'
TEAL='285557'
GILT='f4c264'
FLESH=['c9875b','845039','e9bb8c','a4593b','c57e53']
WIG=['311e19','1b1a20','bfbeb0','592e26','271b1e']


def limb(m,a,b,c,color,leg=False):
    # Continuous cuffs and sleeves around elbow and wrist.
    w=.082 if leg else .065
    m.tube([a,mix(a,b,.21),b,mix(b,c,.48),c],np.array([.99,1.1,.864,.84,.77])*w,color,'cloth',8,.56)
    if leg:m.ball(c+[0,-.033,.049],[.074,.055,.149],INK,'elm',8)
    else:m.tube([mix(b,c,.91),mix(b,c,1.04)],.051,CREAM,'cloth',7)


def head(m,i,doc,look):
    skin=FLESH[i%5]
    m.lathe([0,0,0],[(-.135,.024,.063,0,.018),(-.121,.069,.078,0,.008),(-.062,.084,.112),(.043,.091,.106),(.085,.086,.086),(.116,.049,.056),(.122,0)],skin,'flesh',10,.63)
    for s in (-1,1):
        m.ball([s*.09,-.033,.006],[.018,.035,.024],skin,'flesh',6)
    if doc:
        m.lathe([0,.039,0],[(0,.103,.115),(.052,.12,.132),(.105,.103,.112),(.117,0)],MASK,'cloth',10,.6)
        m.lathe([0,.034,0],[(0,.103,.115),(.018,.11,.121)],'447b7a','cloth',10)
        m.lathe([0,0,0],[(-.126,.068,.06,0,.044),(-.092,.084,.086,0,.043),(-.036,.083,.086,0,.047),(-.024,.057,.071,0,.064)],'b1e1db','cloth',10)
        for y in (-.065,-.089):
            m.tube([[-.06,y,.102],[0,y-.008,.133],[.06,y,.102]],.004,'578d95','grain',5)
        for s in (-1,1):
            m.tube([[s*.083,-.028,.066],[.098*s,-.017,.01],[.078*s,-.09,.066]],.004,CREAM,'cloth',5)
            m.ball([s*.035,-.004,.101],[.027,.011,.009],CREAM,'grain',8)
            m.ball([s*.033,-.003,.111],.011,INK,'grain',7)
            m.tube([[s*.012,.013,.109],[s*.04,.022,.099],[s*.064,.015,.082]],[.004,.008,.003],WIG[i%5],'grain',6)
        if i==2:
            m.tube([[0,.067,.113],[0,.067,.13]],.047,'a6abb3','metal',10,spec=60)
            m.ball([0,.066,.13],.021,CREAM)
    else:
        m.lathe([0,0,0],[(.037,.096,.108),(.081,.107,.116),(.122,.086,.09),(.145,.017,.025,(-1)**i*.061,0)],WIG[i%5],'grain',11)
        m.tube([[0,-.007,.086],[0,-.039,.119]],.017,skin,'grain',6)
        m.tube([[-.028,-.075,.108],[0,-.073,.114],[.028,-.074,.108]],.003,'622f28','grain',6)
        for s in (-1,1):
            m.tube([[s*.076,.06,.029],[s*.088,.014,.021],[s*.083,-.028,.029]],[.025,.012,.005],WIG[i%5],'grain',7)
            m.tube([[0,.001,.117],[s*.073,.008,.086],[s*.096,0,-.004]],.007,INK,'metal',5)
            m.ball([s*.038,-.004,.103],[.043,.029,.02],INK,'metal',8)
            m.tube([[s*.019,.01,.122],[s*.053,.011,.121]],.003,'a0c6d3','metal',4)


def step(phase,s):
    return A([0,max(0.,.114-.174*s*sin(phase+.935)),.35*s*sin(phase-.62)-.057])


def body(m,f,i,at,yaw,doc=False,lean=0,run=None,targets=None):
    phase=run if run!=None else 0
    z=np.sin(phase) if run!=None else 0.
    bob=.005*sin(.112*f+i) if run==None else -.084+.043*cos(phase*2)
    skin=FLESH[i%5]
    suit=CREAM if doc else [NAVY,'343440','1f2a31','5b4137'][i%4]
    trousers=TEAL if doc else suit
    o=A([0,.95+bob,0])
    rot=ry(yaw)
    with m.at(at,rot):
        for s in (-1,1):
            ankle=A([s*.126,.088,.04])
            knee=A([s*.121,.53,.093])
            if run!=None:
                knee+=[0,.126+.108*s*z,.213+.175*z*s]
                ankle+=step(phase,s)
            limb(m,o+[s*.111,0,0],knee,ankle,trousers,True)
        # The doctor's coat tails flare over the scrubs on the chase.
        with m.at(o,rx(lean)):
            m.lathe([0,0,0],[(-.22 if doc else -.11,.226,.144),(.065,.172,.124),
                      (.29,.19,.126),(.438,.237,.146),(.507,.193,.115),(.527,.079,.089)],suit,'cloth',12,.61,tile=(3,2))
            m.tube([[0,.461,.031],[0,.709,.087]],.074,skin,'flesh',9)
            m.quad([[-.091,.497,.116],[0,.183,.151],[.092,.497,.116],[0,.511,.119]],TEAL if doc else CREAM,'cloth')
            if doc:
                m.tube([[-.083,.525,.084],[-.103,.43,.143],[-.067,.262,.161],[0,.187,.169],[.094,.334,.158],[.088,.536,.041]],.009,'243045','metal',6)
                m.ball([.077,.249,.166],[.028,.03,.015],'a9a598','metal',7,spec=60)
                for a,b in [(.065,.021),(.021,.064)]:m.box([-.139,.372,.126],[a,b,.016],'c02a32')
            else:
                m.tube([[0,.495,.131],[0,.429,.154],[0,.213,.149]],[.018,.028,.014],'9c3044','cloth',5)
                m.ball([.123,.397,.129],[.019,.028,.01],GILT,'metal',7,spec=60)
            shy=e(f,370+i*4,379+i*4)-e(f,498,515)
            with m.at([0,.717,.103],ry((-10+sin(i)*14) if doc else -13+17*shy)@rx(9 if doc else -41*shy-12*e(f,1645,1662))):
                head(m,i,doc,shy)
        for s in (-1,1):
            sh=o+rx(lean)@[s*.202,.435,.049]
            tip=sh+[.04*s,-.512,.054+.018*sin(f*.11)]
            joint=sh+[s*.048,-.255,-.049]
            spread=False
            if run!=None:
                joint=sh+[s*.086,-.195,-s*.226*z]
                tip=joint+[-s*.042,.147-s*.113*z,.201]
            if doc and targets:
                if s in targets:
                    tip=rot.T@(targets[s]-at)
                    joint=mix(tip,sh,.5)+[s*.126,-.124,.01]
                else:
                    tip=sh+[-s*.096,-.169,.347]
                    joint=sh+[.057*s,-.263,.135]
            if not doc:
                salute=(e(f,1446+i*4,1455+i*4)-e(f,1541,1554)) if s==-1 else 0
                joy=e(f,1681+i*4,1693+i*4)
                joy*=.958+.055*sin(i*8+f*.28+s*.9)
                if salute:
                    tip=mix(tip,[-.148,1.687+bob,.134],salute)
                    joint=mix(joint,[-.404,1.624+bob,.193],salute)
                if joy:
                    joint=mix(joint,sh+[s*.173,.19,.032],joy)
                    tip=mix(tip,sh+[s*(.272+.096*cos(f*.231+i)),.521,.11],joy)
                    spread=True
            limb(m,sh,joint,tip,suit)
            if not doc and salute:
                m.box(tip+[.037,.019,0],[.126,.033,.082],skin,'flesh',rot=rz(12))
            else:
                m.ball(tip,[.054,.087 if spread else .066,.052],MASK if doc else skin,'flesh',8)
            if spread:
                for j in range(4):m.tube([tip+[.018*(j-1.5),.037,0],tip+[.029*(j-1.5),.116-.01*(j%2),.003]],.012,skin,'flesh',5)


def exam(m,f):
    p=play.pose('R',f)
    h=p['H']
    # Light sweeps over the pupils. It stays outside the far eyeline.
    shift=e(f,876,900)-e(f,927,946)
    blink=pulse(f,901,11)
    lamp=h+[.27-.105*shift,-.037+.046*shift,.236]
    wrist=p['P']['wrist.R']
    for i,s in enumerate((-1,1)):
        body(m,f,i+2,A([s*.223,0,-.608]),-s*20,True,lean=12+i*4,targets={-s:p['S']+[s*.197,-.011,.032]})
    body(m,f,0,A([-.744,0,.25]),74,True,lean=22,targets={1:wrist+[-.021,.027,0],-1:wrist+[0,-.031,-.026]})
    body(m,f,1,A([.723,0,.328]),-77,True,lean=15,targets={1:lamp})
    ray=norm(h+[.03,-.008,.093]-lamp)
    m.tube([lamp-.113*ray,lamp+.094*ray],.022,'34303a','metal',10)
    m.tube([lamp+.072*ray,lamp+.113*ray],.026,BRONZE,'metal',9,spec=60)
    m.ball(lamp+.115*ray,.022,'ffffd7','grain',8,spec=-1)
    if blink>.01:
        m.ball(lamp+.117*ray,.024+.012*blink,'fffee4','grain',8,spec=-1)

BRONZE='be9655'


def line(m,f):
    for i in range(1,6):
        body(m,f,i,A([i*.637,0,-.292*i]),-9)


def cheer(m,f):
    for s in (-1,1):
        for i in range(3):
            body(m,f,i+1+(s>0),A([s*(.938+.56*i),0,.486+.12*i]),-s*42)


def positions(f):
    for i in range(4):
        t=f-1648-i*5
        x=([.23,-.78,.88,-.52])[i]*.87
        yield i,A([x,0,1.42+.088*t]),t*.476+1.21*i


def chase(m,f):
    for i,at,phase in positions(f):
        body(m,f,i,at,0,True,lean=20,run=phase)
