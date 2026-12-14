"""Part 9. Keep the locked room and score independent of the direct Foley pass."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from foley import render as render_foley
from sound import add, digest, dump, master, rate, shapes, speech, spf, wav, wavfile
from storage import local, output


# Source recordings live outside the derived audio tree so a clean build can
# restore the exact garden returns and variant B without applying a second gain.
RECORDINGS = {
    "music": ("v1_b_gentleshape.wav", "a1356264438e9dbd1e6b7cd05f4d527ac75803f5d971526efce640c3873e8ef1"),
    "atmos": ("garden.wav", "4e1521a718427adbc38669d857166765ff8a8abd68a8345852d3a28aa57f9411"),
}
VOICE = "8cc1c79c755bd9f603fd79d5ef9dd46ea61bcc122c288dcbaa6d1d002cc212c9"


def recording(path, expected, count):
    if digest(path) != expected:
        raise ValueError(f"Changed source recording {path}")
    hz, x = wavfile.read(path)
    if hz != rate or x.dtype != np.float32 or x.shape != (count, 2) or not np.isfinite(x).all():
        raise ValueError(f"Wrong recording format or duration {path}")
    return x


def dialogue(n):
    p = json.loads(local("part9/performance.json").read_text())
    t = {r["id"]: r["start"] / 30 for r in p}
    vo = np.zeros((n * spf, 2))
    act = {w: np.zeros((n, 4)) for w in "MGD"}
    for r in p:
        k, w = r["id"], r["speaker"]
        x = speech(wav(r["path"]))
        assert len(x) == r["samples"]
        a = shapes(x)
        a[:, 0] = np.clip(a[:, 0] * 1.07, 0, 1)
        for at in dict(
            what=[0.38],
            means=[0.12],
            once=[0.26],
            forever=[0.025],
            mint=[0.63],
            remember=[0.53],
            priest=[0.51],
            here=[0.8],
        ).get(k, []):
            a[:, 0] *= 1 - 0.85 * np.exp(-(((np.arange(len(a)) - at * len(a)) / 1.1) ** 2))
        act[w][r["start"] : r["end"]] = a
        add(
            vo,
            x,
            t[k],
            -18 + dict(how=-1, always=-0.55, forever=-0.5, ours=0.3).get(k, 0),
            dict(M=-0.055, G=0.09, D=-0.11)[w],
            0.004,
        )
    return vo.astype("f"), {k: v.round(6).tolist() for k, v in act.items()}


def mix(foley_only=False):
    frames = json.loads(local("part9/shots.json").read_text())["frames"]
    count = frames * spf
    folder = local("audio/part9")
    fixed = {}
    for name, (filename, expected) in RECORDINGS.items():
        path = folder / (name + ".wav") if foley_only else local("part9/reference/" + filename)
        fixed[name] = recording(path, expected, count)
    if foley_only:
        voice = recording(folder / "dialogue.wav", VOICE, count)
    else:
        voice, articulation = dialogue(frames)
        dump(local("part9/articulation.json"), articulation)

    # Keep the original float32 summation order and the production master chain.
    stems = dict(dialogue=voice, atmos=fixed["atmos"], foley=render_foley(count), music=fixed["music"])
    with TemporaryDirectory(dir=output("out/part9")) as tmp:
        master(tmp, stems, 2.0)
        staged = Path(tmp)
        unchanged = {key: value[1] for key, value in RECORDINGS.items()}
        if foley_only:
            unchanged["dialogue"] = VOICE
        for name, expected in unchanged.items():
            if digest(staged / (name + ".wav")) != expected:
                raise ValueError(f"Stem changed in master bus: {name}")
        names = ["foley", "premix", "mix"]
        if not foley_only:
            names += ["dialogue", "atmos", "music"]
        for name in names:
            filename = name + ".wav"
            (staged / filename).replace(folder / filename)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--foley-only", action="store_true", help="read the other three stems without changing them")
    mix(cli.parse_args().foley_only)
