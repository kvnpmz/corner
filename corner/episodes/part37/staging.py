"""Daylight in the agency car park. The camera never leaves the driver's door."""
import numpy as np
import business, look, play, pink_coupe as coupe
from ensemble import hands, men, perform
from model import A, Mesh, ry, rx, rz
from pink_coupe.cabin import FLOOR
from motion import ease
import blocking

palette = men


def pose(k, f):
    p = business.pose(k, f)
    if k == "M":
        feet = {side: ([x, FLOOR+perform.ANKLE, z], ry(s*4), rx(-90))
                for s, side, x, z in [(1, "L", .471, .534), (-1, "R", .232, .586)]}
        hands.repose(p, ankles=feet)
    elif f < 39:
        # Two short arcs. Pull clear before the motor starts.
        pull = (1-ease(f, 0, 5)+ease(f, 5, 9)-ease(f, 9, 14)+ease(f, 14, 20))
        arm = hands.spec([.881+.068*pull, 1.05+.014*pull, .159+.018*pull],
                         [.1, -1.35, 1.05], [-.82,1,-.47], [0,-.4,-1], "fist")
        hands.repose(p, {"L": hands.blend(arm, (ease(f, 19, 38), hands.hang(p, 1), [.09,0,.075]))})
    # Thumb opposition over the hidden screen. All three bones turn together
    # about the root joint, preserving the grip of the fingers on the back.
    side = "L" if k == "M" else "R"
    phone = "reply" if k == "M" else "thread"
    spin = blocking.prop(phone, f)[1]
    if k == "M":
        press = ease(f,"moment.send-6","moment.send")-ease(f,"moment.send","moment.send+6")
        turn = rz(16+32*press) @ rx(-9+9*press)
    else:
        slide = ease(f,"line.pro.end-3","line.pro.end+6")-ease(f,"line.pro.end+6","line.pro.end+13")
        # Bring his thumb around the rim as he raises the phone a final time.
        rest = ease(f, "moment.buzz+5", "moment.buzz+24")
        release = ease(f, "word.sender.replied", "line.sender.end+10")
        turn = rz(-29+16*slide-23*rest+4*release) @ rx(-8+6*slide-2*release)
    for j in range(1,4):
        key = f"finger1-{j}.{side}"
        p["R"][key] = spin @ turn @ spin.T @ p["R"][key]
    p["R"], p["P"] = hands.rig.solve(world=p["R"],origin=p["P"]["root"])
    return p


def phone(m, blue):
    m.box([0,0,0], [.074,.154,.009], "102129","metal",6,33)
    m.box([0,0,.003], [.071,.151,.006], "296368" if blue else "893649","grain",6,33)
    m.box([0,0,.006], [.067,.145,.001], "327479" if blue else "a94947","grain",7,33)
    sign = 1 if blue else -1
    m.box([sign*.016,.054,.007], [.033,.034,.004],"163037","metal",3,33)
    for x,y in [(.024,.062),(.009,.046)]:
        for z,r,c in [(.009,.0074,"c1986a"),(.010,.0064,"131a24"),(.011,.0034,"324554")]:
            m.tube([(sign*x,y,z),(sign*x,y,z+.0011)],r,c,"metal",12,.6,33)
        m.ball((sign*x-.0015,y+.0015,.0122),.0012,"c4e8e4","grain",6,spec=33)
    m.ball((sign*.007,.063,.009),.003,"fff1bc","grain",8,spec=33)
    m.box([-sign*.037,.024,0],[.002,.022,.005],"cf9969","metal",5,33)


def correspondence():
    """Paint the two neighbouring messages on one piece of glass."""
    from PIL import Image, ImageDraw, ImageFont
    ink, teal, gold, paper = "#102439", "#124356", "#ffcc79", "#fff4db"
    screen = Image.new("RGB", (680,1400), paper)
    d = ImageDraw.Draw(screen)

    def label(x, y, size, text, color=ink, anchor="lm"):
        face = ImageFont.truetype("engine/fonts/Inter-Bold.ttf", size)
        d.text((x,y), text, font=face, anchor=anchor, fill=color)

    # Mail toolbar and status row.
    d.rectangle((0,0,679,194), fill=teal)
    label(40,42,32,"10:47",paper)
    for i in range(4):
        d.rectangle((510+12*i,49-6*i,516+12*i,55), fill=paper)
    d.rounded_rectangle((579,28,635,54),5,outline=paper,width=4)
    d.rectangle((585,34,620,48),fill=paper)
    d.rectangle((638,35,641,47),fill=paper)
    d.line([(62,104),(36,131),(62,158)],fill=gold,width=9,joint="curve")
    label(100,130,54,"Re: Running late",paper)
    for x in (597,618,639):
        d.ellipse((x-6,126,x+6,138),fill=paper)

    # A collapsed preview of Marv's message, followed by the open reply.
    d.rectangle((0,195,679,486), fill="#e4e5d9")
    d.ellipse((34,246,126,338),fill="#9b4853")
    label(80,291,51,"M",paper,"mm")
    label(150,265,50,"Marv")
    label(151,325,34,"to All Staff","#435567")
    label(638,269,32,"10:47","#435567","rm")
    label(37,407,56,"I’m gooning till noon.","#263f50")
    d.rectangle((0,484,679,487),fill="#a2afa8")

    # The gold star on navy echoes the brass and teal agency sign.
    for radius,color in ((51,teal),(45,gold),(41,ink)):
        d.ellipse((81-radius,602-radius,81+radius,602+radius),fill=color)
    star = []
    for i in range(10):
        a = np.pi*i/5
        r = 15 if i%2 else 34
        star.append((81+r*np.sin(a),602-r*np.cos(a)))
    d.polygon(star,fill=gold)
    label(149,574,48,"Secretary of Defense")
    label(151,637,34,"to All Staff","#435567")
    d.polygon([(342,633),(364,633),(353,645)],fill=teal)
    label(64,821,132,"same ;)")

    # A double arrow on the actual reply-all control.
    d.rounded_rectangle((36,1200,644,1326),63,fill=teal)
    for x in (160,188):
        d.line([(x+28,1235),(x,1263),(x+28,1291)],fill=gold,width=9,joint="curve")
    d.line([(190,1263),(251,1263)],fill=gold,width=9)
    label(279,1262,48,"Reply all",paper)
    d.rounded_rectangle((233,1370,447,1380),5,fill=teal)

    rng = np.random.default_rng(3701)
    tooth = rng.normal(1,.026,(1400,680,1))
    return np.asarray(screen)/255 * tooth


def handset(m, f):
    phone(m, True)
    if play.cut[f]["id"] != "inbox":
        return
    # The face is on local -Z. From this side +X is frame left.
    def face(w, h, z, color, tex, material):
        m.quad([[w,-h,z],[-w,-h,z],[-w,h,z],[w,h,z]], color,tex,spec=material)
    face(.0367,.0767,-.0046,"488988","metal",33)
    face(.0361,.0761,-.0047,"0a1820","grain",33)
    face(.034,.070,-.0048,"ffffff","mail",34)
    m.box([0,.0729,-.0048],[.016,.0012,.0002],"59616b","metal",8,33)
    m.tube([(.013,.0729,-.0048),(.013,.0729,-.005)],.0017,"354956","metal",10,.6,33)


PROPS = {"thread": handset, "reply": lambda m,f: phone(m, False)}


def lot(scope):
    """Warm stucco, shaded blue-green arcades, gold lettering and cobbles."""
    from PIL import Image, ImageDraw, ImageFont
    m = Mesh()
    rng = np.random.default_rng(3737)
    name = Image.new("RGB", (512,78), "#163e54")
    d = ImageDraw.Draw(name)
    d.rectangle((4,4,507,73),outline="#e4b87b",width=2)
    d.text((256,38),"SPECIAL AGENTS",font=ImageFont.load_default(size=44),
           fill="#ffe8b8",anchor="mm")
    scope.map("agency",np.asarray(name)/255)
    blocks = Image.new("RGB",(384,384),"#544542")
    d = ImageDraw.Draw(blocks)
    for row in range(24):
        for j in range(-1,12):
            x,y = 32*j+16*(row%2),16*row
            base = (np.array([131,118,112])+rng.normal(0,11)).astype(int)
            d.rounded_rectangle((x,y,x+31,y+15),3,tuple(base),outline=tuple(base-22))
            d.line((x+3,y+1,x+28,y+1),fill=tuple(base+19))
    scope.map("paving",np.asarray(blocks)/255*rng.normal(1,.08,(384,384,1)))
    m.quad([[-16,0,15],[16,0,15],[16,0,-15],[-16,0,-15]],"ffffff","paving",(8,8),spec=30)
    for x in (-4.47,-1.5,1.83,4.8):
        m.box([x,.002,0],[.082,.004,5.44],"e4cb9e","plaster",2,30)
        m.box([x-.37,.002,2.7],[.78,.005,.073],"e4cb9e","plaster",2,30)

    def block(x,y,z,w,h,depth,color,tex="plaster"):
        m.box([x,y,z],[w,h,depth],color,tex,1.3,31)

    def facade(agency,wall,trim):
        block(0,5,-.22,7.92,10,.43,wall)
        block(0,.09,.475,7.92,.18,1,"bea78c")
        for x in [-3.79,3.79]:
            block(x,5,.046,.28,10,.16,"e3be94")
        for y in [.34,3.23,6.43,9.61]:
            block(0,y,.12,7.93,.19,.28,"f4d3aa")
            block(0,y-.13,.058,7.93,.081,.136,"a7765a")
        for x in [-2.8,-1.4,0,1.4,2.8]:
            block(x,1.43,.043,1.39,2.35,.1,"38464b")
            block(x,1.81,.098,1.23,1.01,.025,"626063")
            block(x-.651,1.42,.123,.11,2.42,.19,trim)
            block(x,2.154,.104,1.4,.064,.09,trim)
            block(x,.464,.117,1.39,.48,.14,trim)
            if x==0:
                for sign in (-1,1):
                    block(.125*sign,1.24,.165,.039,.42,.08,"dea76a","metal")
            else:
                for slat in range(7):
                    block(x,2.39-.079*slat,.134,1.23,.047,.045,"ab8868")
        block(0,2.859,.135,7.53,.664,.295,trim)
        if agency:
            m.quad([[-2.08,2.54,.29],[2.08,2.54,.29],[2.08,3.176,.29],[-2.08,3.176,.29]],
                   "ffffff","agency",spec=32)
        for y in (4.81,8.04):
            for x in (-2.54,0,2.54):
                block(x,y,.04,1.5,2.29,.1,"e9c294")
                block(x,y,.11,1.18,2.03,.058,"3a4247","grain")
                for level in (-.73,0,.7):
                    block(x,y+level,.155,1.19,.052,.059,"a27353")
                block(x,y,.158,.059,2.03,.059,"553931")
                block(x,y-1.12,.198,1.79,.119,.48,"dead83")
                for side in (-1,1):
                    block(x+side*.901,y,.135,.54,2.08,.071,trim,"rib")
                if x or y<6:
                    block(x,y-.41,.45,1.68,.061,.07,"352d2c","metal")
                    for i in range(-5,6):
                        block(x+i*.16,y-.755,.444,.026,.69,.032,"372b28","metal")
                if (x>0) == (y<6):
                    block(x,y-.907,.45,.83,.202,.18,"934635")
                    for j in range(-2,3):
                        m.ball([x+.14*j,y-.766,.494],[.155,.129,.13],"526137",sides=6,spec=31)
                        m.ball([x+.15*j,y-.675,.569],.076,"d23f29",sides=5,spec=31)
    for wall, heading in [([-4.55,0,-5.56],0),([6.4,0,0],-90),([-7.8,0,0],90)]:
        with m.at(wall,ry(heading)):
            for j in (-1,0,1):
                with m.at([7.92*j,0,0]):
                    facade(heading==0 and j==0, ("deb091","dba276","bf7962")[j],
                           ("163e54","385456","633340")[j])
    return m.pack()


# The driver's pane is its own group of triangles. Intersect it with the
# moving top edge, keeping the curved front corner tucked in its track.
LIGHT = """
uniform float raised;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==60){
        float edge=.973+.318*raised+.027*pos.z-pos.y;
        // The high sky is reflected mainly along the upper edge. Below
        // that highlight the uncoated glass lets the warm interior through.
        vec3 cabinColor=texelFetch(coupeView,ivec2(gl_FragCoord.xy),0).rgb;
        float streak=pos.z*.86+.48*edge;
        float stripe=smoothstep(.02,.028,streak)-smoothstep(.098,.11,streak);
        float band=smoothstep(.151,.163,streak)-smoothstep(.17,.19,streak);
        float rim=1.-smoothstep(.0,.048,edge);
        float luma=dot(cabinColor,vec3(.299,.587,.114));
        vec3 clear=mix(vec3(luma),cabinColor,1.105);
        c=clear*vec3(.958,.975,1.)+vec3(.051,.071,.095);
        c+=vec3(.057,.082,.107)*(stripe+.67*band+rim);
        c+=vec3(.42,.52,.54)*(1.-smoothstep(.001,.004,edge));
        return -1;
    }
    if(id>=40 && id<=59)return coupePaint(id,c,n,v);
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11 && artist==1) c*=vec3(1.11,1.18,1.25);
        return mat;
    }
    if(id==30){
        float shade=zone(pos.xz,vec2(0.,0.),vec2(1.26,2.71));
        float feet=zone(pos.xz,vec2(1.48,.15),vec2(.33,.42));
        c*=vec3(.765,.765,.855)*(1.-.68*shade)*(1.-.57*feet);
        return -1;
    }
    if(id==31 || id==32){
        float sun=smoothstep(.05,.18,mod(pos.y+.065*pos.x,3.2)-.12);
        float fill=.84+.14*n.z+.15*n.y-.09*n.x;
        c*=fill*(vec3(.84,.83,.92)+sun*vec3(.28,.135,.047));
        if(pos.x>5.) c=mix(c,vec3(.415,.422,.467),.21);
        return -1;
    }
    if(id==33){c*=.92+.13*n.y; return -1;}
    if(id==34){
        // A broad strip of sky at the corner, well clear of the reply.
        float edge=uv.x+1.6*uv.y+.6*v.z;
        c+=vec3(.105,.139,.157)*(1.-smoothstep(.36,.38,edge));
        c*=.96+.04*uv.y;
        return -1;
    }
    return 0;
}
"""


def raised_glass(triangles, height):
    """Cut the side glass before both the depth and colour passes.

    At four samples the renderer writes depth even where a fragment shader
    would discard a pixel. The opening above the glass needs no triangles.
    Keep each crossing in the same winding order as the original window.
    """
    if height >= 1:
        return triangles
    vertices = []
    for tri in triangles.reshape(-1,3,12):
        distance = .973 + .318*height + .027*tri[:,2] - tri[:,1]
        clip = []
        for j, point in enumerate(tri):
            a, b = distance[j-1], distance[j]
            if (a < 0) != (b < 0):
                clip.append((a*point-b*tri[j-1])/(a-b))
            if b >= 0:
                clip.append(point)
        for j in range(2,len(clip)):
            vertices.extend((clip[0],clip[j-1],clip[j]))
    return np.array(vertices,dtype=np.float32).reshape(-1,12)


def stage(width, samples):
    global scope, street, car, pane
    src = "".join((coupe.HERE/name).read_text() for name in ("coupe.glsl", "actors.glsl")) + LIGHT
    scope = look.Look(width, samples=samples, samplers=coupe.SAMPLERS, episode=src, once=samples==4)
    coupe.upload(scope)
    men.upload(scope)
    scope.map("mail", correspondence())
    street = dict(draws=scope.upload(lot(scope)), uniforms=dict(cabin=0))
    car = dict(draws=scope.upload(coupe.make(omit=("glass_L",)).pack()),
               uniforms=dict(cabin=0,coupeTransmission=0.))
    window = coupe.make(omit=set(coupe.RIG["parts"])-{"glass_L"}).pack()
    window["flat"][:,11] = 60
    pane = window["flat"]
    tex = scope.ctx.texture((scope.w,scope.h), 4, dtype="f2")
    scope.atlas["inside"] = tex
    scope.interior = scope.ctx.framebuffer([tex])
    return scope


def prepare(f, batch_type=Mesh):
    visible = play.cut[f]["visible"]
    props = ["thread" if k=="G" else "reply" for k in visible]
    layers = [dict(mesh=business.draw(batch_type(), f, props).pack(), uniforms=dict(cabin=0))]
    for k in visible:
        p, mesh = play.person(k, f, batch_type)
        layers.append(dict(mesh=mesh.pack(), bind=play.cast[k].bind,
                           uniforms=dict(cabin=2,artist="MG".index(k),anchor=p["S"],speech=float(p["talk"]))))
    return layers


def draw(f, layers, *, readback=None):
    lens = play.lenses[f]
    scene = [street,car,*layers]
    common = dict(time=f/30, raised=blocking.pane(f))
    glass = raised_glass(pane,common["raised"]) if common["raised"] > 0 else ()
    if len(glass) and "M" in play.cut[f]["visible"]:
        scope.render(scene, lens, common)
        scope.ctx.copy_framebuffer(scope.interior, scope.out)
        scene.append(dict(mesh={"flat":glass}, bind={"coupeView":"inside"}, uniforms={"cabin":0}))
    return scope.render(scene, lens, common, readback=readback)
