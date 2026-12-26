"""Answers that depend only on the bytes they came from, kept so that no build asks twice.

What a transcriber hears in one exact recording, or what Blender reads in one exact file, cannot change
between two builds. Every check still runs on every build. It only asks about what is new.
Set CORNER_FRESH to ignore everything that is kept.
"""
from cornerctl.slot_guard import current
import hashlib
import json
import os
from pathlib import Path

import directed
from recognition import distinct

FOLDER = current() / "work/tmp/cache"
MOST = 2000


def digest(value):
    return hashlib.sha256(directed.encode(value)).hexdigest()


def _read(path):
    try:
        data = json.loads(path.read_bytes())
        known = data["answers"]
        return known if isinstance(known, dict) and data["checksum"] == digest(known) else {}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def answers(kind, judge, items, ask):
    """One answer for each item in order, and how many had to be asked.

    items describe the exact bytes, and judge names the program, version and rules that answer, so any
    change asks again. ask(numbers) gets the positions of the new items and returns their answers.
    Only answers that these items don't need are ever dropped, the longest unused first.
    """
    keys = [digest([judge, item]) for item in items]
    path = directed.local(FOLDER / f"{kind}.json")
    stored = _read(path)
    usable = {} if os.getenv("CORNER_FRESH") else stored
    these = {key: usable[key] for key in keys if key in usable}
    new = [i for i, key in enumerate(keys) if key not in these]
    if kind == "heard":
        # Blender's contract still asks for every pose, including duplicates.
        first, _ = distinct(keys[i] for i in new)
        new = [new[i] for i in first]
        from cornerctl.telemetry import note
        note("soundtrack", requests=len(keys), misses=len(new), reused=len(keys) - len(new))
    if new:
        these |= zip((keys[i] for i in new), ask(new), strict=True)
        others = [row for row in stored.items() if row[0] not in these]
        stored = dict(others[-MOST:]) | these
        path.parent.mkdir(parents=True, exist_ok=True)
        stage = path.with_name(f"{path.name}.{os.getpid()}.tmp")
        stage.write_bytes(directed.encode(dict(answers=stored, checksum=digest(stored))))
        os.replace(stage, path)
    return [these[key] for key in keys], len(new)


def program(*files):
    """Name a judge by the exact files it runs from."""
    return {str(path): directed.sound.digest(Path(path).resolve()) for path in files}
