"""Screenplay -> measured local alternatives -> explicit selections -> sample-clock edit."""

from cornerctl.slot_guard import current
import os
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

import directed
from directions import ID, read, require
import sound
import words

HERE = OUT = current()
V = HERE / "checks/night"
SPEC = HERE / "voices.json"
OPTIONS = V / "options.json"
LOCK = HERE / "approved.json"
DECISIONS = HERE / "take-decisions.json"
SILENCE = sound.rate // 10


def script_lines():
    """Speakers and captions in the order the edit places them."""
    script = (HERE / "SCRIPT.md").read_text().splitlines()
    dialogue = {}
    for line in script:
        if re.match(r"^\s*\*\*[^*]*/", line):
            m = re.fullmatch(rf"\*\*({ID}) / ({ID})\*\* (.+)", line.strip())
            require(m and m[2] not in dialogue, line, "expected unique **actor / id** Caption")
            dialogue[m[2]] = (m[1], m[3])
    return dialogue


def lines():
    config = read(SPEC)
    require(config.keys() <= {"voices", "lines", "silent"}, SPEC, "unknown voice bank field")
    dialogue = script_lines()
    require(
        bool(dialogue) == (not config.get("silent", False)),
        SPEC,
        "supply dialogue or explicitly set silent for a speechless scene",
    )
    actors = read(HERE / "cues.json")["actors"]
    require(set(config["lines"]) == dialogue.keys(), SPEC, "match SCRIPT.md line IDs exactly")
    bank = config.get("voices", {})
    require(bank.keys() <= actors.keys() - sound.cast.keys(), SPEC, "only add other cast voices")
    phonon = set()
    if bank:
        menu = subprocess.check_output([sound.speakers["phonon"][0], "--list"], text=True)
        phonon = {r.split("\t")[0] for r in menu.splitlines()}
    result = {}
    for key, (actor, caption) in dialogue.items():
        require(actor in actors, key, "add the speaker to cues.json")
        voice = sound.cast[actor][1] if actor in sound.cast else bank.get(actor)
        require(actor in sound.cast or voice in phonon, actor, "choose a listed Phonon voice")
        row = config["lines"][key]
        require(
            row.keys() <= {"direction", "reads", "gap", "at", "sample", "pick", "why", "overlap"}
            and isinstance(row.get("direction"), str)
            and row["direction"].strip(),
            key,
            "supply a direction and valid timing/selection fields",
        )
        reads = row.get("reads", [caption, caption])
        require(isinstance(reads, list) and len(reads) >= 2, key, "supply at least two audition reads")
        variants = []
        for i, item in enumerate(reads):
            item = {"delivery": item} if isinstance(item, str) else item
            require(item.keys() <= {"delivery", "tag", "repair", "voice", "shorten"}, key, "unknown read option")
            span = item.get("shorten")
            if "shorten" in item:
                require(not item.get("repair") and isinstance(span, list) and len(span) == 2
                        and all(type(f) is int for f in span) and 0 < span[0] < span[1],
                        key, 'use "shorten": [first, end] in take frames, separately from a custom repair')
            v = item.get("voice", voice)
            require(v == voice or (actor not in sound.cast and v in phonon), key, "invalid alternate voice")
            delivery = item.get("delivery", caption)
            tag = item.get("tag", f"{key}-{i}")
            require(all(isinstance(x, str) and x.strip() for x in (delivery, tag)), key, "empty read")
            variants.append(
                dict(
                    id=key,
                    speaker=actor,
                    text=caption,
                    voice=v,
                    direction=row["direction"],
                    delivery=delivery,
                    tag=tag,
                    repair=item.get("repair"),
                    **({"shorten": span} if span else {}),
                )
            )
        result[key] = row, variants
    return result


def take(spec, generate=False):
    key, voice, text, tag = (spec[k] for k in ("id", "voice", "delivery", "tag"))
    line = key, spec["speaker"], spec["text"], spec["direction"]

    def fetch(name):
        directed.local(sound.takepath(voice, text, name))
        return sound.schedule(
            "audition", [line], {key: 0}, {key: name}, generate, {line[1]: (line[1], voice)}, {key: text}
        )[0]

    event = fetch(tag)
    if spec["repair"] or "shorten" in spec:
        raw = event["path"]
        if "shorten" in spec:
            first, end = spec["shorten"]
            name = f"shorten-{first}-{end}"
            try:
                repaired = sound.shorten(sound.raw(raw), first, end)
            except ValueError as exc:
                raise ValueError(f"{key}: {exc}") from exc
        else:
            import craft
            name = spec["repair"]
            repaired = craft.repair(key, name, sound.raw(raw))
        tag += "-" + name + "-" + event["sha256"][:16]
        dest = directed.local(sound.takepath(voice, text, tag))
        y = np.asarray(repaired, dtype="f")
        require(y.ndim == 1 and np.isfinite(y).all(), key, "bad repaired signal")
        if generate and not dest.exists():
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                p = Path(tmp) / "repair.wav"
                wavfile.write(p, sound.rate, y)
                sound.wav(p)
                os.link(p, dest)
        require(dest.is_file(), key, "audition the edited reading with corner build N voices")
        rate, stored = wavfile.read(dest)
        require(
            rate == sound.rate and np.array_equal(y, stored),
            key,
            "use a new repair name for new processing",
        )
        event = fetch(tag)
    x = sound.wav(event["path"])
    require(x.std() > 0.004, key, "near-silent take, audition a replacement")
    return event


def audition():
    V.mkdir(parents=True, exist_ok=True)
    bank, clips, pending = {}, [], []
    old = read(OPTIONS) if OPTIONS.is_file() else {}
    reused = 0
    for key, (_, variants) in lines().items():
        bank[key] = []
        for i, spec in enumerate(variants):
            e = take(spec, True)
            path = directed.local(V / f"{i}-{key}.wav")
            previous = old.get(key, [])
            if i < len(previous):
                item = previous[i]
                if (
                    item.get("event") == e
                    and path.is_file()
                    and item.get("clipSHA") == sound.digest(path)
                    and "heard" in item
                ):
                    bank[key].append(item)
                    reused += 1
                    continue
            x = sound.wav(e["path"])
            wavfile.write(path, sound.rate, (np.pad(np.clip(x, -1, 1), SILENCE) * 32000).astype("<i2"))
            pitch = []
            for j in range(0, len(x) - 2400, 480):
                y = x[j : j + 2400]
                if y.std() > 0.025:
                    z = correlate(y, y)[2399:]
                    lag = 145 + z[145:650].argmax()
                    if z[lag] > 0.38 * z[0]:
                        pitch.append(sound.rate / lag)
            item = dict(
                event=e,
                clipSHA=sound.digest(path),
                clip=str(path),
                pitch=np.round(np.percentile(pitch or [0], [10, 50, 90])).tolist(),
                db=round(float(20 * np.log10(x.std())), 1),
            )
            clips.append(path)
            pending.append(item)
            bank[key].append(item)
        require(
            len({o["event"]["path"] for o in bank[key]}) == len(variants), key, "duplicate audition keys"
        )
    from cornerctl.telemetry import note
    note("audition", pending=len(clips), reused=reused)
    if clips:
        for item, (text, heard) in zip(pending, sound.hear(*clips), strict=True):
            item["heard"], e = text, item["event"]
            times = words.measure(sound.wav(e["path"]), e["text"], [(word, at - SILENCE / sound.rate) for word, at in heard])
            if times:
                item["words"] = times
    directed.publish(V, {OPTIONS.name: directed.encode(bank)})
    print(
        f"PASS {len(bank)} lines, {len(clips)} measured, {reused} reused. "
        f"Compare with corner direct {HERE.name[4:]} takes, add --timing to try the edit."
    )


def placed(e, row, events):
    """Place one selected reading after the preceding lines without changing the audition."""
    key = e["id"]
    timing = row.keys() & {"gap", "at", "sample"}
    require(len(timing) <= 1 and all(type(row[k]) is int for k in timing), key, "use gap, at or sample")
    prev = events[-1] if events else {"end": 0, "startSample": 0}
    start = row.get("sample", row.get("at", prev["end"] + row.get("gap", 0)) * sound.spf)
    require(
        start >= prev["startSample"]
        and (all(start >= p["endSample"] for p in events) or row.get("overlap") is True),
        key,
        "reversed cue or undeclared interruption",
    )
    require(
        all(p["speaker"] != e["speaker"] or p["end"] <= start // sound.spf for p in events),
        key,
        "same-speaker overlap",
    )
    end = start + e["samples"]
    event = dict(e)
    if row.get("overlap"):
        event["overlap"] = True
    event.update(start=start // sound.spf, end=(end + 1599) // 1600, startSample=start, endSample=end)
    return event


def projected(bank, *, draft=False):
    """Project the audition on the production clock. Only a draft can stand in take zero for a missing pick."""
    choices = read(SPEC)["lines"]
    events = []
    for line, caption in script_lines().items():
        require(line in choices and line in bank, line, "script changed since the audition")
        row = choices[line]
        i = row.get("pick")
        assumed = draft and i is None
        if assumed:
            i = 0
        require(type(i) is int and 0 <= i < len(bank[line]), line, "choose an auditioned reading")
        option = bank[line][i]
        event = option["event"]
        require((event["speaker"], event["text"]) == caption, line, "script changed since the audition")
        if "words" in option:
            event = dict(event, words=option["words"])
        events.append(placed(event, row, events))
        yield line, i, events[-1], assumed


def conform(approve=False):
    choices = lines()
    part = HERE.name.removeprefix("part")
    require(OPTIONS.is_file(), OPTIONS, f"nothing has been auditioned, run corner build {part} voices first")
    options = read(OPTIONS)
    require(choices.keys() == options.keys(), SPEC, f"the lines changed, run corner build {part} voices")
    events, lock, reasons, voices = [], {}, {}, {}
    for key, (row, variants) in choices.items():
        i = row.get("pick")
        require(
            type(i) is int
            and 0 <= i < len(variants)
            and isinstance(row.get("why"), str)
            and row["why"].strip(),
            key,
            "audition, set pick and explain why",
        )
        if approve:
            require(len(options[key]) == len(variants), key, f"the readings changed, run corner build {part} voices")
            for spec, item in zip(variants, options[key], strict=True):
                require(
                    item["event"] == take(spec)
                    and "heard" in item
                    and sound.digest(directed.local(item["clip"])) == item["clipSHA"],
                    key,
                    f"this take changed, run corner build {part} voices",
                )
        e = take(variants[i])
        require(e == options[key][i]["event"], key, f"this take changed, run corner build {part} voices, then approve")
        if "words" in options[key][i]:
            e["words"] = options[key][i]["words"]
        require(voices.setdefault(e["speaker"], e["voice"]) == e["voice"], key, "inconsistent voice")
        events.append(placed(e, row, events))
        lock[key] = [e["take"], e["path"], e["sha256"]]
        reasons[key] = [i, row["why"]]
    decisions = dict(
        choices=reasons,
        options=sound.digest(OPTIONS),
        variants=directed.digest(directed.encode([v for _, v in choices.values()])),
    )
    if approve:
        directed.publish(
            HERE, {DECISIONS.name: directed.encode(decisions), LOCK.name: directed.encode(lock)}
        )
        print("PASS take lock only", len(lock))
    require(
        read(LOCK) == lock and read(DECISIONS) == decisions, LOCK, "stale lock, audition and approve again"
    )
    return events


def inputs():
    import craft

    paths = [SPEC, OPTIONS, DECISIONS, *getattr(craft, "inputs", lambda: [])()]
    for row, variants in lines().values():
        s = variants[row["pick"]]
        if s["repair"] or "shorten" in s:
            paths.append(sound.takepath(s["voice"], s["delivery"], s["tag"]))
    return paths
