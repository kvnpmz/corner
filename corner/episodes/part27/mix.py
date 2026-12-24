"""Hall acoustics, a phone on vibrate, footsteps inside and the owner's Neon Drive bed.
Local Corner stem selects in media/, original frames at 30 fps.
    tile: Part 23, foley [291, 327)
    hall: Part 23, atmosphere [1181, 1543)
    road: Part 20, atmosphere [68, 129)
    motor: Part 20, foley [570, 578)
    sleeve: Part 25, foley [881, 893)
    click: Part 25, foley [1096, 1103)
    shoes: Part 23, foley [486, 494)
    hinge: Part 25, foley [584, 599)
"""
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from scipy.io import wavfile
import sound
import blocking as b

GAIN = 1.95
MEDIA = Path(__file__).parent / "media"


def levels(e):
    level = dict(quiet=-19.3, ring=-19.7, heard=-19.6, shock=-17.6, lower=-19.,
                 married=-17.95, news=-17.9, menu=-17.9, wish=-17.65)
    return dict(db=level.get(e["id"],-18.25),pan={"M":-.047,"G":.062,"B":0}[e["speaker"]])


def process(e,x):
    y = sound.speech(x)
    if e["id"] in ("ring","heard"):
        return .53*y+.49*sound.filt(y,[365,7400])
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
    # Footsteps from the stairs give way to the held silence on the landing.
    for j,f in enumerate([2,8,13,19,25,31,36]):
        start=[1,11,19,29][j%4]
        fx(f,clip("tile",start,start+6,[115,87,122,94][j%4]),-33,.32*np.sin((f-21)*.17))
    for f,db,pan,speed in [(263,-38,-.19,74),(328,-38,-.21,83),(369,-40,-.13,97),
                          (401,-41,-.06,92),(663,-38,-.16,85),(844,-40,.19,97)]:
        fx(f,clip("sleeve",speed=speed),db,pan)
    for f,speed in [(b.BUZZ,104),(b.BUZZ+15,99)]:
        fx(f,clip("motor",speed=speed),-26,-.09,.009)
    # Increasing proximity through the wood. Stop short of the whispered warning.
    for j,(f,db) in enumerate([(990,-38),(1010,-35),(1029,-32),(1047,-29),(1063,-27)]):
        a = 1 if j%2 else 11
        shoe = clip("tile",a,a+7,78+10*(j%2))
        fx(f,sound.filt(shoe,400+125*j,"lowpass"),db,.19,.001)
        fx(f+1,clip("shoes",2,8,73+3*j),db-8,.21)
    fx(b.TURN,clip("hinge",speed=80),-36,.25)
    fx(b.TURN+17,clip("click",speed=137),-32,.24,.0007)

    rate,track=wavfile.read(MEDIA/"neon_drive_bed.wav")
    assert rate==sound.rate and len(track)>=s.samples and track.shape[1]==2
    # Pull back under the first exchange, then leave space for the last two lines.
    t=np.arange(s.samples)/sound.spf
    gain=np.interp(t,[0,28,53,227,264,465,509,1249,1306,1440,1473,1570,1583],
                     [7,7,0,0,-2,-2,0,0,-2,-2,-4,-4,-15])
    music=track[:s.samples].astype("f")*(10**(gain/20)/32768)[:,None]
    s.add("music",music,db=-38.1,fade=.19)
