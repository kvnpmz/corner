"""Dry soles on a brick path. Follow the ankle lift stored in the final blocking."""
import json
from pathlib import Path

import numpy as np
from scipy import signal

RATE = 48000
SAMPLES = 1600


def contacts():
    # The rig lifts one ankle by max(0, side * walk) * 8 cm. The downward
    # zero crossing is the footfall. Interpolate across frames before spotting it.
    anim = json.loads(Path(__file__).with_name("animation.json").read_text())
    index = anim["columns"].index("walk")
    cues = []
    for actor in "MGF":
        walk = np.array(anim["actors"][actor])[:,index]
        for i in np.flatnonzero(np.diff(np.signbit(walk))):
            if i < 65:
                continue
            fraction = walk[i] / (walk[i]-walk[i+1])
            frame = int(i) + float(fraction)
            side = "L" if walk[i] > 0 else "R"
            cues.append((frame,actor,side))
    return sorted(cues)


def shoe(rng, actor):
    """One pressure envelope and an irregular, soft friction tail. No tuned hit."""
    stretch = rng.uniform(.86, 1.16)
    t = np.arange(round(RATE * stretch * rng.uniform(.18,.255))) / (RATE * stretch)
    def band(lo, hi):
        sos = signal.butter(2,[lo,hi],btype="bandpass",fs=RATE,output="sos")
        y = signal.sosfilt(sos,rng.standard_normal(t.size))
        return y / np.std(y)
    body = dict(M=190, G=233, F=304, C=292)[actor] * rng.uniform(.86,1.14)
    r = rng.uniform(.003,.008)
    pressure = (1 - np.exp(-t/r)) ** 1.6 * np.exp(-t/rng.uniform(.031,.052))
    bottom = band(body*.50, body*1.52)
    upper = band(325,rng.uniform(690,1100))
    # A little sand moves with the leather. Its loudness is independent of weight.
    grain = band(rng.uniform(610,1040),rng.uniform(1750,3900))
    knots = np.linspace(0,t[-1],int(rng.integers(17,44)))
    grit = np.interp(t,knots,rng.beta(1.7,2.5,len(knots)))
    drag = np.exp(-.5*((t-rng.uniform(.025,.093))/rng.uniform(.019,.053))**2)
    amount = rng.uniform(.045,.20) * (1.45 if actor in 'FC' else .85)
    sole = pressure * (bottom + upper*rng.uniform(.15,.45)) + amount*grain*grit*drag
    sole *= np.clip(np.minimum(t/.005,(t[-1]-t)/.03),0,1)
    return np.tanh(sole*.82)


def walk_track(size):
    rng = np.random.default_rng(702377)
    out = np.zeros((size,2),np.float32)
    log = []
    # Favour a different walker as the camera cuts. Keep the off-camera group
    # well back. Allow a shoe to brush the ground without making an audible beat.
    accent = [(78,126), (273,322), (531,587), (855,928), (1150,1242)]
    def spot(f, actor, side, db, kind):
        x = shoe(rng,actor)
        pan = dict(M=.04, G=.31, F=-.32, C=-.22)[actor]
        pan += (.035 if side=="L" else -.035) + rng.uniform(-.036,.036)
        gains = np.array([1-pan,1+pan])
        start = round(f*SAMPLES)
        env = 10**(db/20)/np.sqrt(np.mean(x*x))
        out[start:start+len(x)] += x[:,None]*gains*env
        log.append(dict(actor=actor,side=side,frame=round(f,4),sample=start,
                        length=len(x),rms=round(db,2),kind=kind))
    last = -100
    for f,k,side in contacts():
        front = any(a<=f<b for a,b in accent)
        if k=="G" and (194<=f<306 or 910<=f<967):
            front = True
        if k=="F" and 786<=f<846:
            front = True
        chance = dict(M=.74,G=.26,F=.18)[k] + (.23 if front else 0)
        if 707<f<827:
            chance *= .60
        # No double clack across walkers. Keep a few exact hero contacts.
        hero = (k=="M" and int(np.ceil(f)) in (559,579,1183))
        if not hero and (rng.random()>chance or f-last < rng.uniform(6.3,10.6)):
            continue
        db = dict(M=-42.8,G=-46.8,F=-48.3)[k] + rng.uniform(-4.7,2.5)
        if front:
            db += 3.6 if k=="M" else 4.5
        if hero:
            db = -38.6
        if 699<f<811:
            db -= 4
        if side=="L" and k=="M":
            db += 1.
        spot(f,k,side,db,"walk")
        last=f
    return out, sorted(log,key=lambda x:x["sample"])
