"""Do Not Disturb • pizzicato, combs of tile echoes and a pressure-driven reed."""
import numpy as np
import sound
from scipy.signal import sosfilt,butter

SR=48000
GAIN=2.25
def levels(e):
    return dict(db=-13.4 if e['id']=='incoming' else -17.8,
                pan=.07 if e['speaker']=='M' else 0,fade=.001)
def process(e,x):
    x=sound.speech(x)
    t=np.arange(len(x))/SR
    if e['id']=='position':x*=np.interp(t,[0,.11,.16,.22,.27],[1,1,1.3,1.3,1])
    if e['id']=='clicks':x*=np.interp(t,[0,.04,.08,.18,.24],[1.6,1.6,1,1,1])
    return x

def reflection(s,e,x):
    if e['id']=='incoming':return
    for delay,atten in ((.019,-37),(.039,-41),(.069,-46)):
        s.add('atmosphere',sound.filt(x,[277,3200]),line=e['id'],offset=int(SR*delay),db=atten,pan=-.28)

def design(s):
    end=s.events[-1]['end']
    rng=np.random.default_rng(2129)
    def time(d):return np.arange(int(d*SR))/SR
    def wav(hz,t):return np.sin(np.pi*2*hz*t)
    def noise(t,a,b):return sound.filt(rng.normal(size=len(t)),[a,b])
    def burst(d,h,z,decay):
        t=time(d)
        return (wav(h,t)+.4*wav(2.007*h,t)+.24*wav(3.1*h,t)+z*sound.norm(noise(t,420,5200),-4))*np.exp(-decay*t)
    def fx(f,x,db,pan=.18,echo=True):
        s.add('foley',x,frame=end+f,db=db,pan=pan,fade=.001)
        if echo:
            for lag,g in ((.015,13),(.027,15),(.053,19),(.094,24),(.137,28)):
                s.add('atmosphere',sound.filt(x,[140,4500]),frame=end+f,offset=int(lag*SR),db=db-g,pan=-pan,fade=.002)
    t=time((end-57)/30)
    street=noise(t,66,440)+.4*noise(t,1020,2310)+.13*wav(108,t)
    s.add('atmosphere',street,frame=64,db=-41,fade=.17)
    # Palm-muted bass with answers on a high detuned pair. Cut on the door.
    for i,note in enumerate([40,47,51,52,53,52,47,39,40,52,58,59,57,52,47,46,45,52,57,60,59,58,52,47,40,52,55,58,57,53,47,39]):
        onset=65+i*10
        if onset>=end:break
        t=time(min(.35,(end-onset)/30))
        h=440*2**((note-69)/12)
        x=(wav(h,t)+.5*wav(2*h,t)+.35*wav(3.01*h,t)+.21*wav(5*h,t))*np.exp(-9*t)
        if i%8 in (2,3,6):x+=.7*(wav(h*4,t)+wav(h*4.03,t))*np.exp(-6*t)
        s.add('music',x,frame=onset,db=-34 if i%4==0 else -38,pan=.19*(-1)**i,fade=.006)
    for i in range(5):
        s.add('foley',burst(.16,168+i,1.3,24),frame=68+i*16,db=-35-i,pan=.16)
    t=time(43.7)
    s.add('atmosphere',noise(t,92,540)+.28*noise(t,1950,3400),frame=end+2,db=-52,fade=.2)
    t=time(.43)
    fx(4,noise(t,180,1440)*t,-34)
    fx(15,burst(.38,83,.86,15),-24)
    fx(17,burst(.23,365,1.2,18),-32)
    for i,f in enumerate([20,35,50,65,79,90]):
        fx(f,burst(.19,131+12*(i%2),.6,29),-30+min(5,i),-.25+i*.1)
        fx(f+3,burst(.16,291,1.2,33),-36+i)
    fx(98,burst(.15,841,2,24),-29)
    fx(102,burst(.18,418,.86,24),-26)
    fx(117,burst(.23,104,1.1,25),-26)
    fx(118,burst(.12,1480,.36,37),-34)
    for i,h in enumerate([1687,2282,1156]):fx(127+3*i,burst(.21,h,.27,24),-33-i)
    t=time(.51)
    fx(141,noise(t,280,1090)*np.sin(t*6)**2,-33)
    fx(152,burst(.3,95,.62,14),-28)
    for j in (174,189,204):
        t=time(.46)
        fx(j,noise(t,1400,5300)*np.sin(6.7*t)**2,-41)
    def reed(f,d,pitch,level,shape,feed=False):
        t=time(d);u=t/d
        rand=sound.norm(noise(t,2,31),0)
        hz=pitch*np.interp(u,*zip(*shape))*(1+.074*rand+.06*wav(6,t))
        phase=np.cumsum(hz)/SR*2*np.pi
        flap=np.sin(phase+.6*np.sin(phase*2)+.39*np.sin(phase*3))
        spit=np.maximum(0,np.cos(phase))**4
        air=sound.norm(noise(t,410,3580),-8)
        x=(flap+.57*np.sin(phase*.5)+1.21*spit*air+.13*air)
        x=sound.filt(x,64,'highpass')+.23*sound.norm(sound.filt(x,[270,870]),0)
        amp=np.clip(.78+.32*wav(3.37,t)+.19*rand+.2*wav(10.2,t),.08,1)
        x=np.tanh(x*1.47)*amp*np.minimum(1,(1-u)*13)
        if feed:
            q=np.clip((t-(743-f)/30)*80,0,1)
            x=q*x+(1-q)*sound.norm(sound.filt(x,[345,2040]),-8)
        fx(f,x,level,.14)
    def plunge(f,h,db):
        t=time(.54)
        x=wav(h*(.57+2.6*t),t)*np.exp(-14*t)+.6*wav(67,t)*np.exp(-19*t)
        x+=.43*sound.norm(noise(t,130,1860),0)*np.exp(-13*t)
        for j in range(16):
            a=np.maximum(0,t-rng.uniform(.027,.29))
            x+=.24*np.sin(2*np.pi*h*rng.uniform(2,9)*a*(1+7*a))*np.exp(-52*a)
        fx(f,x,db)
    reed(245,.61,138,-27,[(0,.62),(.29,1),(.52,.69),(.86,1.29),(1,1.33)])
    plunge(293,122,-23)
    plunge(324,314,-31)
    reed(494,3.38,95,-22,[(0,1.42),(.22,.74),(.40,1.5),(.46,.97),(.68,1.17),(.8,.77),(1,.57)])
    for f,h,db in [(528,149,-27),(550,125,-27),(566,136,-25),(584,166,-27),(607,96,-26)]:
        plunge(f,h,db)
    fx(568,burst(.081,2480,2.1,52),-31,-.08)
    fx(570,burst(.064,1071,.53,55),-35)
    fx(668,burst(.15,203,1.2,15),-35,-.2)
    reed(704,3.29,69,-22,[(0,1.29),(.26,.81),(.46,1.21),(.72,1.09),(1,.56)],True)
    plunge(785,142,-27)
    # Vortex, air intake, then a much smaller refill.
    fx(830,burst(.2,432,.52,24),-31)
    t=time(3.51)
    x=(sound.norm(noise(t,78,390),0)+.64*sound.norm(noise(t,541,4680),0))
    x*=np.interp(t,[0,.21,1.32,1.91,2.18,2.46,3.5],[0,.91,1,.32,.86,.14,0])
    fx(834,x*(1+.23*wav(3.9,t)),-25)
    for f in (890,897,903):plunge(f,98+(f-890)*4,-34)
    for f in (964,986):
        t=time(.31)
        fx(f,noise(t,175,1770)*np.sin(10*t),-34)
        fx(f+7,burst(.105,132,1,30),-35)
    reed(1006,.225,257,-31,[(0,.72),(.45,1),(1,1.63)])

    # Leave the near consonants clear of plucked harmonics.
    t=np.arange(s.samples)/SR
    for e in s.events:
        if e['speaker']=='M':
            q=t-e['startSample']/SR
            s.stems['music']*=np.interp(q,[-.15,-.045,.32,.51],[1,.45,.45,1])[:,None]
