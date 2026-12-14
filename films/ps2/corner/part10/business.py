from acting import *
from villa import *
def owners(f):
    return dict(bag="M",bagSingles=2,single="D",double="G",bouquet="D",receipt="M",ring="trunk",navy="trunk")

def positions(f,rows):
    def tr(w,p):
        r=rows[w]
        return r[:3]+rot(*r[3:6])@p
    sit=rows['M'][18]
    lift=.074*(ease(f,a["almost"]+7,a["reply"]+6)-ease(f,a["rise"]+11,rise+18))
    return (tr("D",[.114,-.349,.324]),tr("M",[.131,-.511+.013*sin(f*.103)+.169*sit,.265+.025*sit]),
            tr("G",[.047,-.426+lift+.088*rows["G"][18],.329]),tr("D",[-.219,-.425+.022*sin(f*.045),.374]))
def single(b, P):
    a = np.linspace(-pi, pi, 23)
    q = []
    for y, r in [
        (-0.044, 0),
        (-0.043, 0.059),
        (-0.028, 0.071),
        (0.016, 0.071),
        (0.037, 0.062),
        (0.044, 0.031),
        (0.052, 0),
    ]:
        rad = r * (1 + 0.058 * np.cos(7 * a + y * 40))
        q.append(np.stack([rad * np.sin(a), y + 0.004 * np.cos(5 * a + 34 * y), rad * np.cos(a)], 1))
    b.grid(A(q) + P, [1.19] * 3, "singlePaper")


def bouquet(b, P):
    spray(b, P + [0, 0.134, 0], 0.124, 774, 9, True)
    tube(b, [P - [0, 0.097, 0], P + [0, 0.107, 0]], 0.022, ivory, "silk", res=7)
    for s in [-1, 1]:
        tube(
            b,
            [P + [0, 0.068, 0], P + [s * 0.063, 0.034, -0.023], P + [s * 0.03, -0.123, -0.031]],
            0.012,
            rose,
            "silk",
            res=5,
        )


def props(b, f, rows, show):
    parcel, bag, double, posy = positions(f, rows)
    if "M" in show:
        sack(b, bag, 0)
    if "D" in show:
        bouquet(b, posy)
    if set(show) & set(owners(f)["single"]):
        single(b, parcel)
    if "G" in show:
        burger(b, double, True, True, 0.44)


def elbow(S, W, s, R, dist=0.302):
    line = unit(W - S)
    pole = R @ [s * 0.37, -0.77, -0.79]
    h = np.sqrt(max(0.0004, dist**2 - (np.linalg.norm(W - S) * 0.5) ** 2))
    return (S + W) * 0.5 + unit(pole - line * (pole @ line)) * h


def arms(b, w, f, row, rows):
    R = rot(*row[3:6])
    H = row[:3]
    tr = lambda p: H + R @ p
    c = skin[w]
    parcel, bag, double, posy = positions(f, rows)
    result=[]
    female=w in women
    for s in (-1,1):
        S=tr([(0.158 if female else 0.204 if w in "XJ" else 0.19)*s,-.163,-.019])
        W=tr([s*(.208 if female else .234),-.678,.076+.023*sin(f*.06+ord(w))*s])
        handR=R@rot(171,77*s)
        custom=False
        style="loose"
        sit=row[18]
        W=mix(W,tr([s*.146,-.412,.305]),sit)
        W+=R@[0,.061*row[19],(.071 if w in "MG" and a["denim"]<f<a["row"]+10 else .166)*s*row[19]*sin(pi*row[20])]
        handR=R@rot(171-61*sit,s*77*(1-sit))
        if w=='M' and s==-1:
            q=pulse(f,a['notes']+18,18)+pulse(f,a['rehearse']+16,20)
            show=ease(f,a["what"]+14,a['chair']+13)-ease(f,a['eyes']+12,a['sister'])
            W=mix(W,tr([-.158,-.326,.238]),q)
            W=mix(W,A([.99,.972,14.863]),show)
            handR=R@rot(171-165*q-55*sit,-77+65*q,-28*q)
            if show:
                handR=rot(171-81*show,-77+14*show,-34*show)
                style="wave"
        if w=='G' and s==1:
            W=mix(W,tr([.064,-.38,.265]),sit)
            q=pulse(f,a['answer']+19,23)+pulse(f,a['advice']+27,15)
            W=mix(W,tr([.228,-.406,.273]),q)
            handR=R@rot(171-83*q-61*sit,77-38*q-60*sit,29*q)
        if w=='B':
            q=(ease(f,a['sister']-9,a['sister']+15)-ease(f,a['save']+4,back+16)) if s==1 else 0
            W=mix(tr([.23*s,-.567,.201]),tr([s*.31,-.282,.308]),q)
            handR=R@rot(150-105*q,s*38,36*q)
        if w=='P':
            if s==1:
                W=tr([.15,-.366,.275])
                handR=R@rot(95,-28,46)
                Q=R@rot(-34,0,12)
                book=W+R@[-.057,.041,.054]
                box(b,book,[.075,.088,.019],oak,"wood",R=Q)
                for dy,dx,dy2 in [(.003,.004,.041),(.015,.024,.004)]:
                    box(b,book+Q@[0,dy,.02],[dx,dy2,.0013],brass,m=7,R=Q)
                style="grip"
            else:
                q=ease(f,a['rise']+2,rise-3)-ease(f,rise+14,rise+55)
                W=tr([-.268,-.476+.53*q,.276])
                handR=R@rot(98-90*q,-34,29*q)
                style="wave"
        if w=='S' and s==1 and f<89:
            q=1-ease(f,50,89)
            W=mix(W,A([2.65+.058*sin(.134*f),1.016,9.129+.016*sin(.61*f)]),q)
            handR=rot(-133,18,17)
            style="grip"
            if f<58:tube(b,[W+[.035,-.091,-.052],W+[-.049,.052,-.068]],.006,brass,res=6)
        if w in 'KONCJEVI' and s==1:
            W=tr([.161,-.381+.055*sin(f*.044+ord(w)),.283])
            handR=R@rot(61,32,28)
            style="grip"
            Q=R@rot(-21+12*sin(.062*f+ord(w)),9,11)
            card=W+R@[-.049,.048,.057]
            box(b,card,[.069,.093,.003],ivory,"twill",R=Q)
            for dy in [-.028,0,.033]:box(b,card+Q@[0,dy,.004],[.04,.003,.001],brass,R=Q)
        if w=='M' and s==1:
            W=grip(b,bag,1,c);custom=True
        if w=='G' and s==-1:
            W=support(b,double-[0,.053,0],c);custom=True
        if w=='D':
            W=grip(b,posy,1,c,.016,.018) if s==-1 else parcel_hand(b,parcel,-1,c,0)
            custom=True
        E = elbow(S, W, s, R, 0.278 if female else 0.3)
        if female:
            ball(b, S, [0.057, 0.058, 0.055], c, "hide", res=8)
            tube(
                b,
                [S, E * 0.57 + S * 0.43, E, E * 0.78 + W * 0.22, W],
                [0.054, 0.048, 0.04, 0.042, 0.028],
                c,
                "hide",
                res=9,
            )
            if w == "D":
                tube(b, [W * 0.88 + E * 0.12, W * 0.84 + E * 0.16], 0.034, gold, m=7, res=9)
            if not custom:
                hand(b, W, handR, c, style, s)
        else:
            sleeve(b, w, S, E, W, handR, s, "custom" if custom else style)
        result.append([S, E, W])
    return A(result)


def footprints(w,f,r):
    x,z,d,v,ph=ground(w,f)
    if w in seats and f>=paths[w][-1][0]:
        x,z=seats[w]
        return A([[x+.119*s,0,z+.42+.028*s] for s in (-1,1)])
    Q=rot(0,d if v else r[4])
    goal=[]
    for i,s in enumerate((-1,1)):
        F=A([x,0,z],float)
        if v:
            # One planted shoe per stride. Interpolate the other between fixed landing sites.
            for (t,X,Z),(u,U,V) in zip(paths[w],paths[w][1:]):
                if t<=f<u:break
            n=max(1,round(np.hypot(U-X,V-Z)/.49))
            j=int((ph-i)//2)*2+i
            h=ph-j
            g=mix(max(0,j-.5),min(n,j+1.5),ease(h,0,1))/n
            F=mix([X,0,Z],[U,0,V],g)
            F[1]=.093*sin(pi*min(1,h))**2
        if w=="D" and s==1:F[1]+=.079*(pulse(f,a['ache']+34,16)+pulse(f,offer-14,11))
        goal.append(F+Q@[s*.112,0,.031*s])
    return A(goal)
def figure(b, w, f, rows, actor):
    r = rows[w]
    strategy=registry.lookup(w)
    if strategy:
        state=strategy.pose(r,f)
        state.feet=footprints(w,f,r)
        state.baseR=rot(0,r[4])
        strategy.build(b,actor,state)
        strategy.dress(b,actor,state)
        return
    H = r[:3]
    R = rot(*r[3:6])
    Q = rot(*r[6:9])
    jaw, fric, rnd, wide, sm, bl, br, gx, gy = r[9:18]
    head = H + R @ [0, 0.027, 0]
    actor.head(b, head, Q, jaw, sm, bl, br, (gx, gy), fric, 0.005 * sin(f * 0.072), rnd, wide)
    coiffure(b, w, head, Q)
    if w in women:
        dress(b,w,H,R,f*.082+ord(w),r[18],footprints(w,f,r))
    else:upper(b, w, H, R, f * 0.082 + ord(w))
    if w not in women:
        legs(b, w, H, rot(0,0 if w in seats and f>=paths[w][-1][0] else r[4]), footprints(w, f, r),r[18],R)
    return arms(b, w, f, r, rows)
