#!/usr/bin/env python3
"""t97: window characterisation, frame-equity vs reference, cue drift, frame counts."""
import hashlib, json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 48000
HOP = 0.005


def load(p):
    with wave.open(str(p), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2"), w.getframerate()


def frame_db(a, sr):
    n = int(HOP * sr)
    m = len(a) // n
    x = a[:m * n].astype(np.float64).reshape(m, n) / 32768.0
    return 20 * np.log10(np.maximum(np.sqrt((x * x).mean(axis=1)), 1e-9))


def window(a, sr, t0, t1):
    x = a[int(t0 * sr):int(t1 * sr)]
    z = int((x == 0).sum())
    y = x.astype(np.float64) / 32768.0
    return dict(zeros_frac=round(z / max(len(x), 1), 3),
                peak_dbfs=round(20 * np.log10(max(float(np.abs(y).max()), 1e-9)), 1),
                rms_dbfs=round(20 * np.log10(max(float(np.sqrt((y * y).mean())), 1e-9)), 1))


def count_frames(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_frames",
                          "-select_streams", "v:0", "-show_entries",
                          "stream=nb_read_frames", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return int(out or 0)


def frame_hashes(paths):
    hs = {}
    for p in paths:
        hs[hashlib.sha256(Path(p).read_bytes()).hexdigest()] = str(p)
    return hs


def main(proj, ref):
    proj = Path(proj)
    new, sr = load(proj / "edit/mix.wav")
    old, _ = load("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/edit/mix.wav")
    res = {}
    res["audible_frames"] = {
        "new_s": round(float((frame_db(new, sr) > -45).sum()) * HOP, 3),
        "old_s": round(float((frame_db(old, sr) > -45).sum()) * HOP, 3),
    }
    res["worst_span_16.82_17.44"] = window(new, sr, 16.82, 17.44)
    res["worst_span_33.27_33.705"] = window(new, sr, 33.27, 33.705)
    res["first_last"] = window(new, sr, 39.9, 40.4)

    # frame equity vs reference
    fdir = proj / "frames"
    frames = sorted(fdir.glob("f_*.png"))
    res["frames"] = dict(count=len(frames),
                         first=frames[0].name if frames else None,
                         last=frames[-1].name if frames else None)
    our = frame_hashes(frames)
    refdir = Path("tmp/t97/refframes")
    refdir.mkdir(exist_ok=True)
    for f in refdir.glob("*.png"):
        f.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ref), "-vf",
                    "fps=30,scale=720:1280", "-start_number", "0",
                    str(refdir / "r_%05d.png")], check=True)
    rframes = sorted(refdir.glob("r_*.png"))
    rour = frame_hashes(rframes)
    same = set(our) & set(rour)
    res["ref_frames"] = dict(count=len(rframes),
                             identical_sha_matches=len(same),
                             examples=[our[h] for h in list(same)[:3]])
    res["mp4_frames"] = count_frames(proj / "out/008-blue-soldier-hunts.mp4")

    # cue drift vs words.json (subs are generated from word timings)
    words = json.loads((proj / "vo/words.json").read_text())
    wtimes = sorted((w["start"], w["end"]) for w in words["words"])
    srt = (proj / "subs/subs.srt").read_text()
    blocks = re.findall(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)\n(.*?)(?:\n\n|$)",
                        srt, re.S)
    cues = [dict(t0=int(h1) * 3600 + int(m1) * 60 + int(s1) + int(ms1) / 1000.0,
                 t1=int(h2) * 3600 + int(m2) * 60 + int(s2) + int(ms2) / 1000.0,
                 text=" ".join(t.split())) for h1, m1, s1, ms1, h2, m2, s2, ms2, t in blocks]
    drift = []
    for c in cues:
        nearest0 = min(abs(c["t0"] - a) for a, b in wtimes)
        nearest1 = min(abs(c["t1"] - b) for a, b in wtimes)
        drift.append(round(max(nearest0, nearest1), 3))
    res["cues"] = dict(n=len(cues), drift_max=max(drift) if drift else None,
                       drift_mean=round(float(np.mean(drift)), 3) if drift else None,
                       all=[dict(t0=c["t0"], t1=c["t1"], text=c["text"]) for c in cues])
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
