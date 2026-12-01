#!/usr/bin/env python3
"""tank3d gates. Pass/fail only, no model, no composite score.
Run after out/tank-dead-zone.mp4 exists:  python3 check.py
"""
import json, re, subprocess, sys, hashlib, shutil, os
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
MP4 = HERE / "out" / "tank-dead-zone.mp4"
TL = json.loads((HERE / "timeline.json").read_text())
AUD = json.loads((HERE / "audit.json").read_text())
FPS = TL["fps"]
TOTAL = float(TL["total"])
rows = []


def gate(name, ok, detail):
    rows.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + " — " + detail)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe_dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(p)]).stdout.strip())


# ---------- 1. container ----------
info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                       str(MP4)]).stdout)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next(s for s in info["streams"] if s["codec_type"] == "audio")
dur = float(info["format"]["duration"])
gate("duration 30 ± 0.3 s", abs(dur - 30.0) <= 0.3, "%.3f s" % dur)
gate("1080x1920", v["width"] == 1080 and v["height"] == 1920, "%dx%d" % (v["width"], v["height"]))
gate("fps 30 exact (+r = avgfps)", v["r_frame_rate"] == "30/1" == v["avg_frame_rate"],
     "%s / %s" % (v["r_frame_rate"], v["avg_frame_rate"]))
gate("h264 + AAC", v["codec_name"] == "h264" and a["codec_name"] == "aac",
     "%s + %s" % (v["codec_name"], a["codec_name"]))
adur = float(a.get("duration", 0))
gate("A/V within 1 frame", abs(dur - adur) <= 1.0 / FPS, "video %.3f s, audio %.3f s" % (dur, adur))

# ---------- 2. loudness ----------
eb = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(MP4), "-af",
          "ebur128=peak=true", "-f", "null", "-"]).stderr
i_lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)[-1])
tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)[-1])
gate("loudness −16 ± 1 LUFS", abs(i_lufs + 16.0) <= 1.0, "%.1f LUFS" % i_lufs)
gate("true peak ≤ −1.5 dBFS", tp <= -1.5, "%.1f dBFS" % tp)

# ---------- 3. captions, from the page's own metrics ----------
ch = [c for s in AUD["shots"] for c in s["chunks"]]
mincap = min(c["capPct"] for c in ch)
maxcap = max(c["capPct"] for c in ch)
gate("caption cap height 4–6 % of frame", 4.0 <= mincap and maxcap <= 6.0,
     "%.2f–%.2f %%" % (mincap, maxcap))
mind = min(min(c["x0"], 1080 - c["x1"]) / 1080 * 100 for c in ch)
maxw = max((c["x1"] - c["x0"]) / 1080 * 100 for c in ch)
gate("caption side margin ≥ 6 %", mind >= 6.0, "min %.1f %%" % mind)
gate("caption width ≤ 94 %", maxw <= 94.0, "max %.1f %%" % maxw)
nwords = [c["nwords"] for c in ch]
gate("caption card 2–4 words", min(nwords) >= 2 and max(nwords) <= 4,
     "%d–%d words" % (min(nwords), max(nwords)))
mincon = min(c["contrast"] for c in AUD["contrast"])
gate("caption contrast ≥ 4.5:1", mincon >= 4.5, "min %.2f:1" % mincon)

# ---------- 4. measures ----------
words = sum(s["words"] for s in AUD["shots"])
rps = words / TOTAL
gate("reading speed 2.0–2.8 words/s", 2.0 <= rps <= 2.8, "%.2f w/s (%d words / %.2f s)" % (rps, words, TOTAL))
sdur = [float(s["dur"]) for s in TL["shots"]]
cuts_per_min = len(sdur) / TOTAL * 60
gate("pacing 2–4 s per shot", min(sdur) >= 2.0 and max(sdur) <= 4.0,
     "%.2f–%.2f s" % (min(sdur), max(sdur)))
gate("cuts 15–30 per minute", 15 <= cuts_per_min <= 30, "%.1f cuts/min" % cuts_per_min)

# ---------- 5. frames: duplicates, black, stillness ----------
digests = sorted((p.name, hashlib.md5(p.read_bytes()).hexdigest()) for p in (HERE / "frames").glob("*.jpg"))
runlen, best = 1, 1
for i in range(1, len(digests)):
    runlen = runlen + 1 if digests[i][1] == digests[i - 1][1] else 1
    best = max(best, runlen)
gate("no duplicate-frame run > 2", best <= 2, "longest identical run %d" % best)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(MP4), "-vf", "scale=108:192,format=gray",
                      "-f", "rawvideo", "-"], capture_output=True).stdout
g = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 192, 108).astype(np.int16)
mean_l = g.mean(axis=(1, 2))
gate("no black / NaN frames", mean_l.min() > 12 and np.isfinite(g).all(),
     "darkest frame mean luma %.1f" % mean_l.min())
# stillness: fraction of pixels that changed across any 3 s span
w = int(3.0 * FPS)
frac = np.array([(np.abs(g[i] - g[i + w]) > 10).mean() * 100 for i in range(len(g) - w)])
worst = frac.min()
gate("stillness ≤ 3.0 s without ≥ 2 % change", worst >= 2.0,
     "quietest 3 s span moved %.1f %% of pixels (mean %.1f %%)" % (worst, frac.mean()))

# ---------- 6. determinism: same spec + seed => identical frames ----------
tmp = HERE / "det"
shutil.rmtree(tmp, ignore_errors=True)
tmp.mkdir()
checks = [0, int(len(digests) * 0.42), len(digests) - 1]
ok = True
detail = []
for n in checks:
    subprocess.run(["node", str(HERE / "shoot.mjs"), "http://127.0.0.1:8123/tank3d/index.html",
                    str(tmp), "1", str(FPS), str(n), "1080", "1920"],
                   capture_output=True, env={**os.environ, "IMG": "jpg"})
    f = tmp / ("f_%05d.jpg" % n)
    same = f.exists() and hashlib.md5(f.read_bytes()).hexdigest() == digests[n][1]
    ok = ok and same
    detail.append("f%d %s" % (n, "same" if same else "DIFFERENT"))
gate("same spec + seed => identical frames", ok, ", ".join(detail))

# ---------- 7. sound balance ----------
def wav(p):
    import wave
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0

vo, bed = wav(HERE / "vo" / "all.wav"), wav(HERE / "vo" / "bed.wav")
n = min(len(vo), len(bed))
act = np.abs(vo[:n]) > 1e-4
ratio = 20 * np.log10(np.sqrt(np.mean(vo[:n][act] ** 2)) / max(1e-9, np.sqrt(np.mean(bed[:n][act] ** 2))))
gate("VO : bed 8–14 dB", 8.0 <= ratio <= 14.0, "%.1f dB" % ratio)
gate("one VO clip per shot, real durations", len(TL["shots"]) == 10 and all(
    abs(probe_dur(HERE / "vo" / (s["id"] + ".wav")) - float(s["dur"])) < 0.05 for s in TL["shots"]),
     "10 clips, each within 50 ms of its timeline slot")

# ---------- 8. claim–picture ----------
NEED = {
    "gun": ["gun"],
    "ring": ["ring", "dead zone", "dead ring"],
    "turret": ["turret"],
    "slope": ["crest", "slope"],
    "marker": ["metres out", "impact"],
}
bad = []
for s in AUD["shots"]:
    low = (s["label"] + " " + " ".join(c["w"] for c in s["chunks"])).lower()
    for key, pats in NEED.items():
        if any(p in low for p in pats) and not s["objects"].get(key, False):
            bad.append("%s wants %s" % (s["id"], key))
gate("claim–picture: named objects on screen", not bad, "all named objects present" if not bad else "; ".join(bad))

# ---------- 9. geometry honesty ----------
gm = AUD["geom"]
gate("numbers on screen match the geometry",
     abs(gm["deadR"] - 12.9) < 0.1 and abs(gm["crestR"] - 60.0) < 0.2 and abs(gm["depDeg"] - 10.0) < 0.01,
     "deadR %.2f m, crestR %.2f m, depression %.1f°, slope %.2f°" % (
         gm["deadR"], gm["crestR"], gm["depDeg"], gm["slopeDeg"]))

failed = [r for r in rows if not r[1]]
print("\n%d gates, %d failed" % (len(rows), len(failed)))
(HERE / "gates.json").write_text(json.dumps(
    {"pass": not failed, "rows": [{"gate": n, "pass": p, "detail": d} for n, p, d in rows]}, indent=1))
sys.exit(1 if failed else 0)
