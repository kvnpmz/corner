"""Traffic outside the street door, dry paper inside, the clock on the wall."""
import numpy as np
import sound
from directions import when

GAIN=0.0
R=48000

def levels(e):
    return dict(pan=-.052 if e['speaker']=='M' else .052)

def design(session):
    rng=np.random.default_rng(31245)
    def air(n,lo,hi):
        return sound.filt(rng.normal(size=n),[lo,hi])
    def time(sec):
        return np.arange(round(sec*R))/R
    def bed(n,lo,hi,db,pan,fade):
        session.add('atmosphere',air(n,lo,hi),db=db,pan=pan,fade=fade)
    door=when('shot.desk.start')*1600
    bed(door+3000,82,890,-34,-.20,.09)
    t=time(1.65)
    phase=2*np.pi*(136*t-13*t*t)
    motor=.5*np.sin(phase)+.28*np.sin(2*phase)+.17*np.sin(3*phase)+air(len(t),100,410)*2
    session.add('atmosphere',motor/(1+((t-.48)*2.35)**2),db=-34,pan=.2,fade=.16)
    bed(session.samples,98,559,-50,.15,.15)
    bed(session.samples,240,2750,-62,-.25,.25)
    for f in range(67,session.samples//1600,30):
        t=time(.125)
        tick=air(len(t),780,2880)*np.exp(-t*170)+.16*np.sin(2*np.pi*t*(931 if f%60==7 else 746))*np.exp(-t*85)
        session.add('foley',tick,frame=f,db=-50,pan=.12,fade=.0012)
    def paper(start,end,level,pan):
        t=time((end-start)/30)
        sweep=np.sin(np.pi*t/t[-1])**.68
        x=air(len(t),380,2800)*sweep*(.57+.23*np.sin(94*t)+.2*np.cos(42*t))
        x+=.15*air(len(t),2000,5380)*sweep
        session.add('foley',x,frame=start,db=level,pan=pan,fade=.014)
    for move,frames,pan in [('out',34,.23),('pass',26,-.08),('back',19,.04)]:
        f=when('cue.'+move+'.peak')
        paper(f-frames,f+1,-40 if move=='pass' else -44,pan)
    for cue in ['take','finger']:
        t=time(.17)
        x=(air(len(t),115,560)*4+.11*air(len(t),540,5860))*np.exp(-46*t)
        session.add('foley',x,frame=when('cue.'+cue+'.peak'),db=-43,fade=.002)
