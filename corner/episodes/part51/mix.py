"""Only the radio plays music. The coupe's two horns share a single recording."""
import numpy as np
import sound
import marv_pistol
import footsteps
from blocking import BANG,DOWN
from directions import when

GAIN=.85
R=48000
tau=2*np.pi

def process(event,x):
    dry=sound.speech(x)
    if event['speaker']=='M':
        # Catch Marv's short peaks here so they don't pull whole syllables
        # and the radio down together in the master limiter.
        from scipy.ndimage import maximum_filter1d, gaussian_filter1d
        peak=maximum_filter1d(abs(dry),size=577)
        gain=np.minimum(1.,4.2*dry.std()/np.maximum(peak,1e-8))
        dry=dry*gaussian_filter1d(gain,72)
        if event['id'] in ('habit','never'):
            # Soften the hiss on the final T without trimming the release.
            left=(len(dry)-np.arange(len(dry)))/R
            dry*=np.interp(left,[.09,.17],[.61,1.])
        return dry
    if event['id']=='done':
        # A wooden door. Preserve a little unfiltered consonant through the gap.
        return .82*sound.filt(dry,[135,2230])+.18*dry
    return dry

def levels(event):
    return dict(pan={'M':-.045,'G':.045,'O':.085}[event['speaker']],
                db=-18.9 if event['id']=='done' else -17.65)

def reflection(session,event,x):
    if event['id']=='done':
        for ms,db in [(18,-34),(36,-39),(71,-42)]:
            session.add("atmosphere",sound.filt(x,[130,1830]),line='done',offset=ms*48,db=db,pan=.05,fade=.003)

def horn():
    t=sound.clock(.593)
    rng=np.random.default_rng(2351)
    sounder=np.zeros_like(t)
    for hz,lag,level in [(405,.0,1.),(507,.009,.83)]:
        u=np.maximum(0,t-lag)
        pitch=hz*(1-.074*np.exp(-u*138)+.0019*np.sin(tau*17*u)-.028*np.clip((u-.315)*24,0,1))
        a=tau*np.cumsum(pitch)/R
        reed=sum(w*np.sin(i*a+.91*i) for i,w in enumerate([.0,.63,.92,.62,.28,.34,.18,.22,.15,.12,.049]))
        sounder+=level*np.tanh(.91*reed)*(1-np.exp(-u*155))*np.exp(-np.maximum(0,u-.315)*43)
    return sound.filt(sounder+.22*sound.air(rng,len(t),970,4300)*np.exp(-t*35),[210,3650])

def design(s):
    rng=np.random.default_rng(5199)
    def hit(f,hz,db,decay=.038,dust=.32,pan=0,delay=0):
        t=sound.clock(4*decay)
        a=tau*t*hz
        x=(np.sin(a)+.44*np.sin(a*1.581)+.21*np.sin(a*2.54))*np.exp(-t/decay)
        x+=dust*sound.air(rng,len(t),380,4870)*np.exp(-3*t/decay)
        s.add('foley',x,frame=int(f),offset=delay,db=db,fade=.001,pan=pan)
    def clink(f,db):
        for j in range(6):
            hit(f,rng.uniform(1180,3460),db-rng.uniform(0,6),rng.uniform(.012,.053),.47,.135,int(rng.uniform(0,5450)))
    day=when('moment.day')
    bump=when('moment.bump')
    door=when('moment.open')
    s.fx('room',db=-49)
    s.fx('traffic',day,seconds=3.5,db=-36)
    # Rising siren, shot, grille rattling on the way down.
    t=sound.clock(BANG/30)
    phase=tau*np.cumsum(796+256*np.sin(tau*1.24*t-.92))/R
    wail=np.tanh(1.34*np.sin(phase)+.29*np.sin(phase*2)+.19*np.sin(phase*3))
    s.add('foley',wail*(1+.21*np.sin(9*t)),db=-26.6,fade=.009,pan=.119)
    shot=sound.raw(marv_pistol.SOUND)[30*1600:57*1600].copy()
    s.add('foley',shot,frame=BANG-1,db=-25.7,pan=-.018,fade=.003)
    s.add('atmosphere',sound.filt(shot,[133,2570]),frame=BANG+1,db=-34,pan=.21)
    hit(BANG+1,1658,-30,.081,.4,.17)
    for j in range(18):
        hit(BANG+int(rng.uniform(3,23)),rng.uniform(584,2178),rng.uniform(-44,-36),.029,.69,.22)
    hit(BANG+16,161,-27,.063,.76,.19)
    hit(BANG+18,371,-33,.045,.56,.21)
    s.fx('cloth',31,seconds=.75,db=-41,pan=-.126)
    hit(DOWN,103,-26,.056,.46,-.13)
    hit(DOWN,643,-31,.027,.83,-.13,324)
    hit(DOWN+1,1505,-36,.019,.47,-.11)
    # Bring the first phrase out instantly, settle behind the question,
    # and cut the desk radio on Marv's final consonant.
    track=sound.raw("audio/music/neon_drive.wav")[:(day-BANG)*1600]
    radio=sound.filt(track,[155,5270])
    level=np.interp(np.arange(len(track))/1600+BANG,
             [BANG,BANG+5,when('line.done.start')-9,when('line.done.start')-1,door,door+12,bump-9,bump+34,bump+48,day],
             [-32,-26,-26,-37,-37,-34,-34,-38,-34,-34])
    radio=sound.norm(radio,0)*10**(level/20)
    s.add('music',radio,frame=BANG,db=20*np.log10(radio.std()),fade=.005,pan=-.12)
    # Latch, hinge, soles and webbing in the corridor.
    hit(door,567,-31,.022,.56,.05)
    hit(door+2,188,-32,.058,.5)
    t=sound.clock(1.04)
    hinge=np.sin(tau*(355*t+53*t**2)+2*np.sin(t*51))*np.sin(np.pi*t/1.04)**1.3
    s.add('foley',hinge+.21*sound.air(rng,len(t),421,2701),frame=door+2,db=-41,pan=.12)
    hit(door+34,127,-35,.057,.54)
    import play
    if hasattr(play,'curves'):
        for f,k,_ in footsteps.contacts({k:play.curves[k][:,play.columns.index("walk")] for k in 'OG'}):
            if f<door or f>door+142:continue
            s.add('foley',footsteps.shoe(rng,k,frequency=152 if k=='O' else 230),frame=round(f),db=-32 if k=='O' else -36,fade=.002)
    s.fx('cloth',door+26,db=-37,pan=.08)
    s.fx('cloth',bump-14,seconds=.52,db=-36)
    hit(bump,117,-29,.043,.69,.04)
    hit(bump,801,-34,.019)
    clink(bump+17,-38)
    hit(bump+29,1143,-37.7,.016,.64)
    hit(bump+40,236,-31,.029,.91)
    clink(bump+40,-36)
    honk=horn()
    for home,levels in [(bump,[-28.7,-29.1]),(day,[-27.9,-29.0,-30.8])]:
        for i,db in enumerate(levels):
            f=home+i*24
            s.add('foley',honk,frame=f,db=db,pan=.06,fade=.001)
            s.add('atmosphere',sound.filt(honk,[340,1820]),frame=f+2,db=db-13.5,pan=-.21)
    # Slow rattle of linked wooden slats, the last one settling against the stop.
    for j in range(11):
        hit(day+62+2*j,345+rng.uniform(-55,75),-45+(j/2),.022,.77,.09)
    s.fx('cloth',day+47,seconds=1.18,db=-45)
    hit(day+84,207,-31,.053,.63,.07)
