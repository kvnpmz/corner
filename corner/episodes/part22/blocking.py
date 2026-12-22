"""Bedroom, hall and kitchen. Frame offsets below are local to lines or cuts."""
import numpy as np
from model import A, X, Y, Z, rz, rx, ry, mix
from ensemble import hands, furniture, tux
from directions import COLUMNS as BASIC
from motion import ease as e, pulse as bump, keys

COLUMNS=BASIC+"drop lift tap crouch listen aim check recoil land reach tab lid tick clock brace shift offer".split()
GRILLE=A([.34,.907,-.089])
BOWL=A([.332,0,.075])
WIDE=([.013,.48,1.958],[.013,.54,0],46)
def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl"]

def base(k,f,events,speech):
    if k!='M':return np.zeros(len(COLUMNS))
    a={v['id']:f-v['start'] for v in events}
    b={v['id']:f-v['end'] for v in events}
    breath=np.sin(.086*f)
    v=dict(y=.975,z=-.22,lcurl=.3,rcurl=.3,clock=b['insist']-80)
    if a['here'] < -15:
        m=a['missing']
        lift=e(m,-23,5)
        v.update(y=0,z=0,bz=-21,bx=3,drop=1-e(f,-4,9),lift=lift,
                 pitch=3-9*lift+3*breath,yaw=3-6*e(f,24,47)+9*e(f,101,118),
                 roll=9-6*lift,brow=-.5+.55*e(f,61,72)+.24*lift,
                 gazeX=-2+9*e(f,50,54)-10*e(f,81,87),
                 gazeY=-7+15*e(f,22,26)-18*e(f,46,49)+12*e(f,71,76)-8*lift)
    elif a['vents'] < 5:
        n=a['naps']
        h=a['here']
        tap=e(h,-14,1)*(1-e(h,24,66))
        v.update(y=0,z=0,tap=tap,by=0,bx=.3*breath,
                 pitch=8*bump(h,8,15)-2*e(n,-29,-19)+3*bump(n,10,8),
                 yaw=7*e(n,-49,-34)-9*e(n,-12,1),roll=2+2*breath,
                 gazeX=10*e(n,-55,-52)-13*e(n,-17,-14),
                 gazeY=-12*bump(h,4,15)+10*bump(n,-29,16),brow=.54*bump(n,-23,18)-.21)
    elif a['ate'] < -24:
        d=a['voice']; w=a['weight']; t=a['daddy']; u=a['meat']; l=a['worry']
        down=e(d,-76,-33)
        listen=e(d,-42,-27)*(1-e(b['voice'],12,42))
        check=e(b['yes'],4,26)
        glance=keys(t,[[-73,0],[-57,-39],[-46,-38],[-27,25],[-16,22],[1,-8]])[0]
        soft=e(t,-18,7)*(1-e(b['daddy'],8,29))
        high=e(u,-22,4)*(1-e(b['meat'],8,41))
        alarm=e(l,-37,-7)
        still=1-e(d,2,14)*(1-e(d,46,66))
        sway=breath*still
        v.update(x=.018-.054*check,y=.975-.826*down+.009*sway,z=-.22-.566*(1-down),
               crouch=down,listen=listen,aim=e(w,-60,-19),check=check,
               bx=3+6*bump(d,-56,14)-3*soft+1.2*sway,by=5+5*down+glance*.42-18*check,
               bz=-18*listen+1.4*sway,
               pitch=27*(1-down)+5+2*sway-11*listen-5*check-6*soft+5*np.sin(t*.128)*soft-12*high+7*alarm,
               yaw=17*(1-down)+3-9*listen+glance-10*check+9*alarm,
               roll=4-16*listen+6*soft-6*high-5*alarm,
               brow=-.34+.71*bump(w,5,17)+.62*e(d,0,9)-.74*e(d,47,62)+.85*soft+.59*high+.92*alarm,
               gazeX=9*(1-down)+.37*keys(t,[[-78,0],[-67,-39],[-48,-39],[-42,25],[-20,25],[-12,-4]])[0]+5*bump(d,49,17),
               gazeY=-16*(1-down)-3+6*listen+5*soft-9*alarm+10*e(b['worry'],12,22),
               blink=e(u,-14,-7)*(1-e(u,13,22)),smile=.32*soft+.23*high-.48*alarm)
    else:
        q=b['insist']; r=q-80; j=b['test']
        land=e(r,10,26)
        recoil=e(r,5,12)*(1-e(r,26,49))
        reach=e(q,-20,25)
        tab=e(q,41,53)
        lid=e(r,-4,-1)
        tick=e(j,59,61)
        see=e(r,30,59)
        # Bracing against the pull. Rebalance, look round the tin at the
        # animal, bring it down out of the sightline, then offer it again.
        brace=e(r,-27,-3)*(1-e(r,-3,8))
        shift=keys(r,[[36,0],[74,1],[116,-.38],[148,.37],[178,-.17]])[0]
        offer=keys(r,[[38,0],[59,.19],[108,1],[131,.88],[163,-.1],[182,.18]])[0]
        v.update(brace=brace,shift=shift,offer=offer,x=-.065-.034*land-.051*shift,y=.344-.239*land+.036*bump(r,11,5)+.004*breath*(1-land),
            z=-.906-.362*land,seat=1,reach=reach,tab=tab,lid=lid,tick=tick,land=land,recoil=recoil,
            bx=27-39*land-12*recoil+19*see+breath+10*brace+10*offer,by=3+8*land-10*shift,bz=4*recoil+5*shift+3*brace,
            pitch=28-20*bump(a['ate'],7,19)+14*reach-42*recoil-16*see+13*bump(j,34,11)+breath,
            yaw=6-8*reach-19*bump(r,7,5)+13*e(r,9,20)-11*bump(j,34,11),
            roll=-4+12*recoil+8*bump(j,-4,16),gazeY=-12+8*bump(a['ate'],6,22)-3*reach+11*see-14*bump(j,33,12),
            gazeX=-5-12*bump(r,5,4)+4*reach+2*e(r,11,17)-10*bump(j,31,12),
            brow=.36*bump(a['ate'],5,16)-.33+.99*e(r,4,10)-.6*e(r,37,61)+.32*bump(j,-13,14),
            blink=bump(r,25,2.2))
    return [v.get(name,0.) for name in COLUMNS]

def camera(f,shot):
    t=f-shot['start'];a=t/shot['duration']
    if shot['id']=='lane':return WIDE
    if shot['id']=='carpet':
        return ([-.045,.065,.508+.27*(1-np.exp(-t/50))],[-.022,.079-.012*a,0],39)
    if shot['id']=='grille':
        x=.088+.127*e(t,0,27)-.158*e(t,97,127)
        return ([-.104+.038*a,.94,.752-.151*a],[x,.887,-.093],39)
    raise ValueError(shot)

def transform(p,R,O):
    for name in ('S','H'):p[name]=O+R@p[name]
    p['C']=R@p['C']
    p['R']={k:R@v for k,v in p['R'].items()}
    p['P']={k:O+R@v for k,v in p['P'].items()}

def position(p,goal):
    transform(p,np.eye(3),goal-p['H'])

def shoes(c):
    # Both soles stay on the tile. The heels slip forward together as he
    # loses his balance, then hold still through the seated reaction.
    z=-.714+.32*e(c['clock'],5,20)
    return {s:A([-.065+sign*.18,.092,z-sign*.018]) for s,sign in [('L',1),('R',-1)]}

def tin(c):
    # Keep his forearm clear of the nearer knee on the way down.
    t=c['clock']
    lift=.055*bump(t,14,6)*e(t,4,9)*(1-e(t,22,27))
    return A([-.09-.041*c['land']-.036*c['brace']-.053*c['shift']+.056*c['offer'],.608-.159*c['land']+.073*c['recoil']+.021*c['reach']+.013*c['tick']+.038*c['brace']+lift-.055*c['offer']+.034*c['shift'],
              -.326-.527*c['land']-.08*c['recoil']])

def metal(c):
    base=tin(c)+Y*.033
    angle=10*c['lid']+.61*c['tick']
    hinge=base-X*.045
    center=hinge+rz(angle)@(X*.045)
    rivet=center+rz(angle)@(-X*.018+Y*.002)
    turn=rz(angle+26+12*c['tab']+13*c['lid'])
    ring=rivet+turn@(X*.026)
    return hinge,angle,rivet,ring,turn

def solve(row,f,setname):
    c=dict(zip(COLUMNS,row))
    p=tux.pose(row,f)
    touch=hands.touching; spec=hands.spec
    if setname=='bed':
        R=rz(-90)
        head=A([.004,.087+.063*c['drop']+.009*c['lift'],.001])
        corner=A([-.146,.158+.146*c['lift'],.27])
        arm=touch('R',p['H']+R.T@(corner-head),[-.55,-1,-.15],[.89,0,.36],[0,-.3,-1],'pinch','pinch')
        hands.repose(p,{'R':arm,'L':spec([.236,.20,.15],[1,-1,0],[0,1,.2],[-1,0,0])})
        transform(p,R,head-R@p['H'])
    if setname=='quilt':
        right=spec([-.313,-.086,-.018],[-1,.1,-1],[.12,-1,0],[0,0,-1])
        aim=touch('R',[-.019,.376,.196+.035*(1-bump(f,303,4))],[-1,-1,.06],[1,.16,0],[0,0,-1],'two','two')
        hands.repose(p,{'R':hands.blend(right,(c['tap'],aim,[0,.01,.138])),
                        'L':spec([.295,-.078,-.018],[1,0,-1],[-.15,-1,0],[0,0,-1])},
                     {side:([sign*.184,-.901,.052],ry(sign*14),None) for side,sign in [('L',1),('R',-1)]})
        transform(p,rx(-90),A([0,.099,0]))
    if setname=='hall':
        d=c['crouch']
        if c['listen']:
            position(p,mix(p['H'],GRILLE-p['R']['head']@[.083,-.018,0],c['listen']))
        wrist=p['S']+[-.111,-.26-.16*d,.349-.16*d]
        guide=GRILLE+[-.03,.36*(1-c['aim']),-.28*(1-c['aim'])]-wrist
        axis=guide/np.linalg.norm(guide)
        across=np.cross(axis,Z)
        hands.repose(p,{'R':spec(wrist,[-1,-.85,0],Z,across,'hold'),
                        'L':spec(p['S']+[.132,-.345,-.107],[.3,-1,-.8],[0,-1,.25],[-1,0,0])})
    if setname=='kitchen':
        # An upward pole keeps knees on their own side even when the hip
        # and ankle are at almost the same height after the fall.
        feet=shoes(c)
        bend=-8+37*e(c['clock'],7,24)
        ankles={s:(feet[s],ry(sign*12),rz(-sign*bend)@rx(-90)) for s,sign in [('L',1),('R',-1)]}
        right=spec(tin(c)+[-.102,-.025,-.052],[-1,-.55,0],[.075,.04,1],[1,.13,-.19],'cup')
        _,_,_,ring,T=metal(c)
        target=ring+T@[.008+.035*(1-e(c['clock'],-54,-39)),-.01685+.0041*c['tab']+.005*c['lid']+.045*(1-c['reach']),0]
        finger=touch('L',target,[1,-.5,-.17],[-.92,-.304,.21],[.24,-.91,-.22],'two','index')
        finger['curl'][1]=[67,80,40]
        left=hands.blend(spec(tin(c)+[.278,-.031,-.032],[1,-1,0],[.11,-.74,.6],[-.43,-.52,-.1],'loose'),(c['reach'],finger,[0,.082,0]))
        hands.repose(p,{'R':right,'L':left},ankles)
        floor=furniture.Surface(0,-.846,3,2,0)
        furniture.hooks(p,floor,floor)
        def contact(side,q):
            if side=='R':
                _,faces=hands.hand_data(side)
                q[:,[0,2]]=hands.wrap(q[:,[0,2]]-tin(c)[[0,2]],faces,.054)+tin(c)[[0,2]]
            else:
                local=q-tin(c)
                near=np.linalg.norm(local[:,[0,2]],axis=1)<.055
                q[near,1]=np.maximum(q[near,1],tin(c)[1]+.034)
        p['touch']=contact
    p['c']=c
    return p
