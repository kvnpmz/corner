from business import *
from sound import dump
from pathlib import Path
def setup(w,aa):
    global screen,cast,world,focus
    lights()
    screen=Screen(w,w*16//9,aa)
    focus=Focus(screen)
    world=build()
    cast=loadcast();bind(cast)
def data():
    global curves,lenses
    curves={w:np.stack([motion(w,f) for f in range(N)])for w in order if w!='D'}
    lenses=[lens(f,s)for f,s in enumerate(cut)]
def rows_at(f):return {w:c[f]for w,c in curves.items()}
def person(b,w,f):return figure(b,w,f,rows_at(f),cast[w])
def lens(f,s):
    r=rows_at(f);k=s['id'];u=(f-s['start'])/s['duration']
    G,M,Y,Q,W=[eye(r[x])for x in 'GMYQW']
    def view(P,T,width):
        P,T=A(P),A(T)
        return P,T,float(np.degrees(2*np.arctan(width/.5625/2/np.linalg.norm(P-T))))
    def close(p,d,w,y=-.052):return view(p+A(d),p+[0,y,0],w)
    if k in ['alarm','hair','spins','brass','night','blank','bid','tip','polite','secret']:
        R=rot(0,turn(f));G,M=R.T@G,R.T@M
        def aboard(P,T,w):return view(R@P,R@T,w)
        if k=='alarm':
            v=ease(f,3,36)
            T=mix(M,(G+M)*.5,v)+[.015*(1-v),-.01,.042+.065*v]
            return aboard(T+[.025,.73,.196],T,.261+.394*v)
        if k=='hair':
            T=G+[.069,-.01,.061];return aboard(T+[.189,.666,.256],T,.481-u*.066)
        if k=='spins':
            T=M+[-.061,0,.081];return aboard(T+[-.276,.586,.27],T,.433)
        if k=='brass':
            T=G+[.018,-.051,.055]
            return aboard(T+[.406,.258,.319],T,.413-.054*u)
        if k=='night':
            T=M+[-.062,-.065,.057];return aboard(T+[-.328,.649,.543],T,.442)
        if k=='blank':
            T=G+[.123,-.088,.045];return aboard(T+[.412,.474,.683],T,.618-.125*u)
        if k=='tip':
            v=window(f,485,506,531,547)
            T=M+[.042,-.124-.107*v,.063+.062*v]
            return aboard(T+[.17,.213,.83],T,.448-.049*v)
        if k=='polite':
            T=M+[0,-.098,.024];return aboard(T+[.23,.052,.818],T,.474-.094*u)
        T=(G+M)*.5+[0,-.167,0]
        return aboard(T+[.055,.153,1.461],T,.985 if k=='bid' else .919)
    if k=='round':return view([-3.57,1.742,.099],[0,1.06,0],3.796)
    if k in ['breakfast','order','point','purr']:
        return close(Y,[.054,.203,-.91],dict(breakfast=.515,order=.685,point=.475,purr=.402)[k]-.037*u,-.143 if k=='order' else -.099)
    if k=='brake':return view([.323,3.28,3.47],[0,1.12,0],3.65)
    if k=='elastic':return close(G,[1.138,.303,.173],1.018-.193*u,-.189)
    if k=='peel':return view([.028,2.647,3.483],[0,1.244,0],3.231)
    if k in ['cant','promise','discovery']:
        return close(G,[.921,.108,.461],dict(cant=.551,promise=.38,discovery=.996)[k]-.051*u,-.238 if k=='discovery' else -.091)
    if k in ['why','inside']:return close(M,[-.913,.073,.422],.513-.077*u if k=='why' else .409,-.077)
    if k=='approach':return view([0,2.918,3.162],[0,1.36,-.45],3.46-1.31*u)
    if k=='nest':return view([0,1.725,1.411],[0,1.461,-.553],1.432-.345*ease(f,1323,1361))
    if k=='study':return close(W,[.297,-.22,.938],.657-.118*u,-.294+.093*u)
    if k=='thirds':return view([.035,2.619,.172],[0,1.105,-.285],1.21-.53*ease(f,1448,1479))
    if k=='cheer':return view([.25,1.622,1.12],[2.641,1.47,.02],2.643)
    if k=='voice':return close(G,[.353,.06,.883],.484,-.102)
    if k=='reach':return view([.327,1.863,1.266],mix([-.116,1.064,2.49],[-.153,1.347,2.232],ease(f,1534,1565)),1.296-.214*u)
    if k=='return':return view([1.282,1.643,1.641],mix([-.181,1.382,1.943],Q,.89*ease(f,1603,1643)),1.224-.686*ease(f,1603,1643))
    return view([-.067,1.419,-2.681],mix([-.227,1.241,2.49],[-.223,1.266,2.49],u),1.011-.159*u)
def drawlist(f,cam):
    return list(cut[f]['visible'])
def render(f,custom=None,hide=''):
    b=Batch();r=rows_at(f);cam=lenses[f] if custom is None else custom
    pos,aim,fov=cam
    active=[w for w in drawlist(f,cam)if w not in hide]
    if custom is not None:active=[w for w in ('MG' if f<1534 else 'GQY') if w not in hide]
    pr=stage.pr
    pr['breeze'].value=f*.053
    pr['phase'].value=(.128-.005*f if f<71 else -.227)
    pr['interior'].value=0
    for w in active:person(b,w,f)
    if cut[f]['id']=='reach' and custom is None:
        disk(b,A([0,.157,0]),1.904,.168,ox);disk(b,A([0,.311,0]),1.91,.011,brass,7)
    if custom is not None or cut[f]['id'] not in ['cheer','return','reach','study','breakfast','point','order','purr','voice']:bed(b,f)
    props(b,f,r,active)
    pr['feet'].value=([[*pt,.219] for w in active for pt in footprints(w,f,r[w])]+[[0]*4]*40)[:40]
    stage.ctx.enable(stage.gl.DEPTH_TEST)
    shadow.cast([b],aim)
    screen.start()
    camera(pos,aim,fov)
    world.draw()
    depth=np.linalg.norm(aim-pos)
    if depth<2.53:focus.soften(.003+.005*ease(2.53-depth,0,1.78))
    b.draw()
    pic=screen.read();b.release()
    return pic
def owners(f):
    return dict(glasses='G' if f<1606 else 'shared' if f<=1609 else 'Q',pockets="mattress" if f<881 else "G" if f<926 else "GM" if f<1394 else "lowering" if f<1428 else "ticking",turn=turn(f))
def log():
    dump(
        "part13/cameras.json",
        dict(
            columns="shot x y z aimX aimY aimZ vFov".split(),
            frames=[[s["id"], *np.r_[p, a, v].round(6)] for s, (p, a, v) in zip(cut, lenses)],
        ),
    )
    dump(
        "part13/animation.json",
        dict(
            columns=columns,
            actors={k: np.round(v, 7).tolist() for k, v in curves.items()},
            inventory=[owners(f) for f in range(N)],
            corners=[np.round(corners(f)@bedR(f).T,6).tolist() for f in range(N)],
            glasses=[np.round(np.r_[p,R.ravel()],6).tolist() for f in range(N) for p,R in [specs(f,rows_at(f))]],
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
    im.save("out/part13/comparisons/" + os.getenv("L", "board") + ".jpg", quality=96)
