"""The agency basement, with the lane running to camera right."""
import numpy as np
from math import pi, sin, cos
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from ensemble import men as palette, hands, studio
from ensemble.bones import slerp
from model import Mesh, norm, rx, ry, rz, mix
from motion import ease
from directions import when
import street, pink_coupe as coupe
import play, look, business, marv_pistol, blocking as b


def defenders(k, p):
    # The cups start just under Gus's collar, swivelling on the steel yoke.
    u = 1 if k == 'M' else ease(p['frame'], 'moment.seal-16', 'moment.seal')
    R = p['R']['head']
    start = p['S'] + p['C'] @ [0, .03, .14]
    at = mix(start, p['H'] + R @ [0, -.012, -.012], u)
    return at, slerp(p['C'], R, u), .119+.045*sin(pi*u), -66*(1-u)


def pose(k, f):
    p = business.pose(k, f)
    if k != 'G':
        return p
    # Let the wrist clear the bench before the fingers curl around the grip.
    lift = b.relative(f)
    for side, start, finish in [('L', 0, 14), ('R', 10, 27)]:
        if start < lift < finish:
            u = (lift-start)/(finish-start)
            lead = business.crew().arm(k,side,f)
            home = business.crew().arm(k,side,f-lift+start)
            take = business.crew().arm(k,side,f-lift+finish)
            wrist = mix(home['wrist'],take['wrist'],ease(u,.25,1))
            wrist[1] += (.194 if side=='L' else .087)*sin(pi*u)**2
            lead = dict(lead,wrist=wrist)
            hands.repose(p, {side:lead})
    # Clear the short return of the bench on the way to the watch and file.
    # Pull the elbow in close and then reach out, reversing that order to lower.
    for start, peak, end, back in [(90,100,113,.05),(143,152,160,.066),
                                   (1105,1113,1122,.123),(1157,1164,1172,.091),
                                   (1361,1368,1378,.047),(1427,1435,1442,.065)]:
        if start < f < end:
            w = ease(f,start,peak) - ease(f,peak,end)
            left = business.crew().arm(k,"L",f)
            wrist = left['wrist'] - w*np.array([0,0,back])
            hands.repose(p, {'L': dict(left, wrist=wrist)})
    if 112 < f < 142:
        at, R = wristwatch(p)
        push = hands.touching("R", at+R @ [0,.078,0], p['C'] @ [-1,-.55,.06],
                              p['C'] @ [.75,-.67,.06], p['C'] @ [-.48,-.74,-.19], "point", "index")
        w = ease(f,112,126)-ease(f,128,142)
        hands.repose(p, {"R":hands.blend(business.crew().arm(k,"R",f), (w,push,[0,.053,0]))})
    t = f - when('moment.seal')
    w = ease(t, -30, -16) - ease(t, 4, 19)
    if w > 0:
        at, R, span, _ = defenders(k, p)
        arms = {}
        for side, sign in [('L', 1), ('R', -1)]:
            goal = at + R @ [sign*(span+.052), -.012, .014]
            arm = hands.touching(side, goal, R @ [sign, -.72, .8],
                                 R @ [-.08*sign, .95, -.35], R @ [-sign, 0, 0], 'loose', 'palm')
            arc = [sign*.07, .024, .208] if t > 0 else [sign*.033, .024, .03]
            arms[side] = hands.blend(business.crew().arm(k, side, f), (w, arm, R @ arc))
        hands.repose(p, arms)
    return p


def details(k, m, p):
    at, R, span, tilt = defenders(k, p)
    band = '1c2228'
    shell = 'f3a423' if k == 'G' else 'c94c29'
    with m.at(at, R):
        with m.at([0, 0, 0], rx(tilt)):
            path = [[span*cos(a), .176*sin(a), 0] for a in np.linspace(0, pi, 15)]
            m.tube(path, [.009]*3 + [.018]*9 + [.009]*3, band, 'rib', 7)
            m.tube([[x, y+.014, z] for x,y,z in path[3:-3]], .007, '53525a', 'metal', 6)
        for s in (-1, 1):
            with m.at([s*span, 0, 0], rz(s*5)):
                m.ball([-.019*s, 0, 0], [.029,.076,.061], band, 'rib', 12)
                m.ball([s*.008, 0, 0], [.036,.071,.057], shell, 'metal', 12)
                m.ball([s*.029, 0, 0], [.019,.047,.04], '372e2c', 'metal')
                m.ball([s*.041, 0, 0], [.009,.021,.021], shell, 'metal')
                m.box([s*.05, .002, 0], [.002,.006,.027], 'fff1c0')
    if k == 'G':
        watch(m,p)


def wristwatch(p):
    wrist = p['P']['wrist.L']
    elbow = p['P']['lowerarm01.L']
    axis = norm(wrist-elbow)
    up = -hands.hand_axes(p, 'L')[1]
    side = norm(np.cross(up, axis))
    R = np.stack([side, np.cross(axis, side), axis], 1)
    return wrist-axis*.041, R


def watch(m,p):
    with m.at(*wristwatch(p)):
        m.tube([[0,0,-.021],[0,0,.021]], .061, '25242b','rib',12, ref=[0,1,0])
        for y, r, c in [(.057,.034,'28272d'),(.064,.031,'c89d57'),(.068,.027,'ffecd0')]:
            m.tube([[0,y-.005,0],[0,y+.002,0]],r,c,'metal',16)
        for a in range(0,360,30):
            with m.at([0,.071,0],ry(a)):
                m.box([0,0,.023],[.002,.001,.005],'2b2420')
        for a, length in [(-50,.017),(24 if p['frame']>400 else 0,.021)]:
            with m.at([0,.072,0],ry(a)):
                m.box([0,0,length/2],[.003,.002,length],'362627')


def pistol(m, f):
    marv_pistol.draw(m,asset=marv_pistol.PROP)
    for s in b.REPORTS:
        if 0 <= b.relative(f)-s < 5:
            with m.at(marv_pistol.MUZZLE, np.eye(3)*2.05):
                marv_pistol.draw(m, b.relative(f)-s, asset=marv_pistol.FLASH)


def binder(m, f):
    for y in [.004,.061]:
        m.box([0,y,0],[.26,.008,.326],'9c3022','cloth')
    m.box([0,.032,0],[.248,.048,.314],'e8d4af','grain')
    m.box([0,.034,-.158],[.26,.06,.011],'aa3722','cloth')
    m.quad([[-.11,.066,.15],[.11,.066,.15],[.11,.066,-.15],[-.11,.066,-.15]],
           'ffffff','manual',spec=34)


PROPS = {'sidearm':pistol, 'binder':binder}


def target(m, f):
    t = b.relative(f)
    twist = sum((ease(t-s,0,2)-ease(t-s,2,9))*7 for s in b.REPORTS)
    with m.at(b.PAPER, ry(-90 + twist)):
        with m.at([0,.74,0], rx(sum(11*ease(t-s,0,2)*(1-ease(t-s,2,9)) for s in b.REPORTS))):
            paper(m, -.74)
            for (x,y), s in zip([(-.07,.022),(.08,-.036),(.02,.055)], b.REPORTS):
                if t>=s:
                    m.ball([x,y-.74,.007],[.048,.041,.004],'29242d')


def paper(m, y=0):
    m.quad([[-.58,y-.74,0],[.58,y-.74,0],[.58,y+.74,0],[-.58,y+.74,0]],
           'ffffff','bull',spec=34)
    for x in (-.38,.38):
        m.box([x,y+.72,0],[.096,.119,.06],'58555a','metal')


def textures(scope):
    rng = np.random.default_rng(390)
    def send(key, im):
        scope.map(key, np.asarray(im)/255*rng.normal(1,.05,(im.height,im.width,1)))
    im = Image.new('RGB',(464,592),'#fff5d8')
    d = ImageDraw.Draw(im)
    for i,r in enumerate([206,174,142,110,78,48]):
        d.ellipse((232-r,296-r,232+r,296+r), fill=['#20232b','#fff1cf'] [i%2] if i<5 else '#ce3520')
    d.rectangle((11,11,452,580),outline='#664938',width=3)
    send('bull', im)
    im=Image.new('RGB',(220,300),'#a63726')
    d=ImageDraw.Draw(im)
    for i,key in enumerate(['EMERGENCY','PROCEDURES']):
        d.text((110,49+26*i),key,anchor='mm',fill='#ffedbe',font=ImageFont.truetype('engine/fonts/Inter-Bold.ttf',24))
    d.rectangle((86,145,134,260),fill='#ffeabe')
    d.rectangle((53,178,167,226),fill='#ffeabe')
    send('manual',im)


    for key, label, bg, ink, size in [
        ('bunker','B2   /   FIRING RANGE','#20323a','#ffe7ad',30),
        ('fan','AIR FILTER','#dac282','#252a30',51),
        ('lane','02','#caa054','#222733',105)
    ]:
        im=Image.new('RGB',(320,78) if key!='lane' else (170,135),bg)
        d=ImageDraw.Draw(im)
        d.rectangle((4,4,im.width-5,im.height-5),outline=ink,width=2)
        d.text((im.width/2,im.height/2-1),label,anchor='mm',fill=ink,font=ImageFont.truetype('engine/fonts/Inter-Bold.ttf',size))
        send(key,im)


def plaque(m,key,x,y,z,w,h):
    m.quad([[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]],'ffffff',key,spec=34)


def security(m, f):
    # The two leaves meet first, then the horizontal bolt slams home.
    with m.at([-1.4,0,-1.943]):
        gap=.59*(1-ease(f,31,51))
        for s in (-1,1):
            with m.at([s*gap,0,0]):
                m.box([s*.392,1.1,0],[.774,2.2,.09],'65767c','metal',2,32)
                for y in (.54,1.64):
                    m.box([s*.41,y,.05],[.55,.84,.034],'2a383e','metal',2,32)
                    m.box([s*.41,y,.068],[.52,.79,.035],'52636b','metal',3,32)
                m.box([s*.055,1.1,.072],[.076,2.18,.068],'dbab64','metal',2,38)
                m.box([s*.4,1.12,.103],[.68,.2,.111],'29363b','metal',3,32)
                for x in [.19,.57]:
                    m.box([x*s,1.12,.157],[.099,.268,.088],'77878a','metal',3,32)
                if s==-1:
                    u=.56*ease(f,53,59)
                    m.box([-.37+u,1.121,.175],[.81,.129,.08],'d7a357','metal',3,39)
                    m.box([-.56+u,1.126,.25],[.124,.19,.09],'97311f','metal',3,32)


def room():
    m=Mesh()
    m.box([.7,-.05,0],[10,.1,8],'606664','plaster',2,30)
    m.box([.31,.002,0],[.115,.004,8],'ffc440','grain',2,30)
    # Glazed dado, stained concrete, cable chases and felt baffles.
    for origin, angle in [([0,0,-2.1],0),([-4.68,0,0],90)]:
        with m.at(origin,ry(angle)):
            m.box([0,1.5,0],[11,3.1,.1],'354649','plaster',2,32)
            for j in range(6):
                for i in range(-5,6):
                    m.box([i*1.05+.52*(j%2),1.08+j*.35,.036],[1.044,.345,.058],
                          ['84958c','8e9788','89998e'][(i+2*j)%3],'plaster',1.3,32)
            for i in range(-13,14):
                m.box([i*.423,.458,.055],[.415,.914,.05],'255157','metal',2,32)
            for h,d,c in [(.08,.16,'182b35'),(.931,.043,'cca054'),(1,.09,'19434b'),(2.84,.21,'384447')]:
                m.box([0,h,.08],[11,d,.061],c,'metal',3,32)
            for y,r,clr in [(2.52,.043,'974631'),(2.667,.078,'34404a')]:
                m.tube([[-5,y,.19],[5,y,.19]],r,clr,'metal',10,.4,32)
                for x in range(-4,6):
                    m.tube([[x,y,.19],[x+.07,y,.19]],r+.012,'7d827f','metal',8,.5,32)
    with m.at([-1.4,0,-1.943]):
        m.box([0,1.1,-.05],[1.6,2.28,.07],'131a21','rib',4,32)
        for s in (-1,1):
            m.box([s*.84,1.12,.069],[.17,2.25,.2],'354450','metal',2,32)
            for y in [.32,1.9]:
                m.box([s*.785,y,.14],[.225,.17,.12],'1e303c','metal',2,32)
        m.box([0,2.23,.064],[1.85,.27,.2],'253439','metal',2,32)
        plaque(m,'bunker',0,2.237,.171,1.08,.253)
        for s in [-1,1]:
            m.ball([s*.697,2.24,.178],[.082,.084,.072],'bb3021','grain',8,.5,37)
    with m.at([1.28,1.33,-1.94]):
        m.box([0,0,0],[.89,1.07,.123],'24363c','metal',2,32)
        m.box([0,0,.067],[.825,.99,.063],'577675','metal',2,32)
        m.box([-.068,-.055,.113],[.53,.639,.05],'172427','metal',2,32)
        for j in range(12):
            m.box([-.068,-.332+.051*j,.147],[.516,.02,.087],'7e8e83','metal',2,32,rot=rx(-21))
        plaque(m,'fan',-.045,.369,.114,.453,.111)
        for h in (-.091,.091):
            m.box([.314,h,.154],[.059,.059,.132],'372f28','metal',3,32)
        m.box([.314,0,.213],[.05,.232,.058],'ebb459','metal',3,39)
        for h in (-.31,.31):
            m.box([-.409,h,.123],[.08,.13,.073],'af915c','metal',3,32)
    m.box([5.2,1.5,0],[.12,3,8],'252b36','rib',3,32)
    for z in np.arange(-2.1,3,.19):
        m.box([5.1,1.55,z],[.14,3,.15],'344048','rib',2,32,rot=ry(25))
    m.box([.7,3,0],[11,.1,8],'445358','plaster',2,32)
    for x in (-3.35,-.14,2.4,4.58):
        m.box([x,2.876,0],[.36,.12,6],'252e35','metal',2,32)
        m.box([x,2.785,0],[.31,.11,1.87],'84918f','metal',3,32)
        m.box([x,2.738,0],[.241,.044,1.76],'fff4d3','grain',2,36)
    for z in [1.04,-1.04]:
        m.box([2.54,.004,z],[4.37,.008,.04],'d3ae73','grain',3,30)
    with m.at([4.49,2.594,0],ry(-90)):
        plaque(m,'lane',0,0,0,.414,.324)
    m.box([-.121,1.,.557],[.925,.06,.389],'72452d','elm',3,30)
    m.box([-.52,.484,.659],[.072,.966,.08],'385052','metal',3,32)
    m.box([.584,1.0,0],[.486,.06,1.46],'72452d','elm',3,30)
    m.box([.584,1.032,-.04],[.42,.006,.39],'263535','rib',4,30)
    m.box([.526,1.051,.05],[.21,.031,.075],'17292f','rib',5,30)
    for z in (-.63,.63):
        m.box([.59,.48,z],[.38,.98,.08],'35414b','metal')
    m.box([4.6,2.33,0],[.064,.09,1.25],'c29659','metal')
    m.box([4.6,2.58,0],[.08,.49,.066],'28252a','metal')
    return m


def stage(width, samples):
    global scope, basement, streetset, car, glass
    source = (coupe.HERE/'coupe.glsl').read_text()+studio.PEOPLE.read_text()+studio.SHADOWS+Path(__file__).with_name('range.glsl').read_text()
    scope = look.Look(width, samples=samples, samplers=coupe.SAMPLERS, episode=source, once=samples==4)
    coupe.upload(scope)
    street.textures(scope)
    streetset=dict(draws=scope.upload(street.block()),uniforms=dict(cabin=0))
    tex=scope.ctx.texture((scope.w,scope.h),4,dtype='f2')
    scope.atlas['inside']=tex
    scope.interior=scope.ctx.framebuffer([tex])
    def parked(windows):
        a=coupe.layers(cast='',glass=windows)[0]
        if windows:
            a['uniforms']['coupeTransmission']=.84
            a['bind']=dict(coupeView='inside')
        a['draws']=scope.upload(a.pop('mesh'))
        return a
    car,glass=parked(False),parked(True)
    palette.upload(scope)
    marv_pistol.upload(scope)
    textures(scope)
    basement = scope.upload(room().pack())
    return scope


def prepare(f,batch_type=Mesh):
    if play.cut[f]['set']=='agency':
        return []
    items = business.draw(batch_type(),f)
    target(items,f)
    security(items,f)
    book=business.places(play,f)['binder']
    spots = [studio.shadow(book,(.171,.2),.73),
             studio.shadow([.59,0,0],(.39,1.06),.6)]
    if b.relative(f)<20:
        spots.append(studio.shadow([.5,1.03,0],(.121,.087),.69))
    layers = [dict(mesh=items.pack(), uniforms=dict(cabin=0))]
    for k in play.cut[f]['visible']:
        p,mesh=play.person(k,f,batch_type)
        spots.extend(studio.under(p))
        layers.append(dict(mesh=mesh.pack(), bind=play.cast[k].bind,
                           uniforms=dict(cabin=2,artist='MG'.index(k),anchor=p['S'],speech=float(p['talk']))))
    return [dict(uniforms=dict(cabin=0, **studio.shades(spots))), *layers]


def draw(f,layers,*,readback=None):
    lens=play.lenses[f]
    if not layers:
        scope.render([streetset,car],lens,dict(time=f/30),clear=(.55,.71,.89))
        scope.ctx.copy_framebuffer(scope.interior,scope.out)
        return scope.render([streetset,glass],lens,dict(time=f/30),clear=(.55,.71,.89),readback=readback)
    walls=dict(layers[0],draws=basement)
    lamp=(.5+.5*cos(f*.36)) if f<60 else .18
    flash=float(b.relative(f) in b.REPORTS)
    return scope.render([walls,*layers[1:]],lens,dict(time=f/30,alarm=lamp,fire=flash),readback=readback)
