"""'Nine Lives' for muted bass, little metal tines and brushed calfskin."""
import numpy as np
import sound

GAIN=1.0
SR=48000

def levels(e):
    db={'kitty':-14.5,'secure':-19,'daddy':-19.6,'meat':-18.9,'worry':-19,'test':-18.4}.get(e['id'],-18.2)
    return dict(db=db,pan=-.045 if e['speaker']=='G' else .012,fade=.0015)

def process(e,x):
    y=sound.speech(x)
    if e['speaker']=='G':
        y=.7*y+.26*sound.filt(y,[210,5900])+.12*sound.filt(y,[1270,3140])
    return y

def reflection(s,e,x):
    if e['speaker']=='G' or e['id']=='kitty':return
    for dt,g,pan in ((751,-38,-.3),(1517,-42,.34),(2561,-46,-.18)):
        s.add('atmosphere',sound.filt(x,[280,4500]),line=e['id'],offset=dt,db=g,pan=pan)

def design(s):
    rng=np.random.default_rng(22071)
    def wave(t,h):return np.sin(2*np.pi*h*t)
    def time(d):return np.arange(round(d*SR))/SR
    def air(t,a,b):return sound.norm(sound.filt(rng.normal(size=len(t)),[a,b]),-3)
    def soundfx(f,x,db,pan=0,offset=0):
        s.add('foley',x,frame=f,db=db,pan=pan,fade=.0006,offset=offset)
    def tick(f,g,p,h):
        t=time(.102)
        click=(.73*wave(t,h)+.49*wave(t,h*1.66)+.29*wave(t,h*2.93)+.36*air(t,2400,10200))*np.exp(-65*t)
        soundfx(f,click,g,p,143)
    def velvet(f,d,g,p):
        t=time(d)
        soundfx(f,(air(t,225,795)+.32*air(t,1620,4800))*np.sin(np.pi*t/d)**2,g,p)
    def knock(f,h,g,p,offset=0):
        t=time(.157)
        body=wave(t,h*(1+.5*np.exp(-64*t)))+.56*wave(t,2.13*h)+.27*air(t,300,1470)
        soundfx(f,body*np.exp(-40*t),g,p,offset)
    lines={r['id']:r for r in s.events}
    st=lambda k:lines[k]['start']
    end=lambda k:lines[k]['end']
    stop=end('insist')
    t=time((stop-66)/30)
    s.add('atmosphere',air(t,88,360)+.15*air(t,500,1750)+.17*wave(t,120),frame=66,db=-48,fade=.18)
    # Moving line in 5+3, the top voice enters only in the hallway. Leave space for the calls.
    for i,on in enumerate(range(st('last'),stop,10)):
        if st('daddy')-21<on<end('meat')+30:continue
        j=i%16
        if j in (1,4,6,9,12,15):continue
        note=[38,0,45,50,0,39,0,38,33,0,45,48,0,41,38,0][j]
        h=440*2**((note-69)/12)
        t=time(min(.49,(stop-on)/30))
        x=(wave(t,h)+.73*wave(t,2*h)+.23*wave(t,h*2.991)+.17*wave(t,h*4.97))*np.exp(-8*t)
        x+=air(t,700,5400)*.26*np.exp(-124*t)
        if j in (3,7,11) and on>st('vents'):
            x+=(wave(t,h*4)+wave(t,h*4.011))*.34*np.exp(-6.7*t)
        s.add('music',x,frame=on,db=-34-(j%3)*1.65,pan=.16*(-1)**j,fade=.002)
    velvet(st('missing')-23,.96,-36,-.28)
    velvet(st('here')-12,.42,-41,-.12)
    knock(st('here')+5,156,-36,-.04)
    tick(st('vents')+7,-37,.17,1070)
    velvet(st('voice')-75,.87,-36,-.17)
    knock(st('voice')-37,113,-34,.04)
    velvet(end('yes')+8,.5,-41,.18)
    # Ring insert and first locked hold are silent. Then enamel, nail, pad and suit.
    r=stop+80
    tick(r-4,-29,-.1,1622)
    knock(r-4,641,-37,-.1,827)
    for i,d in enumerate([0,2,5,6,11,12,14,15]):
        p=min(.24,-.66+.067*d)
        tick(r+d,-39+(i%3),p,2371+163*(i%4))
        knock(r+d,244-13*i,-34+(i%4),p,253)
    velvet(r+11,.61,-33,-.14)
    knock(r+26,83,-26,-.08,82)
    knock(r+27,119,-36,-.05,302)
    velvet(r+27,.37,-38,0)
    tick(end('test')+60,-38,-.17,1921)
