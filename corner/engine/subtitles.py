"""Subtitles drawn into the picture, so they survive every upload.

The words come from the approved script and the times from the locked recordings. Compiling the
directions writes candidate.srt, and every movie draws exactly the text and times of that file.
Layout is measured on the delivered 720 by 1280 picture and scaled down for smaller previews.
The text keeps clear of the buttons and captions that phone apps lay over a vertical video.
"""
from functools import lru_cache
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = Path(__file__).resolve().parent / "fonts/Inter-Bold.ttf"
WIDTH, HEIGHT, STEP = 720, 1280, 1600
SIZE, LEADING, STROKE, MARGIN = 44, 54, 5, 24
MEASURE = 500
SAFE = 132, 1040
PLACES = dict(low=1000, high=330)
LINGER, READING, SHORTEST, LONGEST, AFTER_CUT, BLINK = 8, 18, 24, 45, 12, 3
PAUSE = 0.25
LETTERS, OUTLINE = (255, 255, 255), (14, 11, 10)
SENTENCE, CLAUSE = re.compile(r'[.!?…]["”’)]*$'), re.compile(r'[,;:—–]["”’)]*$')
DASH = re.compile(r"[‒–—―]|(?<!\w)-|-(?!\w)")
JOINING = set("and but or so because that when while if than then who which where to for in on at of with from".split())


def require(ok, where, fix):
    if not ok:
        raise ValueError(f"{where}: {fix}")


@lru_cache
def face():
    return ImageFont.truetype(FONT, SIZE)


@lru_cache(4096)
def width(text):
    return face().getlength(text)


@lru_cache(4096)
def drawable(character):
    """A character the font lacks draws the same box as a character that cannot exist."""
    blank = face().getmask("\uffff")
    mask = face().getmask(character)
    return character.isspace() or (mask.size, bytes(mask)) != (blank.size, bytes(blank))


def strength(word):
    """How naturally a reader pauses after this word."""
    return 3 if SENTENCE.search(word) else 2 if CLAUSE.search(word) else 0


def lines(words):
    """The words on one or two balanced lines, or None when they need more room."""
    if width(" ".join(words)) <= MEASURE:
        return [" ".join(words)]
    best = None
    for i in range(1, len(words)):
        top, bottom = " ".join(words[:i]), " ".join(words[i:])
        if max(width(top), width(bottom)) > MEASURE:
            continue
        cost = abs(width(top) - width(bottom)) / MEASURE + 0.15 * (width(top) > width(bottom))
        cost -= 0.2 * strength(words[i - 1]) + 0.12 * (words[i].lower() in JOINING)
        if best is None or cost < best[0]:
            best = cost, [top, bottom]
    return best and best[1]


def pieces(text):
    """Split a line that is too long for the screen, at the places a reader would pause."""
    words = text.split()
    best = {0: (0.0, None)}
    for end in range(1, len(words) + 1):
        for start in range(end - 1, -1, -1):
            if start not in best or lines(words[start:end]) is None:
                continue
            size = width(" ".join(words[start:end])) / (2 * MEASURE)
            cost = best[start][0] + 1 + (1 - size) ** 2 * 0.5
            if end < len(words):
                cost -= 0.25 * strength(words[end - 1]) + 0.2 * (words[end].lower() in JOINING)
            if end not in best or cost < best[end][0]:
                best[end] = cost, start
    require(len(words) in best, repr(text), "a word is too long for one subtitle line")
    cuts, end = [], len(words)
    while end:
        start = best[end][1]
        cuts.append(" ".join(words[start:end]))
        end = start
    return cuts[::-1]


def sentences(text):
    parts = [[]]
    for word in text.split():
        parts[-1].append(word)
        if strength(word) == 3:
            parts.append([])
    return [" ".join(p) for p in parts if p]


def weight(text):
    """Rough speaking time in syllables. Numbers and capitals are read out one by one."""
    count = 0
    for word in re.findall(r"[^\W_]+(?:['’][^\W_]+)*", text):
        if word.isdigit() or word.isupper() and len(word) > 1:
            count += 2 * len(word)
        else:
            count += max(1, len(re.findall(r"[aeiouyáéíóúàèìòùäëïöü]+", word.lower().removesuffix("e"))))
    return max(1, count)


def pauses(x):
    """Pauses of a recording as (voiced seconds before it, start, end), and all voiced seconds.

    A sound under 40 ms does not end a pause, unless speech follows it closely: that is a first letter.
    """
    energy = (np.pad(x, (0, -len(x) % 480)).reshape(-1, 480).astype(float) ** 2).mean(1)
    voiced = energy > energy.max() * 0.066**2
    edges = np.flatnonzero(np.diff(np.r_[False, voiced, False])).reshape(-1, 2)
    for (_, before), (a, b), (after, _) in zip(edges, edges[1:], edges[2:]):
        if b - a < 4 and a - before >= 4 and after - b >= max(4, (a - before) / 2):
            voiced[a:b] = False
    edges = np.flatnonzero(np.diff(np.r_[False, voiced, False])).reshape(-1, 2)
    spoken = np.cumsum(voiced) / 100
    return [(float(spoken[a - 1]), a / 100, b / 100) for (_, a), (b, _) in zip(edges, edges[1:]) if b - a >= 4], spoken


def starts(x, parts):
    """When each part of a recorded line begins, in seconds, and how long the pause before it is.

    A part starts after the pause that fits its share of the syllables best. Each choice moves the
    expectation for the rest, so one drawn-out word does not shift everything that follows it.
    """
    gaps, spoken = pauses(x)
    weights, total = [weight(p) for p in parts], float(spoken[-1])
    paths = [(0.0, 0.0, [(0.0, 0.0)])]
    for i in range(1, len(parts)):
        found = {}
        for cost, at, chosen in paths:
            expected = at + weights[i - 1] / sum(weights[i - 1 :]) * (total - at)
            moment = float(np.searchsorted(spoken, expected)) / 100
            options = [(cost + 0.45, expected, (moment, 0.0))]
            options += [(cost + abs(v - expected) - 0.8 * min(b - a, 0.5), v, (b, b - a))
                        for v, a, b in gaps if a > chosen[-1][0] and v < total]
            for price, position, start in options:
                if start[0] > chosen[-1][0] and (start not in found or price < found[start][0]):
                    found[start] = price, position, [*chosen, start]
        paths = list(found.values())
    require(paths, " ".join(parts), "the recording is too short for this many subtitles")
    return min(paths, key=lambda path: path[0])[2]


def fits(text):
    return lines(text.split()) is not None


def place(value, where):
    """The bottom edge of the text in pixels of the 1280, from a name or a number."""
    bottom = PLACES.get(value) if isinstance(value, str) else value
    top, end = SAFE[0] + 2 * LEADING, SAFE[1]
    require(type(bottom) is int and top <= bottom <= end, where,
            f'use "low", "high" or the bottom edge of the text in pixels, {top} to {end}')
    return bottom


def parts(e, own, recording):
    """(text, seconds) for each subtitle of a line. Nothing is shown before the pause in front of it."""
    text = " ".join(e["text"].split())
    if own is not None:
        require(isinstance(own, list) and own and all(isinstance(p, str) and p.split() for p in own),
                f"subtitles {e['id']}", "list the texts one after another")
        own = [" ".join(p.split()) for p in own]
        require(" ".join(own) == text, f"subtitles {e['id']}", f"together they must read: {text}")
        for p in own:
            require(fits(p), f"subtitles {e['id']}", f"{p!r} needs more than two lines, split it again")
        cut = own
    else:
        cut = [p for sentence in sentences(text) for p in pieces(sentence)]
    if len(cut) == 1:
        return [(cut[0], 0.0)]
    timed = [(p, *start) for p, start in zip(cut, starts(recording(e["path"]), cut), strict=True)]
    if own is not None:
        return [(p, at) for p, at, _ in timed]
    merged = [timed[0][:2]]
    for p, at, pause in timed[1:]:
        if pause < PAUSE and fits(f"{merged[-1][0]} {p}"):
            merged[-1] = f"{merged[-1][0]} {p}", merged[-1][1]
        else:
            merged.append((p, at))
    return merged


def finish(start, spoken, text, cuts, limit):
    """The frame a subtitle leaves on: late enough to read it, on a cut rather than just beside one."""
    need = start + max(SHORTEST, -(-30 * len(text) // READING))
    end = min(max(spoken + LINGER, need), spoken + LONGEST)
    for cut in cuts:
        if spoken <= cut < end + BLINK and cut >= min(need, limit):
            end = cut
            break
        if spoken - AFTER_CUT < cut < end:
            end = max(end, cut + AFTER_CUT)
    return limit if end + BLINK > limit else end


def compose(events, shots, frames, chosen, recording):
    """Every subtitle of the film in frames. chosen maps a line ID to the filmmaker's own split."""
    known = {e["id"] for e in events}
    require(isinstance(chosen, dict), "subtitles", "map line IDs to lists of texts")
    require(chosen.keys() <= known, "subtitles", f"no spoken line is called {', '.join(sorted(chosen.keys() - known))}")
    cuts = [s["start"] for s in shots[1:]]
    cues = []
    for e in events:
        missing = sorted({c for c in e["text"] if not drawable(c)})
        require(not missing, f"subtitles {e['id']}", f"the font cannot draw {' '.join(missing)}")
        require(not DASH.search(e["text"]), f"subtitles {e['id']}",
                "take out the dash, start a new subtitle at the pause or use other punctuation")
        split = parts(e, chosen.get(e["id"]), recording)
        begin = [int(e["startSample"] + at * 48000) // STEP for _, at in split]
        after = min((o["start"] for o in events if o["startSample"] >= e["endSample"]), default=frames)
        end = finish(begin[-1], e["end"], split[-1][0], cuts, min(after, frames))
        for (text, _), a, b in zip(split, begin, [*begin[1:], end], strict=True):
            require(a < b, f"subtitles {e['id']}", "two texts start on the same frame, join them")
            cues.append(dict(line=e["id"], start=a, end=b, text="\n".join(lines(text.split()))))
    return sorted(cues, key=lambda c: (c["start"], c["end"]))


def stamp(frame):
    seconds, milliseconds = divmod(round(frame * 1000 / 30), 1000)
    return f"00:{seconds // 60:02d}:{seconds % 60:02d},{milliseconds:03d}"


def write(cues):
    return "\n".join(f'{i}\n{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}\n' for i, c in enumerate(cues, 1))


def read(text):
    """The subtitles of an .srt file that Corner wrote, in frames."""
    cues = []
    for i, block in enumerate(filter(None, text.strip().split("\n\n")), 1):
        rows = block.split("\n")
        times = rows[1] if len(rows) > 2 else ""
        found = [re.fullmatch(r"00:(\d\d):(\d\d),(\d\d\d)", part) for part in times.split(" --> ")]
        require(rows[0] == str(i) and len(found) == 2 and all(found) and all(rows), f"subtitle {i}", "run corner build N prep")
        start, end = (round((60000 * int(m[1]) + 1000 * int(m[2]) + int(m[3])) * 30 / 1000) for m in found)
        require(f"{stamp(start)} --> {stamp(end)}" == times and start < end, f"subtitle {i}", "run corner build N prep")
        cues.append(dict(start=start, end=end, text="\n".join(rows[2:])))
    return cues


def extent(text):
    """Width and height of a text. Even halves keep every preview on the same pixels as the movie."""
    rows = text.split("\n")
    return 4 * int(np.ceil(max(map(width, rows)) / 4)), LEADING * len(rows)


@lru_cache(256)
def plate(text, shrink=1):
    """Letters, their outline and a soft shadow, as colour and opacity on a canvas of their own."""
    rows = text.split("\n")
    size = [shrink * -(-(v + 2 * MARGIN) // shrink) for v in extent(text)]
    letters, outline = Image.new("L", size), Image.new("L", size)
    for i, row in enumerate(rows):
        spot = round((size[0] - width(row)) / 2), MARGIN + LEADING * i + round(0.76 * LEADING)
        ImageDraw.Draw(letters).text(spot, row, font=face(), fill=255, anchor="ls")
        ImageDraw.Draw(outline).text(spot, row, font=face(), fill=255, anchor="ls", stroke_width=STROKE)
    shadow = np.asarray(outline.filter(ImageFilter.GaussianBlur(7)), float) / 255
    letters, outline = (np.asarray(im, float) / 255 for im in (letters, outline))
    opacity = 1 - (1 - 0.6 * shadow) * (1 - outline)
    colour = np.array(OUTLINE) + letters[..., None] * (np.array(LETTERS, float) - OUTLINE)
    if shrink > 1:
        def pooled(a):
            return a.reshape(size[1] // shrink, shrink, size[0] // shrink, shrink, -1).mean((1, 3))
        shown = pooled(opacity)
        colour, opacity = pooled(colour * opacity[..., None]) / np.maximum(shown, 1e-6), shown[..., 0]
    return (Image.fromarray(np.rint(np.clip(colour, 0, 255)).astype(np.uint8)),
            Image.fromarray(np.rint(255 * opacity).astype(np.uint8)))


@lru_cache(256)
def cores(text):
    """Pixels that belong fully to the letters, and pixels that belong fully to their outline."""
    colour, opacity = (np.asarray(im, int) for im in plate(text))
    solid = opacity >= 254
    return solid & (colour[..., 1] >= 250), solid & (colour[..., 1] <= 16)


def touches(a, b, reach=0):
    return a[0] - reach < b[2] and b[0] < a[2] + reach and a[1] - reach < b[3] and b[1] < a[3] + reach


def settled(text, bottom):
    """The box of a text, centred, with its bottom edge at a height."""
    w, h = extent(text)
    return (WIDTH - w) // 2, bottom - h, (WIDTH + w) // 2, bottom


class Track:
    """The subtitles of one film, each with its place on the picture."""

    def __init__(self, cues, shots):
        self.cues = []
        for cue in sorted(cues, key=lambda c: (c["start"], c["end"])):
            shot = next((s for s in shots if s["start"] <= cue["start"] < s["end"]), None)
            require(shot, repr(cue["text"]), "this subtitle starts after the film, run corner build N prep")
            box = settled(cue["text"], shot.get("subtitles", PLACES["low"]))
            for other in sorted((c["box"] for c in self.cues if c["end"] > cue["start"]), key=lambda b: -b[3]):
                if touches(box, other):
                    height = box[3] - box[1]
                    above = other[1] - height >= SAFE[0]
                    box = settled(cue["text"], other[1] if above else other[3] + height)
            self.cues.append(dict(cue, shot=shot["id"], box=box))

    def at(self, f):
        return [c for c in self.cues if c["start"] <= f < c["end"]]

    def burn(self, image, f):
        """The frame with its subtitles. The image passed in, a picture or a raw movie frame, never changes."""
        active = self.at(f)
        if not active:
            return image
        shrink, rest = divmod(WIDTH, image.size[0])
        require(rest == 0, f"{image.size[0]} pixels", "subtitles need a width that divides 720")
        image = image.convert("RGB") if isinstance(image, Image.Image) else Image.frombytes(
            "RGB", image.size, image.tobytes())
        for cue in active:
            colour, opacity = plate(cue["text"], shrink)
            image.paste(colour, tuple((v - MARGIN) // shrink for v in cue["box"][:2]), opacity)
        return image

    def covers(self, f, box):
        """Whether a text of this frame, its outline or its shadow reaches a box of the full picture."""
        return any(touches(c["box"], box, MARGIN) for c in self.at(f))

    def hidden(self, f, height, width):
        """The part of a small copy of this frame that shows text and not the scene."""
        mask = np.zeros((height, width), bool)
        for cue in self.at(f):
            x0, y0, x1, y1 = (v * height / HEIGHT for v in cue["box"])
            reach = MARGIN * height / HEIGHT
            mask[max(0, int(y0 - reach)) : int(np.ceil(y1 + reach)),
                 max(0, int(x0 - reach)) : int(np.ceil(x1 + reach))] = True
        return mask

    def contrast(self, image, cue):
        """How much brighter the letters are than their outline in a finished frame, of 255."""
        x, y = cue["box"][0] - MARGIN, cue["box"][1] - MARGIN
        letters, outline = cores(cue["text"])
        h, w = letters.shape
        area = np.asarray(image.crop((x, y, x + w, y + h)).convert("L"), float)
        return float(area[letters].mean() - area[outline].mean())


def load(folder):
    """The subtitles a movie of this episode shows."""
    folder = Path(folder)
    shots = json.loads((folder / "shots.json").read_text())["shots"]
    return Track(read((folder / "candidate.srt").read_text(encoding="utf-8")), shots)
