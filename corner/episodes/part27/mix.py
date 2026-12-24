"""Hall acoustics, a phone on vibrate, a sole on tile. No score.
Local Corner stem selects in media/, original frames at 30 fps.
    tile: Part 23, foley [291, 327)
    rubber: Part 23, foley [1244, 1249)
    hall: Part 23, atmosphere [1181, 1543)
    road: Part 20, atmosphere [68, 129)
    motor: Part 20, foley [570, 578)
    slide: Part 25, foley [1345, 1384)
    sleeve: Part 25, foley [881, 893)
    click: Part 25, foley [1096, 1103)
    shoes: Part 23, foley [486, 494)
    hinge: Part 25, foley [584, 599)
"""
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
import sound
import blocking as b

GAIN = 2.3
MEDIA = Path(__file__).parent / "media"


def levels(e):
    level = dict(signal=-18.6, hang=-19.4, second=-21., look=-19., nod=-18.4,
                 bob=-18.35, eyes=-18.7, heard=-20.6, yes=-19.4, answer=-17.6)
    return dict(db=level.get(e["id"],-18.25),pan={"M":-.047,"G":.062,"B":0}[e["speaker"]])


def process(e,x):
    y = sound.speech(x)
    if e["id"]=="sunday":
        return sound.filt(y,[295,4350])
    if e["id"] in ("yes","second"):
        # Pull the chest out as Marv tries to match the whisper.
        return .41*y + .61*sound.filt(y,[430,6800])
    return y


def reflection(s,e,x):
    if e["speaker"]=="B":
        return
    for delay,db,pan in [(731,-39,.29),(1251,-42,-.34),(2247,-46,.21)]:
        s.add("atmosphere",sound.filt(x,[220,4300]),line=e["id"],offset=delay,db=db,pan=pan)


def design(s):
    def clip(name,a=0,z=None,speed=100):
        y = sound.raw(MEDIA/(name+".wav"))[a*1600:None if z is None else z*1600]
        return y if speed==100 else resample_poly(y,100,speed)
    def fx(f,x,db,pan=0.,fade=.002):
        s.add("foley",x,frame=f,db=db,pan=pan,fade=fade)
    room = clip("hall")
    bed = np.tile(room,5)[:s.samples]
    s.add("atmosphere",bed,db=-49,pan=.14,fade=.2)
    s.add("atmosphere",bed[::-1],db=-53,pan=-.39,fade=.2)
    s.add("atmosphere",clip("road"),db=-32,pan=-.22,fade=.18)
    for j,f in enumerate([0,4,10,14,20,24,30,34,40,44,50]):
        start = [1,11,19,29][j%4]
        fx(f,clip("tile",start,start+6,[115,87,122,94][j%4]),-32+3*(12<f<47),.42*np.sin((f-21)*.17))
    for f,db,pan,speed in [(6,-35,-.25,72),(25,-35,.26,64),(49,-39,-.19,85),
                          (216,-40,.2,83),(242,-38,-.19,74),(645,-43,.23,94),
                          (738,-37,.17,82),(762,-39,-.16,85),(811,-38,.21,87),
                          (1089,-35,.23,85),(1141,-33,-.12,94)]:
        fx(f,clip("sleeve",speed=speed),db,pan)
    fx(158,clip("slide",0,23),-34,-.15)
    fx(174,clip("slide",34,39,118),-31,-.11)
    for f,speed in [(203,104),(218,99)]:
        fx(f,clip("motor",speed=speed),-26,-.09,.009)
    fx(b.PLANT,clip("tile",11,18),-35,.21,.0007)
    fx(b.PLANT, sound.filt(clip("rubber",speed=98),[590,3300]),-24,.2,.008)
    fx(b.PLANT,clip("shoes",2,8,speed=161),-32,.21,.0015)
    fx(b.PLANT+1,sound.filt(clip("rubber",speed=137)[::-1],450,"highpass"),-28,.18,.017)
    # Increasing proximity through the wood. Stop short of the whispered warning.
    for j,(f,db) in enumerate([(1003,-38),(1023,-35),(1042,-32),(1060,-29),(1080,-27)]):
        a = 1 if j%2 else 11
        shoe = clip("tile",a,a+7,78+10*(j%2))
        fx(f,sound.filt(shoe,400+125*j,"lowpass"),db,.19,.001)
        fx(f+1,clip("shoes",2,8,73+3*j),db-8,.21)
    fx(b.TURN,clip("hinge",speed=80),-36,.25)
    fx(b.TURN+17,clip("click",speed=137),-32,.24,.0007)
