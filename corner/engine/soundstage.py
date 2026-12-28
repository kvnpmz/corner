"""Sample-accurate dialogue, editable sound design and independent stem and AAC tests."""

from cornerctl.dialogue import because, flagged
from cornerctl.slot_guard import current
from cornerctl import telemetry
from pathlib import Path
import re
import subprocess as sp
import tempfile

import numpy as np
from scipy.io import wavfile

import directed
from directions import require
import kept
import sound

STEMS = ("dialogue", "atmosphere", "foley", "music")
FILES = (*STEMS, "premix", "mix")
AUDIO = (current() / "audio")


class Session:
    def __init__(self, events, frames):
        self.events = events
        self.samples = frames * sound.spf
        self.times = {e["id"]: e["startSample"] / sound.rate for e in events}
        self.stems = {k: np.zeros((self.samples, 2), "f") for k in STEMS}

    def add(self, stem, x, *, line=None, frame=0, offset=0, db, pan=0.0, fade=0.01):
        if isinstance(frame, str):
            from directions import when
            require(line is None, stem, "a named frame already counts from the start of the film, omit line")
            frame = when(frame)
        start = round(self.times[line] * sound.rate) if line else 0
        start += frame * sound.spf + offset
        require(
            type(start) is int
            and 0 <= start < self.samples
            and -1 <= pan <= 1
            and fade > 0
            and np.isfinite(db),
            stem,
            "invalid placement, level, pan or fade",
        )
        sound.add(self.stems[stem], x, start / sound.rate, db, pan, fade)

    def _span(self, name, at, until):
        """First and last frame of a sound, from frames or named times. Without until it ends with the film."""
        from directions import when
        first, last = (when(t) if isinstance(t, str) else t for t in (at, self.samples//sound.spf if until is None else until))
        require(type(first) is int and 0 <= first * sound.spf < self.samples, name, "start inside the film")
        require(type(last) is int and first < last <= self.samples//sound.spf, name, "end after the start and inside the film")
        return first, last

    def fx(self, name, at=0, *, db, seconds=None, until=None, pan=0., seed=None, fade=None):
        """Place a sound from sound.EFFECTS on a frame, cue or word. Give seconds or until to set its length and seed to repeat a texture."""
        require(name in sound.EFFECTS, name, "choose " + ", ".join(sound.EFFECTS))
        make, stem, length, edge = sound.EFFECTS[name]
        require(seconds is None or until is None, name, "give seconds or until, not both")
        frame, last = self._span(name, at, until)
        if seconds is None:
            seconds = length if length and until is None else (last - frame) / sound.fps
        require(np.isfinite(seconds) and .01 <= seconds <= 60, name, "give 0.01 to 60 seconds")
        rng = np.random.default_rng(frame if seed is None else seed)
        x = make(sound.clock(seconds), rng)
        self.add(stem, x, frame=frame, db=db, pan=pan, fade=edge if fade is None else fade)

    def radio(self, song, at=0, until=None, *, start=0., db=-33, heard="near", then=(), under=.6, pan=-.1, fade=.02):
        """Play a song as a radio in the scene. It keeps its place when the view changes and steps back while somebody talks.

        start is where in the song to come in, in seconds, and db its level while nobody speaks. heard is near for a small
        speaker beside us, muffled through glass or a wall, distant from far off or down a phone, or full for the record
        itself. then lists the changes, each a time, heard, db and, for a gradual one, how many frames it takes. under is
        how much of the music stays during a line.
        """
        first, last = self._span("radio", at, until)
        begin, n = round(start * sound.rate), (last - first) * sound.spf
        x = sound.raw(song)[begin:begin + n]
        require(begin >= 0 and len(x) == n, song, f"the song is {(n - len(x)) / sound.rate:.1f} seconds too short for that, "
                "come in earlier or give until")
        self._views("music", x, first, [(first, heard, db), *then], under, pan, fade)

    def engine(self, at, until=None, *, key=None, leave=None, db=-27, heard="full", then=(), under=1., pan=0., seed=None, fade=.02):
        """Start a car. key is the turn of the ignition, when the starter begins to strain. The engine catches at the
        given time and idles, and from leave it pulls away.

        heard is full beside the car, muffled from indoors or distant, and then lists the changes as for radio.
        """
        first, last = self._span("engine", at, until)
        rng = np.random.default_rng(first if seed is None else seed)
        if key is not None:
            turn, _ = self._span("engine", key, first)
            t = sound.clock((first - turn) / sound.fps + .08)
            self.add("foley", sound.starter(t, rng), frame=turn, db=db - 3, pan=pan, fade=.019)
        go = None if leave is None else (self._span("engine", leave, last)[0] - first) / sound.fps
        x = sound.motor(sound.clock((last - first) / sound.fps), rng, go)
        self._views("foley", x, first, [(first, heard, db), *then], under, pan, fade)

    def _views(self, stem, x, first, views, under, pan, fade):
        """Place one unbroken sound that is heard from several places in turn, each at its own level."""
        from directions import when
        require(all(len(v) in (3, 4) and v[1] in sound.HEARD for v in views), stem,
                "write each change as (time, heard, db) or (time, heard, db, frames), with heard " + ", ".join(sound.HEARD))
        require(0 <= under <= 1, stem, "under is a share of the music from 0 to 1")
        at = [((when(v[0]) if isinstance(v[0], str) else v[0]) - first) * sound.spf for v in views] + [len(x)]
        over = [(v[3] if len(v) == 4 else 0) * sound.spf or 96 for v in views]
        require(all(type(a) is int and 0 < o <= b - a for a, b, o in zip(at, at[1:], over)), stem,
                "list the changes in order, each finished before the next and inside the sound")
        n, out, dip = np.arange(len(x)), np.zeros(len(x)), np.ones(len(x))
        for i, (_, heard, db, *_) in enumerate(views):
            a, b = at[i], at[i + 1]
            y = sound.HEARD[heard](x)
            y = y * 10 ** (db / 20) / max(1e-7, y[a:b].std())
            if i:
                y *= np.interp(n, [a, a + over[i]], [0, 1])
            if i + 1 < len(views):
                y *= np.interp(n, [b, b + over[i + 1]], [1, 0])
            out += y
        for e in self.events:
            a, b = (e[k] - first * sound.spf for k in ("startSample", "endSample"))
            s = slice(max(0, a - 7 * sound.spf), max(0, b + 12 * sound.spf))
            if s.start < s.stop and s.start < len(out):
                edge = [a - 7 * sound.spf, a, b, b + 12 * sound.spf]
                dip[s] = np.minimum(dip[s], np.interp(n[s], edge, [1, under, under, 1]))
        out *= dip
        self.add(stem, out, frame=first, db=20 * np.log10(max(1e-7, np.sqrt((out * out).mean()))), pan=pan, fade=fade)

    def render(self, mix):
        for e in self.events:
            x = sound.wav(e["path"])
            require(len(x) == e["samples"] and x.std() > 0.004, e["id"], "bad recording")
            processed = getattr(mix, "process", lambda e, x: sound.speech(x))(e, x)
            require(len(processed) == len(x), e["id"], "preserve the take clock")
            level = dict(db=-18.0, pan=0.0, fade=0.002)
            if hasattr(mix, "levels"):
                level.update(mix.levels(e))
            self.add("dialogue", processed, line=e["id"], **level)
            if hasattr(mix, "reflection"):
                mix.reflection(self, e, processed)
        mix.design(self)
        require(tuple(self.stems) == STEMS, "design", "retain the four ordered stems")
        AUDIO.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=AUDIO) as tmp:
            folder = Path(tmp)
            sound.master(folder, self.stems, getattr(mix, "GAIN", 0.0))
            verify(self.events, self.samples, folder)
            directed.publish(AUDIO, {p.name: p.read_bytes() for p in folder.glob("*.wav")})


def db(x):
    if not x.size:
        return None
    return round(float(10 * np.log10(max(1e-16, np.mean(x.astype(float) ** 2)))), 3)


def timing(craft, stems, samples):
    """Hold the stems to what craft.py promises: SILENCE and AUDIBLE for a stretch, LANDS for a sound on its frame.

    A time is a place in the film such as "moment.on", None for the end, or a sample number.
    """
    def place(t):
        from directions import when
        return samples if t is None else when(t) * sound.spf if isinstance(t, str) else t

    def told(t):
        return "the end" if t is None else f"{t} (frame {place(t) // sound.spf})" if isinstance(t, str) else f"sample {t}"

    def stretch(rule, name, start, stop):
        a, b = place(start), place(stop)
        require(name in stems and 0 <= a < b <= samples, rule,
                f"{name} from {told(start)} to {told(stop)} is not a stretch of a stem in this film")
        return a, b, f"from {told(start)} to {told(stop)}"

    for name, start, stop in getattr(craft, "SILENCE", ()):
        a, b, where = stretch("SILENCE", name, start, stop)
        heard = np.flatnonzero(stems[name][a:b].any(axis=1))
        require(not heard.size, name, f"expected silence {where}, "
                f"but it sounds at frame {(a + int(heard[0] if heard.size else 0)) // sound.spf}")
    for name, start, stop in getattr(craft, "AUDIBLE", ()):
        a, b, where = stretch("AUDIBLE", name, start, stop)
        for start in range(a, b, sound.rate // 2):    # half seconds, so that no gap of a second fits between two
            piece = stems[name][start:min(b, start + sound.rate // 2)]
            require(start > a and len(piece) < sound.rate // 4 or db(piece) > -55, name,
                    f"expected to be heard {where}, but there is almost nothing at frame {start // sound.spf}")
    for name, t in getattr(craft, "LANDS", ()):
        at = place(t)
        require(name in stems and 0 <= at < samples, "LANDS", f"{told(t)} in {name} is not a place in a stem of this film")
        first = max(0, at - 4 * sound.spf)
        loud = abs(stems[name][first : at + 5 * sound.spf]).max(axis=1)
        loud = np.pad(loud, (0, -len(loud) % 48)).reshape(-1, 48).max(axis=1)
        require(loud.max() > .003, name, f"expected a sound on {told(t)}, but there is none within four frames")
        late = (first + int(np.argmax(loud > .3 * loud.max())) * 48 - at) / sound.spf
        require(-.1 < late < 2, name, f"expected a sound on {told(t)}, but it starts {abs(late):.1f} frames {'late' if late > 0 else 'early'}")


def verify(events, samples, folder=AUDIO):
    import craft

    stems = {}
    for k in FILES:
        path = folder / f"{k}.wav"
        rate, a = wavfile.read(path)
        expected = np.int32 if k == "mix" else np.float32
        require(
            rate == 48000 and a.dtype == expected and a.shape == (samples, 2) and np.isfinite(a).all(),
            path,
            "invalid rate, depth, count or signal",
        )
        stems[k] = a
    codec = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name",
            "-of",
            "csv=p=0",
            folder / "mix.wav",
        ],
        text=True,
    ).strip()
    require(codec == "pcm_s24le", "mix", "master to PCM24")
    require(np.array_equal(sum(stems[k] for k in STEMS), stems["premix"]), "premix", "stem sum differs")
    master = stems["mix"].astype(float) / 2**31
    require(master.std() > 0 and abs(master).max() < 0.89, "mix", "silence or insufficient headroom")
    active = np.zeros(samples, bool)
    for e in events:
        s = slice(e["startSample"], e["endSample"])
        active[s] = True
        require(
            np.std(stems["dialogue"][s]) > getattr(craft, "MIN_SPEECH", 0.055),
            e["id"],
            "weak dialogue stem",
        )
    require(not stems["dialogue"][~active].any(), "dialogue", "place tails and reflections in atmosphere")
    timing(craft, stems, samples)
    if hasattr(craft, "check_stems"):
        craft.check_stems(events, stems)
    return stems


def decode(movie, samples):
    data = sp.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", movie, "-map", "0:a:0", "-f", "f32le", "-"]
    )
    x = np.frombuffer(data, np.float32).reshape(-1, 2)
    require(
        samples <= len(x) <= samples + 1024 and np.isfinite(x).all() and abs(x).max() < 1,
        movie,
        "invalid decoded stereo or padding",
    )
    return x[:samples]


def levels(x, events):
    active = np.zeros(len(x), bool)
    for e in events:
        active[e["startSample"] : e["endSample"]] = True
    return db(x[active]), db(x[~active])


def separation(spoken, pauses, minimum):
    if spoken is not None and pauses is not None and not spoken - pauses > minimum:
        return (f"speech versus pause level {spoken - pauses:.3f} dB (need > {minimum} dB, "
                f"speech {spoken}, pauses {pauses}). Check the mix between lines")
    return ""


def encoded_levels(mix, events, frames):
    """Use the movie encoder's audio track alone. Measure loudness including padding, levels on exact samples."""
    import check
    import encode

    with tempfile.TemporaryDirectory(dir=mix.parent) as tmp:
        path = Path(tmp) / "probe.m4a"
        sp.run(["ffmpeg", "-v", "error", "-ss", "0.0", "-i", mix, "-t", str(frames / 30),
                *encode.AAC, path], check=True)
        result = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-xerror", "-i", path, *check.LOUDNESS],
                        text=True, capture_output=True, check=True)
        require("Summary:" in result.stderr, mix, "missing FFmpeg loudness summary")
        loudness, peak = check.loudness_summary(result.stderr.rsplit("Summary:", 1)[1])
        x = decode(path, frames * sound.spf)
        return [loudness, peak, *levels(x, events)]


def precheck(events, frames):
    """Reuse only measurements. Apply the film's current limit even on a hit. Never certify a movie here."""
    import check
    import craft
    import encode

    mix = AUDIO / "mix.wav"
    judge = kept.program(__file__, encode.__file__, check.__file__)
    judge["ffmpeg"] = sp.check_output(["ffmpeg", "-version"], text=True)
    key = [sound.digest(mix), frames, [[e["startSample"], e["endSample"]] for e in events]]
    def measure(new):
        with telemetry.timed("encoded_mix"):
            return [encoded_levels(mix, events, frames)]

    (result,), _ = kept.answers("encoded-mix", judge, [key], measure)
    loudness, peak, spoken, pauses = result
    issues = check.level_issues(loudness, peak)
    if problem := separation(spoken, pauses, getattr(craft, "MIN_SEPARATION_DB", 10)):
        issues.append(problem)
    require(not issues, "encoded mix", ". ".join(issues))
    return result


GUARD = 2048


def isolated(events, stems, decoded=None):
    """Voices alone at the start of the film, for an episode that sets craft.ISOLATED_UNTIL.

    Until that sample only dialogue may be heard, with silence between the lines. How many lines,
    how loud and what they say belong to the film, so levels are reported and never judged. The
    encoder may ring for GUARD samples around a line, which is not counted as sound.
    """
    import craft

    until = getattr(craft, "ISOLATED_UNTIL", None)
    if until is None:
        return None
    samples = len(stems["mix"])
    require(type(until) is int and 0 < until <= samples, "ISOLATED_UNTIL", f"use a sample number up to {samples}")
    alone = [e for e in events if e["startSample"] < until]
    require(alone, "ISOLATED_UNTIL", "no line starts before that sample, so there is no voice to isolate")
    for name in STEMS[1:]:
        early = np.flatnonzero(stems[name][:until].any(axis=1))
        require(not early.size, name, f"starts at sample {early[0] if early.size else 0}, "
                f"but this film asks for voices alone until {until}")
    silent = np.ones(until, bool)
    silent[max(0, until - GUARD) :] = False
    for e in alone:
        silent[max(0, e["startSample"] - GUARD) : e["endSample"] + GUARD] = False
    result = dict(until=until, lines=[e["id"] for e in alone], silentSamples=int(silent.sum()))
    first, later = alone[0], next((e for e in events if e["startSample"] >= until), None)
    for name, track in (("pcm", stems["mix"].astype(float) / 2**31), ("aac", decoded)):
        if track is None:
            continue
        require(not track[:until][silent].any(), name, f"something besides the voices sounds before sample {until}")
        result[name] = dict(first=db(track[first["startSample"] : first["endSample"]]),
                            later=db(track[later["startSample"] : later["endSample"]]) if later else None)
    return result


def internal_quiet_ms(energy):
    """Longest gap between active 10 ms blocks. Includes deliberate rests."""
    active = np.flatnonzero(energy > energy.max() * .066**2)
    return int(max(0, np.diff(active).max(initial=1) - 1) * 10)


def transcripts(*clips):
    """What the transcriber hears in each clip, and how many it had to hear. A sound it knows is not played again."""
    judge = kept.program(sound.hearer, sound.hearer.with_name("SHA256SUMS"))
    return kept.answers("heard", judge, [sound.digest(clip) for clip in clips],
                        lambda new: sound.hear(*(clips[i] for i in new)))


def listen(movie, events, samples, dest):
    import craft

    x = decode(movie, samples)
    rows = []
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:

        def clip(name, y):
            path = Path(tmp) / (name + ".wav")
            wavfile.write(path, 48000, (y * 32767).astype("<i2"))
            return path

        clips = [clip("mix", x.mean(1))]
        for e in events:
            a, b = e["startSample"], e["endSample"]
            y = x[a:b].mean(1)
            energy = (np.pad(y, (0, -len(y) % 480)).reshape(-1, 480) ** 2).mean(1)
            voiced = np.flatnonzero(energy > energy.max() * 0.001)
            require(len(voiced), e["id"], "missing decoded line")
            src = sound.speech(sound.wav(e["path"]))
            corr = float(np.corrcoef(src, y)[0, 1])
            require(np.isfinite(corr), e["id"], "invalid take correlation")
            rows.append(
                dict(
                    id=e["id"],
                    speaker=e.get("speaker"),
                    text=e["text"],
                    direction=e.get("direction", ""),
                    startSample=a,
                    endSample=b,
                    internalQuietMs=internal_quiet_ms(energy),
                    db=db(x[a:b]),
                    correlation=corr,
                    peak=float(abs(x[a:b]).max()),
                    attack_ms=int(voiced[0] * 10),
                    release_ms=int((len(energy) - 1 - voiced[-1]) * 10),
                )
            )
            clips.append(clip(f"line-{e['id']}", y))
        heard, asked = transcripts(*clips) if rows else ([""], 0)
        require(len(heard) == len(clips), movie, "incomplete transcription")

        def words(text):
            return re.sub(r"[\W_]", "", text.casefold())

        retries = []
        for row, e, text in zip(rows, events, heard[1:], strict=True):
            row.update(heard=text, wordsMatch=words(text) == words(e["text"]))
            if not row["wordsMatch"]:
                y = x[e["startSample"] : e["endSample"]].mean(1)
                retries.append((row, e, clip(f"pad-{e['id']}", np.pad(y, 9600))))
        if retries:
            telemetry.note("padded", retries=len(retries))
            padded, _ = transcripts(*(path for _, _, path in retries))
            for (row, e, _), text in zip(retries, padded, strict=True):
                row.update(padded=text, paddedMatch=words(text) == words(e["text"]))
    spoken, pauses = levels(x, events)
    report = dict(
        sha256=sound.digest(movie),
        lines=rows,
        spoken=spoken,
        pauses=pauses,
        opening=db(x[:16000]),
        tail=db(x[-16000:]),
        transcript=heard[0],
        wordsMatch=words(heard[0]) == words(" ".join(e["text"] for e in events)),
        inspect=[r["id"] for r in rows if not r["wordsMatch"] or r["correlation"] < 0.90],
    )
    if hasattr(craft, "ISOLATED_UNTIL"):
        report["isolated"] = isolated(events, verify(events, samples), x)
    problem = separation(spoken, pauses, getattr(craft, "MIN_SEPARATION_DB", 10))
    require(not problem, movie, problem)
    directed.publish(dest, {"audio-review.json": directed.encode(report)})
    lines = ", ".join(map(because, flagged(report, samples // 1600)))
    print("PASS decoded speech", spoken, pauses, "listen to", lines or "nothing in particular", flush=True)
    if asked < len(heard):
        print(f"Transcribed {asked} of {len(heard)} sounds, the others are byte for byte the ones heard before")
    return report, x
