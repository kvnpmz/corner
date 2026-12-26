"""Gus shouts once in this film, in his own voice with nothing done to it.

Corner's audition script always reads at Pocket's calm default setting, where he only ever speaks. The same voice
at the tool's liveliest setting really does shout. media/gus_shout.wav is that reading, exactly as the tool wrote it:

    pocket-tts generate --config english_2026-04.yaml --voice voices/javert.safetensors --temperature 1.0
        --text="Hey! Hey! Terry! I'm in here too!"

The two calls of "Hey!" only exist to work him up. What the film plays is the rest of it in one unbroken piece, with
the pause he left himself. Pitch, speed, tone and timing are untouched.
"""
from pathlib import Path

import numpy as np
import sound

TAKE = Path(__file__).resolve().parent / "media" / "gus_shout.wav"
FROM, TO = 2.21, 4.62                          # seconds: just before the T of "Terry", just after the end of "too"


def reading(key, name, raw):
    assert (key, name) == ("shout", "natural1")
    x = np.array(sound.raw(TAKE)[int(FROM * sound.rate):int(TO * sound.rate)])
    k = sound.rate // 200                      # 5 ms, both in silence, so the cut cannot click
    x[:k] *= np.linspace(0, 1, k, dtype="f")
    x[-k:] *= np.linspace(1, 0, k, dtype="f")
    return x
