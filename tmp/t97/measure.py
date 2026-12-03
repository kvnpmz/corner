#!/usr/bin/env python3
"""t97 read-only measurements of the applied re-TTS (t96) audio."""
import hashlib, json, sys, wave
from pathlib import Path
import numpy as np

SR = 48000


def load(p):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate()
        assert w.getnchannels() == 1, (p, w.getnchannels())
        a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    return a, sr


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def zero_runs(a, sr):
    z = (a == 0).astype(np.int8)
    d = np.diff(np.concatenate(([0], z, [0])))
    s = np.where(d == 1)[0]
    e = np.where(d == -1)[0]
    return [(float(i) / sr, float(j) / sr, float(j - i) / sr) for i, j in zip(s, e)]


def frame_db(a, sr, hop=0.005):
    n = int(hop * sr)
    m = len(a) // n
    x = a[:m * n].astype(np.float64).reshape(m, n) / 32768.0
    rms = np.sqrt((x * x).mean(axis=1))
    return 20 * np.log10(np.maximum(rms, 1e-9)), hop


def audible(a, sr, thr=-45.0):
    db, hop = frame_db(a, sr)
    live = np.where(db > thr)[0]
    if not len(live):
        return None
    return float(live[0] * hop), float((live[-1] + 1) * hop)


def stats(a):
    x = a.astype(np.float64) / 32768.0
    if not len(x):
        return dict(rms=-240.0, peak=-240.0)
    rms = 20 * np.log10(max(float(np.sqrt((x * x).mean())), 1e-9))
    peak = 20 * np.log10(max(float(np.abs(x).max()), 1e-9))
    return dict(rms=round(rms, 2), peak=round(peak, 2))


def main(proj):
    proj = Path(proj)
    out = {}
    for p in sorted((proj / "vo").glob("c*.wav")):
        a, sr = load(p)
        au = audible(a, sr)
        zr = zero_runs(a, sr)
        out[p.stem] = dict(
            bytes=p.stat().st_size, sha256=sha(p),
            dur=round(len(a) / float(sr), 4),
            rms=stats(a)["rms"], peak=stats(a)["peak"],
            speech=au,
            speech_dur=round(au[1] - au[0], 4) if au else 0.0,
            max_zero=max((r[2] for r in zr), default=0.0),
            zero_total=round(sum(r[2] for r in zr), 4),
        )
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
