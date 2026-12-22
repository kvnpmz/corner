"""House regular and headliner. Both on the series armature."""
import numpy as np
from ensemble import men, women, gus
from ensemble.men import pose, build
from model import ease
DESIGN=women.DESIGN
men.SEED.update(I=2401,D=2402)
def paint(key):
    m=women.paint(key)
    if key=='I':
        men.LIBRARY['Ilocks']=gus.locks(__import__('art').Painter(124))*[.33,.38,.49]
    return m

def veteran(p,x,y,z,brow):
    p[:,0]*=1+.103*ease((-y-.015)/.055)
    p[:,2]+=.008*ease((z-.091)/.02)*np.exp(-((y+.035)/.016)**2)
    p[:,1]+=.014*ease((-y-.068)/.04)

def star(p,x,y,z,brow):
    women.shape(p,x,y,z,brow)
    p[:,0]*=1-.085*ease((-y-.041)/.045)
    p[:,1]+=.004*ease((-y-.07)/.035)

def cast(key,materials):
    actor=women.cast(key,materials)
    actor.design["maps"].update(band="rib",shoes="elm")
    actor.design["band"]=dict(colour="7c7b3e" if key=="I" else "e69859",tile=(2,.7))
    actor.design.update(fit=veteran if key=='I' else star,ring=False,hand='bc7950' if key=='I' else 'a56849',crown=None,tie=None,cuffs=None)
    return actor

def dress(m,man,p):
    if man.key=="D": jumpsuit(m,man,p)
    else:
        man.dress(m,p)
        polo(m,p)
    with m.at(p['H'],p['R']['head']):
        if man.key=='I':
            for s in (-1,1):
                m.tube([[s*x,y,z] for x,y,z in [(.082,.001,.035),(.088,.052,.028),(.080,.065,-.037),(.044,.051,-.091)]],[.005,.011,.012,.005],'a89686','flesh',7,.55,3)
                m.tube([[s*x,y,z] for x,y,z in [(0,-.055,.107),(.017,-.054,.106),(.031,-.057,.097)]],[.005,.009,.004],'453126','flesh',7,.42,3)
        else:
            for s in (-1,1):
                for j in range(3):
                    m.tube([[s*.02,.127+.004*j,-.061],[s*.078,.082+.002*j,.047],[s*(.073+.006*j),.02,.071],[s*.088,-.047,.049+.003*j],[s*.075,-.103+.004*j,.069]],[.014,.02,.012,.01,.002],'d5a079','Dlocks',6,.75,3)
            m.ball([0,.149,-.068],[.083,.086,.086],'ffe6db','Dlocks',10,.8,3)
            for s in (-1,1):
                m.ball([.097*s,-.052,.031],[.012,.024,.012],'ffce71','metal',6,.6,42)
                m.tube([[0,.157,-.086],[.034*s,.146,-.033],[.061*s,.129,.007],[.077*s,.068,.029],[.085*s,.012,.046]],[.015,.016,.013,.012,.003],'f6b553','metal',6,.77,42)
            m.ball([0,.192,-.077],[.091,.008,.085],'e0a04a','metal',10,.77,42)

def polo(m,p):
    with m.at(p['S'],p['C']):
        for s in [-1,1]:
            m.quad([[.006*s,-.019,.15],[.058*s,-.094,.167],[.119*s,-.021,.141],[.069*s,.036,.107]],'69723b','rib',spec=38)
        m.box([0,-.12,.155],[.024,.12,.012],'464b2a','rib',spec=38)
        for y in [-.083,-.122,-.162]:
            m.ball([0,y,.166],.006,'ead89f','metal',6,spec=42)

def jumpsuit(m,man,p):
    from model import mix
    P=p['P'];S=p['S'];C=p['C'];B=p['R']['root']
    garnet='bd1838'
    with m.at(S,C):
        man._band.draw(m)
        m.lathe([0,0,.05],[(-.05,.164,.10),(.017,.131,.104),(.049,.091,.087),(.064,.083,.074)],garnet,'cloth',14,.65,37)
    # Continuous fitted panels, following chest and pelvis separately through the turn.
    a=np.arange(16)*np.pi/8
    def ring(base,r,w,d):
        return base+np.outer(w*np.sin(a),r[:,0])+np.outer(d*np.cos(a),r[:,2])
    rings=[ring(P['root']+B@[0,y,z],B,w,d) for y,w,d,z in [(-.066,.148,.106,.054),(.012,.176,.119,.047),(.106,.157,.114,.042),(.174,.126,.1,.042)]]
    rings+=[ring(S+C@[0,y,z],C,w,d) for y,w,d,z in [(-.252,.128,.11,.056),(-.158,.169,.131,.062),(-.091,.19,.131,.055),(-.025,.214,.108,.047),(.018,.112,.091,.03),(.032,.073,.063,.023)]]
    m.rings(np.asarray(rings),garnet,'cloth',.75,37,tile=(3,2))
    m.rings(np.asarray(rings[2:4])*1.0+np.outer(np.sin(a),B[:,0])*.004+np.outer(np.cos(a),B[:,2])*.005,'cc8645','metal',.7,42)
    for s,side in [(-1,'R'),(1,'L')]:
        sh,el,wrist,hip,knee,boot=[P[b+'.'+side] for b in ['upperarm01','lowerarm01','wrist','upperleg01','lowerleg01','foot']]
        m.tube([mix(sh,S,.28),sh,mix(sh,el,.48),el,mix(el,wrist,.36),wrist],[.063,.071,.053,.042,.044,.031],garnet,'cloth',9,.74,37)
        m.tube([mix(el,wrist,.81),mix(el,wrist,.98)],[.04,.034],'f1ba6f','metal',8,.67,42)
        m.tube([mix(hip,P['root'],.18),mix(hip,knee,.21),mix(hip,knee,.61),knee,mix(knee,boot,.33),boot],[.081,.088,.075,.061,.062,.045],garnet,'cloth',10,.78,37)
        m.tube([boot,mix(boot,knee,.36),mix(boot,knee,.67)],[.064,.077,.071],'54142c','elm',10,.61,39)
        with m.at(boot,p['R']['foot.'+side]):
            m.lathe([0,0,.053],[(-.092,.056,.126),(-.07,.062,.133),(-.021,.062,.124),(.047,.054,.063,0,-.044)],'461527','elm',10,.48,39)
