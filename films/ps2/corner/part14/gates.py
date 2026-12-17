"""Additional local checks supplement engine/check.py."""

from sound import *
from readings import voices as cast
from pathlib import Path


def verify():
    import wave

    base = Path("audio/part14")
    files = ["dialogue", "atmos", "foley", "music", "premix"]
    with wave.open(str(base / "mix.wav")) as w:
        n = w.getnframes()
        assert (w.getsampwidth(), w.getframerate(), w.getnchannels()) == (3, rate, 2)
    assert n == spf * json.load(open("part14/shots.json"))["frames"]
    arrays = []
    for name in files:
        hz, x = wavfile.read(base / (name + ".wav"))
        assert (
            hz == rate
            and x.shape == (n, 2)
            and x.dtype == np.float32
            and np.isfinite(x).all()
            and abs(x).max() > 0.00001
        )
        arrays.append(x)
    diff = abs(sum(arrays[:4]) - arrays[4]).max()
    assert diff == 0
    perf = json.load(open("part14/performance.json"))
    art = json.load(open("part14/articulation.json"))
    for r in perf:
        assert r["voice"] == cast[r["speaker"]][1]
        assert str(takepath(r["voice"], r.get("delivery", r["text"]), r["take"], r["engine"])) == r["path"]
        assert len(wav(r["path"])) == r["samples"]
        x = np.array(art[r["speaker"]][r["start"] : r["end"]])
        assert x.shape[1] == 4 and x.min() >= 0 and x.max() <= 1
    dump(
        "out/part14/mixcheck.json",
        dict(
            samples=n,
            rate=rate,
            bits=24,
            channels=2,
            files=files,
            max_unity_error=float(diff),
            takes=len(perf),
            paths_and_lengths="pass",
        ),
    )


if __name__ == "__main__":
    verify()
