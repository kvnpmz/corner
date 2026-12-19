"""Production constraints for the particular edit of Hard Boiled."""
import numpy as np
from scipy.io import wavfile

import acting
import props
import story


def inputs():
    return ["next/audio/foley.wav"]


def constraints(play, c):
    k = story.plan(play.shots, play.beats, play.events)

    def ear(f):
        p = play.pose("M", f)
        return acting.grip(p, "R", (2, 3)), p["H"] + p["R"]["head"] @ props.EAR

    def take(f):
        bag = play.pose("E", f)["bag"]
        return acting.grip(play.pose("G", f), "R"), acting.bag_mouth(*bag, .009)

    c.contact("open", (0, 60), ear, tolerance=.003, every=True)
    c.contact("signoff", (k.beats["earUp"]["peak"], k.n), ear, tolerance=.003, every=True)
    c.contact("offer", (k.take, k.take+4), take, tolerance=.004, every=True)
    c.ownership("gift", [(0,k.take,"bag"), (k.take,k.tucked,"gus hand"), (k.tucked,k.fetch,"gus pocket"),
                         (k.fetch,k.n,"gus hand")], lambda f: story.eggs(k,f)["gift"][0])
    c.ownership("last", [(0,k.dip,"bag"), (k.dip,k.release,"stranger hand"), (k.release,k.flash,"air"),
                         (k.flash,k.n,"burst")], lambda f: story.eggs(k,f)["last"][0])
    c.continuity("shell", lambda f: list(story.eggs(k,f)["gift"]))
    hz, samples = wavfile.read("next/audio/foley.wav")
    assert hz == c.rate
    amplitudes = np.max(abs(samples), axis=1)

    def onset(f, level):
        i = (f-3)*1600
        return i + int(np.flatnonzero(amplitudes[i:i+6*1600] > level)[0])

    c.foley("flash", k.flash, lambda: onset(k.flash, .23), tolerance_samples=100)
    c.foley("shell", k.crack, lambda: onset(k.crack, .06), tolerance_samples=160)
    c.foley("relay", k.click, lambda: onset(k.click, .13), tolerance_samples=200)
