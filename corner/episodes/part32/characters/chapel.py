"""Four seats at the service. The family and the men from downtown."""
import numpy as np
from model import ease, rz, rx, ry
from ensemble import men, women, gus, formal
from ensemble.men import build, pose
import art

DESIGN=women.DESIGN
men.SEED.update(A=3211, B=3212, P=3213, W=3214)
SILK = dict(A=('231f2b','332637','f6d9a6'),B=('262f3d','334359','c6d3cd'),
            P=('352137','442c41','fae0c5'),W=('295053','335353','c3c7ba'))

def paint(key):
    mat = women.paint(key)
    cloth,stripe,shirt = SILK[key]
    men.wear(key,dict(formal.DUTY,cloth=cloth,stripe=stripe,shirt=shirt,collar='191724'))
    l = gus.locks(art.Painter(men.SEED[key]))
    hair = np.mean(l, axis=2, keepdims=True)
    men.LIBRARY[key+'locks'] = hair * dict(A=[.33,.28,.29],B=[.56,.49,.48],
                                           P=[1.77,1.64,1.57],W=[.72,.31,.22])[key]
    if key in 'AB':
        men.LIBRARY[key+'tie']=men.LIBRARY[key+'weave']*([1.8,1.,1.] if key=='A' else [.89,.75,.87])
    return mat

def square(p,x,y,z,brow):
    p[:,0] *= 1+.16*ease((-y-.009)/.055)
    p[:,1] += .008*ease((-y-.065)/.052)
def hawk(p,x,y,z,brow):
    p[:,2] += .012*ease((z-.091)/.02)*np.exp(-((y+.031)/.021)**2)
    p[:,0] *= 1-.11*ease((-y-.017)/.065)

def cast(key,materials):
    man=women.cast(key,materials)
    man.design.update(fit=dict(A=square,B=hawk,P=women.bob,W=women.shape)[key],crown=None,
                      hand='bc7d59',ring=False)
    if key in 'PW':
        man.design.update(tie=None,band=dict(colour=SILK[key][0],tile=(2,.7)))
    else:
        man.tie.tex=key+'tie'
    return man

def shades(m):
    for side in (-1,1):
        with m.at([side*.041,0,.095], ry(side*18)):
            m.ball([0,0,0],[.039,.024,.008],'110f17','metal',8,.5,31)
            m.tube([[-.035,.015,.004],[.035,.015,.004]],.0022,'d69747','metal',5,spec=32)
            m.tube([[-.028,.009,.005],[-.004,.009,.009]],.0018,'787276','metal',5,spec=31)
        m.tube([[.072*side,.012,.08],[.087*side,.008,-.011]],.003,'2a2226','elm',5,spec=31)
    m.tube([[-.012,.01,.101],[.012,.01,.101]],.003,'d39751','metal',6,spec=32)

def dress(m,man,p):
    k=man.key
    man.dress(m,p)
    with m.at(p['H'],p['R']['head']):
        if k in 'AB':
            shades(m)
            if k=='A':
                for s in (-1,1):
                    m.tube([[0,-.054,.109],[s*.021,-.056,.104],[s*.036,-.068,.092]],
                           [.006,.009,.003],'321e1d','flesh',7,.6,31)
            else:
                with m.at([0,.09,0],rz(5)):
                    m.lathe([0,0,0],[(-.017,.146,.164),(-.01,.15,.17),(-.005,.105,.123),(.073,.092,.114),(.082,.074,.095)],'302830','cloth',16,.72,31)
                    m.lathe([0,0,0],[(-.002,.109,.125),(.022,.105,.123)],'6e4944','rib',16,.67,31)
        if k in 'PW':
            hair=k+'locks'
            for s in (-1,1):
                for j in range(3):
                    m.tube([[.015,.119+j*.007,.047],[s*.048,.104+j*.006,.082],[s*.078,.067+j*.006,.058],
                            [s*.085,.033+j*.006,.018],[s*.07,.044,-.073]],
                           [.011,.018,.018,.016,.007],'f7ece0',hair,7,.67,3)
                m.ball([s*.09,-.055,.012],.01,'fceac6','metal',8,.75,32)
            if k=='W':
                m.ball([0,.012,-.083],[.112,.15,.083],'d4a07f',hair,12,.6,3)
            else:
                for s in (-1,1):
                    m.tube([[s*.066,.095,.063],[s*.079,.06,.05],[s*.083,.017,.041],[s*.076,-.023,.058]],
                           [.021,.016,.01,.002],'eadbcc',hair,7,.65,3)
                    pts=[[s*.041+.033*np.cos(a),.022*np.sin(a)-.007,.1-s*.009*np.cos(a)] for a in np.linspace(0,2*np.pi,15)]
                    m.tube(pts,.002,'b37232','metal',6,.6,32)
                    m.tube([[s*.074,0,.09],[s*.087,.008,-.017]],.002,'be893c','metal',6,.62,32)
                m.tube([[-.009,-.005,.103],[0,.001,.109],[.009,-.005,.103]],.002,'d0984b','metal',6,.6,32)
                with m.at([.004,.124,-.002],rz(-12)@rx(-8)):
                    m.lathe([0,0,0],[(-.03,.115,.128),(-.018,.135,.143),(-.011,.111,.121),(.042,.101,.103),(.054,.073,.081)],'311c31','cloth',16,.55,31)
                    m.lathe([0,0,0],[(-.012,.115,.124),(.008,.113,.121)],'743445','rib',16,.75,31)
                    for a in np.arange(8)*np.pi/4:
                        m.ball([-.071+.023*np.sin(a),.011+.018*np.cos(a),.096],[.014,.016,.012],'c28480','cloth',6,.63,31)
                    m.ball([-.071,.012,.108],.015,'ffcd77','metal',8,.67,32)
    if k=='P':
        with m.at(p['S'],p['C']):
            for a in np.linspace(-1.32,1.32,21):
                m.ball([.111*np.sin(a),.03-.114*np.cos(a),.087+.092*np.cos(a)],.0102,'f7ebcf','metal',7,.63,32)
