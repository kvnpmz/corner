"""Finish Marv's Pocket TTS recording before Corner auditions and caches it."""

from pathlib import Path
import re
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "corner" / "engine")]
import marv_tone
import sound


def pace(text, seconds):
    words = len(re.findall(r"\w+(?:['’-]\w+)*", text))
    return min(1.07, max(1.0, 5.5 * seconds / max(words, 1)))


def tighten(x, text):
    factor = pace(text, len(x) / sound.rate)
    if factor <= 1.0005:
        return x

    rate = 24000
    speech = resample_poly(x, 1, 2)
    # Feed silence through atempo at both ends to protect the first and last consonants.
    pad = round(rate * 0.14)
    data = subprocess.check_output(
        ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-filter_threads", "1",
         "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "pipe:0",
         "-af", f"atempo={factor:.6f}", "-f", "f32le", "pipe:1"],
        input=np.pad(speech, pad).astype("<f4").tobytes(),
    )
    first, last = round(pad / factor), round((pad + len(speech)) / factor)
    timed = np.frombuffer(data, "<f4")[first:last]
    if len(timed) != last - first or not np.isfinite(timed).all():
        raise ValueError("Invalid timed Marv recording")
    pcm = np.clip(np.rint(timed * 32768), -32768, 32767).astype(np.int16)
    return resample_poly(pcm.astype(float) / 32768, 2, 1)


def record(source, output, text):
    x = sound.wav(Path(source)).astype(float)
    y = marv_tone.finish(tighten(x, text))
    # Match the Pocket launcher format. Corner trims these margins before scheduling.
    pcm = np.clip(np.rint(resample_poly(y, 1, 2) * 32768), -32768, 32767).astype("<i2")
    wavfile.write(output, 24000, np.pad(pcm, 7200))


if __name__ == "__main__":
    record(*sys.argv[1:])
