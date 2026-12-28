"""Pitch and tone of the approved Marv-tone-with-Gus audition, on 48 kHz mono speech."""

import numpy as np
import parselmouth
from parselmouth.praat import call
from scipy import signal
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, gaussian_filter1d, uniform_filter1d

import sound

RATE = sound.rate


def deadpan(x):
    """Lower and narrow the pitch contour without shifting the words or formants."""
    margin = round(.075 * RATE)
    padded = parselmouth.Sound(np.pad(x, margin), RATE)
    manipulation = call(padded, "To Manipulation", .005, 62, 280)
    tier = call(manipulation, "Extract pitch tier")
    count = call(tier, "Get number of points")
    if not count:
        return x  # No voiced sound to pitch, e.g. a whispered interjection.
    times = [call(tier, "Get time from index", i + 1) for i in range(count)]
    hz = np.array([call(tier, "Get value at index", i + 1) for i in range(count)])
    median = np.median(hz)
    center = np.clip(92 * (median / 100) ** .29, 86, 99)
    semitones = 12 * np.log2(hz / median)
    target = center * 2 ** (5 * np.tanh(semitones * .58 / 5) / 12)
    call(tier, "Remove points between", 0, padded.duration)
    for t, pitch in zip(times, np.clip(target, hz * .76, hz * 1.16)):
        call(tier, "Add point", t, pitch)
    call([manipulation, tier], "Replace pitch tier")
    audio = call(manipulation, "Get resynthesis (overlap-add)").values[0]
    return audio[margin:margin + len(x)].copy()


def _fade(x):
    edge = np.minimum(np.arange(len(x)), np.arange(len(x))[::-1])
    return x * np.clip(edge / (.002 * RATE), 0, 1)


def _equalize(x, hz, db, *, initial=False):
    if initial:
        taps, beta = 2401, 5.5
    else:
        taps, beta = 1841, 4.2
        grid = np.arange(0, RATE // 2 + 1, 5)
        db = PchipInterpolator(hz, db)(grid)
        hz = grid
    kernel = signal.firwin2(taps, hz, 10 ** (np.asarray(db) / 20), fs=RATE, window=("kaiser", beta))
    return signal.fftconvolve(x, kernel, mode="same")


def _spectrum(x, size, hop, fft=None):
    settings = dict(fs=RATE, nperseg=size, noverlap=size - hop, nfft=fft)
    freqs, _, spectrum = signal.stft(x, **settings)

    def reconstruct():
        return signal.istft(spectrum, **settings)[1][:len(x)]

    return freqs, spectrum, reconstruct


def _consonants(x, hz, db, *, tail=0):
    """Keep detail in consonants without boosting the same bands across vowels."""
    freqs, spectrum, reconstruct = _spectrum(x, 1536, 240, 1920)
    power = abs(spectrum) ** 2
    low = power[freqs < 1200].sum(0)
    high = power[freqs >= 3200].sum(0)
    ratio = 10 * np.log10((high + 1e-15) / (low + 1e-15))
    weight = gaussian_filter1d(np.clip((ratio + 25) / 19, 0, 1), 1.05)
    spectrum *= 10 ** (PchipInterpolator(hz, db)(freqs)[:, None] * weight / 20)
    if tail:
        strength = np.sqrt(power.sum(0))
        level = 20 * np.log10(strength / max(np.percentile(strength, 95), 1e-12) + 1e-9)
        quiet = gaussian_filter1d(np.clip((-level - 18) / 23, 0, 1), 2)
        spectrum *= 10 ** (-quiet * tail / 20)
    return reconstruct()


def _dry(x):
    """Use delayed prediction to attenuate likely room reflections, preserving phase."""
    _, spectrum, reconstruct = _spectrum(x, 1728, 384)
    y = spectrum[:407]
    order = 11
    delays = range(3, 3 + order)
    taps = np.stack([np.roll(y, i, axis=-1) for i in delays], axis=1)
    for j, delay in enumerate(delays):
        taps[:, j, :delay] = 0
    residual = y
    for _ in range(3):
        power = abs(residual) ** 2
        variance = uniform_filter1d(power, 3, axis=1)
        weight = 1 / (variance + power.max(axis=1, keepdims=True) * .002 + 1e-13)
        weighted = taps.conj() * weight[:, None, :]
        cov = weighted @ taps.transpose(0, 2, 1)
        diagonal = cov.diagonal(axis1=1, axis2=2).real.mean(axis=1)
        cov += np.eye(order)[None, :, :] * (.04 * diagonal[:, None, None] + .1)
        coeff = np.linalg.solve(cov, weighted @ y[:, :, None])
        residual = y - np.sum(taps * coeff, axis=1)
    floor = np.max(abs(y) ** 2) * 1e-11 + 1e-30
    original = gaussian_filter(abs(y) ** 2, (1.7, 1.25))
    direct = gaussian_filter(abs(residual) ** 2, (1.7, 1.25))
    y *= np.clip(np.sqrt((direct + floor) / (original + floor)), .28, 1) ** .6
    return reconstruct()


def _gaps(x):
    """Reduce low-level noise in the gaps and soften trailing energy."""
    _, spectrum, reconstruct = _spectrum(x, 1296, 240)
    power = gaussian_filter(abs(spectrum) ** 2, (1.15, 1.15))
    low, high = np.percentile(power, [6, 97], axis=1, keepdims=True)
    late = np.zeros_like(power)
    for i in range(4, power.shape[1]):
        late[:, i] = .91 * late[:, i-1] + .09 * power[:, i-4]
    ratio = (high * .0012 + low * 2 + late * .055) / (power + 1e-15)
    gain = np.clip(1 / (1 + ratio) ** .52, .31, 1) ** .77
    spectrum *= gaussian_filter(gain, (1.7, 1.1))
    return reconstruct()


def _level(x):
    # K-weighted playback level and peak limit from the approved comparison.
    w = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285],
                       [1, -1.69065929318241, .73248077421585], x)
    w = signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], w)
    return x * min(.089 / max(np.sqrt(np.mean(w ** 2)), 1e-12), .89 / max(abs(x).max(), 1e-12))


def rebalance(x):
    """Apply the tone audition to the earlier deadpan signal, before playback gain."""
    # Undo the earlier peak softening before the two frequency-dependent passes.
    x = np.arctanh(np.clip(x, -.999999999, .999999999))
    x = _equalize(x,
        [0,45,75,96,150,210,270,325,395,475,540,640,760,840,935,1080,1220,1450,1700,
         2000,2190,2370,2530,2700,2900,3080,3350,3520,3800,4100,4350,4650,4870,5100,
         5400,6000,7000,8200,9800,11500,12500,24000],
        [-22,-7,-2.7,-2.2,.85,2.7,3.1,2,-.2,-1.3,-2.7,-.7,2.6,3.4,1.6,-3.9,-5,
         -3.4,-2.2,-1.6,-.1,2.1,3,1,-3,-5.9,-6.5,-7.2,-4.9,-4.5,-7.3,-10.2,-12.8,
         -11,-6.7,-2,0,1.5,1.5,0,0,-8])
    x = _consonants(x, [0,1000,2000,2650,3060,3850,4800,5300,6000,7300,10100,12500,24000],
                    [0,0,1,1,6,5,11,9,7,5,5,0,0], tail=4)
    x = _equalize(x,
        [0,80,120,175,230,300,420,520,605,760,840,970,1080,1280,1550,1980,2380,2610,
         2870,3150,3400,3670,3970,4310,4660,4880,5340,6250,7450,8900,10400,11800,24000],
        [0,3,2,1,-1.5,-1.3,-.9,.7,.1,1,.9,-.2,-1.7,-1,-.8,0,.4,3,3,0,-.8,1,1.2,
         -1,-2,-2.5,-.8,1,1.8,2.2,.5,0,0])
    x = _consonants(x, [0,1200,2800,3050,3800,4800,5700,7450,10400,12000,24000],
                    [0,0,0,.2,3.8,5,3.8,3.4,2,0,0])
    return _level(_fade(_gaps(_dry(x))))


def finish(x):
    """Process a trimmed, paced Marv take exactly once, keeping its duration."""
    n = len(x)
    if n < 1728:
        x = np.pad(x, (0, 1728 - n))
    x = _equalize(deadpan(x),
        [0,45,75,108,150,210,310,415,580,810,1200,1600,2300,2850,3650,4450,5500,6700,
         8300,9800,11500,12500,24000],
        [-23,-11,-5,-4.5,-3,-1,-1,-1.4,-2.2,-2,0,-.6,1.1,.6,2.5,3.4,5.8,7.8,8.4,
         7.4,3,0,-6], initial=True)
    y = rebalance(_fade(sound.speech(x)))[:n]
    if len(y) != n or not np.isfinite(y).all() or y.std() < .004:
        raise ValueError("Invalid finished Marv recording")
    return y
