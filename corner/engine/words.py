"""When each word of a take is spoken, so a cut, a look or a nod can land on it.

`corner build N voices` asks the local speech model once for every take, and one answer gives both
the words and their times. It is kept with the audition. Words after a pause are placed by the sound
itself and the others are good to about three frames. A take the model lost gets an estimate from
its pauses and syllables, which can be off by ten.
"""

from difflib import SequenceMatcher
import re

import numpy as np

import subtitles

SYLLABLE = 0.08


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
    """Give each written word the time of the heard one, also where the model wrote one for 1 or misheard it.

    A word it skipped sits between its neighbours. None if fewer than half of the words are the same.
    """
    words = [plain(word) for word in text.split()]
    times, same = np.full(len(words), np.nan), 0
    for how, a, b, c, d in SequenceMatcher(None, words, [plain(word) for word, _ in heard], False).get_opcodes():
        same += (b - a) * (how == "equal")
        if b - a == d - c:
            times[a:b] = [max(0.0, at) for _, at in heard[c:d]]
    if same * 2 < len(words) or not same:
        return None
    known = np.flatnonzero(np.isfinite(times))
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


def measure(x, text, heard):
    """When each word of a trimmed take starts, from the words the speech model heard in it. None if it lost the line."""
    times = align(text, heard)
    return times and settle(x, text, times)
