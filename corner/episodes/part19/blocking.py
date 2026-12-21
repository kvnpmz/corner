"""Coupe coordinates, metres. Relative clocks travel in the compiled rows."""
from math import sin,pi,cos
import numpy as np
from directions import COLUMNS as STANDARD
from motion import ease, pulse, keys, mix, anchored
from model import A,ry,rx,rz,norm

COLUMNS=STANDARD+['signing','part','gun','cower','brace','reach','tuck','stride','photo']
BAL=A([2.32,3.51,15.5])
def road(f):
    return -9.6*max(0,1-f/108)**2

def base(k,f,events,speech):
    at=anchored(events)
    t=f-next(e['end'] for e in events if e['id']=='sign')
    q=at('movie')
    rise=at('down')
    fan=at('know')
    ending=at('seconds')
    breath=sin(f*.079+ord(k))
    r=dict(signing=t,photo=f-ending,roll=.6*sin(f*.05),pitch=.65*breath,yaw=.75*sin(f*.042),
           brow=.04*breath,smile=.045,lcurl=.3,rcurl=.3)
    if k in 'MG':
        bob=(.0025*sin(f*.34)+.0015*sin(f*1.3))*(1-ease(f,86,108))
        r.update(x=.37 if k=='M' else -.37,y=.378+bob,z=-.239,seat=1,bx=-1+.6*breath,
            lx=.6,rx=.1,ly=.73,ry=.73,lz=.15,rz=.15)
    if k=='M':
        part=ease(f,114,134)-ease(f,234,252)
        take=ease(t,-48,-9)-ease(t,194,225)
        tuck=ease(t,139,179)-ease(t,197,223)
        r.update(part=part+tuck,gun=ease(f,125,153)-ease(f,215,235),reach=take,tuck=tuck)
        # Body rotates first to give the right elbow a lane across the wheel.
        turn=ease(f,fan-75,fan-25)-ease(f,ending+49,ending+81)
        over=ease(t,-39,8)-ease(t,131,167)
        r['by']=turn*14+over*27-13*(ease(f,q-23,q)-ease(f,rise+64,rise+111))
        r['bz']=-2*turn-8*over+3*part
        r['bx']+=over*6+4*pulse(f,107,7)
    if k=='G':
        low=ease(f,7,28)-ease(f,rise-38,rise-4)
        r.update(cower=low,z=-.239-.099*low,bz=6*low)
        r['bx']+=low*(65+2*breath)
        r['pitch']+=low*69
        r['by']=18*(ease(f,rise-26,rise+5)-ease(f,ending+40,ending+75))
    if k=='P':
        r.update(x=2.36,y=2.777,z=15.64,hips=-171,by=-171,yaw=-171,pitch=9+3*(1-ease(f,178,204)),
                 lx=2.22,rx=2.47,ly=3.2,ry=3.2,lz=15.35,rz=15.35)
    if k in 'LK':
        # Six planted paces out of the stall. The last step shortens before the bend.
        u=6*ease(f,at('film')-10,fan-180)
        lean=ease(f,fan-83,fan-14)
        el=ease(t,-60,-26)-ease(t,124,166)
        r.update(x=3.35-1.79*u/6,y=.981+.018*abs(sin(pi*u))-.067*lean,
                 z=2.7-2.61*u/6,by=-146+56*lean,hips=-146+56*ease(f,fan-137,fan-82),
                 yaw=-139+37*lean, pitch=4+10*lean,bx=4+83*lean+breath,
                 lx=1.08,rx=1.08,ly=1,ry=1,lz=.27,rz=-.2,stride=u,brace=el)
    return [r.get(c,0.) for c in COLUMNS]

def camera(f,shot):
    u=(f-shot['start'])/max(1,shot['duration']-1)
    if shot['id']=='barrel':
        return [.89,3.225,14.72],BAL+[-.102+.065*u,-.313,-.253],26
    if shot['id']=='arrival':
        return mix([-3.83,1.04,5.66],[-2.94,1.42,5.40],u),[.15,1.115,0],71-u*4
    if shot['id']=='red':
        step=ease(f,328,541)
        x,y,z=3.35-1.79*step,1.3,2.7-2.61*step
        a=ease(u,0,.32)-ease(u,.61,1)
        return [x-.72+.12*u,y+.18+.021*sin(6*step*pi),z-1.08],[x-.18,y+.19-.19*a,z-.3],43-11*a
    if shot['id']=='portrait':
        return BAL,[.032+.009*sin(.19*f),1.082+.006*sin(.108*f),-.16],7.54-.96*u
    raise ValueError(shot)

def tray(t):
    # Normal points towards the street until it tips flat onto the sill.
    b=ease(t,-63,-23)
    h=ease(t,124,158)
    pos=mix([1.072,.817,.087],[.802,1.039,.021],b)+[.24*h,-.23*h,.082*h]
    return pos,rz(65*(1-b)+53*h)
def orderpad(c):
    t=c['signing']
    a=ease(t,-379,-309)
    R=ry(c['hips'])
    pos=A([c['x'],c['y'],c['z']])+R@[0,.32,.306]
    if not a:return pos,R@rx(82)
    Q,B=tray(t)
    if a==1:return Q,B
    return mix(pos,Q,a),ry(c['hips']*(1-a))@rx(82*(1-a))@rz(65*a)
def autograph(u):
    # Continuous high initial loop, small lowercase loops and a long return underline.
    a=u*2*pi
    return A([.014+.044*sin(4*a)*(1-.67*u)-.04*ease(u,.72,.86),
              .014, .098-.204*u+.030*sin(4*a+.98)*(1-.6*u)-.024*ease(u,.72,.96)])
def pen(c,p=None):
    t=c['signing'];o,R=orderpad(c)
    base=o+R@[.061,.03,.079]
    axis=R@[0,0,-1]
    lift=ease(t,-30,-4)
    target=A([.737,1.056,.066])
    offer=norm([.20,.96,.21])
    u=np.clip((t-43)/65,0,1)
    mark=o+R@autograph(u)
    a=ease(t,22,43);b=ease(t,108,123)
    nib=mix(mix(base,target,lift),mark,a)+[0,.044*sin(pi*a)+b*.075,0]
    axis=norm(mix(mix(axis,offer,lift),norm([-.55,.78,.19+.16*sin(8*pi*u)]),a))
    # Pass the steering rim on its inboard side before slipping into the welt.
    if t>108:
        nib,axis=stash(t)
        if p is not None and t>155:
            snap=ease(t,155,191)
            nib=mix(nib,p["S"]+p["C"]@[.012,-.224,.215],snap)
            axis=norm(mix(axis,p["C"][:,1],snap))
    return nib,axis
def stash(t):
    q=keys(t,[(108,.802+autograph(1)[0],1.053,.021+autograph(1)[2]),
              (124,.727,1.127,-.056),(143,.577,1.064,.069),(159,.446,.896,.077),
              (174,.376,.828,-.009),(191,.375,.695,-.021)])
    return q,norm(mix([-.55,.78,.19],[.028,1,-.06],ease(t,108,168)))
def gunframe(p):
    R=p['C']@rz(-78)
    grip=p['S']+p['C']@[.093,-.142,.211]
    return grip-R@[-.074,.052,0],R,grip

def rim(s):
    radial=rx(23)@[s*cos(.22),sin(.22),0]
    return A([.37,.879,.318])+.174*radial,radial

def belt(p,s):
    S,C=p['S'],p['C']
    return A([[s*.725,1.117,-.45],S+C@[s*.172,.044,.041],S+C@[s*.136,.011,.146],
              S+C@[s*.073,-.105,.206],S+C@[-s*.062,-.292,.19],
              p['P']['root']+[-s*.174,.068,.149],[s*.118,.385,-.119]])

def solve(k,row,f):
    from ensemble import perform
    rig=perform.rig
    c=dict(zip(COLUMNS,row))
    p=perform.pose(row,f)
    p['c']=c
    world={b:r for b,r in p['R'].items() if not b.startswith(('finger','metacarpal','toe'))}
    local={}
    t=c['signing'];root=p['P']['root']
    for s,side in [(1,'L'),(-1,'R')]:
        if k in 'MG':
            outer=(s>0)==(k=='M')
            foot=A([root[0]+s*(.101 if outer else .138),.295,.534 if outer else .586])
            world['root']=rx(-90)
            rig.plant(world,p['P'],side,foot,ry(s*4))
            world['root']=p['R']['root']
        elif k=='P':
            rig.plant(world,p['P'],side,root+world['root']@[s*.15,-.87,.05],world['root'])
        else:
            u=c['stride'];j=int(u);active=(j%2==0)==(s==1)
            a=j-(1 if active else 0);b=j+(1 if active else 0)
            def step(i):
                v=np.clip(i,0,6)/6
                return A([3.35-1.79*v,.092,2.7-2.61*v])+ry(-146+56*ease(i,5,6))@[s*.122,0,.044]
            foot=mix(step(a),step(b),ease(u,j,j+1))+[0,.082*sin(pi*(u-j))*active,0]
            rig.plant(world,p['P'],side,foot,ry(c['hips']+s*7))
        pole=A([s*.39,-1,-.39])
        if k=='P':
            centre,orientation=cameraPose(f)
            w=centre+orientation@[s*.106,-.08,.122 if s>0 else -.048]
            pole=A([-s*.77,-1,.35])
            d=orientation@[-.5*s,.55,.55];palm=orientation@[-s,.7,-.08];curl=.79
        if k=='G':
            w=root+[s*.173,.304-.046*c['cower'],.279+.137*c['cower']]
            d=A([-s*.31,-.04,1]);palm=A([0,-1,0]);curl=.37+.25*c['cower']
        if k=='M':
            point,rad= rim(s)
            d=norm(A([0,.29,1.]));palm=-rad;curl=.94
            w=point-.084*d+rad*.037
            if side=='R':
                g=c['gun']; h=c['reach'];turn=c['tuck']
                # Peel the hand from the rim into the lap first, out of the insert lens.
                low=ease(f,103,124)-ease(f,239,272)+ease(t,182,195)-ease(t,230,258)
                w=mix(w,[.171,.618,.013],low)
                d=mix(d,[.81,.235,.23],low)
                palm=mix(palm,[0,-.35,-1],low)
                curl-=.54*low*(1-g)
                _,_,grip=gunframe(p)
                w=mix(w,grip+[-.082,-.004,.034],g)+[0,-.006*sin(pi*g),.023*sin(pi*g)]
                d=mix(d,[1,.12,-.16],g);palm=mix(palm,[0,0,-1],g)
                curl=mix(curl,.94,g)-.45*sin(pi*g)
                nib,axis=pen(c,p)
                dest=nib+.073*axis
                pw=dest+mix([-.086,.007,.036],[-.092,.015,.045],turn)
                reach=ease(t,-46,13)-ease(t,193,223)
                w=mix(w,pw,reach)+[.023*sin(pi*reach),(.066-.115*turn)*sin(pi*reach),.022*sin(pi*reach)]
                d=mix(d,[1,.04,-.14],reach);palm=mix(palm,[.03,-.13,-1],reach)
                curl=mix(curl,.83,reach)-.61*sin(pi*reach)-.52*(ease(t,-10,6)-ease(t,9,20))-.48*(ease(t,191,199)-ease(t,204,220))
                pole=mix(pole,[-.35,-.84,.74],reach)
        if k in 'LK':
            o,R=orderpad(c)
            pole=p['C']@[s*.68,-.47,-.71]
            d=R@[.18,.1,-s];palm=R@[0,1,0];curl=.64
            w=o+R@[.054,-.052,.215*s]
            if s==1:
                lift=ease(t,-53,-30)-ease(t,17,36)
                tip,axis=pen(c)
                w=mix(w,tip+.148*axis+[.065,.006,.077],lift)
                d=mix(d,[-.5,-.22,-1],lift);palm=mix(palm,[-.7,-.48,.31],lift)
                curl+=.21*lift-.47*sin(pi*lift)
        rig.reach(world,p['P'],side,w,pole)
        spec=dict(fwd=d,palm=palm,curl=[(a*curl,67*curl,34*curl) for a in (40,47,49,52)],
                  thumb=(-18,27,22),spread=(-2,-1,1,2))
        rig.hand(world,local,side,s,spec,p['t'],ripple=False)
    p['R'],p['P']=rig.solve(world,local,root)
    # Keep the supporting fingers under the order book. Curl the far ends around its edges.
    if k=='L':
        def support(side,v):
            if side=='L' and -53<t<36:return
            o,R=orderpad(c)
            q=(v-o)@R
            ok=(abs(q[:,0])<.115)&(abs(q[:,2])<.14)&(q[:,1]<.03)
            q[ok,1]=np.minimum(q[ok,1],-.0055)
            v[:]=o+q@R.T
        p['touch']=support
    if k in 'ML':
        under=p.get('touch')
        def grip(side,v):
            if under:under(side,v)
            def clear(q,d,a,z,r,gain=1):
                diff=v-q
                length=diff@d
                transverse=diff-length[:,None]*d
                w=np.linalg.norm(transverse,axis=1)
                select=(length>=a)&(length<=z)&(w<r)
                v[select]+=gain*(r-w[select])[:,None]*norm(transverse[select])
            if k=='M':
                if side=='R' and c['gun']>0:
                    _,r,q=gunframe(p)
                    clear(q,r[:,1],-.051,.045,.021,c['gun'])
                if side=='L' or (c['gun']+c['reach']<.4):
                    centre,d=rim(1 if side=='L' else -1)
                    clear(centre,norm(np.cross(rx(23)[:,2],d)),-.06,.06,.016)
            if -42<t<202 and ((k=='M' and side=='R') or (k=='L' and side=='L' and t<32)):
                q,d=pen(c,p if k=='M' else None)
                clear(q,d,.02,.175,.013)
        p['touch']=grip
    return p

def cameraPose(f):
    up=ease(f,178,204)
    a=ease(f,41,64)
    return BAL+[0,-.282*(1-up)+.003*sin(f*.25),-.132],ry(-195+24*a)@rx(4+4*up)
