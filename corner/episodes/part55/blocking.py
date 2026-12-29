"""Choreography. In the door setups, Z is distance from the threshold."""
import numpy as np
from model import A, ry, rx, rz, norm
from motion import ease as e, pulse, mix, keys
from ensemble import hands
from directions import COLUMNS
import marv_pistol

def inputs():
    return marv_pistol.inputs()


def prop(name,f):
    if name=='bucket':
        # Hold the handles out from the shirt as Gus leans to inspect the belt.
        if f<504:return A([.369,.836,.765-.043*e(f,60,97)]),ry(0)
        v=e(f,509,548)
        return mix([.429,.94,.166],[.442,.826,-.152],v)+[0,.047*np.sin(np.pi*v),0],ry(-61)
    if name=='cream':
        h=e(f,308,329)-e(f,464,492)
        reach=e(f,296,307)-e(f,492,503)
        return prop('bucket',f)[0]+mix([-.009,.018+.253*reach,-.036],[-.075,.476,-.17],h),ry(-22)@rz(6*h)
    if name=='gun':
        return barrel(f)
    raise KeyError(name)


def lift(k,f,p):
    """The referee grasps the forearm, one cuff down from the wrist."""
    import play
    up=e(f,1709,1740)+.04*pulse(f,1738,5)
    wait=e(f,1688,1706)
    w=keys(f,[(1687,.012,1.007,.558),(1706,-.011,1.278,.7),(1715,-.029,1.39,.729),(1739,-.043,1.935,.467),(1748,-.042,1.913,.46)])
    if k=='G':
        arm=hands.spec(w,[-1,-1.66,-.14],[-.18,.53+up*.53,.8-.65*up],[.29,.19,-1],'fist')
        return hands.repose(p,{'R':arm})
    g=play.pose('G',f)
    hand=g['P']['wrist.R']
    down=norm(g['P']['lowerarm01.R']-hand)
    side=norm(A([1.,0,0])-down*down[0])
    fore=np.cross(down,side)
    rot=np.stack([side,-down,fore],1)
    band=hand+.076*down
    arm=hands.spec(band+rot@[-.059,.01,-.059],[-.89,-.87,.17],
                   rot@[.05,.17,1],rot@[1,-.13,-.03],'cup')
    return hands.repose(p,{'L':hands.blend(hands.hang(p,1),(wait,arm,[.016,.03,.04]))})


PIN=A([-1.42,1.68,.35])
GRIP=A([-.163,.055,.030])
BRACE=A([-.168,-.042,-.078])
BANG=1201

def barrel(f):
    draw=e(f,1173,1193)
    kick=e(f,BANG,BANG+2)-e(f,BANG+2,BANG+10)
    holster=e(f,1210,1231)
    arm=draw-holster
    wrist=A([-1.373,1.454,4.044])
    delta=PIN-wrist
    bore=A(marv_pistol.MUZZLE)-GRIP
    az=np.degrees(np.arctan2(-delta[2],delta[0])+np.arcsin(bore[2]/np.linalg.norm(delta[[0,2]])))
    elev=np.degrees(np.arctan2(delta[1],(ry(az).T@delta)[0])-np.arcsin(bore[1]/np.sqrt(delta@delta-bore[2]**2)))
    r=ry(az)@rz(elev-84*(1-arm**1.7)+16*kick)
    w=mix([-1.118,.995,4.412],wrist,arm)-.049*kick*r[:,0]+[.082*np.sin(np.pi*arm),.177*np.sin(np.pi*arm**.6),.113*np.sin(np.pi*arm)]
    return w-r@GRIP,r


def aim(p,f):
    o,r=barrel(f)
    arms={'R':hands.spec(o+r@GRIP,[.82,-1,0],r@[1,0,0],r@[0,0,-1],'trigger')}
    brace=hands.spec(o+r@BRACE,[-.88,-.66,0],r@[.86,-.04,.51],r@[-.41,.53,.74],'cup')
    arms['L']=hands.blend(hands.hang(p,1),(e(f,1175,1192)-e(f,1211,1223),brace,[-.037,0,-.089]))
    return hands.repose(p,arms)


def gesture(p,f,side,weight,wrist,fwd,palm,shape='rest',elbow=None,arc=(0,0,0)):
    s=1 if side=='L' else -1
    rest=hands.thigh(p,s) if p['sit'] else hands.hang(p,s)
    goal=hands.spec(p['S']+p['C']@wrist,p['C']@(elbow or [s*.78,-.86,.2]),p['C']@fwd,p['C']@palm,shape)
    return hands.repose(p,{side:hands.blend(rest,(weight,goal,p['C']@arc))})


def wave(p,f,side,start):
    t=f-start
    s=1 if side=='L' else -1
    wag=.09*np.sin(t*.482)
    return gesture(p,f,side,e(t,0,11)-e(t,32,44),[s*.312,.124,.218],[wag*3,1,0],[0,0,1],'flat',arc=[s*.08,.03,.17])


def salute(p,f):
    w=e(f,1444,1456)-e(f,1514,1532)
    goal=hands.touching('R',p['H']+p['R']['head']@[-.072,.035,.077],[-1,-.38,.75],
                        p['C']@[.94,.04,-.26],p['C']@[0,-1,-.1],'slab','fingers')
    arm=hands.blend(hands.hang(p,-1),(w,goal,[-.195,.008,.18]))
    # The fingertips travel with the rising forearm before turning to the brow.
    hands.repose(p,{'R':arm})
    along=norm(p['P']['wrist.R']-p['P']['lowerarm01.R'])
    arm['fwd']=norm(mix(arm['fwd'],along,e(w,.015,.26)*(1-e(w,.83,1))))
    return hands.repose(p,{'R':arm})


def palms(p,f):
    """He turns both palms up as if showing Gus the tools he works with."""
    from directions import when
    t=f-when('line.hands.start')
    arms={}
    for side,s in [('R',-1),('L',1)]:
        amount=e(t+s,0,23)
        target=hands.spec(p['S']+p['C']@[-.063+s*.235,-.244+.008*s,.328],
                          p['C']@[s*.93,-.86,-.48],p['C']@[-.67*s,.101,1],
                          p['C']@[-.07*s,1,-.14],'slab')
        arms[side]=hands.blend(hands.hang(p,s),(amount,target,p['C']@[s*.104,0,.112]))
    return hands.repose(p,arms)


def move(k,f,p):
    if f>=1687 and k in 'AG':return lift(k,f,p)
    if k=='A' and 1444<=f<1532:return salute(p,f)
    if k=='G' and 548<f<561:
        # Lead with the knuckles, straight up, until clear of the rolled rim.
        import business
        hand=business.crew().arm('G','L',548)
        hand['wrist']=hand['wrist']+[0,.119*e(f,548,554),0]
        arm=hands.blend(hand,(e(f,553,561),hands.hang(p,1),[.042,.054,.02]))
        return hands.repose(p,{'L':arm})
    if k=='G' and 1475<=f<1511:
        w=e(f,1475,1485)-e(f,1501,1511)
        u=e(f,1483,1502)
        gesture(p,f,'L',w,[.247,.104-.314*u,.154+.115*u],[-.86,-.33,.07],[-.17,-.35,-.9],'hold',arc=[.071,0,.147])
        gesture(p,f,'R',w,[-.248,-.172-.11*u,.232],[.72,-.34,.4],[.28,.11,-1],'cup',arc=[-.077,0,.159])
    if k=='M':
        if 1233<=f<1381:
            from directions import when
            if f>=when('line.hands.start'):return palms(p,f)
        if 568<=f<651:
            gesture(p,f,'L',e(f,568,601)-e(f,620,640),[.276,.043,.47],[-.08,.14,1],[-1,-.4,.0],'point',arc=[.118,.04,.16])
        if 1006<=f<1079:
            y=.727+.10*(1-pulse(f,1039,3.4)-pulse(f,1052,3.6))
            goal=hands.touching('R',[-.48,y,-.061],[-1,-.47,-.08],[-.56,-.51,.66],[0,-1,-.19],'flat','fingers')
            return hands.repose(p,{'R':hands.blend(hands.thigh(p,-1),(e(f,1009,1033)-e(f,1057,1077),goal,[-.08,.09,.025]))})
        if 1172<=f<=1232:return aim(p,f)
        if 821<=f<=907:return wave(p,f,'L',837)
    if k=='D' and 761<=f<=883:return wave(p,f,'R',806)
    if k=='R' and f>=1620:
        for side,s in [('L',1),('R',-1)]:
            run=np.sin((f-1624)*.567)*s
            gesture(p,f,side,1,[s*.278,-.174+.125*run,.151+.247*run],[-.32*s,.47+.42*run,1],[-s,0,.06],'loose')
    return p
