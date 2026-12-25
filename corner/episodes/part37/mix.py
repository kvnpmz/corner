"""Heard from the outside, with just a little slap off the door and brickwork."""
import numpy as np
import sound
from directions import when

GAIN = 0.0
TAU = 2*np.pi


def levels(event):
    return dict(pan=-.04 if event["speaker"] == "M" else .04)


def reflection(s, event, voice):
    s.add("atmosphere", sound.filt(voice,[180,2300]), line=event["id"],
          offset=1139, db=-44, fade=.004, pan=-.19)


def design(s):
    rng = np.random.default_rng(3714)

    def noise(t, lo, hi):
        return sound.air(rng,len(t),lo,hi)

    # Distant traffic through the archway, gravelly air above the engine note.
    s.fx("room", db=-49)
    for start, secs, hz, pan in [(0,4.3,91,-.31),("line.all.end",4.9,113,.33),
                                 ("line.pro.end",5.7,94,-.26),("line.rush.end",5.3,87,.33),
                                 ("line.record.end",5.1,122,-.29),("line.said.start",4.5,109,.27)]:
        t = sound.clock(secs)
        u = t/secs
        phase = TAU*hz*t*(1.09-.085*u)
        tires = noise(t,157,980)+.18*noise(t,650,2560)
        engine = np.sin(phase)+.31*np.sin(2*phase)+.23*np.sin(3*phase)
        car = (tires+.72*engine)/(1+(6.7*(u-.46))**2)
        s.add("atmosphere", np.column_stack((car*(1-u),car*u)), frame=start, pan=pan, db=-43, fade=.35)

    # Same dashboard speaker before and after. Resume on a downbeat, then
    # keep the bass audible under the one vibration and the name of the sender.
    song = sound.raw("audio/music/skyline_car.mp3")
    def radio(start, timecode, length, level, dip=False):
        t = sound.clock(length)
        i = round(timecode*sound.rate)
        x = song[i:i+len(t)]
        body = sound.filt(x,[46,1100])+.28*sound.filt(x,[160,3350])
        if dip:
            at = (when("moment.buzz")-start)/30
            body *= 1-.86*np.clip((t-at+.085)/.16,0,1)
        s.add("music", body, frame=start, db=level, pan=-.12, fade=.032)
    radio(0, 19.425, .65, -24)
    on = when("moment.radio")
    radio(on, 20.46, (s.samples-on*sound.spf)/sound.rate, -31, True)

    # Knuckle against tempered glass. Short decays at inharmonic frequencies.
    for f, freq in [(5,377),(14,364)]:
        t = sound.clock(.17)
        x = .85*noise(t,520,5400)*np.exp(-224*t)
        for k, amp, decay in [(1,1,53),(2.7,.48,56),(4.24,.28,86),(6.7,.21,119)]:
            x += amp*np.sin(TAU*k*freq*t)*np.exp(-decay*t)
        s.add("foley", x, frame=f, db=-25, pan=-.13, fade=.0007)

    def button(frame, level):
        t = sound.clock(.084)
        x = (noise(t,900,4500)+1.7*np.sin(TAU*682*t))*np.exp(-111*t)
        s.add("foley", x, frame=frame, db=level, fade=.001)

    # The motor takes the load, whines, slows down into the rubber stop.
    for f, frames, hz in [(21,28,213),(when("moment.close"),30,186)]:
        button(f-1,-36)
        t = sound.clock(frames/30)
        u = t*30/frames
        rate = hz*(1-.34*np.exp(-35*u)-.25*u**9+.011*np.sin(44*t))
        phase = np.cumsum(TAU*rate/sound.rate)
        motor = .79*np.sin(phase)+.36*np.sin(2*phase)+.18*np.sin(4*phase)
        felt = .36*noise(t,144,876)+.13*noise(t,880,3320)
        s.add("foley", motor+felt, frame=f, db=-29, fade=.043, pan=-.09)
        t = sound.clock(.116)
        stop = (noise(t,120,730)+np.sin(TAU*141*t))*np.exp(-44*t)
        s.add("foley", stop, frame=f+frames-1, db=-30, fade=.003)

    for at in [18,"line.ask.end-3","line.pro.end-4","line.third.end","line.order.end-5","moment.send+6"]:
        s.fx("cloth", at, db=-42, seconds=.36)
    button("moment.send",-33)
    t = sound.clock(.30)
    # A short, level haptic pulse, with a rattle from the phone case.
    phase = TAU*196*t
    rattle = np.maximum(0,np.cos(phase)-.6)*noise(t,1270,3660)
    x = np.sin(phase)+.83*np.sin(2*phase)+.48*np.sin(3*phase)+.37*np.sin(5*phase)
    s.add("foley", x+1.45*rattle, frame="moment.buzz", db=-21, pan=.1, fade=.013)
