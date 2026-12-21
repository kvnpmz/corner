"""The florist. Blunt-cut fringe, brass drops, canvas over rolled lawn."""
import numpy as np
from model import A, mix, norm
from ensemble import men, women, figure
from ensemble.men import pose, build
men.SEED.update(K=1917,L=1918)
paint=women.paint
DESIGN=women.DESIGN

def cast(key,materials):
    m=women.cast(key,materials)
    def profile(p,x,y,z,brow):
        women.bob(p,x,y,z,brow)
        p[:,2]+=.012*np.exp(-((x/.015)**2+((y+.033)/.032)**2))*np.clip((z-.076)*40,0,1)
        p[:,0]*=1-.052*np.exp(-((y+.058)/.038)**2)
    m.design['fit']=profile
    m.design['hand']='a26349'
    return m

def dress(m,man,p):
    hair=man.key+'locks'
    with m.at(p['H'],p['R']['head']):
        for s in [-1,1]:
            m.ball([.051*s,-.012,-.07],[.069,.146,.081],'e4ced1',hair,10,.5,3)
            m.tube([[s*.04,.117,.046],[s*.079,.076,.054],[s*.091,.02,.041],[s*.092,-.058,.034],[s*.083,-.126,.025]],
                [.032,.038,.027,.023,.013],'ffe3bf',hair,8,.48,3)
            m.tube([[s*.088,-.043,.05],[s*.088,-.079,.053]],.0024,'ffb83f','metal',5,.5,8)
            m.ball([s*.088,-.083,.053],[.008,.011,.008],'ffe695','metal',6,.44,8)
        for j in range(-5,6):
            x=j*.013; z=.112-.032*(j/5)**2
            m.tube([[x*.62-.014,.128,.039],[x-.008,.093,z-.013],[x,.057,z],[x+.005,.031+.002*(j%3),z+.001]],
                   [.012,.016,.014,.009],['e4c3b6','ffebd2','dcbbbc'][j%3],hair,5,.46,3)
    S,C,P=p['S'],p['C'],p['P']
    hip=P['root']+p['R']['root']@[0,.00,.035]
    waist=mix(hip,S,.43)+C@[0,0,.018]
    green='597031'; ivory='ffe9c6'
    a=np.arange(16)*np.pi/8
    def line(o,w,d,r=C):
        return o+np.stack([w*np.sin(a),a*0,d*np.cos(a)],1)@r.T
    with m.at(S,C):
        m.tube([[0,-.17,.015],[0,-.07,.015],[0,.0,0],[0,.046,-.007]], [.162,.172,.125,.075],ivory,'cloth',12,.48,8)
        for s in [-1,1]:
            m.tube([[.099*s,-.107,.129],[.118*s,.015,.06],[.105*s,.02,-.087]],.019,green,'rib',6,.4,8)
            m.ball([.099*s,-.078,.151],.008,'ddb064','metal',6,.4,8)
    m.rings(A([line(waist,.156,.127),line(S+C@[0,-.14,.028],.179,.167),line(S+C@[0,-.055,.025],.20,.159),line(S+C@[0,.01,-.004],.168,.109),line(S+C@[0,.034,-.006],.082,.073)]),ivory,'cloth',.49,8,(3,2))
    for s,side in ((1,'L'),(-1,'R')):
        sh,el,wr=[P[b+'.'+side] for b in ('upperarm01','lowerarm01','wrist')]
        m.tube([mix(sh,S,.37),sh,mix(sh,el,.6),el,mix(el,wr,.18)],[.076,.086,.062,.065,.058],ivory,'cloth',9,.53,8,(2,2))
        m.tube([mix(el,wr,.10),mix(el,wr,.22),mix(el,wr,.26)],[.065,.061,.052],'fff6df','rib',10,.35,8)
        m.tube([mix(el,wr,.19),mix(el,wr,.5),wr],[.048,.042,.027],'af6851','flesh',9,.62,5)
        leg,k,foot=[P[b+'.'+side] for b in ('upperleg01','lowerleg01','foot')]
        m.tube([leg,k,foot],[.11,.078,.052],'4d4540','cloth',8,.52,8)
        with m.at(foot,p['R']['foot.'+side]):
            m.ball([0,-.036,.043],[.06,.055,.129],'683723','elm',8,.44,8)
    R=p['R']['root']
    rings=A([line(hip+R@[0,-.34,.043],.247,.228,R),line(hip,.216,.17,R),line(waist,.166,.142),line(S+C@[0,-.14,.026],.185,.184),line(S+C@[0,-.059,.035],.206,.166)])
    m.rings(rings,green,'cloth',.35,8,(4,3))
    m.tube(rings[-1,[14,15,0,1,2]],.005,'b2b25b','rib',5,.3,8)
