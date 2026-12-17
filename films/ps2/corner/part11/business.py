from acting import *
from villa import *
def owners(f):
    return dict(bag="M",bagSingles=2,single="D",double="G" if f<touch else "GX" if f<release else "X",load="G" if f<load else "X",bouquet="D",receipt="M",ring="trunk",navy="trunk")

def positions(f,rows):
    def tr(w,p):
        r=rows[w]
        return r[:3]+rot(*r[3:6])@p
    current=(tr("D",[.114,-.349,.324]),tr("M",[.131,-.342+.006*sin(f*.103),.29]),
            parcel(f),tr("D",[-.219,-.425+.018*sin(f*.045),.374]))
    return tuple(mix(A(init),new,ease(f,0,15)) if i!=2 else new for i,(init,new) in enumerate(zip(carry["food"],current)))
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
    if set(show)&set(owners(f)["double"]):
        burger(b, double, True, True, 0.44)


def elbow(S, W, s, R, dist=0.302):
    line = unit(W - S)
    pole = R @ [s * 0.37, -0.77, -0.79]
    h = np.sqrt(max(0.0004, dist**2 - (np.linalg.norm(W - S) * 0.5) ** 2))
    return (S + W) * 0.5 + unit(pole - line * (pole @ line)) * h


def arms(b, w, f, row, rows, shoulder=None):
    R = rot(*row[3:6])
    H = row[:3]
    tr = lambda p: H + R @ p
    c = skin[w]
    parcel, bag, double, posy = positions(f, rows)
    result=[]
    female=w in women
    for s in (-1,1):
        S=tr([(shoulder if shoulder else 0.158 if female else 0.204 if w=="J" else 0.19)*s,-.163,-.019])
        W=tr([s*(.208 if female else .234),-.584,.167+.023*sin(f*.06+ord(w))*s])
        handR=R@rot(171,77*s)
        custom=False
        style="loose"
        if row[18]:
            W=A([seats[w][0]+s*.146,.731,seats[w][1]+.334])
            handR=rot(101,0)
            if s==1 and w in 'GX':
                W[1]-=(.028 if w=='G' else .013)*ease(f,0,20)
        if w=='B':
            W=tr([s*.23,-.52,.23])
            handR=R@rot(151,s*38)
        if w=='W' and s==-1:
            q=wave(f)
            W=mix(W,tr([-.236+.034*sin(.29*f),.059,.119]),q)
            handR=R@rot(101*(1-q),3,18*sin(.29*f)*q)
            style='wave'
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
                W=tr([-.268,-.417+.024*sin(.05*f),.245])
                handR=R@rot(118,-34,29)
        if w in 'KONCJEVI' and s==1:
            W=tr([.161,-.381+.055*sin(f*.044+ord(w)),.283])
            handR=R@rot(61,32,28)
            style="grip"
            Q=R@rot(-21+12*sin(.062*f+ord(w)),9,11)
            card=W+R@[-.049,.048,.057]
            box(b,card,[.069,.093,.003],ivory,"twill",R=Q)
            for dy in [-.028,0,.033]:box(b,card+Q@[0,dy,.004],[.04,.003,.001],brass,R=Q)
        if w=='S' and s==-1 and (end["sidepieces"]-4)+16<f<fin:
            amount=window(f,(end["sidepieces"]-4)+16,t["burger"]-7,y0+11,fin)
            W=mix(W,tr([-.243,-.297,.333]),amount)
            handR=rot(*(amount*row[3:6]))@rot(101+8*amount,-68*amount,1*amount)
            style='loose'
        if w=='M' and s==-1 and t["christmas"]-35<f<(end["sidepieces"]-4)+36:
            amount=window(f,t["christmas"]-35,t["christmas"]-8,(end["sidepieces"]-4)+5,(end["sidepieces"]-4)+36)
            W=mix(W,tr([-.16,-.334,.221]),amount)-[.056*sin(pi*amount),0,0]
            handR=rot(*(amount*row[3:6]))@rot(101-77*amount,-59*amount,-13*amount)
            style='pinch'
        if w=='M' and s==1:
            W=grip(b,bag,1,c);custom=True
        if w=='G' and s==-1:
            origin,loose=gus_palm(f,double)
            W=support(b,origin,c,loose,settle(f));custom=True
        if w=='G' and s==1:
            q=window(f,a['lapel']-9,a['lapel']+15,a['lapel']+20,t['lunch']-16)
            indicate=window(f,t['lunch']-37,t['lunch']-5,t['pickles']+11,t['pickles']+42)
            W=mix(W,tr([.148,-.347,.191]),q)
            W=mix(W,A([2.35,.839,14.934]),indicate)
            handR=rot(*(q*row[3:6]))@rot(101-103*q-32*indicate,19*q,11*q)
            style='touch'
        if w=='X' and s==-1:
            centre,loose=tanner_palm(f,double)
            W=receive(b,centre,c,loose)
            custom=True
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
    if w in seats:
        x,z=seats[w]
        return A([[x+.119*s,0,z+.42+.028*s] for s in (-1,1)])
    return A([[r[0],0,r[2]]+rot(0,r[4])@A([s*.118,0,.057*s]) for s in (-1,1)])

def figure(b, w, f, rows, actor):
    r = rows[w]
    strategy=registry.lookup(w)
    if strategy:
        state=strategy.pose(r,f)
        state.feet=footprints(w,f,r)
        state.baseR=rot(0,r[4])
        state.rows=rows
        state.legsR=rot(0,0 if w in seats else r[4])
        strategy.build(b,actor,state)
        return strategy.dress(b,actor,state)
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
        legs(b, w, H, rot(0,0 if w in seats else r[4]), footprints(w, f, r),r[18],R)
    return arms(b, w, f, r, rows)

def gus_palm(f,P):
    q=ease(f,release-1,release+27)
    lift=window(f,ready-21,ready+4,ready+8,rest)
    knee=mix(A([1.972,.717,14.958]),A([1.979,.909,14.919]),lift)
    origin=mix(P-[0,.053,0],knee+[.091,.041,.011],q)
    origin[1]+=.024*sin(pi*q)-.031*pulse(f,release+5,4)*ease(f,release-1,release+4)
    origin[2]+=.047*sin(pi*q)
    origin[1]-=.017*q+.029*window(f,release-1,release+1,release+5,release+15)
    return origin,ease(f,release-6,release)*(1-q)
def settle(f):
    q=ease(f,release+7,release+28)
    lift=window(f,ready-21,ready+4,ready+8,rest)
    return rot(165*q,-80*q+34*lift,23*lift)
def tanner_palm(f,P):
    close=ease(f,touch-29,touch)
    origin=mix(A([2.458,.79,15.056]),P,close)
    origin[0]+=.053*window(f,touch-23,touch-8,touch-5,touch)
    return origin,1-ease(f,touch,load)
