"""The oath. All positions are metres, desk centre is directly below the origin."""
import numpy as np
from model import A, rx, ry, rz, mix
from directions import when
from ensemble import hands
import marv_pistol

TOP = .77
RAISED = A([-.255,1.927,-.375])
UP = ry(-46) @ rz(90)
GRIP = A([-.163,.055,.030])
BORE = RAISED + UP @ (A(marv_pistol.MUZZLE) - GRIP)
HOLE = A([BORE[0],2.48-.36*BORE[0],BORE[2]])


def inputs():
    return marv_pistol.inputs() + ["library/vehicles/pink_coupe/v1/"+name for name in
        ["actors.glsl","coupe.glsl","rig.json","maps.npz"]]


def e(f,a,b):
    return hands.smooth((f-a)/(b-a))


def salute(f):
    t=f-when("moment.bang")
    start=A([-.308,1.01,-.724])
    lift=e(t,-29,-3)
    kick=e(t,0,2)-e(t,2,8)
    down=e(t,21,57)
    w=mix(start,RAISED,lift)+A([-.113,-.02,.179])*np.sin(np.pi*lift)
    w+=A([-.016,-.025,.0])*kick+A([-.039,-.48,.041])*down
    R=rz(5*kick)@UP
    return w-R@GRIP,R


LAND=A([-.137,TOP+.0121+.017,-.062])
FLAT=rx(-90)


def file_at(f):
    a=e(f,0,15)
    y=.105*(1-min(1,f/10)**1.7)
    return A([-.113+.022*(1-a),TOP+y,-.106-.133*(1-a)]),ry(-5-7*(1-a))


def lay(f):
    t=f-when("moment.land")
    a=e(t,-51,-7)
    level=e(t,-34,-14)
    R=rz(90-90*level)@rx(-46-44*e(t,-49,-17))
    w=RAISED+A([-.039,-.48,.041])
    u=LAND+FLAT@GRIP
    pos=mix(w,u,a)
    pos+=A([-.055,0,.079])*np.sin(a*np.pi)
    pos[1]=mix(w[1],u[1]+.129,e(t,-48,-14))-.129*min(1,max(0,(t+14)/14))**1.47
    return pos-R@GRIP,R


def surrender(p,f):
    t=f-when("moment.land")
    at,R=lay(f)
    d=e(t,-11,1)
    let=e(t,2,16)
    wrist=at+R@GRIP+A([.002*d,.023*d+.123*let,.001*d-.07*let])
    r=hands.spec(wrist,[-1.,-.13,-.35],R[:,0],-R[:,2],"trigger")
    openhand=hands.spec(wrist,[-1.,-.13,-.35],[1,.04,.25],[0,-1,0],"flat")
    r=hands.blend(r,(d,openhand))
    return hands.blend(r,(e(t,10,41),hands.hang(p,-1),[-.192,.18,0]))


def travel(g):
    t=g/30
    return 1.65*t+4.1*t*t/(1+.24*t)


def camera(f,shot):
    t=f-shot["start"]
    a=e(t,0,76)
    return [.62-.22*a,.764+.61*a,-5.78+.504*a],[0,.713+1.46*a,travel(t)-1.03],43+5*a


def open_wallet(p,f):
    # Long edges parallel to the table. Inner side toward Gus.
    up=e(f,637,667)-e(f,710,755)
    at=A([-.024,.585,.396])+up*A([.025,.456,0])
    clear=e(up,.58,1.)
    at[2]-=.139*clear
    rot=rx(-1-42*clear)@rz(4-2*up)
    arms={}
    for side,s in [("L",-1),("R",1)]:
        wrist=at+rot@[s*.147,-.058,-.025]
        curl=hands.spec(wrist,[s,-.74,.5],rot@[-.69*s,.79,.035],rot@[-.26*s,-.11,1],"cup")
        rest=hands.spec([s*.218,.83,.34],[s,-1,.28],[-.16*s,-.29,-1],[.0,-1,.0],"loose")
        a=e(f,621,640)-e(f,750,767)
        arms[side]=hands.blend(rest,(a,curl,[0,.088,0]))
    hands.repose(p,arms)
    if 625<=f<=766:
        p["wallet"]=(at,rot)
        table=p["touch"]
        def leather(side,q):
            table(side,q)
            s=-1 if side=="L" else 1
            base=at+rot@[s*.004,0,0]
            R=rot@ry(-s*14)
            local=(q-base)@R
            distance=np.maximum(np.abs(local[:,0]-.057*s)-.057,np.abs(local[:,1])-.062)
            w=np.clip(1-distance/.009,0,1)
            z=local[:,2]
            z-=w*np.maximum(0,z+.006)*.99
            q[:]=base+local@R.T
        p["touch"]=leather


def pose(k,p,f):
    t=f-when("moment.bang")
    land=f-when("moment.land")
    if k=="M" and f<=53:
        at,R=file_at(f)
        arm=hands.touching("R",at+R@[-.045,.062,-.112],[-1,-.42,-.46],[.56,0,1],[0,-1,0],"flat","palm")
        r=hands.blend(arm,(e(f,15,50),hands.hang(p,-1),[-.127,.166,-.002]))
        hands.repose(p,{"R":r})
        touch=p["touch"]
        def cover(side,q):
            touch(side,q)
            if side!="R":return
            loc=(q-at)@R
            on=(abs(loc[:,0])<.195)&(abs(loc[:,2])<.144)
            if f<=16:
                q[:,1]+=at[1]+.0123-np.min(q[on,1])
            q[on,1]=np.maximum(q[on,1],at[1]+.0122)
        p["touch"]=cover
    if k=="M" and t>=-151:
        left=hands.spec(p["S"]+p["C"]@[.166,-.155,.162],[1,-1,.33],
                        p["C"]@[-.96,.38,.01],p["C"]@[0,0,-1],"flat")
        l=hands.blend(hands.hang(p,1),(e(t,-147,-115)-e(t,20,52),left,[.16,0,.22]))
        if land>=-51:
            r=surrender(p,f)
            at,R=lay(f)
        else:
            at,R=salute(f)
            gun=hands.spec(at+R@GRIP,[-.78,-.6,-.35],R[:,0],-R[:,2],"trigger")
            r=hands.blend(hands.hang(p,-1),(e(t,-55,-30),gun,[-.09,0,0]))
        u=e(land,1,31)-e(land,60,94)
        if u>0:
            # The other hand keeps his partner's card.
            hold=hands.spec([.242,1.046,-.305],[1,-.32,-.6],[-.65,.57,.62],[-.67,-.57,-.52],"hold")
            l=hands.blend(l,(u,hold,[.109,0,.016]))
        hands.repose(p,{"L":l,"R":r})
        if -10<=land<=6:
            table=p["touch"]
            def release(side,q):
                table(side,q)
                if side!="R":return
                a=(q-at)@R
                # As the fingers open, keep their pads on the upper surface of the grip.
                x,y,z=a.T
                cover=np.maximum(np.abs(x+.017)-.09,np.abs(y-.067)-.08)
                on=np.clip(1.-np.maximum(0,cover)/.018,0.,1.)*e(land,-10,-2)
                z+=on*np.maximum(.0182-z,0)*.994
                q[:]=a@R.T+at
                q[:,1]=np.maximum(q[:,1],TOP+.0123)
            p["touch"]=release
        if u>0:
            Rcard=ry(-22)@rz(-11+17*(1-u))
            p["card"]=(hands.grip(p,"L")+Rcard@[-.027,.014,.006],Rcard)
        if t>=-29:
            p["pistol"]=(p["P"]["wrist.R"]-R@GRIP if land<-14 else at,R)
    if k=="G" and 621<=f<=768:
        open_wallet(p,f)
    if k=="G" and f>1109:
        give=hands.spec([-.071,.883,.247],[-.74,-.51,.29],[.32,.22,-1],[.07,1,.19],"flat")
        rest=hands.spec([-.218,.83,.34],[-.73,-1,.28],[.12,-.23,-1],[.0,-1,.0],"loose")
        l=hands.blend(rest,(e(f,1117,1162),give,[-.023,.094,0]))
        hands.repose(p,{"L":l})
    return p
