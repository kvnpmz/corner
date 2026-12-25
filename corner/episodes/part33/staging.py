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
    return p['H']+r@[-.103,-.047,.013],r@rx(-24)@rz(-4)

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
    spin=ry(-110)@rz(-68)
    return w+spin@[.141,-.045,-.018],spin

def gun(m,p):
    with m.at(*sidearm(p)):
        marv_pistol.draw(m,asset=marv_pistol.PROP)

def palm(p,s,f):
    # Up throughout. Small adjustments in the wrists, with a little more spread on 'both'.
    insist=smooth((f-when('word.angel.both')+4)/10)
    w=p['S']+[s*(.312+.005*insist),.12+.016*s+.029*insist+.005*np.sin(f*.092+s),.118]
    arm=hands.spec(w,[s*.53,-1,-.46],[s*(.068+.071*insist),1,-.092],
                   [-s*.26,.075,1],'flat')
    arm['spread']=A([-8,-3,5,14])*(1.+.3*insist)
    arm['thumb']=A([-24,7,1])
    return arm

def signal(p,f):
    # Broken wrist going down. Three quick scoops in the other direction.
    d=f-when('moment.off')
    b=f-when('moment.back')
    up=smooth((f-when('line.happy.start')-2)/24)-smooth((d+2)/12)
    lazy=smooth((d+8)/11)-smooth((d-8)/13)
    back=smooth((b+5)/9)
    rush=sum(smooth((b-start)/width)-smooth((b-start-width)/fall)
             for start,width,fall in [(0,7,7),(14,6,6),(26,7,6),(39,6,7),(52,6,7),(65,6,7)])
    wave=hands.spec([.139,1.30+.1*up-.158*lazy,.195],[.6,-.9,-.51],
                    [.56,.78+up*.3-1.55*lazy,-.14],[.14,-.43-.64*lazy,.97-.72*lazy],'lap')
    call=hands.spec([.197-.111*rush,1.14+.273*rush,.236+.09*(1-rush)],
                    [.85,-1,-.58],[.85-1.29*rush,.24+.86*rush,.11-.46*rush],
                    [-.47,.97-.85*rush,.25-.96*rush],'flat')
    call['curl']*=1+4*rush
    call['spread']=A([-9,-4,4,10])
    rest=hands.spec([.102,.768,.278],[.57,-1,-.62],[-.53,-.17,.82],[-.1,-1,-.1],'loose')
    stand=smooth((f-when('shot.ready.start')+3)/11)-smooth((f-when('shot.ready.end'))/10)
    off=smooth((d+30)/17)-smooth((d-10)/12)
    return hands.blend(rest,(off+stand,wave),(back,call))

def pose(k,f):
    p=business.pose(k,f)
    if k=='M':
        hands.repose(p,{'R':palm(p,-1,f),'L':palm(p,1,f)})
    elif k=='G':
        at,R=receiver(p)
        hold=hands.spec(at+R@[-.047,-.089,-.003],[-.51,-1,.29],R@[.34,.98,.19],R@[1,-.16,.09],'cup')
        hold['curl']*=.34
        hands.repose(p,{'R':hold,'L':signal(p,f)})
        before=p.get("touch")
        def contact(side,q):
            if before:before(side,q)
            if side=='R':
                g=(q-at)@R
                g[:,0]=np.minimum(g[:,0],-.009)
                q[:]=at+g@R.T
        p['touch']=contact
    elif k=='W':
        r=ry(-110)@rz(-68)
        hold=hands.spec([.62,1.385+.006*np.sin(.097*f),.93]+ry(-110)@[.085,0,.405],ry(-110)@[1,-.73,-.35],r@[1,-.22,-.22],r@[0,0,-1],'trigger')
        hands.repose(p,{'L':hold})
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
