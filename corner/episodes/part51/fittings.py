"""Desk and hall decoration. Brass, bakelite, cork, bottle green paint."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from model import rx,ry,rz,A
from motion import ease
from directions import when

def box(m,p,size,c,tex='elm',tag=33,r=None):
    m.box(p,size,c,tex,2.63,tag,rot=r)

def panel(m,x,y,z,w,h,name,tag=67):
    m.quad([[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]],'ffffff',name,spec=tag)

def font(size):
    return ImageFont.truetype('engine/fonts/Inter-Bold.ttf',size)

def artwork(scope):
    def upload(name,im):
        noise=np.random.default_rng(51).normal(.965,.044,(im.height,im.width,1))
        scope.map(name,np.asarray(im)/255*noise)
    for key,name,w,h,size,fg,bg,frame in [
        ('swat','SWAT',252,87,76,'#f8edcb','#17212b',False),
        ('plaquette','M A R V',456,125,82,'#372c27','#d7a661',True),
        ('next','NEXT DAY  ·  2:00 PM',820,106,70,'#ffefc6','#18373e',True),
        ('floor','2',146,170,120,'#e4c898','#254447',True)]:
        im=Image.new('RGB',(w,h),bg)
        d=ImageDraw.Draw(im)
        if frame:d.rectangle((4,4,w-5,h-5),outline=fg,width=3)
        d.text((w//2,h//2-3),name,font=font(size),fill=fg,anchor='mm')
        upload(key,im)
    im=Image.new('RGB',(480,126),'#3b2820'); d=ImageDraw.Draw(im)
    d.rounded_rectangle((3,3,476,122),9,fill='#e8b45f',outline='#ffe094',width=6)
    for i in range(45):
        x=19+10*i
        d.line((x,66,x,90 if i%5 else 107),width=4,fill='#422722')
        if i%10==0:d.text((x+14,37),str(88+4*i//10),font=font(29),fill='#603827',anchor='mm')
    d.rectangle((277,5,284,120),fill='#bc361a')
    upload('scale',im)
    im=Image.new('RGB',(400,400),'#f8eac2'); d=ImageDraw.Draw(im)
    for i in range(12):
        a=i*np.pi/6
        d.text((200+142*np.sin(a),196-142*np.cos(a)),str(i or 12),font=font(42),anchor='mm',fill='#302c2c')
        for j in range(5):
            t=a+j*np.pi/30
            d.line([(200+r*np.sin(t),200-r*np.cos(t)) for r in [181 if j else 171,191]],fill='#322929',width=5 if j else 3)
    upload('clock',im)

def receiver(m):
    with m.at([-.587,.755,.675],ry(-93)):
        for x in [-.154,.154]:box(m,[x,.003,0],[.063,.024,.134],'272329')
        box(m,[0,.117,0],[.391,.218,.152],'673620')
        box(m,[0,.117,.071],[.383,.207,.021],'d39a57','metal')
        box(m,[0,.117,.082],[.366,.19,.011],'24252b','cloth')
        for i in range(13):
            box(m,[-.077,.034+.0136*i,.091],[.195,.007,.01],'ab7449','elm')
        box(m,[.104,.162,.088],[.147,.056,.013],'8b6034')
        panel(m,.104,.162,.096,.142,.042,'scale')
        for x in [.065,.144]:
            for z,r,c in [(.101,.033,'171921'),(.121,.027,'b78d58'),(.124,.021,'f9d385')]:
                m.tube([[x,.077,z-.02],[x,.077,z]],r,c,'metal',12,.34,33)
            box(m,[x,.092,.126],[.003,.012,.004],'381d13')
        m.ball([.162,.216,-.04],.018,'38261f','metal',8,.4,33)
        m.tube([[.163,.22,-.04],[.098,.405,-.03]],.004,'c9bc9d','metal',7,.5,33)
        m.ball([.098,.405,-.03],.008,'fce7be','metal',6,.4,33)

def clock(m):
    with m.at([.707,1.894,1.8],ry(-90)):
        for z,r,c in [(-.01,.259,'302b26'),(.019,.25,'b98e50'),(.044,.233,'241f1b'),(.048,.221,'f4e4c4')]:
            m.tube([[0,0,z-.056],[0,0,z]],r,c,'metal',40,.5,33)
        a=np.arange(49)*2*np.pi/48
        ring=np.column_stack((np.cos(a),np.sin(a)))
        m.mesh(np.column_stack((.218*ring,np.full(49,.05))),[[0,i,i+1] for i in range(1,47)],.5+.5*ring,'ffffff','clock',spec=67)
        for deg,l,w in [(-60,.124,.021),(0,.172,.015)]:
            with m.at([0,0,.058],rz(deg)):
                box(m,[0,l*.43,0],[w,l,.004],'241e1f')
        m.ball([0,0,.062],.018,'932d17','metal',8,.55,33)

def dress(m):
    receiver(m)
    clock(m)
    # Slatted sun on the blinds, furniture in the shade
    with m.at([-.379,1.714,-1.395]):
        box(m,[0,0,0],[1.44,1.87,.099],'663d2c')
        box(m,[0,0,.052],[1.305,1.728,.04],'c4dbd7','grain',31)
        for j in range(20):
            box(m,[0,.824-.087*j,.104],[1.312,.019,.092],'ddbd8b','elm',33,rx(24))
        for x in [-.518,.518]:box(m,[x,0,.162],[.018,1.757,.015],'9d7243','rib')
        box(m,[0,-.887,.083],[1.52,.079,.274],'97734b')
    for i in range(2):
        x=-1.38-i*.46
        box(m,[x,.664,-1.104],[.456,1.328,.63],'243b43','metal')
        for j in range(4):
            y=.195+.314*j
            box(m,[x,y,-.771],[.431,.30,.059],'486568','metal')
            box(m,[x,y+.066,-.735],[.166,.06,.022],'b28452','metal')
            box(m,[x,y+.066,-.72],[.139,.037,.01],'e6ce93')
            box(m,[x,y-.018,-.717],[.173,.032,.048],'302421','metal')
        for j in range(i+2):
            box(m,[x,1.36+.072*j,-1.051],[.31,.068,.41],['954632','c3894d','bd8d64'][j],r=ry(j*8-4))
    for j in range(3):
        with m.at([.367,.753+.006*j,.717],ry(4*j-20)):
            box(m,[0,0,0],[.262,.005,.329],['b78a44','ded0a8','f1ddb8'][j],'grain')
            for v in range(9):
                box(m,[0,.003,.091-.016*v],[.207-.022*(v%3),.0004,.002],'867355')
    box(m,[.333,.777,.73],[.153,.009,.01],'813224',r=ry(-56))
    # The corridor is deeper than the width of an open leaf.
    for a,b,y,h in [(-3,-1.37,1.5,3),(.16,.84,1.5,3),(-1.37,.16,2.607,.786)]:
        box(m,[(a+b)/2,y,2.64],[b-a,h,.146],'78999b','plaster',32)
    for x in [-1.392,.182]:
        box(m,[x,1.125,2.563],[.131,2.25,.196],'76452b')
        box(m,[x,1.13,2.456],[.079,2.26,.041],'aa7046')
    box(m,[-.61,2.204,2.53],[1.701,.111,.168],'76432b')
    box(m,[0,1.48,4.476],[8,3,.126],'ce9662','plaster',32)
    box(m,[0,.449,4.368],[8,.933,.104],'3a5254')
    box(m,[0,.949,4.32],[8,.078,.087],'4a2b23')
    for x in [-2.5,-1.45,.31,1.67]:
        box(m,[x,1.31,4.31],[.099,2.62,.122],'4b3225')
    with m.at([-.68,1.745,4.383],ry(180)):panel(m,0,0,0,.343,.406,'floor')

def leaf(m,f):
    # Swing into the office. Ease onto the moving hinge and off at the stop.
    t=np.clip(f-when('moment.open'),0,34)
    alpha=(t*t/10 if t<5 else 29-(34-t)**2/10 if t>29 else t-2.5)/29
    # Ease the moving edge past Gus before the officer comes into view.
    alpha+=.042*np.sin(2*np.pi*alpha)
    with m.at([-1.321,0,2.637],ry(96*alpha)):
        box(m,[.716,1.068,0],[1.432,2.136,.082],'935332')
        with m.at([.716,1.46,-.05],ry(180)):
            box(m,[0,0,0],[1.239,1.123,.038],'462e25')
            box(m,[0,0,.021],[1.156,1.046,.016],'aebaa4','grain')
            box(m,[0,-.035,.04],[.513,.144,.03],'633d2b')
            panel(m,0,-.035,.058,.485,.125,'plaquette')
            for x in [-.205,.205]:m.ball([x,-.035,.062],.008,'4c3623','metal',7,.6,33)
        box(m,[.716,.409,-.032],[1.228,.65,.041],'5a3122')
        box(m,[.716,.409,-.055],[1.128,.551,.02],'804528')
        box(m,[1.298,.916,-.074],[.093,.253,.066],'49352c','metal')
        m.ball([1.298,.935,-.141],.053,'d29d52','metal',10,.63,33)

def uniform(m,p):
    # Padded ballistic helmet, goggles pushed up, neck seal and plate carrier
    with m.at(p['H'],p['R']['head']):
        m.tube([[0,.037,0],[0,.124,-.004],[0,.173,-.008],[0,.187,-.012]],
               [.146,.141,.098,.055],'263242','cloth',14,.48,33)
        m.tube([[0,.04,0],[0,.061,0]],.151,'101720','rib',16,.53,33)
        for s in [-1,1]:
            box(m,[s*.057,.093,.129],[.108,.064,.038],'10161e','metal',33,ry(s*17))
            box(m,[s*.06,.097,.146],[.089,.043,.02],'496068','metal',33,ry(s*17))
            m.ball([s*.108,-.014,0],[.038,.082,.071],'181f29','metal',9,.45,33)
            m.tube([[s*.114,-.039,.027],[s*.066,-.113,.054],[s*.017,-.123,.042]],.017,'151925','cloth',6,.5,33)
        m.ball([0,-.084,.06],[.092,.072,.07],'192433','cloth',12,.34,33)
        m.tube([[-.115,-.023,.011],[-.124,-.076,.121],[-.067,-.081,.148]],.006,'11141b','metal',6,.65,33)
    with m.at(p['S'],p['C']):
        for sign in [-1,1]:
            box(m,[0,-.18,sign*.106],[.363,.429,.134],'202d3d','cloth')
            if sign==1:panel(m,0,-.136,.18,.286,.092,'swat')
            for i in [-1,1]:
                box(m,[i*.131,-.032,sign*.08],[.068,.073,.209],'1a2432','rib')
                for j in range(3):
                    box(m,[i*.091,-.232-.047*j,sign*.18],[.164,.033,.027],'37414a','rib')
        with m.at([0,-.17,-.182],ry(180)):panel(m,0,0,0,.298,.103,'swat')
        for i in [-1,0,1]:
            box(m,[i*.106,-.356,.202],[.092,.143,.073],'25313e','cloth')
            box(m,[i*.106,-.322,.247],[.089,.053,.018],'364352','rib')
