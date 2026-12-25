"""A building alarm, steel, the filter and finally just the range."""
import numpy as np
from scipy.signal import resample_poly
import sound
import marv_pistol
import blocking as b
from directions import when

GAIN = 1.0


def levels(e):
    db = dict(gus=-20, four=-18.8, lockdown=-19.6, early=-18.9, down=-18.4)
    return dict(db=db.get(e['id'],-18.3), pan=-.055 if e['speaker']=='M' else .055)


def reflection(s, e, x):
    if e['id'] == 'gus':
        return
    for n, pan, db in [(877,.32,-38),(1460,-.36,-40),(2399,.15,-46)]:
        s.add('atmosphere',sound.filt(x,[225,4400]),line=e['id'],offset=n,pan=pan,db=db)


def design(s):
    rng=np.random.default_rng(392)
    def fx(frame, x, db, pan=0, fade=.002):
        s.add('foley',x,frame=frame,db=db,pan=pan,fade=fade)

    def metal(frame, length, freq, db):
        t = sound.clock(length)
        k = t/length
        impact = sound.air(rng,len(t),220,6000)*np.exp(-55*k)
        ring = sum(np.sin(2*np.pi*t*freq*a)*np.exp(-7*k)/a**.5 for a in [1,1.48,3.66,6.39])
        fx(frame,2*impact+ring,db,.02,.0007)

    s.fx('traffic', seconds=35/30, db=-36, fade=.078)
    # Repeating relay siren. Heard through glass, then directly.
    t = sound.clock(51/30)
    u = (t*1.85)%1
    pitch=440+241*np.sin(np.minimum(1,u*1.55)*np.pi/2)**2
    w = np.cumsum(pitch)*2*np.pi/48000
    horn=(np.sin(w)+.29*np.sin(3*w)+.2*np.sin(1.013*w))*np.interp(u,[0,.08,.74,.83,1],[.18,1,1,.18,.18])
    fx(8,horn*np.interp(t,[0,.87,.91,1.7],[.39,.39,1,1]),-26,.05,.01)
    t=sound.clock(17/30)
    fx(35,(sound.air(rng,len(t),80,480)+.32*sound.air(rng,len(t),1100,3300))*(.7+.25*np.sin(t*147)),-26,-.08,.015)
    metal(51,.49,82,-21)
    metal(55,.16,491,-31)
    metal(59,.44,136,-21)
    metal(60,.19,353,-29)
    # Fan winding down in Gus's ears as the pads meet.
    seal=when('moment.seal')
    t=sound.clock((seal+2-53)/30)
    fan=.68*np.sin(t*2*np.pi*119)+sound.air(rng,len(t),108,635)+.32*sound.air(rng,len(t),750,2450)
    s.add('atmosphere',fan,frame=53,db=-42,pan=.1,fade=.12)
    metal(126,.074,975,-40)
    for f,db in [(98,-43),(425,-44),(581,-44),(1108,-43),(1359,-41),(1432,-39),(1448,-39)]:
        s.fx('cloth',f,seconds=.34,db=db)
    s.fx('paper',1127,seconds=.58,db=-34,pan=.14)
    s.fx('knock',1146,seconds=.12,db=-38,pan=.17)
    s.fx('cloth',seal-17,seconds=.52,db=-35)
    s.fx('knock',seal-1,seconds=.15,db=-33)
    t=sound.clock(.46)
    breath = (sound.air(rng,len(t),375,1290)+.41*sound.air(rng,len(t),1300,4120))*np.sin(np.pi*(t/.46)**.72)**2
    fx(seal+5,breath,-39,0,.013)

    # Take just the report and room decay, ending before the case drops.
    bang=sound.raw(marv_pistol.SOUND)[31*1600:49*1600]
    for n,shift in zip(b.REPORTS,[100,98,101]):
        hit=when('line.gus.end') + n
        x=resample_poly(bang,100,shift)
        fx(hit,x,-17.7 if n!=b.REPORTS[-1] else -15.5,.04,.0003)
        fx(hit+1,sound.filt(x,[140,1450]),-27,-.21,.002)

    # Round off only the sharpest steel and range peaks before the AAC encode.
    foley = s.stems['foley']
    foley[:] = .51*np.tanh(foley/.51)

    # Leave room around the voice even at the two changes of perspective.
    foley[:65*sound.spf] *= .73
    foley[(when('line.gus.end')+b.REPORTS[0])*sound.spf:] *= .72
