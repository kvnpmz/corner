#!/usr/bin/env python3
"""t97: mix / overlap / reference comparison for the applied re-TTS."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 48000


def load(p):
    with wave.open(str(p), "rb") as w:
        assert w.getnchannels() == 1
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    return a, sr


def zero_runs(a, sr):
    z = (a == 0).astype(np.int8)
    d = np.diff(np.concatenate(([0], z, [0])))
    s = np.where(d == 1)[0]
    e = np.where(d == -1)[0]
    return [(i / sr, j / sr, (j - i) / sr) for i, j in zip(s, e)]


def shell(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()


def lufs(p):
    out = subprocess.run(
        ["ffmpeg", "-nostats", "-hide_banner", "-i", str(p),
         "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    i = o = lra = pk = None
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("I:"):
            i = line
        if line.startswith("LRA:"):
            lra = line
        if line.startswith("Peak:") and "dBFS" in line:
            pk = line
    return i, lra, pk


def band_rms(a, sr, t0, t1):
    x = a[int(t0 * sr):int(t1 * sr)].astype(np.float64) / 32768.0
    if not len(x):
        return -240.0, -240.0
    rms = 20 * np.log10(max(float(np.sqrt((x * x).mean())), 1e-9))
    pk = 20 * np.log10(max(float(np.abs(x).max()), 1e-9))
    return round(rms, 2), round(pk, 2)


def audible(a, sr, thr=-45.0, hop=0.005):
    n = int(hop * sr)
    m = len(a) // n
    x = a[:m * n].astype(np.float64).reshape(m, n) / 32768.0
    db = 20 * np.log10(np.maximum(np.sqrt((x * x).mean(axis=1)), 1e-9))
    live = np.where(db > thr)[0]
    if not len(live):
        return None
    return float(live[0] * hop), float((live[-1] + 1) * hop)


def main(new_proj, old_proj, ref):
    newp, oldp = Path(new_proj), Path(old_proj)
    res = {}
    # --- mixes
    for tag, p in (("new", newp / "edit/mix.wav"), ("old", oldp / "edit/mix.wav")):
        a, sr = load(p)
        zr = zero_runs(a, sr)
        big = [r for r in zr if r[2] > 0.2]
        au = audible(a, sr)
        res[tag] = dict(
            path=str(p), bytes=p.stat().st_size,
            dur=round(len(a) / float(sr), 4),
            zero_total=round(sum(r[2] for r in zr), 3),
            zero_runs=len(zr), max_zero=round(max((r[2] for r in zr), default=0.0), 4),
            runs_gt_0p2=[[round(x, 3), round(y, 3), round(d, 3)] for x, y, d in big],
            rms=band_rms(a, sr, 0, len(a) / sr)[0],
            peak=band_rms(a, sr, 0, len(a) / sr)[1],
            audible=au, audible_dur=round(au[1] - au[0], 3) if au else 0.0,
        )
        i, lra, pk = lufs(p)
        res[tag]["lufs_integrated"] = i
        res[tag]["lufs_lra"] = lra
        res[tag]["lufs_true_peak"] = pk

    # --- reference audio
    rp = Path(ref)
    tmp = Path("tmp/t97/ref.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(rp),
                    "-vn", "-ac", "1", "-ar", "48000", str(tmp)], check=True)
    ra, rsr = load(tmp)
    au = audible(ra, rsr)
    res["ref"] = dict(dur=round(len(ra) / float(rsr), 3),
                      rms=band_rms(ra, rsr, 0, len(ra) / rsr)[0],
                      peak=band_rms(ra, rsr, 0, len(ra) / rsr)[1],
                      audible=au, audible_dur=round(au[1] - au[0], 3) if au else 0.0)
    i, lra, pk = lufs(tmp)
    res["ref"]["lufs_integrated"] = i
    res["ref"]["lufs_lra"] = lra
    res["ref"]["lufs_true_peak"] = pk

    # --- per-clause overlap from edit.jsonl + vo wavs
    edits = [json.loads(l) for l in (newp / "edit.jsonl").read_text().splitlines() if l.strip()]
    clips = {e["scene"]: e for e in edits if e.get("type") == "clip"}
    spans = {}
    for cid, e in clips.items():
        a, sr = load(newp / e["vo"])
        au = audible(a, sr)
        if au:
            spans[cid] = (e["start"] + au[0], e["start"] + au[1])
        else:
            spans[cid] = None
    pairs = [("c02", "c03"), ("c09", "c10"), ("c13", "c14")]
    ov = {}
    mixa, msr = load(newp / "edit/mix.wav")
    for p, q in pairs:
        s1, s2 = spans.get(p), spans.get(q)
        key = p + "/" + q
        if not s1 or not s2:
            ov[key] = dict(a=spans.get(p), b=spans.get(q), concurrent=0.0, mix=None)
            continue
        lo, hi = max(s1[0], s2[0]), min(s1[1], s2[1])
        dur = max(0.0, hi - lo)
        ov[key] = dict(a=[round(v, 3) for v in s1], b=[round(v, 3) for v in s2],
                       concurrent=round(dur, 3),
                       mix=band_rms(mixa, msr, lo, hi) if dur > 0 else None)
    res["overlap_new"] = ov

    # same for old state (old edit.jsonl + old vo files)
    oedits = [json.loads(l) for l in (oldp / "edit.jsonl").read_text().splitlines() if l.strip()]
    oclips = {e["scene"]: e for e in oedits if e.get("type") == "clip"}
    ospans = {}
    for cid, e in oclips.items():
        a, sr = load(oldp / e["vo"])
        au = audible(a, sr)
        ospans[cid] = (e["start"] + au[0], e["start"] + au[1]) if au else None
    oov = {}
    for p, q in pairs:
        s1, s2 = ospans.get(p), ospans.get(q)
        if not s1 or not s2:
            oov[p + "/" + q] = dict(a=ospans.get(p), b=ospans.get(q), concurrent=0.0, mix=None)
            continue
        lo, hi = max(s1[0], s2[0]), min(s1[1], s2[1])
        dur = max(0.0, hi - lo)
        oov[p + "/" + q] = dict(a=[round(v, 3) for v in s1], b=[round(v, 3) for v in s2],
                                concurrent=round(dur, 3),
                                mix=band_rms(mixa, msr, lo, hi) if dur > 0 else None)
    res["overlap_old"] = oov
    res["spans_new"] = {k: ([round(v[0], 3), round(v[1], 3)] if v else None) for k, v in spans.items()}
    res["spans_old"] = {k: ([round(v[0], 3), round(v[1], 3)] if v else None) for k, v in ospans.items()}
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
