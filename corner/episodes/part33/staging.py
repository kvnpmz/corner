"""On either end of a phone call."""
from pathlib import Path
import numpy as np
import play, business, look, marv_pistol, blocking, rooms
from directions import when
from ensemble import men, hands
from model import A, Mesh, mix, norm, rx, ry, rz
from blocking import smooth, crew

palette=men

def fit(k,man):
    if k=='G':man.design['hand']='b97049'

def receiver(p):
    r=p['R']['head']
    return p['H']+r@[-.108,-.047,.013],r@rx(-24)@rz(-4)

def phone(m,p):
    at,R=receiver(p)
    with m.at(at,R):
        for x,w,h,d,c in [(0,.014,.169,.082,'252233'),(-.004,.009,.163,.077,'243940'),
                           (-.008,.004,.156,.071,'32505a')]:
            m.box([x,0,0],[w,h,d],c,'metal',7,61)
        m.box([-.011,.052,.017],[.004,.043,.031],'101620','metal',8,61)
        for y in (.044,.061):
            m.tube([[-.011,y,.018],[-.016,y,.018]],.007,'78959c','metal',10,spec=62)
        m.box([0,.019,.042],[.007,.038,.003],'b7a67e','metal',5,62)

def sidearm(p):
    w=p['P']['wrist.L']
    spin=ry(-110)@rz(-74)
    return w+spin@[.143,-.052,.026],spin

def gun(m,p):
    with m.at(*sidearm(p)):
        marv_pistol.draw(m,asset=marv_pistol.PROP)

def palm(p,s,f):
    # Up throughout. Small adjustments in the wrists, with a little more spread on 'both'.
    insist=smooth((f-when('word.angel.both')+4)/10)
    # Leave both palms raised out of the close-ups. Let them draw a little
    # nearer as she comes into view, in time to frame his face for the quote.
    wide=.033*(1.-smooth((f-when('shot.reveal.start'))/34)) if s==1 else 0.
    w=p['S']+[s*(.282+wide+.005*insist),.128+.016*s+.025*insist+.005*np.sin(f*.092+s),.15]
    arm=hands.spec(w,[s*.19,-1,-.48],[s*(.068+.071*insist),1,-.092],
                   [-s*.26,.075,1],'flat')
    arm['spread']=A([-8,-3,5,14])*(1.+.3*insist)
    arm['thumb']=A([-24,7,1])
    return arm

def signal(p,f):
    # Let the elbow lead the lazy flick. Quick repeated scoops in the other direction.
    d=f-when('moment.off')
    b=f-when('moment.back')
    up=smooth((f-when('line.regret.start')-2)/24)-smooth((d+2)/12)
    lazy=smooth((d+6)/12)-smooth((d-3)/16)
    back=smooth((b+5)/9)
    rush=sum(smooth((b-start)/width)-smooth((b-start-width)/fall)
             for start,width,fall in [(0,7,7),(14,6,6),(26,7,6),(39,6,7),(52,6,7),(65,6,7)])
    wave=hands.spec([.07+.060*lazy,1.30+.075*up-.086*lazy,.273+.076*lazy],[.50,-1,-1.05],
                    [.27-.43*lazy,.79+up*.3-.89*lazy,.23+.80*lazy],[.035,-.31-.69*lazy,.93-.68*lazy],'lap')
    call=hands.spec([.067-.018*rush,1.12+.265*rush,.232+.18*(1-rush)],
                    [.6,-1,-.58],[.57-.98*rush,.28+.87*rush,.67-.91*rush],
                    [-.47,.97-.85*rush,.25-.96*rush],'flat')
    call['curl']*=1+4*rush
    call['spread']=A([-9,-4,4,10])
    rest=hands.spec([.102,.768,.278],[.57,-1,-.62],[-.53,-.17,.82],[-.1,-1,-.1],'loose')
    stand=smooth((f-when('shot.ready.start')+3)/11)-smooth((f-when('shot.ready.end'))/10)
    off=smooth((d+30)/17)-smooth((d-5)/17)
    return hands.blend(rest,(off+stand,wave),(back,call))

def pose(k,f):
    p=business.pose(k,f)
    if k=='M':
        hands.repose(p,{'R':palm(p,-1,f),'L':palm(p,1,f)})
    elif k=='G':
        at,R=receiver(p)
        hold=hands.spec(at+R@[-.036,-.085,.007],[-.73,-1,.08],R@[.18,.98,.23],R@[1,-.16,.09],'cup')
        hold['curl']*=.245
        hands.repose(p,{'R':hold,'L':signal(p,f)})
        before=p.get("touch")
        def contact(side,q):
            if before:before(side,q)
            if side=='R':
                g=(q-at)@R
                # The fingers rest against the case, curving over the raised camera lenses.
                rise=np.clip((g[:,1]-.009)/.020,0.,1.)
                g[:,0]=np.minimum(g[:,0],-.0101-.006*rise)
                q[:]=at+g@R.T
        p['touch']=contact
    elif k=='W':
        r=ry(-110)@rz(-74)
        hold=hands.spec([.62,1.21+.006*np.sin(.097*f),.93]+ry(-110)@[.116,0,.525],ry(-110)@[.6,-.35,-.8],r@[1,.02,0],r@[0,0,1],'trigger')
        hold['curl'][1:,1:]*=1.02
        hands.repose(p,{'L':hold})
        at,R=sidearm(p)
        # Keep the front of the glove wrapped around the oval grip.
        def wrap(side,q):
            if side!="L":return
            g=(q-at)@R
            x,y,z=g.T
            edge=np.column_stack((x+.079-.25*y,z*1.18))
            use=(y>.001)&(y<.086)
            faces=hands.rig.hands[side+"faces"]
            faces=faces[np.all(use[faces],axis=1)]
            hands.wrap(edge,faces,.021)
            x[use]=edge[use,0]-.079+.25*y[use]
            z[use]=edge[use,1]/1.18
            q[:]=g@R.T+at
        p['touch']=wrap
    else:
        sit,move,bend=crew(k,f)
        arms={}
        for side,s in [('R',-1),('L',1)]:
            w=p['P']['root']+[s*.239,-.097,.172]
            rest=hands.spec(w,[s*.43,-1,-.7],[-s*.1,-1,.18],[-s,0,.04],'loose')
            ready=hands.spec([w[0]-s*.063,.81,-1.526],[s*.57,-1,-.6],[-s*.22,-.14,1],[0,-1,-.2],'lap')
            arms[side]=hands.blend(rest,(smooth(sit+1.3*bend),ready,[0,.148,.0]))
        hands.repose(p,arms)
    return p

def stage(width,samples):
    global scope,sets
    shader=Path("library/vehicles/pink_coupe/v1/actors.glsl").read_text()+Path(__file__).with_name('morning.glsl').read_text()
    scope=look.Look(width,samples=samples,samplers=men.SAMPLERS,episode=shader,once=samples==4)
    men.upload(scope)
    marv_pistol.upload(scope)
    sets={name:dict(draws=scope.upload(setup().pack()),uniforms=dict(cabin=0))
          for name,setup in [('sun',rooms.sun),('kitchen',rooms.kitchen)]}
    return scope

def prepare(f,batch_type=Mesh):
    layers=[]
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        if k=='W':gun(m,p)
        # Bridge the gap inside the turned-back cuff at deep wrist flexion.
        if k in "MGW":
            for side in ['R','L']:
                m.ball(p['P']['wrist.'+side], [.031,.031,.03],play.cast[k].design["hand"],'grain',10,.65,5)
        if k=='G':phone(m,p)
        if k=='M':
            # The sunlit palm gets a little shade from the plant. Warm light
            # bounces off the other arm of the chair into the shadowed palm.
            for hand in m.batches[play.cast[k].design['maps']['skin']]:
                if len(hand) and np.all(hand[:,11]==5):
                    hand[:,8:11]*=([.86,.91,.94] if hand[:,0].mean()<p['S'][0] else [1.21,1.16,1.10])
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,
                      uniforms=dict(cabin=2,artist="MGABW".index(k),anchor=p["S"],speech=float(p["talk"]),
                                    head=p["H"],headFrame=p["R"]["head"].T.flatten())))
    if 'A' in play.cut[f]['visible']:
        chairs=batch_type()
        for k,x in (('A',-.104),('B',.537)):
            _,move,_=crew(k,f)
            rooms.chair(chairs,x,-2.06-.115*move)
        layers.insert(0,dict(mesh=chairs.pack(),uniforms=dict(cabin=0)))
    return layers

def draw(f,layers,*,readback=None):
    name=play.cut[f]['set']
    return scope.render([sets[name],*layers],play.lenses[f],dict(time=f/30,room=int(name=='kitchen')),readback=readback)
