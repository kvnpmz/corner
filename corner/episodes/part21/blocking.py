"""Wait for the Flush. Metres, Y up. t is frames from the end of Gus's advice."""
from math import sin,cos,pi,radians
import numpy as np
from directions import COLUMNS as STANDARD
from motion import ease as E,pulse,keys,mix
from model import A,ry,rx,rz,norm

COLUMNS=STANDARD+'clock walktime reach extend press pinch lift cup puff recoil swallow water'.split()
SNAP=568
FOOT=A([.603,.024,.728])
HINGE=A([.421,1.254,.448])
def phase(t,a,b,c,d):
    return E(t,a,b)-E(t,c,d)

def base(k,f,events,speech):
    t=f-events[-1]['end']
    air=sin(.079*f+ord(k))
    r=dict(clock=t,roll=.42*sin(.055*f),brow=.04*air,smile=.04,lcurl=.32,rcurl=.32)
    if k=='M':
        lean=E(t,130,204)
        point=phase(t,126,197,342,374)
        grip=phase(t,449,471,874,908)
        shake=phase(t,703,749,836,873)*sin(t*1.07)
        away=phase(t,727,762,834,917)
        puff=phase(t,1135,1174,1223,1245)
        buck=E(t,1307,1322)
        swallow=pulse(t,437,6)
        wince=phase(t,411,431,490,517)
        sniff=pulse(t,401,6)
        alert=phase(t,1020,1092,1167,1190)
        panic=E(t,1289,1307)
        r.update(x=0,y=.565,z=0,seat=1,bx=32*lean-4*away+.61*shake+.32*air+2*sniff+2*puff-14*buck,
            by=18*lean,bz=-16*lean+5*away+.65*shake+7*buck,
            pitch=3+3*lean+16*point+3*phase(t,185,211,257,283)+1.4*air-6*sniff+5*wince-9*away+3*puff-14*buck,
            yaw=4+32*lean+1.1*sin(t*.061)-16*away+8*puff+4*alert-17*buck,
            roll=2*lean+8*away+4*wince-13*buck+.53*air,
            smile=.14*(1-lean)-.62*wince-.29*grip-.5*panic+.24*phase(t,910,950,1009,1064),
            brow=.07*air-.42*point+.64*sniff-1.1*wince-.52*grip+.93*alert-.4*puff+1.36*panic,
            blink=.55*wince+.2*grip+.58*away+.32*puff-.21*panic+.93*buck,
            gazeX=-5+lean*12-10*point+11*alert-6*puff,
            gazeY=-5-24*point+lean*3+8*sniff-7*grip-4*alert+6*panic,
            reach=E(t,122,205),extend=E(t,162,223)-E(t,580,627),
            press=.42*phase(t,249,263,491,502)+phase(t,524,SNAP,590,617),
            pinch=grip,lift=phase(t,-113,-84,129,198),puff=puff,recoil=buck,
            swallow=swallow,water=panic)
        if t<0:
            show=E(t,-116,-88)
            r.update(yaw=9+9*show,pitch=1+12*show+.9*air,gazeX=1+10*show,gazeY=-4-11*show,
                     brow=.15*air+.49*show,smile=.22-.36*show)
    elif k=='G':
        lean=phase(f,-8,14,38,87)
        follow=E(f,0,97)
        hear=phase(t,620,680,705,738)
        off=E(t,710,727)
        r.update(x=-.37,y=.378,z=-.239,seat=1,bx=1+9*lean+.54*air+4*hear-8*off,
            by=5*follow,bz=-2+2*lean+6*off,pitch=2+4*lean+.8*air+4*hear-7*off,
            yaw=-10+35*follow-16*E(f,153,209)-14*hear+5*off,roll=-4*hear-7*off,
            gazeX=-11+19*E(f,-4,64)+14*phase(f,85,142,153,215)-19*E(f,144,218)+18*off,gazeY=2+4*phase(f,6,20,48,70)-5*hear-12*phase(t,-60,-45,-36,-23),
            blink=-.12*lean-.16*off,brow=.6*lean+.07*air-.6*hear+1.24*off,
            smile=.10*E(f,166,214)-.55*off,lift=E(t,627,669),cup=off)
    else:
        j={'B':(42,.039,16,90,2.54),'P':(0,0,25,-64,1.75),'F':(0,.027,19,182,4.34)}[k]
        start,v,step,rot,z=j
        u=(min(f,175)-start)/step
        o=A([{'B':0,'P':3.55,'F':2.33}[k],.969,z])+ry(rot)@[0,0,u*step*v]
        r.update(x=o[0],y=o[1]+.087*E(f,72,80)*(k=="B")+.087*(k!="B")-.026*abs(cos(pi*u))*(v>0),z=o[2],hips=rot,by=rot+3*sin(pi*u),
                 yaw=rot+7*air+(-22*E(f,78,124) if k=='P' else 0),pitch=5+air,walktime=u,step=step*v,
                 bz=2*sin(pi*u),gazeX=-6+4*air)
    return [r.get(h,0) for h in COLUMNS]

def camera(f,s):
    u=(f-s['start'])/max(1,s['duration']-1)
    k=s['id']
    if k=='approach':
        return mix([1.05,.68,5.88],[-.22,.92,4.06],u),mix([.63,.81,1.97],[4.36,1,2.30],u),44-4*u
    if k=='ready':return [-.07,1.30,1.13],[0,1.26,.17],30-2*u
    if k=='perch':return [-.18,1.27,1.72],[0,.81,.17],58-5*u
    if k=='spring':return [.07,1.30,1.28],[.066,1.18,.24],39-4*u
    if k in ('advice','monitor'):
        return [-.17,1.109,.65],[-.34+(k=='monitor')*.074,1.074,-.091],42+(k=='monitor')*14-3*u
    if k=='entrance':
        v=E(u,.06,.64)
        return [.105+.053*u,.094-.016*u,.30+v*.6],mix([.80,.10,1.76],[.846,.091,.592],v),39-3*u
    if k=='reprieve':return [.914,.072,1.71],[1.10,.088,.55],54-3*u
    if k=='drop':return [-.04,1.11,1.51],[.184+.08*u,1.05-.22*u,.29],54
    if k in ('probe','snap'):return [.321,.066,.957],[.596,.047,.727],34-5*u
    if k in ('abort','hold'):return [.112,.736,.741],[.396,.622,.57],41-7*u
    if k=='delay':return [.27+.065*u,1.198,1.32],[.289,1.167,.401],46-3*u
    if k=='trap':return [.105,1.176,1.41],[.261,1.115,.326],50+4*u
    return [.255+.053*u,1.168,1.26],[.299,1.161,.416],48-4*u+2*E(u,.96,1)

def sheet(t):
    # Travelling curvature with a suspended root. Integrate constant-length links.
    pts=[HINGE]
    for i in range(16):
        v=i/15
        h=t-5*v
        a=keys(h,[(0,0),(361,0),(395,-26),(411,-19),(453,-34),(480,-29),
            (500,-48),(535,-27),(575,-46),(620,-32),(695,-37),(750,-54),(791,-28),
            (830,-43),(862,8),(886,-5),(902,2),(931,0),(1042,0),(1101,-35),
            (1128,-32),(1150,-34),(1186,21),(1206,13),(1233,18),(1259,16),
            (1277,9),(1299,-56),(1323,-38)])[0]
        a=radians(a*(.73+.56*v)+.055*abs(a)*sin(h*.21-5*v)+v**4*5)
        pts.append(pts[-1]+A([sin(a),-cos(a),0])*.0126)
    return A(pts)

def cup(c):
    return A([.113+.111*c['cup']-.006*c['lift'],-.013+.025*c['cup'],.002+.051*c['cup']])

def tool(c):
    u=c['reach'];v=c['extend']
    hand=mix([.201,.853+.235*c['lift'],.431],[.395,.597,.57],u)
    arc=norm(A([-.22+.37*u,cos(u*pi),.085+sin(u*pi)+.17*u]))
    tip=mix(hand+arc*(.207+.057*u),[.466,.04,.692],E(v,0,.66))
    tip=mix(tip,FOOT-[.025,0,0],E(v,.66,1))
    elbow=mix(mix(hand,tip,.75),[.456,.102,.696],E(v,.47,.82))
    return hand,elbow,tip

def solve(k,row,f):
    from ensemble import perform
    rig=perform.rig
    p=perform.pose(row,f)
    c=p['c']=dict(zip(COLUMNS,row))
    w={b:r for b,r in p['R'].items() if not b.startswith(('finger','metacarpal','toe'))}
    local={}
    H,R,S,root=p['H'],w['head'],p['S'],p['P']['root']
    t=c['clock']
    if k=='M':
        p['arch']=.5*phase(t,298,301,333,360)+.64*phase(t,1021,1100,1116,1150)
        p['round']+=2.75*c['puff']
    for s,side in [(1,'L'),(-1,'R')]:
        d=A([0,-1,.15]);palm=A([-s,0,0]);curl=.45
        guide=A([s*.64,-.98,-.42]);thumb=(-18,27,22)
        if k=='M':
            w['root']=rx(-62)
            rig.plant(w,p['P'],side,A([.148*s,.326,.327]),ry(12*s)@rx(-13))
            w['root']=p['R']['root']
            if s==1:
                u=c['reach'];q=tool(c)[0]
                d=norm(mix([-.58,.10,.8],[-.35,-.16,.93],u));palm=A([-1,0,-.1])
                wrist=q-.076*d-.031*palm
                guide=A([.46,-.86,-1])
                curl=.87-.56*pulse(t,505,7)
                thumb=(-40+23*c["press"],19+11*c["press"],13+14*c["press"])
            else:
                seal=c['pinch'];catch=E(t,1290,1318)
                close=seal+catch
                wrist=mix([-.21,.848,.502],H+R@[-.083,-.105-.022*catch,.154],close)
                d=mix([.5,-.44,.65],R@[.96,.76-.24*catch,-.22],close)
                palm=mix([.4,-1,-.03],R@[.17,-.18,-1],close)
                curl=.29+.04*seal
                guide=A([-.78,-.98,.29])
        elif k=='G':
            w['root']=rx(-90)
            rig.plant(w,p['P'],side,A([root[0]+s*.119,.295,.552]),ry(s*4))
            w['root']=p['R']['root']
            lift=c['lift']*(s==1)
            wrist=mix(root+[s*.155,.258,.252],H+R@(cup(c)+[.077,-.114,.041]),lift)
            d=mix([-.31*s,-.14,1],R@[-.10,1,-.32],lift)
            palm=mix([0,-1,0],R@[-1,0,0],lift)
            curl=.36-.14*lift
        else:
            u=c['walktime'];stride=c['step']
            j=int(np.floor((u+(s<0))/2))*2-(s<0)
            b=E(u,j,j+1)
            foot=root + w['root']@[s*.132,0,(j-.5+2*b-u)*stride+.055]
            foot[1]=.092+.084*sin(pi*b)*(stride>0)+.087*(E(foot[0],1.20,1.35) if k=="B" else 1)
            rig.plant(w,p['P'],side,foot,w['root']@ry(s*6))
            wrist=root+w['root']@[s*.267,.025,.065+s*.185*cos(u*pi)*(stride>0)]
            d=w['root']@d;palm=w['root']@palm;guide=w['root']@guide
            if s==-1 and k=="B":
                wrist=root+w['root']@[-.286,-.045+.371*phase(f,3,23,41,73),.06+.184*phase(f,3,23,41,73)]
                d=w['root']@[0,-1,0];curl=1
        rig.reach(w,p['P'],side,wrist,guide)
        spec=dict(fwd=d,palm=palm,curl=[(a*curl,67*curl,34*curl) for a in (40,47,49,52)],
                  thumb=thumb,spread=(-2,-1,1,2))
        rig.hand(w,local,side,s,spec,p['t'],ripple=False)
    p['R'],p['P']=rig.solve(w,local,root)
    def touch(side,q):
        if k=='G' and side=='L':
            # Wrap around the outside of the earcup, in head coordinates.
            v=(q-H)@R-cup(c)
            r=np.linalg.norm(v[:,1:]/[.069,.059],axis=1)
            keep=r<1
            v[keep,0]=np.maximum(v[keep,0],.025+.024*np.sqrt(1-r[keep]**2))
            q[:]=H+(v+cup(c))@R.T
        if k=='M' and side=='L':
            centre,bend,tip=tool(c)
            axis=norm(bend-centre)
            delta=q-centre
            along=delta@axis
            radial=delta-along[:,None]*axis
            r=np.linalg.norm(radial,axis=1)
            select=(r<.0212)&(abs(along)<.082)
            q[select]+=(.0212-r[select,None])*norm(radial[select])
        if k=='M' and side=='R':
            v=(q-H)@R
            fence=np.clip(1-(v[:,0]/.077)**2-((v[:,1]+.047)/.079)**2,0,1)**.5
            inside=(fence>0)&(v[:,2]>.046)
            v[inside,2]=np.maximum(v[inside,2],.04+.071*fence[inside])
            q[:]=H+v@R.T
    p['touch']=touch
    return p
