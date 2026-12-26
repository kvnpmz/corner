"""The Part 34 interview room, after the polygraph has gone back into storage."""
import numpy as np
from math import sin
from PIL import Image, ImageDraw, ImageFont
from directions import when
from ensemble import hands
from model import Mesh, ease, rx, ry

Y = .752
DECK = np.array([0, Y+.089, .19])
SWITCH = DECK + [.077, 0, .078]


def room():
    b=Mesh()
    b.box([0,-.04,0],[7,.08,7],"413733","plaster",2)
    for angle in [0,90,-90,180]:
        with b.at([0,0,0],ry(angle)):
            b.box([0,1.58,-2.6],[5.28,3.2,.13],"849892","plaster",1.35,spec=31)
            b.box([0,.468,-2.52],[5.28,.936,.05],"375956","plaster",1.7,spec=31)
            for y,t,d,c in [(0.92,.078,.066,"402d21"),(.96,.018,.076,"976c45"),(.08,.15,.065,"372820"),
                            (2.86,.12,.08,"433629"),(2.79,.03,.09,"7f603f")]:
                b.box([0,y,-2.49],[5.2,t,d],c,"elm",1.6)
    b.box([0,3.,0],[5.25,.18,5.25],"a5a28f","plaster",1.6,spec=31)
    # Wired glass, slatted shade, dark frame
    with b.at([.03,1.84,-2.45]):
        b.box([0,0,0],[2.6,1.45,.07],"301f17","elm",2)
        b.box([0,0,.04],[2.48,1.33,.035],"6f8888","plaster",2,spec=31)
        for i in range(-7,8):
            b.box([0,i*.085,.084],[2.5,.019,.092],"617377","metal",3,rot=rx(46),spec=31)
        for x in (-1.,-.97,.97,1.,-.035,.035):
            b.box([x,0,.14],[.01,1.38,.012],"433f30","cloth",2)
        b.box([0,-.711,.071],[2.72,.068,.16],"674029","elm",2)
    for side in (-1,1):
        with b.at([side*2.22,0,-1.6],ry(-side*90)):
            for n in range(3):
                x=.57*(n-1)
                b.box([x,.712,0],[.561,1.424,.54],"233437","metal",2,spec=31)
                for j in range(4):
                    y=.239+.33*j
                    b.box([x,y,.278],[.52,.31,.042],"455654","metal",2,spec=31)
                    b.box([x,y+.06,.303],[.157,.064,.008],"b08c5d","metal",4,spec=31)
                    b.box([x,y+.06,.31],[.137,.046,.005],"c2bda3","grain",5,spec=31)
                    b.box([x,y-.032,.331],[.194,.036,.056],"a59066","metal",3,spec=31)
            for j in range(5):
                b.box([.39,1.436+j*.024,.022],[.34,.023,.38],"b09b75" if j%2 else "916844","paper",3,
                      rot=ry(11*sin(j*10)),spec=31)
    for s in (-1,1):
        with b.at([s*.56,0,0],ry(-s*78)):
            b.box([0,.414,0],[.47,.069,.47],"4e3027","elm",2)
            b.box([0,.729,-.244],[.46,.64,.059],"402a20","elm",2)
            b.box([0,.807,-.212],[.423,.373,.049],"703e2b","cloth",2)
            for x in (-.19,.19):
                for z in (-.19,.19):
                    b.box([x,.2,z],[.04,.4,.04],"272626","metal",3)
    b.box([0,Y-.051,0],[.718,.073,1.31],"39251e","elm",2)
    b.box([0,Y-.017,0],[.732,.034,1.327],"8c5937","elm",1.82,spec=32)
    b.box([0,Y-.021,.664],[.716,.007,.002],"c8a76e","metal",3)
    for x in (-.308,.308):
        for z in (-.6,.6):
            b.box([x,.34,z],[.049,.68,.049],"29302c","metal",3)
    recorder(b)
    with b.at([.096,Y,-.305], ry(-9)):
        b.box([0,.005,0],[.297,.01,.21],"875031","elm",5)
        b.box([0,.015,0],[.285,.011,.206],"e1ccb0","paper",6)
        b.box([0,.021,0],[.297,.003,.212],"c09362","paper",5)
        b.box([.089,.021,-.106],[.086,.003,.031],"c09362","paper",5)
        b.box([-.087,.023,.019],[.04,.001,.132],"902b20","grain",4)
        for j in (-1,1):
            b.box([-.087+.015*j,.024,.019],[.002,.001,.124],"c99e6c")
    return b


def lettering(text, width, height, fg, bg, size):
    image = Image.new("RGB", (width,height), "#"+bg)
    font = ImageFont.truetype("library/cast/DejaVuSerif-Bold.ttf", size)
    ImageDraw.Draw(image).text((width//2,height//2-2), text, font=font, anchor="mm", fill="#"+fg)
    return np.asarray(image)


def knob(b, at, r, h, c, spec=34):
    b.lathe(at, [(0,r),(.85*h,r),(h,.92*r),(h,0)], c, "metal", 24, spec=spec)


def recorder(b):
    with b.at(DECK):
        b.lathe([0,0,0], [(-.089,.149,.109),(-.081,.158,.118),(-.018,.158,.118),
                 (-.01,.153,.113),(-.01,0,0)],"35251d","elm",32,.25,power=.15)
        b.box([0,-.008,0],[.298,.015,.214],"c9a466","metal",5,spec=34)
        b.box([0,0,0],[.292,.004,.208],"28393a","metal",6,spec=35)
        for x in (-.14,.14):
            for z in (-.097,.097):
                knob(b,[x,.002,z],.004,.002,"c9a671")
                b.box([x,.004,z],[.006,.001,.001],"412d27",rot=ry(25))
        for x in (-.078,.078):
            knob(b,[x,.002,-.031],.068,.007,"0f141b")
            knob(b,[x,.009,-.031],.064,.008,"66422c")
        for x in (-.056,.056):
            knob(b,[x,.002,.043],.011,.019,"c49152")
            knob(b,[x,.021,.043],.008,.003,"e7d4ad")
        b.box([0,.01,.041],[.079,.018,.02],"15191a","elm",4)
        b.box([0,.02,.041],[.074,.004,.017],"b7996c","metal",5)
        b.tube([[-.128,.012,.005],[-.061,.012,.052],[.061,.012,.052],[.128,.012,.005]],
               .002,"422514","elm",6,ref=[0,1,0])
        for j in range(10):
            b.box([-.115+.006*j,.0025,.073],[.003,.002,.034],"0d161b")
        b.quad([[-.042,.003,.097],[.039,.003,.097],[.039,.003,.06],[-.042,.003,.06]],
               "ffffff","rec",spec=-31)
        b.box([0,-.043,.119],[.21,.032,.005],"181c23","elm",5)
        for j in range(23):
            b.box([.009*(j-11),-.043,.123],[.004,.026,.004],"7f705e","metal",7)
    knob(b, SWITCH,.034,.009,"ceac73")
    knob(b, SWITCH+[0,.009,0],.029,.004,"181119")


def timing(f):
    off, on = when("moment.off"), when("moment.on")
    return min((f-off, f-on), key=abs)


def live(f):
    return f < when("moment.off") or f >= when("moment.on")


def button(f):
    t = timing(f)
    travel = ease((t+3)/3)*(1-ease((t-2)/4))
    return SWITCH+[0,.029-.011*travel,0]


def moving(b,f):
    at = button(f)
    knob(b, at-[0,.017,0],.025,.017,"ff2516" if live(f) else "581e21",36 if live(f) else 34)
    if live(f):
        knob(b, at,.02,.0007,"ff4b1d",36)
        b.ball(at+[-.012,.0008,.007],[.005,.0005,.002],"fff2bc",spec=36)
    rolled = min(f,when("moment.off")) + max(0,f-when("moment.on"))
    for side in (-1,1):
        with b.at(DECK+[side*.078,.018,-.031],ry(side*23+rolled*(4.8+.5*side))):
            knob(b,[0,0,0],.064,.004,"c4b399")
            for j in range(3):
                with b.at([0,.004,0],ry(120*j)):
                    knob(b,[0,0,.038],.018,.001,"30201b")
            knob(b,[0,.004,0],.017,.005,"29292b")
            knob(b,[0,.009,0],.007,.005,"cab48b")
            b.box([0,.014,0],[.011,.001,.002],"3e3023")


def seated(k,p,f):
    down = [0,-1,0]
    far, near = [0,-.6,-1], [0,-.68,1]
    if k == "M":
        left = hands.spec([-.28,.835,-.22],far,[1,-.15,.09],down)
        right = hands.spec([-.28,.839,.218],near,[.75,-.12,.62],[.25,-1,-.21],"loose")
    else:
        right = hands.spec([.296,.839,-.054],far,[-.83,-.16,-.44],down)
        left = hands.spec([.294,.839,.29],near,[-.63,-.18,.77],down)
        t = timing(f)
        approach = ease((t+17)/13)*(1-ease((t-6)/14))
        lift = .0002+.035*(1-ease((t+9)/6))+.04*ease((t-2)/6)
        tip = hands.touching("L",button(f)+[.005,lift,-.001],near,
                             [-.78,-.72,.22],[-.68,-1,-.06],"point","index")
        left = hands.blend(left,(approach,tip,[.015,.061,.042]))
    return hands.repose(p,{"L":left,"R":right})
