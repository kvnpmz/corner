"""Sample-accurate dialogue, editable sound design and independent stem and AAC tests."""

from cornerctl.dialogue import because, flagged
from cornerctl.slot_guard import current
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

    def fx(self, name, at=0, *, db, seconds=None, pan=0., seed=None, fade=None):
        """Place room, traffic, knock, cloth or paper on a frame, cue or word. Set seed to repeat a texture."""
        from directions import when
        require(name in sound.EFFECTS, name, "choose " + ", ".join(sound.EFFECTS))
        make, stem, length, edge = sound.EFFECTS[name]
        frame = when(at) if isinstance(at, str) else at
        require(type(frame) is int and 0 <= frame * sound.spf < self.samples, name, "start inside the film")
        if seconds is None:
            seconds = length or (self.samples - frame * sound.spf) / sound.rate
        require(np.isfinite(seconds) and .01 <= seconds <= 60, name, "give 0.01 to 60 seconds")
        rng = np.random.default_rng(frame if seed is None else seed)
        x = make(sound.clock(seconds), rng)
        self.add(stem, x, frame=frame, db=db, pan=pan, fade=edge if fade is None else fade)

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
    for name, a, b in getattr(craft, "SILENCE", ()):
        require(0 <= a < b <= samples and not stems[name][a:b].any(), name, f"expected silence [{a},{b})")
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
    active = np.zeros(samples, bool)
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
            active[a:b] = True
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
            padded, _ = transcripts(*(path for _, _, path in retries))
            for (row, e, _), text in zip(retries, padded, strict=True):
                row.update(padded=text, paddedMatch=words(text) == words(e["text"]))
    spoken, pauses = db(x[active]), db(x[~active])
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
    if spoken is not None and pauses is not None:
        require(
            spoken - pauses > getattr(craft, "MIN_SEPARATION_DB", 10), movie, "speech versus pause level"
        )
    directed.publish(dest, {"audio-review.json": directed.encode(report)})
    lines = ", ".join(map(because, flagged(report, samples // 1600)))
    print("PASS decoded speech", spoken, pauses, "listen to", lines or "nothing in particular", flush=True)
    if asked < len(heard):
        print(f"Transcribed {asked} of {len(heard)} sounds, the others are byte for byte the ones heard before")
    return report, x
