from business import *
from sound import dump
from pathlib import Path
shutters=[1323,1698]
def setup(w,aa):
    global screen,cast,world,focus
    extra.cache_clear()
    lights()
    screen=Screen(w,w*16//9,aa)
    focus=Focus(screen)
    world=build()
    cast=loadcast();bind(cast)
    for i in [1,2]:
        path=Path(f'media/part14/photo{i}.png')
        if path.exists():register('photo'+str(i),Image.open(path))
def data():
    global curves,lenses
    curves={w:np.stack([motion(w,f) for f in range(N)])for w in order if w!='D'}
    lenses=[lens(f,s)for f,s in enumerate(cut)]
def rows_at(f):return {w:c[f]for w,c in curves.items()}
def person(b,w,f):return figure(b,w,f,rows_at(f),cast[w])
def view(P,T,width):
    P,T=A(P),A(T)
    return P,T,float(np.degrees(2*np.arctan(width/.5625/2/np.linalg.norm(P-T))))
def lens(f,s):
    r=rows_at(f);k=s['id'];u=(f-s['start'])/s['duration']
    G,M,H=[eye(r[x]) for x in 'GMH']
    def close(p,d,w,y=-.052):return view(p+A(d),p+[0,y,0],w)
    if k=='door':
        return view([.06+.048*u,1.486,2.135],[.008+.034*u,1.468-.118*u,.49],1.001+.087*u)
    if k=='nextdoor':
        return view([.796+1.087*u,1.36,3.553],[.947+.568*u,1.603,.042],3.814-.181*u)
    if k=='bird':return view([1.117+.162*u,1.524,1.047],[1.265,1.46,-.047],.663-.17*u)
    if k=='sweep':return close(G,[-.425,.018,.733],.529-.075*u,.024)
    if k=='thumb':return view([.032,1.495,2.1],(G+M)*.5+[.01,-.146,0],1.058-.106*u)
    if k=='enter':
        T=(M+G)*.5+[0,-.383,0]
        return view(T+[0,.027,-2.219],T,1.484-.383*u)
    if k=='snap':return view([-.077,1.441,1.549],[.018,1.452,.236],.874-.097*u)
    if k=='said':return view(G+[-.377,.039,.871],G+[-.041,-.121,.012],.511-.04*u)
    if k=='heard':return view(M+[.417,.062,.863],M+[.034,-.056,.013],.535-.043*u)
    if k in ('movie','son','family','another'):
        return close(M,[.415,.029,.705],dict(movie=.551,son=.43,family=.507,heard=.479,another=.516)[k]-.075*u,-.012 if f>=970 else -.103)
    if k in ('hang','cake','wince'):return close(G,[-.478,.063,.737],dict(hang=.43,cake=.472,said=.427,wince=.382)[k]-.046*u,-.099)
    if k=='serve':
        v=ease(f,416,454)
        return view([.029-.12*v,1.566+.538*v,1.611-.554*v],mix([0,1.399,.269],mix([.027,1.162,.497],[.206,1.284,.428],ease(f,443,479)),v),.969-.394*v)
    if k=='bite':return view([-.078,1.227,1.612],[0,1.033,.155],1.028-.19*u)
    if k=='offer':
        v=ease(f,806,842)
        return view([.01+.066*u,1.261-.184*v,1.456-.457*v],mix([.059,1.107,.112],card(f),v),.855-.39*v)
    if k=='signal':return view([-.059,1.155,1.38],[.014,1.069,.213],.784)
    if k=='conduct':return view(H+[-.231,-.127,-1.239],H+[-.091,-.055,0],.649-.058*u)
    if k in ('squeeze','policy'):
        return close(H,[-.253,-.122,-1.213],.717-.103*u if k!='policy' else .442,-.131 if k!='policy' else -.061)
    if k in ('wave','encore'):
        return view([.029,1.77+u*.369,.627+u*.23],[0,1.208,-4.151],5.476-.318*u)
    if k in ('gold','again'):
        Q=M if k=='gold' else G
        return close(Q,[.048,.079,1.172],.557,.037)
    if k=='birthday':return view([.005,1.246,1.671],[0,1.169,.124],.981-.143*u)
    if k=='exit':return view([-.161,1.166,1.478],[-.105,1.154,.106],.787)
    if k=='catch':return view([.276,1.204,1.325],(M+G)*.5+[0,-.094,0],.824-.107*u)
    if k in ('one','two'):
        v=ease(u,0,.604)
        return view([.012,1.25,1.536],(M+G)*.5+[0,.024,0],(.884 if k=='one' else .744)*(1-v)+.534*v)
    if k=='feed':return view([.661,1.255,.966],[.631,1.059+.033*u,.295],.347-.073*u)
    if k=='give':
        v=ease(f,1385,1431)
        return view([.044,1.461+.111*v,1.216-.27*v],mix([.18,1.116,.223],[-.022,.806,.598],.94*v),.711-.244*v)
    if k=='look':return view([-.076,1.248,1.551],[0,1.151,.174],.897-.072*u)
    if k=='ear':return view([.198,1.194,1.369],[.154,1.2,.088],.602-.067*u)
    if k=='keep':
        v=ease(f,1722,1754)
        return view([.494-.401*v,1.33+.062*v,1.13+.247*v],[.41-.316*v,1.048-.11*v,.377],.776-.067*v)
    raise KeyError(k)
def drawlist(f,cam):
    P,T,F=cam
    forward=unit(T-P);right=unit(np.cross(forward,[0,1,0]))
    bg=[]
    for w in cut[f]['background']:
        rel=curves[w][f,:3]-P
        if abs(rel@right)<.5625*tan(radians(F*.5))*(rel@forward)+.46:bg.append(w)
    return list(cut[f]['visible'])+bg
@lru_cache(None)
def extra(w,frame):
    b=Batch()
    person(b,w,frame)
    return b
def room(f,active):
    for w in active:
        if w in regulars:
            if rise(w,f)>.5:
                g=984+int((f-984)%26.49)//2*2
            else:g=821
            extra(w,g).draw(curves[w][f,:3]-curves[w][g,:3])
def render(f,custom=None,hide=''):
    b=Batch();r=rows_at(f);cam=lenses[f] if custom is None else custom
    pos,aim,fov=cam;k=cut[f]['id']
    active=drawlist(f,cam)
    if custom is not None and k not in ('wave','encore','conduct','squeeze','policy'):active=list('MG'+('T' if k in ('gold','again') else ''))
    active=[w for w in active if w not in hide]
    pr=stage.pr
    pr['breeze'].value=f*.053
    pr['phase'].value=float(sum(pulse(f,j,2.26)for j in shutters))
    pr['interior'].value=4 if f<266 else 0
    for w in active:
        if w not in regulars or k in ('wave','encore'):person(b,w,f)
    props(b,f,r,active)
    pr['feet'].value=([[*pt,.219] for w in active for pt in footprints(w,f,r[w])]+[[0]*4]*40)[:40]
    stage.ctx.enable(stage.gl.DEPTH_TEST)
    shadow.cast([b],aim)
    screen.start();camera(pos,aim,fov)
    world[0 if f<266 else 1].draw()
    if k not in ('wave','encore'):room(f,active)
    depth=np.linalg.norm(aim-pos)
    if depth<2.61 and f>=266:focus.soften(.003+.005*ease(2.53-depth,0,1.78))
    if f>=266 and f<488:world[2].draw()
    if f>=488 and k not in ('wave','encore','conduct','squeeze','policy'):world[3].draw()
    b.draw()
    pic=screen.read();b.release()
    return pic
def prints():
    global screen,focus
    screen=Screen(720,1280,4);focus=Focus(screen)
    for j,f in enumerate(shutters,1):
        im=render(f).crop((0,244,720,964))
        im.save('media/part14/photo%d.png'%j)
        register('photo'+str(j),im)
def log():
    dump(
        "part14/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[s["id"], *np.r_[p, a, v].round(6)] for s, (p, a, v) in zip(cut, lenses)],
        ),
    )
    dump(
        "part14/animation.json",
        dict(
            columns=columns,
            actors={k: np.round(v, 7).tolist() for k, v in curves.items()},
            inventory=[owners(f) for f in range(N)],
            show=[drawlist(f, lenses[f]) for f in range(N)],
        ),
    )


if __name__ == "__main__":
    w = int(os.getenv("W", "234"))
    cols = int(os.getenv("C", "6"))
    h = w * 16 // 9
    setup(w, 0)
    data()
    fs = list(map(int, sys.argv[1:])) or [(s["start"] + s["end"]) // 2 for s in shots]
    im = Image.new("RGB", (cols * w, ((len(fs) + cols - 1) // cols) * h))
    for i, f in enumerate(fs):
        print(f, cut[f]["id"], "".join(drawlist(f, lenses[f])), flush=True)
        im.paste(render(f), (w * (i % cols), h * (i // cols)))
    im.save("out/part14/comparisons/" + os.getenv("L", "board") + ".jpg", quality=96)
