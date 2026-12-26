"""When each word of a take is spoken, so a cut, a look or a nod can land on it.

`corner build N voices` asks the local speech model once for every take and keeps the answer with
the audition. Words after a pause are placed by the sound itself and the others are good to about
three frames. A take without an answer gets an estimate from its pauses and syllables, which can
be off by ten.
"""

from difflib import SequenceMatcher
from pathlib import Path
import hashlib
import re

import numpy as np

import subtitles

MODEL = Path("/workspace/tools/parakeet/models/asr/int8")
STEP, SYLLABLE = 0.08, 0.08


def plain(word):
    """A word as a reference spells it: small letters and digits, no punctuation."""
    return re.sub(r"[\W_]+", "", word.lower())


def names(text):
    """One reference for each word of a line. A repeated word is counted, as in that.1 and that.2."""
    words = [plain(word) for word in text.split()]
    seen, out = {}, []
    for word in words:
        seen[word] = seen.get(word, 0) + 1
        out.append(f"{word}.{seen[word]}" if words.count(word) > 1 else word)
    return out


def estimate(x, text):
    """Seconds into a trimmed recording at which each word starts, from its pauses and syllables."""
    words = text.split()
    cuts = [0] + [i + 1 for i, word in enumerate(words[:-1]) if subtitles.strength(word)] + [len(words)]
    phrases = [words[a:b] for a, b in zip(cuts, cuts[1:])]
    begins = [at for at, _ in subtitles.starts(x, [" ".join(p) for p in phrases])]
    spoken = subtitles.pauses(x)[1]
    out = []
    for phrase, begin, end in zip(phrases, begins, [*begins[1:], len(x) / 48000], strict=True):
        low, high = (spoken[min(int(at * 100), len(spoken) - 1)] for at in (begin, end))
        share = np.cumsum([0, *(subtitles.weight(word) for word in phrase)])
        out += [begin, *(float(np.searchsorted(spoken, low + (high - low) * u)) / 100 for u in share[1:-1] / share[-1])]
    return out


def align(text, heard):
    """Give each written word the time of the heard one. A word the model missed sits between its neighbours."""
    words = [plain(word) for word in text.split()]
    times = np.full(len(words), np.nan)
    for a, b, n in SequenceMatcher(None, words, [plain(word) for word, _ in heard], False).get_matching_blocks():
        for i in range(n):
            times[a + i] = max(0.0, heard[b + i][1])
    known = np.flatnonzero(np.isfinite(times))
    if len(known) * 2 < len(words) or not len(known):
        return None
    share = np.cumsum([0, *(subtitles.weight(word) for word in words)])[:-1]
    if known[0] > 0:
        times[0], known = 0.0, np.r_[0, known]
    return np.round(np.interp(share, share[known], times[known]), 3).tolist()


def settle(x, text, times):
    """Move each word out of the silences: the model hears a word coming before it is spoken."""
    size = [SYLLABLE * subtitles.weight(word) for word in text.split()]
    times = [0.0, *times[1:]]
    for _, a, b in subtitles.pauses(x)[0]:
        times = [b if a - 0.02 <= at < b else at for at in times]
        before = [i for i, at in enumerate(times) if 0 < at < a]
        if b - a >= 0.15 and before:
            times[before[-1]] = min(times[before[-1]], a - size[before[-1]])
    for i in range(1, len(times)):
        times[i] = max(times[i], times[i - 1] + size[i - 1])
    last = len(x) / 48000
    for i in reversed(range(1, len(times))):
        last = times[i] = min(times[i], last - 0.04)
    return [round(float(max(0.0, at)), 3) for at in times]


def starts(event, recording):
    """Take-relative seconds from the audition, or the same pause estimate for every reader."""
    return event.get("words") or estimate(recording(event["path"]), event["text"])


def picture(event, seconds):
    """Map a take-relative onset to the picture containing its sample, bounded by the line."""
    first = event.get("startSample", event["start"] * 1600)
    return min(event["end"] - 1, (first + round(seconds * 48000)) // 1600)


def frame(event, name, recording):
    """The frame on which one word of a placed line begins."""
    text = event["text"]
    options = names(text)
    subtitles.require(name in options, f"word.{event['id']}.{name}",
                      "say which one, " + " or ".join(o for o in options if o.startswith(name + "."))
                      if any(o.startswith(name + ".") for o in options) else f"use a word of the line: {' '.join(options)}")
    return picture(event, starts(event, recording)[options.index(name)])


def _filters(rate=16000, size=512, bands=128):
    knots = np.linspace(0, 15 + np.log(rate / 2000) * 27 / np.log(6.4), bands + 2)
    knots = np.where(knots >= 15, 1000 * np.exp(np.log(6.4) / 27 * (knots - 15)), knots * 200 / 3)
    f = np.linspace(0, rate / 2, size // 2 + 1)
    rise = (f - knots[:-2, None]) / np.diff(knots)[:-1, None]
    fall = (knots[2:, None] - f) / np.diff(knots)[1:, None]
    return np.maximum(0, np.minimum(rise, fall)) * (2 / (knots[2:] - knots[:-2]))[:, None]


def _features(x, filters):
    x = np.pad(np.r_[x[0], x[1:] - 0.97 * x[:-1]], 256)
    cut = np.lib.stride_tricks.sliding_window_view(x, 512)[::160] * np.pad(np.hanning(401)[:400], 56)
    s = np.log(abs(np.fft.rfft(cut)) ** 2 @ filters.T + 2**-24).T
    return ((s - s.mean(1, keepdims=True)) / (s.std(1, ddof=1, keepdims=True) + 1e-5)).astype("f")


def alignment_key(x, text):
    samples = np.asarray(x)
    return (text, samples.dtype.str, samples.shape, hashlib.sha256(samples.tobytes()).digest())


def listen(takes, folder=MODEL):
    """When each word starts, in seconds, for (trimmed samples at 48 kHz, text) pairs, from the local speech model.

    None stands for a take the model could not follow, and for every take when the model is not installed.
    """
    if not folder.is_dir():
        return [None] * len(takes)
    from recognition import batch
    return batch("alignment", (alignment_key(*take) for take in takes),
                 lambda first, fds: _listen([takes[i] for i in first], folder))


def _listen(takes, folder):
    import onnxruntime
    from scipy.signal import resample_poly

    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = 3
    encoder, decoder = (onnxruntime.InferenceSession(str(folder / name), options, providers=["CPUExecutionProvider"])
                        for name in ("encoder-full.int8.onnx", "decoder_joint-model.int8.onnx"))
    vocabulary = [row.rsplit(" ", 1)[0] for row in (folder / "vocab.txt").read_text(encoding="utf-8").splitlines()]
    blank, filters = len(vocabulary) - 1, _filters()
    sound, length = (i.name for i in encoder.get_inputs())
    inputs = decoder.get_inputs()
    names_in = [i.name for i in inputs]
    out = []
    for x, text in takes:
        f = _features(resample_poly(np.pad(np.asarray(x, float), 4800), 1, 3), filters)
        coded = encoder.run(None, {sound: f[None], length: np.array([f.shape[1]], np.int64)})[0]
        memory = [np.zeros([d if isinstance(d, int) else 1 for d in i.shape], "f") for i in inputs[3:]]
        token, t, stuck, heard = blank, 0, 0, []
        while t < coded.shape[2]:
            step = [coded[:, :, t:t + 1], np.array([[token]], np.int32), np.array([1], np.int32), *memory]
            scores, _, *after = decoder.run(None, dict(zip(names_in, step, strict=True)))
            scores = scores.reshape(-1)
            best, jump = int(scores[: blank + 1].argmax()), int(scores[blank + 1 :].argmax())
            if best != blank:
                piece = vocabulary[best]
                if piece.startswith("▁") or not heard:
                    heard.append([piece.lstrip("▁"), t * STEP - 0.1])
                else:
                    heard[-1][0] += piece
                token, memory, stuck = best, after[:2], stuck + 1
            if best == blank or stuck > 10:
                jump = max(1, jump)
            if jump:
                t, stuck = t + jump, 0
        times = align(text, heard)
        out.append(times and settle(x, text, times))
    return out
