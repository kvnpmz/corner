"""Small room, still cups. Cloth movement follows the two gestures."""
import numpy as np
from readings import HERE, OUT, sound, conform
from board import compose
import subprocess as sp
import re

events = conform()
n = compose(events)["frames"]*sound.spf
folder = HERE.parent/"audio/part15"
stems={k:np.zeros((n,2),"f") for k in ("dialogue","atmosphere","foley","music")}
rng=np.random.default_rng(1513)
for e in events:
    x=sound.speech(sound.wav(e["path"]))
    sound.add(stems["dialogue"], x, e["start"]/30, -18, -.075 if e["speaker"]=="M" else .075, fade=.005)
    if e["id"] in ("cake","light"):
        for offset in ([7,45] if e["id"]=="cake" else [-2,16]):
            cloth=sound.filt(rng.standard_normal(14880), [500,2900])*np.hanning(14880)**2
            sound.add(stems["foley"], cloth, (e["start"]+offset)/30, -46, -.27 if e["speaker"]=="M" else .27)
room=sound.filt(rng.standard_normal((n,2)),[85,560])
sound.add(stems["atmosphere"],room,0,-49,fade=.21)
# The dry exchange has no score. Retain a digital-zero music stem.
sound.master(folder,stems,.5)
p=sp.run(["ffmpeg","-hide_banner","-i",folder/"mix.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True,check=True)
print(p.stderr.split("Summary:")[-1])
