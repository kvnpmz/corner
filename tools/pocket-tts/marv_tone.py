"""Pitch and finish of the approved closer Marv audition, on 48 kHz mono speech."""

import numpy as np
import parselmouth
from parselmouth.praat import call
from scipy import signal

import sound

RATE = sound.rate
FLATTEN = .8
SOFTEN = 4.5


def deadpan(x):
    """Lower and narrow the pitch contour without shifting the words or formants.

    Each swing is first pulled toward the median by FLATTEN, then the contour is centred and limited.
    """
    margin = round(.075 * RATE)
    padded = parselmouth.Sound(np.pad(x, margin), RATE)
    manipulation = call(padded, "To Manipulation", .005, 62, 280)
    tier = call(manipulation, "Extract pitch tier")
    count = call(tier, "Get number of points")
    if not count:
        return x
    times = [call(tier, "Get time from index", i + 1) for i in range(count)]
    hz = np.array([call(tier, "Get value at index", i + 1) for i in range(count)])
    median = np.median(hz)
    flat = median * (hz / median) ** FLATTEN
    center = np.clip(92 * (median / 100) ** .29, 86, 99)
    target = center * 2 ** (5 * np.tanh(12 * np.log2(flat / median) * .58 / 5) / 12)
    call(tier, "Remove points between", 0, padded.duration)
    for t, pitch in zip(times, np.clip(target, flat * .76, flat * 1.16)):
        call(tier, "Add point", t, pitch)
    call([manipulation, tier], "Replace pitch tier")
    audio = call(manipulation, "Get resynthesis (overlap-add)").values[0]
    return audio[margin:margin + len(x)].copy()


def _soften(x):
    """Cut SOFTEN dB above 7.5 kHz, which brings the s sounds to the level of Gus's."""
    taps = signal.firwin2(2401, [0, 5600, 7500, 24000], 10 ** (np.array([0, 0, -SOFTEN, -SOFTEN]) / 20), fs=RATE,
                          window=("kaiser", 5.5))
    return signal.fftconvolve(x, taps, mode="same")


def _fade(x):
    edge = np.minimum(np.arange(len(x)), np.arange(len(x))[::-1])
    return x * np.clip(edge / (.002 * RATE), 0, 1)


def _level(x):
    w = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285],
                       [1, -1.69065929318241, .73248077421585], x)
    w = signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], w)
    return x * min(.089 / max(np.sqrt(np.mean(w ** 2)), 1e-12), .89 / max(abs(x).max(), 1e-12))


def finish(x):
    """Process a trimmed, paced Marv take exactly once, keeping its duration.

    The voice has its own top end, so the take gets the pitch step, the cut on the s sounds and then the
    dialogue treatment every other voice gets in the mix. Corner skips that treatment for these takes.
    """
    y = _level(sound.speech(_fade(_soften(deadpan(x)))))
    if len(y) != len(x) or not np.isfinite(y).all() or y.std() < .004:
        raise ValueError("Invalid finished Marv recording")
    return y
