from business import *
from pathlib import Path
from sound import dump
import stage, sys


def setup(w, aa):
    global party, screen, cast, world, auto, focus
    assert w % 18 == 0
    screen = Screen(w, w * 16 // 9, aa)
    focus = Focus(screen)
    world = build()
    auto = coupe()
    party=loggia()
    cast = loadcast()
    bind(cast)


def data():
    global curves, lenses
    curves = {w: np.stack([motion(w, f) for f in range(N)]) for w in cast}
    lenses = [lens(f, s) for f, s in enumerate(cut)]


def rows_at(f):
    return {w: c[f] for w, c in curves.items()}


def person(b, w, f):
    return figure(b, w, f, rows_at(f), cast[w])


def lens(f, s):
    k = s["id"]
    u = (f - s["start"]) / s["duration"]
    a = ease(u, 0, 1)
    r = rows_at(f)

    def shot(w, az, d, fov, y=-0.009, up=0.03, slide=0, push=0.07, pan=0):
        ang = radians(az + slide * (u - 0.5))
        dir = A([sin(ang), 0, cos(ang)])
        focus = r[w][:3].copy()
        focus[1] = r[w][1]
        focus += dir * 0.047 + [-pan * cos(ang), y, pan * sin(ang)]
        return focus + dir * (d - push * u) + [0, up, 0], focus, fov

    def frame(centre,az,d,span,up=0):
        pos=A(centre)+rot(0,az)@[0,up,d]
        return pos,A(centre),float(np.degrees(2*np.arctan(span/(2*d))))
    def two(x,y,span,az=0,dy=-.15,d=1.84,up=.039):
        mid=(r[x][:3]+r[y][:3])*.5+[0,dy,0]
        return frame(mid,az,d,span,up)
    if k=='surge':return frame(r['M'][:3]+[.01,.066-.223*u,.02],-24-15*u,1.08,.682+.366*u,.067)
    if k=='profiles':return frame([-.26,1.487,16.01],179+4*u,1.233,.994-.239*a,.044)
    if k=='ribbon':
        q=u
        return frame(mix([1.69,1.187,14.864],chair_at(f)+[.026,.896,-.085],q),2,1.179-.093*q,2.47-.842*q,.156)
    if k=='firstsit':
        q=u*(.63+.37*u)
        return frame(mix(chair_at(f)+[.026,.896,-.085],[-.674,.806,-1.108],q)-[0,.108*sin(pi*q),0],9+34*q,1.086+.731*q,1.628+1.087*q,.156+.134*q)
    if k=='alarm':return shot('D',-23,.994,35,-.034,.122,22,.087,.013)
    if k=='glass':
        return frame([1.079-.418*a,1.047+.132*a,-.43],-11+16*u,3.54-.68*u,4.84-1.06*a,.742-.441*u)
    if k=='down':return frame([.553+.08*sin(pi*u),1.324,-.733],-15+4*u,2.68,3.988-.456*u,.154)
    if k=='rescue':return two('M','Y',1.755-.32*u,-11+20*u,-.223)
    if k=='spin':return two('M','Y',2.45,-4+23*u,-.581,2.36,.18)
    if k=='bait':return two('M','Y',1.582-.145*u,-16+21*u,-.123)
    if k=='misstep':
        q=window(f,508,533,559,595)
        return two('M','Y',1.432+1.019*q,-9+27*u,-.168-.556*q,2.16,.121)
    if k=='duck':return frame([-.192,1.206+.09*u,.854],-11+38*u,2.087,2.647-.28*u,.22)
    if k=='info':
        q=.63+.37*u
        return frame(mix((r['G'][:3]+r['M'][:3])*.5+[0,-.116,0],r['M'][:3]+[0,-.029,0],q),-25-24*q,1.752-.53*q,1.732-1.144*q,.131)
    if k=='tap':return frame([-.306,1.263,.69],16+7*u,2.472,2.996-.42*u,.214)
    if k=='switch':return frame([-.078-.05*a,1.093-.195*a,.691-.516*a],19-27*u,2.42,3.123-.644*a,.226)
    if k=='scoop':
        q=ease(f,829,856)
        return frame([1.173+.499*q,1.008+.06*q,-1.03],49,1.67,3.54,.106)
    if k=='wish':return two('Q','M',1.668-.196*u,27-8*u,-.094,1.486)
    if k=='hop':return frame([-.291,1.416-.496*a,.1],-6-10*u,2.252,1.637+.769*a,.073)
    if k=='frames':return two('G','Q',1.685+.331*u,12+12*u,-.118,1.76,.128)
    if k=='lane':return frame([-.211-.583*a,1.016,0],66-3*u,4.181,4.502+.298*u,1.21)
    if k=='appeal':return frame([-.488-.248*u,1.127,-.452],-17-12*u,2.79,2.884+.151*u,.369)
    if k=='coach':return shot('D',-36,1.16,42,-.084,.087,-19,.183,.043)
    if k=='run':
        v=ease(f,1160,1211)
        return frame([-.038+min(0,r['Q'][0]+.563)*.929,.959+.255*ease(f,1201,1248),.079],10-15*u,2.936,3.135-.115*v-.362*ease(f,1218,1254),.192)
    if k=='melt':return two('M','Q',1.764-.114*u,38-4*u,-.051,1.87,.096)
    if k=='pivot':
        v=ease(f,1352,1436)
        q=np.clip((f-1429)/40,0,1)
        return frame([.118+1.235*v+.574*q,1.051-.162*v+.431*q,.125],-16+21*u-15*q,2.885-.977*q,3.045+.493*v-2.013*q,.298+.215*v-.254*q)
    if k=='payment':return frame([1.145+.131*u,1.036,.081],8+29*u,1.745,1.88-.716*a,.144)
    if k=='wave':return shot('Y',-51,1.419,43,-.089,.042,4,.071,.043)
    if k=='wipe':return two('M','D',1.443,-57+8*u,-.052,1.56,.036)
    if k=='peer':
        q=.8+.2*u
        return frame(mix((r['G'][:3]+r['M'][:3])*.5+[0,-.044,0],r['G'][:3]+[0,.01,0],q),22+46*q,1.612-.471*q,1.685-1.17*q,.169)
    if k=='echo':
        q=ease(f,1722,1769)
        return frame([.19+.011*q,1.433-.516*q,.072],14-2*q,1.736+.754*q,1.746+.902*q,.242+.044*q)
    raise KeyError(k)
def incamera(pos,aim,fov,H):
    z=unit(aim-pos);x=unit(np.cross(z,[0,1,0]));d=H-pos
    depth=d@z
    return depth>.21 and abs(d@x)<.31+(depth+.09)*tan(radians(.5*fov))*.5625
def drawlist(f,cam):
    pos,aim,fov=cam
    active=[]
    dz=unit(aim-pos)
    for w,r in rows_at(f).items():
        if w in cut[f]['visible'] or (w in 'IK' and 116<=f<156):
            active.append(w);continue
        if not incamera(*cam,r[:3]):continue
        depth=(r[:3]-pos)@dz
        if depth<np.linalg.norm(aim-pos)-.34:continue
        if f<116 and w=='D' and f>=21 and f<78:continue
        active.append(w)
    return active
def render(f, custom=None, hide=""):
    b = Batch()
    bg = Batch()
    rows = rows_at(f)
    cam = lenses[f] if custom is None else custom
    pos, aim, fov = cam
    stage.direction = (0.87, 0.648, 0.76)
    stage.ambient = (0.506, 0.489, 0.5)
    stage.keycolor = (0.544, 0.484, 0.401)
    stage.warmth = 0.11
    if f<116:
        stage.ambient=(.606,.572,.559)
    else:
        stage.ambient=(.492,.437,.549)
        stage.direction=(-.62,.92,.79)
        stage.keycolor=(.624,.467,.334)
        stage.warmth=.83
    active = [w for w in drawlist(f, cam) if w not in hide]
    feet = []
    front = cut[f]["visible"]
    depth = np.linalg.norm(aim - pos)
    pr["breeze"].value = f * 0.052
    for w in active:
        person(b if w in front or np.linalg.norm(rows[w][:3] - pos) < depth + 0.35 else bg, w, f)
        for pt in footprints(w, f, rows[w]):
            feet.append([*pt, 0.268])
    props(b, f, rows, active)
    pr["feet"].value = (feet + [[0, 0, 0, 0]] * 40)[:40]
    stage.ctx.enable(stage.gl.DEPTH_TEST)
    if f<116 and depth > 1.28:
        terrace.cast([world, (auto, [0, 0, -3.1]), b, bg])
    else:
        pr["gardenVP"].write(mat([4.0, 0, 0], np.zeros((3, 3))).astype("f").tobytes())
        terrace.depth.use(2)
    # At a mid-film entry, match the depth state normally left by the previous screen pass.
    if f>=0:
        stage.ctx.enable(stage.gl.DEPTH_TEST)
    shadow.cast([b, bg], aim)
    screen.start()
    camera(pos, aim, fov)
    if f>=116:party.draw()
    else:world.draw()
    if f<116:auto.draw([0, 0, -3.1])
    bg.draw()
    if depth < 2.8:
        focus.soften(0.0022 + 0.0052 * ease(2.8 - depth, 0.0, 2.2))
    b.draw()
    pic = screen.read()
    b.release()
    bg.release()
    return pic


def log():
    dump(
        "part12/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[s["id"], *np.r_[p, a, v].round(6)] for s, (p, a, v) in zip(cut, lenses)],
        ),
    )
    dump(
        "part12/animation.json",
        dict(
            columns=columns,
            actors={k: np.round(v, 7).tolist() for k, v in curves.items()},
            inventory=[owners(f) for f in range(N)],
            food=[np.round(positions(f, rows_at(f)), 6).tolist() for f in range(N)],
            show=[drawlist(f, lenses[f]) for f in range(N)],
        ),
    )


if __name__ == "__main__":
    w = int(os.getenv("W", "234"))
    cols = int(os.getenv("C", "6"))
    h = w * 16 // 9
    setup(w, 4)
    data()
    fs = list(map(int, sys.argv[1:])) or [(s["start"] + s["end"]) // 2 for s in shots]
    im = Image.new("RGB", (cols * w, ((len(fs) + cols - 1) // cols) * h))
    for i, f in enumerate(fs):
        print(f, cut[f]["id"], "".join(drawlist(f, lenses[f])), flush=True)
        im.paste(render(f), (w * (i % cols), h * (i // cols)))
    im.save("out/part12/comparisons/" + os.getenv("L", "board") + ".jpg", quality=96)
