"""House Rules. The phone, the can and the downward pistol each have one trajectory."""
import numpy as np
from model import A,Mesh,rx,ry,rz
from ensemble import men as palette,studio,hands,perform
from motion import keys,mix,ease,pulse
import business,play,marv_pistol
import pink_coupe as coupe
from pink_coupe import fittings
import apartment as apt, things as prop, blocking as b

def cell(p,f):
    lift=ease(f,645,663)
    tuck=ease(f,668,680)
    drop=ease(f,678,686)
    C=p["C"]
    H=p["R"]["head"]
    base=p["H"]+H@[-.113,-.06,.022]
    mid=p["S"]+C@[-.122,-.043,.272]
    # Clear the lip of the pocket before sliding the phone down into it.
    chest=p["S"]+C@[-.105,-.015-.091*drop,.146]
    # Back of the phone toward the camera at first. Turn its illuminated face out for speaker.
    origin=mix(mix(base,mid,lift),chest,tuck)+C@[-.048*np.sin(np.pi*lift),0,0]
    R=H@ry(-90)@rz(21) if lift==0 else C@ry(-90-110*ease(f,645,657)+33*tuck)@rz(21*(1-lift))@rx(16*(lift-tuck))
    return origin,R

def holster(p):
    return p["origin"]+p["seat"]@[-.224,.035,.036]

def pistol(p,f):
    raiseup=ease(f,703,712)-ease(f,1276,1285)
    lower=ease(f,712,731)-ease(f,1261,1276)
    sway=.036*np.sin((f-817)*.145)*(ease(f,799,822)-ease(f,939,964))
    C=p["seat"]
    R=C@ry(-90)@rz(-90)
    w=holster(p)+C@[-.042*raiseup-.056*lower,.167*raiseup-.188*lower,.023*raiseup+(.116+sway)*lower]
    return w-R@[-.163,.055,.03],R,w

def can(p,f):
    # The loop is the local origin. Reach the sill for real only the second time.
    C=p["seat"]
    hand=p["origin"]+C@[.29,.128,.227]
    if f<300:
        x,y,z,turn=keys(f,[(0,.236,1.012,.071,-72),(15,.167,1.013,.039,-75),(21,.191,1.024,.184,-46),(32,.262,1.126,.369,-9),
            (67,.299,1.052,.217,-23),(152,.289,1.06,.237,-11),
            (184,.332,1.16,.347,5),(212,.388,1.034,.36,13),
            (218,.388,1.046,.359,13),(234,.388,1.036,.358,13),
            (264,.317,1.155,.321,4),(299,.29,1.06,.227,0)])
        return p["origin"]+[x,y-p["origin"][1],z],ry(turn)
    if f<794 or f>=1558:
        second=f>=1558
        lift=ease(f,1588,1608) if second else ease(f,472,565)-ease(f,627,683)
        shake=0 if second else ease(f,514,529)-ease(f,654,678)
        tilt=(ease(f,1599,1615)-ease(f,1627,1637)) if second else ease(f,537,603)-ease(f,622,633)
        h=mix(hand,[.167,1.516,1.495],lift)+A([.009*np.sin(.72*f),.014*np.sin(.54*f),0])*shake
        R=ry(-43*lift)@rx(tilt*(39 if second else 24)+2.1*shake*np.sin(.64*f))
        if second:
            u=ease(f,1630,1643)
            h=mix(h,[.399,1.176,1.745],u)
            R=ry(-43+116*u)@rx(tilt*39)
        return h,R
    tap=sum(pulse(f,t,2.52) for t in b.TAPS)
    reach=ease(f,952,981)-ease(f,1003,1031)
    R=ry(168)
    contact=A([-.08,1.16,apt.DOOR+.022])-R@prop.TIP
    contact[2]+=.067*(1-tap)
    return mix(hand,contact,reach),ry(180-12*reach-13*ease(f,1031,1051))

def pot(f):
    lift=ease(f,1657,1680)
    return prop.BASE+[.101*lift,.22*lift,-.20*lift]

def pose(k,f):
    if f>=1724:
        return fittings.ride(f,driver=True,pos=A([0.,0.,b.distance(f)]),channels=dict(
            yaw=-24*(1-ease(f,1728,1747)),pitch=6*(1-ease(f,1732,1747)),blink=.99*pulse(f,1742,2),smile=.29))
    p=hands.body(dict(zip(play.columns,play.row(k,f))),f)
    C=p["seat"]
    o,R=cell(p,f)
    wrist=R@[.035,-.076,.042]
    phone=hands.spec(o+wrist,C@[-.52,-1,.62],R@[-.64,.74,0],R@[0,0,-1],"slab")
    if 642<f<704:
        # Wrap the thumb around the outside edge. Depress the lit speaker, well above End Call.
        grip=ease(f,642,648)
        tap=pulse(f,665,4)
        # Swing the elbow out. Keep the thumb joint clear of the near edge.
        # The forearm crosses his chest side on as the phone goes into the pocket.
        out=ease(f,647,655)-ease(f,686,700)
        pole=mix(A([-.76,-1.,.2]),A([-1.,.015-.35*ease(f,676,687),.15]),out)
        # Slide the fingertips out from behind the glass before reaching down.
        slide=ease(f,686,690)
        pole[1]+=.075*(slide-ease(f,690,695))
        turn=R@ry(-18*slide)@rx(3.36)@ry(8.31)@rz(-21)
        w=o+R@(A([.111,.021,-.0022])+slide*A([.126,-.039,.066]))
        screen=hands.spec(w,C@pole,turn@[-1,-.451,.23],turn@[0,.052,-1],"slab")
        screen["thumb"]=mix(A([-15.18,75.,78.]),A([-70.,48.15,50.52]),tap)
        screen["oppose"]=-30.51+120.51*tap
        phone=hands.blend(phone,(grip,screen,R@[.042,.00,.003]))
    o,R,w=pistol(p,f)
    right=hands.spec(w,C@[-.62,-1,-.66],R@[1,0,0],R@[0,0,-1],"trigger")
    grab=ease(f,690,703)
    right=hands.blend(phone,(grab,right,C@[-.075,.0,.153]))
    if 689<f<701:
        # Roll the palm as he lets go so the wrist stays with the forearm.
        right["fwd"]=mix(right["fwd"],C@[.45,-.35,.78],ease(f,689,694)-ease(f,695,701))
        right["palm"]=mix(right["palm"],C@[-.03,1,.15],ease(f,689,694)-ease(f,694,700))
    right=hands.blend(right,(ease(f,1285,1302),hands.spec(p["origin"]+C@[-.302,.009,.115], C@[-.48,-1,-.69],C@[0,-1,.03],C@[1,0,0],"loose"),C@[-.095,0,.093]))
    o,R=can(p,f)
    left=hands.touching("L",o,C@[.73,-1,-.83],R@[-.74,.1,.625],R@[-.05,-1,.05],"hold","pinch")
    if f>=1643:
        def carry(side,s,arm,a):
            u=ease(f,a,1657)
            goal=hands.touching(side,pot(f)+[s*.117,.067,0],[s*.67,-1,-.47],
                       [-s*.37,.017,.992],[-s,.34,-.22],"cup","pinch")
            return hands.blend(arm,(u,goal,[s*.047,.084,-.082]))
        left=carry("L",1,left,1643)
        right=carry("R",-1,right,1635)
    hands.repose(p,{"L":left,"R":right},b.ankles(f))
    p["grip_error"]=[np.linalg.norm(p["P"]["wrist."+side]-arm["wrist"]) for side,arm in zip("RL",[right,left])]
    return p

def details(k,m,p):
    f=p["frame"]
    if f>=1724:
        fittings.belt(m,p,1,pos=A([0.,0.,b.distance(f)]))
        return
    with m.at(*cell(p,f)):prop.phone(m,f>=665)
    if f>=633:
        with m.at(p["S"],p["C"]):
            m.box([-.105,-.176,.137+.016*ease(f,643,664)],[.113,.117,.027],"d9cec7","grain",3,8)
            m.box([-.105,-.119,.152+.016*ease(f,643,664)],[.114,.008,.006],"ab9686","cloth",3,8)
            m.box([-.105,-.124,.153+.016*ease(f,643,664)],[.112,.006,.005],"fffbeb","cloth",3,8)
    with m.at(*can(p,f)):prop.insert(m,prop.can())
    if f<1558:
        with m.at(holster(p),p["seat"]):
            m.box([.026,-.159,.051],[.073,.189,.114],"412326","elm",3,8)
            m.box([.026,-.091,.049],[.079,.033,.125],"774435","elm",3,8)
            m.box([.052,-.063,.038],[.032,.274,.068],"502f2a","elm",3,8)
            m.ball([-.016,-.092,.044],.009,"d08f46","metal",spec=8)
        with m.at(*pistol(p,f)[:2]):marv_pistol.draw(m,asset=marv_pistol.PROP)

def move(m,f):
    name=play.cut[f]["set"]
    if name=="entry":apt.swing(m,f)
    if name in {"bay","window","returning","sill"}:
        with m.at(pot(f)):prop.plant(m,5*np.sin(f*.37)*ease(f,1658,1669))
        if 1611<=f<1634:
            o,R=can(pose("G",f),f)
            mouth=o+R@prop.TIP
            for j in range(4):
                for i in range(7):
                    t=((i+f*.23+j*.28)%7)/7
                    if f-6*t<1611 or f-6*t>1628:continue
                    r=mouth+A([.008*j-.014-.123*t,-.048*t-.093*t*t,.025*t+.005*j])
                    m.ball(r,[.007,.019,.007],"aaf7ff","grain",5,.7,-1)
    if name=="sign" or 1549<=f<1558:prop.hanger(m,f-b.SIGN)
    if name=="street":
        with m.at(prop.POT+[0,0,b.distance(f)]):prop.seat(m,f-b.BELT)

def car(f):
    name=play.cut[f]["set"]
    if name=="street":
        d=b.distance(f)
        return dict(pos=[0,0,d],controls=coupe.Controls(travel=d),glass=False)
    if name in ("window","bay","returning"):
        return dict(pos=[-2.4,-.445,7.615],rot=ry(174),glass=.64)

def extra(f):
    spots=[studio.shadow(pot(f),(.127,.115),.81)]
    if 1640<=f<1676:spots.append(studio.shadow([.399,.952,1.745],(.121,.11),.75))
    return spots

def values(f):
    return dict(lamp=float(f<b.OFF or f>=b.ON),room=float(play.cut[f]["set"]!="street"))

moon=dict(studio.LIGHTS["night"],cool=(.53,.525,.715),warm=(.53,.377,.195),sun=(-.36,.68,.58),car=(1.1,.847,1.06))
amber=dict(moon,cool=(.645,.57,.67),warm=(.65,.414,.32),sun=(.61,.72,.21))

sets=dict(home=apt.background,board=apt.ironing,sofa=apt.sofa,entry=apt.entry,
          sign=apt.close,close=apt.close,corridor=apt.corridor,window=apt.bay,
          sill=apt.sill,bay=apt.bay,returning=apt.bay,street=apt.street)
stage,prepare,draw=studio.scene(sets,light={k:amber if k=="street" else moon for k in sets},
    car=car,moving=move,extra=extra,paint="light.glsl",values=values,maps=prop.maps)
