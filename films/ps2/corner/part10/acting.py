from company import *
from motion import anchored
from functools import lru_cache
import os
carry=json.load(open("part10/reference/continuity.json"))
provisional=os.getenv("ROUGH")=="1"
B=json.load(open("part10/storyboard/initial.json" if provisional else "part10/shots.json"))
N=B['frames']
shots=B['shots']
start={s['id']:s['start'] for s in shots}
cut=[s for s in shots for i in range(s['duration'])]
events=[] if provisional else json.load(open("part10/performance.json"))
art={} if provisional or os.getenv("SILENT") else json.load(open("part10/articulation.json"))
T=anchored(events)
columns="x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat travel gait pocket brace".split()
def eye(row):
    return row[:3] + [0, 0.027, 0] + rot(*row[6:9]) @ [0.0019, 0.046, 0.070]


def target(row, point):
    local = rot(*row[6:9]).T @ unit(point - eye(row))
    return np.degrees([np.arctan2(local[0], local[2]), np.arcsin(local[1])]) + [-1.3, -7]


def blink(f,frames):
    return max((pulse(f,i,2.1) for i in frames if abs(f-i)<9),default=0.)

a=start
row=a["row"]; rise=a["stand"]; offer=a["sit"]; back=a["return"]
seats={w:(1.45+.637*i,14.66) for i,w in enumerate("MGXS")}
for i,w in enumerate("KNORLVECJIAF"):
    seats[w]=((-1 if i<8 else 1)*(1.45+.637*(i%4)),14.66-i//4 if i<8 else 12.66)
seats['C']=(-3.361,12.66)
seats["F"]=(1.45,13.66)
seats['I']=(-1.45,12.66)
seats['A']=(-2.087,12.66)
seats['J']=(-2.724,12.66)
seats['E']=(2.087,13.66)
carry['actors']['T']=[-3.45,1.644,7.45,0,45,0,0,45,0]+[0]*9
def routes():
    paths={}
    for w,r in carry["actors"].items():
        x,z=r[0],r[2]
        route=[(0,x,z)]
        if w in 'MG':
            j='MG'.index(w)
            route.extend([(55+7*j,x,z),(a['and']-26,x+.074,9.51-.25*j),(a['denim']+29+6*j,x+.074,9.51-.25*j),
                          (row-87+6*j,-1.037+1.72*j,10.88),(row-56,-.76+1.33*j,13.74),(row-36,-.25+.82*j,15.08),(row+7-j*10,seats[w][0],15.08)])
        elif w in "XS":
            j='XS'.index(w)
            route.extend([(a['and']+27*j,x,z),(a['and']+60+27*j,1.01,10.05),(row-185+6*j,.46,15.18),(row-58+10*j,seats[w][0],15.08)])
        elif w=='P':route.extend([(60,x,z),(136,-.7,7.38),(393,-.48,15.77),(430,-.68,16.47)])
        elif w in 'BD':
            j='BD'.index(w)
            route.extend([(98,x,z),(a['ache']-55,-1.69+.67*j,8.48+.85*j),(a['rise']-50,-1.69+.67*j,8.48+.85*j)])
            if w=='D':
                route.extend([(a['stand'],.14,11.31),(offer-15,.22,15.14),(a["save"]+17,.22,15.14),(back+22,.469,16.117)])
            else:route.extend([(a['stand']+39,-.586,11.14),(a['sister']+6,-.416,14.87),(a["save"]+11,-.416,14.87),(back+21,-.235,15.86)])
        elif w=='T':
            route.extend([(a['uniform']-110,x,z),(a['uniform']-40,-.89,10.027),(a['uniform']+2,-.813,11.302),(a['school']+18,-.29,10.85),(a['rules']+105,-.29,10.85),(row+59,-1.72,10.0),
                          (back-66,-1.72,10.0),(back+16,.042,14.28),(a["yeah"]+21,.042,14.28),(N,-.62,13.14)])
        else:
            X,Z=seats[w]
            if w=='L':route.extend([(11,x,z),(65,2.29,8.05),(136,.56,9.72)])
            elif w=='V':route.extend([(2,x,z),(83,-1.62,6.42)])
            else:route.append((dict(A=186,F=222,C=126,J=204,E=224,I=257,O=132,R=77,K=161,N=207)[w],x,z))
            def to(u,v):
                t,p,q=route[-1]
                route.append((t+max(1,round(np.hypot(u-p,v-q)*29)),u,v))
            if w in 'CJIE':
                to(1.33,7.35)
                to(1.23,9.98)
            if w=='C':
                # Round the cane row before crossing. Keep Marv's gesture clear.
                to(.894,10.223)
                to(.752,11.44)
                to(-.795,11.48)
            if w in 'AF':
                to(-2.87,6.11)
                to(-2.93,9.98)
            if z<10 and w!="C":to(.82*np.sign(X),10.02)
            to(.79*np.sign(X),Z+.54)
            to(X,Z+.42)
        paths[w]=route
    return paths
paths=routes()
def ground(w,f):
    path=paths[w]
    for (t,x,z),(u,X,Z) in zip(path,path[1:]):
        if t<=f<u:
            if x==X and z==Z:return x,z,0,0,0
            frac=(f-t)/(u-t)
            dist=np.hypot(X-x,Z-z)
            beats=max(1,round(dist/.49))
            ph=frac*beats
            env=min(1.,ph*2,(beats-ph)*2)
            return x+frac*(X-x),z+frac*(Z-z),float(np.degrees(np.arctan2(X-x,Z-z))),env,ph
    return *path[-1][1:],0,0,0

def seated(w,f):
    if w not in seats:return 0.
    down={'G':row+8,'M':row+15,'X':row-43,'S':row-24}.get(w,paths[w][-1][0]+9)
    j=ord(w)%9
    return ease(f,down,down+28)-ease(f,rise-3+j,rise+22+j)+ease(f,back-6+j,back+24+j)

def gesture(w,f):
    # Independent head and body tracks. (frame, body yaw, head yaw, pitch, smile, brow, roll)
    if w=='M':return [
        (0,22,20,1,.31,0,2),(50,4,0,3,.18,.1,1),(a['stride']+8,15,37,5,.23,.17,3),
        (a['stride']+31,23,56,-2,.14,.56,6),(a['answer'],15,46,2,.07,.29,3),
        (a['study'],7,15,4,.28,.13,1),(a['study']+30,9,24,-3,.41,.38,-2),
        (a['study']+58,16,43,3,.21,.23,3),(a['and'],22,55,-1,.21,.38,5),
        (a['notes']+9,27,61,6,.06,.54,1),(a['notes']+26,26,53,-3,.16,.3,4),
        (a['ache']+8,-21,-65,4,.38,.16,-2),(a['read']-7,-39,-82,0,.61,.41,4),
        (a['read']+13,-13,-23,14,.19,.02,3),(a['advice']-17,19,51,-1,.075,.39,6),
        (a['uniform'],12,36,3,.12,.17,2),(a['school']+18,0,3,-4,.04,.5,1),(row-115,2,6,0,.12,.21,2),
        (row-18,55,43,8,.28,.1,1),(row+14,6,5,16,.22,.07,1),
        (a['almost'],13,44,3,.32,.4,3),(rise,0,-12,0,.19,.09,0),
        (a['rehearse']-7,-26,-54,2,.19,.21,1),(a['rehearse']+16,-30,-52,9,.08,.28,-2),
        (a['procession'],-45,-85,0,.32,.4,3),(a['notice']-4,-35,-67,-1,.54,.27,4),
        (a['notice']+11,-28,-57,29,.19,.07,1),(offer-1,-31,-64,21,.11,.44,1),
        (offer+10,-38,-66,4,.19,.35,1),(offer+28,-45,-69,10,.31,.3,6),
        (a['what'],-43,-69,0,.36,.33,4),(a['chair'],-54,-86,18,.15,.13,2),
        (a['offer']-8,-51,-69,-2,.16,.44,2),(a['was']+12,-46,-62,5,.25,.13,4),
        (a['eyes']-18,-43,-71,-1,.22,.37,4),(a['eyes']+12,-42,-70,3,.33,.13,6),
        (a['save']+14,-45,-72,2,.41,.26,5),(back+14,-21,-38,0,.75,.3,4),
        (a['taken'],-44,-91,3,.08,.51,1),(a['yeah']+12,-40,-82,4,.17,.19,2),
        (a['question']+16,3,13,1,.25,.13,2),(a['hope']-5,24,58,3,.11,.38,3),
        (a['hope']+6,21,48,1,.13,.4,5),(a['hope']+22,-9,-26,-12,.34,.34,4),
        (a['hope']+36,-17,-34,-10,.12,.2,5),(N-32,-19,-36,-13,.34,.27,4),(N,-18,-32,-11,.86,.12,7)]
    if w=='G':return [
        (0,7,14,0,.625,.13,2),(14,7,15,0,.77,.13,3),(33,8,17,-2,.28,.41,2),
        (52,7,10,1,.035,.32,1),(a['stride']+19,3,13,0,.05,.22,1),
        (a['answer']-4,-6,-13,4,.085,.12,1),(a['answer']+10,-23,-43,3,.035,.04,4),
        (a['answer']+34,-5,9,1,.04,.14,2),(a['and']-26,9,24,1,.08,.21,1),
        (a['and']+3,-19,-43,2,.05,.35,-2),(a['and']+13,-31,-54,1,.03,.77,4),
        (a['read'],-29,-57,4,.075,.17,2),(a['advice']-12,-19,-31,6,.41,.1,3),
        (a['advice']+12,-11,-4,1,.08,.15,1),(a['advice']+31,-26,-46,3,.12,.31,4),
        (a['school'],-21,-53,3,.15,.28,3),(a['saturday']-9,-21,-31,-1,.03,.09,-2),
        (a['saturday']+15,-17,-26,1,.04,.36,3),(a['denim']+4,-13,-29,32,.03,.1,3),
        (a['rules'],-14,-29,-1,.06,.2,3),(row-90,5,0,1,.08,.14,1),
        (row-37,62,69,2,.08,.25,3),(row+9,9,14,16,.13,.06,0),
        (a['almost']-8,6,8,13,.1,.12,1),(a['almost']+12,14,39,4,.17,.28,1),
        (a['almost']+27,24,69,-2,.34,.33,3),(a['rise']+5,22,70,-1,.19,.46,3),
        (rise-6,4,5,0,.07,.24,1),(rise+22,-12,-36,3,.035,.17,1),
        (a['procession'],-48,-97,-1,.06,.1,2),(offer,-21,-51,3,.13,.08,1),
        (a['eyes'],0,-10,2,.19,.16,2),(back,4,8,-2,.24,.1,1),
        (a['yeah'],-2,-15,-2,.17,.13,1),(a['question']-5,-9,-21,4,.2,.26,1),
        (a['question']+12,-21,-58,2,.06,.38,4),(a['question']+28,-22,-69,0,.11,.57,6),
        (a['hope']+13,-28,-68,2,.23,.22,3),(N,-12,-31,-3,.49,.21,4)]
    if w=='D':return [
        (0,118,115,0,.44,.3,3),(21,102,83,-8,.29,.71,2),(103,6,5,3,.38,.11,2),
        (a['ache']-53,21,-24,8,.4,.1,1),(a['ache']-6,39,61,16,.15,.14,-4),
        (a['ache']+13,42,66,2,.25,.23,1),(a['ache']+27,47,63,0,.79,.33,5),
        (a['ache']+43,36,44,9,.26,.08,-3),(a['advice'],-47,-84,5,.38,.26,3),
        (rise-72,12,10,0,.46,.17,1),(rise,4,4,2,.52,.33,3),
        (a['procession']+8,4,8,0,.47,.16,2),(offer-19,34,49,9,.14,.13,-3),
        (offer+11,58,81,-3,.37,.31,4),(a['what']-6,47,66,-2,.11,.39,1),
        (a['what']+17,54,76,2,.22,.71,6),(a['chair']+13,66,97,26,.1,.24,2),
        (a['offer']+18,54,74,-1,.13,.26,3),(a['eyes']+3,61,92,16,.12,.12,2),
        (a['eyes']+20,59,76,-2,.14,.47,1),(a['eyes']+33,58,73,-1,.18,.32,4),
        (a['eyes']+48,57,79,2,.85,.25,6),(a['sister']+2,29,43,3,.74,.19,2),
        (a['sister']+21,-21,-95,1,.32,.14,-2),(a['save']+9,37,76,-1,.49,.4,3),
        (a['save']+29,45,78,2,.62,.22,5),(back+11,-8,-4,3,.53,.2,1),
        (back+43,-78,-99,12,.54,.12,3),(N,-94,-114,2,.65,.25,4)]
    if w=='X':return [(0,177,192,0,.072,.23,2),(43,178,194,-1,.09,.19,1),(87,169,134,9,.23,.22,1),
        (a['and'],119,106,5,.27,.11,2),(a['read'],4,5,1,.2,.2,2),(row-115,64,78,4,.23,.1,2),
        (row-42,2,17,14,.19,.13,1),(row+12,16,41,2,.31,.21,1),(a['almost']-12,-3,-9,6,.17,.19,1),
        (a['almost']+11,-17,-39,3,.14,.12,0),(a['almost']+31,-29,-79,-2,.09,.32,2),
        (a['rise']+5,-28,-82,-4,.14,.22,3),(rise-1,-15,-31,1,.06,.36,1),
        (a['procession'],-49,-95,3,.18,.11,2),(offer+33,-12,-18,0,.14,.1,1),(back,5,16,3,.13,.15,3),(N,-9,-25,-7,.16,.12,1)]
    if w=='T':return [(0,10,0,1,.13,.2,2),(a['uniform']-57,53,64,0,.25,.13,3),
        (a['school']-7,124,141,5,.05,.41,3),(a['school']+13,138,143,10,.01,.58,2),
        (a['saturday'],138,144,-4,.32,.57,-4),(a['denim'],144,153,6,.05,.13,1),
        (a['rules']-6,137,149,7,.14,.04,4),(a['rules']+9,136,135,-6,.12,.72,6),
        (a['rules']+29,128,121,3,.17,.34,2),(a['rules']+48,120,139,-2,.38,.31,1),
        (a['rules']+68,122,146,-7,1.62,.4,-6),(row-1,125,146,-6,1.31,.21,-3),(row+47,0,3,2,.89,.23,2),
        (back-51,18,23,0,.23,.24,3),(back+23,48,57,17,.03,.26,1),
        (a['taken']+5,49,57,19,.04,.18,2),(a['taken']+16,51,61,-2,.23,.85,4),
        (a['yeah']+9,54,69,1,.51,.63,1),(a['question'],88,76,3,.34,.28,1),(N,199,192,4,.2,.13,2)]
poses={w:gesture(w,0) for w in "MGDXT"}
@lru_cache(None)
def movement(w,f):
    x,z,d,v,ph=ground(w,f)
    j=ord(w)
    r=carry['actors'][w]
    u=sin(f*.097+j);b=sin(f*.064+j*1.53)
    seat=seated(w,f)
    bend=sin(pi*seat)
    lean=11*bend
    y=heights[w]+.003*b
    shift=.008*sin(f*.043+j)
    pocket=brace=0.
    bl=blink(f,range(83+j%59,N,117+j%52))
    gx=4*u;gy=-7
    if w in poses:
        by,yaw,pitch,sm,br,roll=keys(f,poses[w])
        if w in 'MG' and a['school']+45<f<row-26:
            by=mix(by,4+62*ease(f,row-77,row-32),ease(f,a['school']+45,a['school']+70)*(1-ease(f,row-47,row-26)))
        if w=='G':
            bl=blink(f,[37,58,a['answer']+2,a['and']-11,a['advice']+5,a['denim']-6,row+9,rise-7,a['question']+1,N-35])
            gy-=11*pulse(f,a['denim'],14)
        if w=='M':
            bl=blink(f,[46,a['stride']+34,a['study']+35,a['notes']-6,a['read']+9,a['uniform'],row+7,rise+13,
                        a['rehearse']+15,offer-9,a['chair']-12,a['offer']+6,a['eyes']+27,back+5,a['hope']+13,N-25])
            lean+=6*pulse(f,offer+21,13)
            gy-=13*pulse(f,a['notice']+15,10)+11*pulse(f,a['chair']+4,18)
            if v: y+=.21*(cycle(w,ph*16)[0,1]-.76)
        if w=='D':
            bl=blink(f,[53,a['ache']+40,offer-15,a['chair']-2,a['eyes']+35,a['sister']+16,back-6])
            ache=pulse(f,a['ache']+8,15)+pulse(f,offer-14,10)
            shift+=.067*ache
            roll-=6*ache
            lean+=4*ache
            gy-=8*pulse(f,a['chair']+18,18)+9*pulse(f,a['eyes']+2,11)
        if w=='X':
            bl=blink(f,[52,279,430,row-7,a['almost']+8,rise-3,offer,back])
            bl-=.34*pulse(f,a['reply']+13,20)
        if w=="T":
            bl=max(blink(f,[a['school']-1,a['rules']+52,a["taken"]-1]),ease(f,a["rules"]-7,a["rules"]+1)-ease(f,a["rules"]+6,a["rules"]+12))
            pocket=ease(f,a['school']-36,a['school']+9)
            brace=ease(f,back+7,a['taken']-7)-ease(f,a['taken']+13,a['yeah']+14)
            lean=32*brace+6*pulse(f,a['school']+13,11)
            y-=.053*brace
            gy-=8*pulse(f,a['taken'],12)
    else:
        by=r[4] if not v else d
        if w=='P':by=180 if f>410 else by
        if w=='B':by=82-80*ease(f,98,195)+38*ease(f,a['eyes'],a['sister']+6)-48*ease(f,back,back+30)
        if w in seats and f>=paths[w][-1][0]:
            by=(j%11-5)*1.6-(40+8*b)*(ease(f,rise+4+j%15,rise+48+j%29)-ease(f,offer+19+j%44,a['sister']))
        if w=='L':y+=.062*(ease(f,4,19)-ease(f,55,89))
        if w=='S' and f<row-48:
            lean=17*(1-ease(f,49,86));by=181+99*ease(f,302,355)+75*ease(f,391,428)+91*ease(f,645,688)-82*ease(f,763,794)
        yaw=by+10*u+7*b
        pitch=3*b+lean
        sm=.38+.21*u;br=.17+.08*b;roll=2+2*u
        if w=='S':
            yaw-=43*seat*(.5+.5*b)
            pitch+=15*(1-ease(f,47,85))
        if w=='B':
            yaw+=33*pulse(f,a["sister"]+22,22)
            sm+=.32*pulse(f,a['sister']+13,20)
        if w=='P':
            pitch+=20*(1-ease(f,a["rise"]-10,a["rise"]+11))
            br+=.44*pulse(f,a['rise']+18,16)
    if w in seats and f>=paths[w][-1][0]:
        x,z=seats[w]
        z+=.42-.38*seat+.043*bend
        y+=(1.218-heights[w])*seat
        if bend>.001:
            sample=clip("M","StandUp" if rise-6<=f<rise+40 else "SitDown",int(30*seat))
            lean+=bend*abs(sample[0,2]-sample[1,2])*32
    # Collar follows the forward arc of the spine above the seated hip.
    F=rot(0,by)
    x,y,z=A([x,y,z])+F@[shift+.023*sin(pi*ph)*v, -.612*(1-cos(radians(lean)))-.029*sin(ph*pi)**2*v,.612*sin(radians(lean))]
    jaw,fr,rnd,wide=art[w][f] if w in art else [0]*4
    if w=='G' and a['almost']<=f<a['rise']:
        rnd+=.4*pulse(f,a['reply']-7,9)
        wide+=.23*pulse(f,a['reply']-7,9)
    if w in 'GX':
        jaw+=.14*pulse(f,a["reply"]+16,10) if w=='X' else 0
    if w not in "MGXTDSBP":jaw=ease(f,60,78)*.22*max(0,sin(f*.35+j))*(1-ease(f,300,600))
    out=A([x,y,z,lean,by+1.23*b+4*cos(pi*ph)*v,.69*b+1.8*v*sin(pi*ph),pitch+u*.88+1.7*jaw,yaw+b*1.44,roll+.61*b,jaw,fr,rnd,wide,sm,bl,br,gx,gy,seat,v,ph,pocket,brace],float)
    if w!='T':
        weight=ease(f,0,9 if w in 'LV' else 25)
        for i in [*range(9),*range(13,18)]:
            if i in (4,7):
                orig=r[i]+360*round((out[i]-r[i])/360)
            else:orig=r[i]
            out[i]=orig+(out[i]-orig)*weight
    return out

def motion(w,f):
    r=movement(w,f).copy()
    def fix(other,lo,hi,exact=False):
        if not lo<=f<=hi:return
        g=target(r,eye(movement(other,f)))
        if not exact:g=np.clip(g,[-16,-19],[16,5])
        weight=ease(f,lo,lo+6)*(1-ease(f,hi-6,hi))
        r[16:18]=mix(r[16:18],g,weight)
    if w in 'GX':
        for lo,hi in [(-8,37),(a['almost']+22,a['rise']+7)]:fix('X' if w=='G' else 'G',lo,hi,True)
    if w=='M':
        for lo,hi in [(a['stride'],a['answer']+18),(a["study"],a["ache"]),(a["advice"]-28,a["school"]),(a['question']+18,a['hope']+12)]:fix('G',lo,hi)
        for lo,hi in [(a['ache']+2,a['read']+8),(offer+1,a['chair']-10),(a['offer']-9,back),(a['hope']+15,N+10)]:fix('D',lo,hi)
        fix('T',a['taken']-16,a['question'])
    if w=='G':
        for lo,hi in [(a['answer'],a['answer']+32),(a['and']-4,a['read']),(a['advice']+12,a['school']),(a['question'],N)]:fix('M',lo,hi)
        fix('T',a['school']+12,a['denim']-12)
    if w=='D':
        for lo,hi in [(a['ache']+5,a['ache']+37),(offer+5,a['chair']),(a['offer'],a['eyes']-7),(a['eyes']+9,a['sister']),(a['save']-3,back)]:fix('M',lo,hi)
    if w=='T':
        fix('G',a['school']-18,row-17)
        fix('M',a['taken']+7,a['question'])
    return r
