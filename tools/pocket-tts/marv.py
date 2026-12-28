"""Apply Marv's approved pacing once, before Corner measures and caches the take."""

from pathlib import Path
import re
import shutil
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corner" / "engine"))
import sound


def pace(text, seconds):
    words = len(re.findall(r"\w+(?:['’-]\w+)*", text))
    return min(1.07, max(1.0, 5.5 * seconds / max(words, 1)))


def tighten(source, output, text):
    # Measure the spoken part on Corner's 48 kHz clock, as in the audition.
    raw = sound.raw(source)
    start, end = sound.trim_bounds(raw, source)
    factor = pace(text, (end - start) / sound.rate)
    if factor <= 1.0005:
        shutil.copyfile(source, output)
        return

    rate = 24000
    speech = resample_poly(raw[start:end].astype(float), 1, 2)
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
    # Match the audition's quiet margins. Corner removes them before scheduling.
    wavfile.write(output, rate, np.pad(pcm, round(rate * 0.30)))


if __name__ == "__main__":
    tighten(*sys.argv[1:])
