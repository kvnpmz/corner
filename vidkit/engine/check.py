#!/usr/bin/env python3
"""vidkit gates — pass/fail only. Nothing here knows the subject.

usage:  check.py <project_dir> [--stills]
        --stills  run only the gates that can be judged from stills + audit.json
                  (fast: ~20 s, no full render). Use it before rendering frames.

Reads:  script.json (spec + optional "gates" overrides), timeline.json, audit.json,
        out/<name>.mp4 and frames/ when doing the full pass.
Writes: gates.json next to the project.
"""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

STILLS = "--stills" in sys.argv
argv = [a for a in sys.argv[1:] if not a.startswith("--")]
HERE = Path(argv[0]).resolve() if argv else Path.cwd()

SC = json.loads((HERE / "script.json").read_text())
TL = json.loads((HERE / "timeline.json").read_text())
AUD = json.loads((HERE / "audit.json").read_text())
G = SC.get("gates", {})

TARGET = float(SC.get("target", 30.0))
FPS = TL["fps"]
W, H = TL["width"], TL["height"]
TOTAL = float(TL["total"])
MP4 = HERE / "out" / (SC.get("slug", HERE.name) + ".mp4")
rows = []


def gate(name, ok, detail):
    rows.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + " — " + detail)


def run(cmd, text=True):
    r = subprocess.run(cmd, capture_output=True)
    return r.stdout.decode("utf-8", "replace") if text else r.stdout


# ---------- stills pass: everything the page can tell us ----------
ch = [c for s in AUD["shots"] for c in s["chunks"]]
cap_lo, cap_hi = G.get("cap_pct", [4.0, 6.0])
mincap, maxcap = min(c["capPct"] for c in ch), max(c["capPct"] for c in ch)
gate("caption cap height %.0f–%.0f %% of frame" % (cap_lo, cap_hi),
     cap_lo <= mincap and maxcap <= cap_hi, "%.2f–%.2f %%" % (mincap, maxcap))
mind = min(min(c["x0"], W - c["x1"]) / W * 100 for c in ch)
maxw = max((c["x1"] - c["x0"]) / W * 100 for c in ch)
gate("caption side margin ≥ 6 %", mind >= 6.0, "min %.1f %%" % mind)
gate("caption width ≤ 94 %", maxw <= 94.0, "max %.1f %%" % maxw)
nw = [c["nwords"] for c in ch]
gate("caption card 2–4 words", min(nw) >= 2 and max(nw) <= 4, "%d–%d words" % (min(nw), max(nw)))
mincon = min(c["contrast"] for c in AUD["contrast"])
gate("caption contrast ≥ 4.5:1", mincon >= 4.5, "min %.2f:1" % mincon)

words = sum(s["words"] for s in AUD["shots"])
rps = words / TOTAL
wpm_lo, wpm_hi = G.get("words_per_s", [2.0, 2.8])
gate("reading speed %.1f–%.1f words/s" % (wpm_lo, wpm_hi), wpm_lo <= rps <= wpm_hi,
     "%.2f w/s (%d words / %.2f s)" % (rps, words, TOTAL))
sdur = [float(s["dur"]) for s in TL["shots"]]
cut = len(sdur) / TOTAL * 60
gate("pacing 2–4 s per shot", min(sdur) >= 2.0 and max(sdur) <= 4.0,
     "%.2f–%.2f s" % (min(sdur), max(sdur)))
gate("cuts 15–30 per minute", 15 <= cut <= 30, "%.1f cuts/min" % cut)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as planmod

prows, ptable = planmod.evaluate(SC, TL, AUD)
for name, ok, detail in prows:
    gate(name, ok, detail)
(HERE / "plan.md").write_text(planmod.render_md(ptable, prows, TOTAL))

bad = ["%s wants %s" % (s["id"], k) for s in AUD["shots"]
       for k in s.get("need", []) if not s["objects"].get(k, False)]
gate("claim–picture: named objects on screen", not bad,
     "all named objects present" if not bad else "; ".join(bad))

facts = AUD.get("facts", {})
fok, fdet = True, []
for name, spec in (SC.get("facts") or {}).items():
    exp = spec[0] if isinstance(spec, list) else spec
    tol = spec[1] if isinstance(spec, list) else 0.01
    got = facts.get(name)
    ok = got is not None and abs(got - exp) <= tol
    fok = fok and ok
    fdet.append("%s %s (want %s±%s)" % (name, got, exp, tol))
gate("numbers on screen match the geometry", fok, "; ".join(fdet) or "no facts declared")

if STILLS:
    failed = [r for r in rows if not r[1]]
    print("\n%d gates, %d failed  (stills pass)" % (len(rows), len(failed)))
    (HERE / "gates.json").write_text(json.dumps(
        {"pass": not failed, "mode": "stills",
         "rows": [{"gate": n, "pass": p, "detail": d} for n, p, d in rows]}, indent=1))
    sys.exit(1 if failed else 0)

# ---------- full pass: the file itself ----------
info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                       str(MP4)]))
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next(s for s in info["streams"] if s["codec_type"] == "audio")
dur = float(info["format"]["duration"])
gate("duration %.1f ± 0.3 s" % TARGET, abs(dur - TARGET) <= 0.3, "%.3f s" % dur)
gate("%dx%d" % (W, H), v["width"] == W and v["height"] == H, "%dx%d" % (v["width"], v["height"]))
gate("fps %d exact (r = avgfps)" % FPS, v["r_frame_rate"] == "%d/1" % FPS == v["avg_frame_rate"],
     "%s / %s" % (v["r_frame_rate"], v["avg_frame_rate"]))
gate("h264 + AAC", v["codec_name"] == "h264" and a["codec_name"] == "aac",
     "%s + %s" % (v["codec_name"], a["codec_name"]))
gate("A/V within 1 frame", abs(dur - float(a.get("duration", 0))) <= 1.0 / FPS,
     "video %.3f s, audio %.3f s" % (dur, float(a.get("duration", 0))))

eb = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(MP4), "-af",
                     "ebur128=peak=true", "-f", "null", "-"], capture_output=True).stderr.decode()
i_lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)[-1])
tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)[-1])
lufs = SC.get("lufs", -16.0)
gate("loudness %.0f ± 1 LUFS" % lufs, abs(i_lufs - lufs) <= 1.0, "%.1f LUFS" % i_lufs)
gate("true peak ≤ −1.5 dBFS", tp <= -1.5, "%.1f dBFS" % tp)

digests = sorted((p.name, hashlib.md5(p.read_bytes()).hexdigest())
                 for p in (HERE / "frames").glob("*.jpg"))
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
w3 = int(3.0 * FPS)
frac = np.array([(np.abs(g[i] - g[i + w3]) > 10).mean() * 100 for i in range(len(g) - w3)])
gate("stillness ≤ 3.0 s without ≥ 2 % change", frac.min() >= 2.0,
     "quietest 3 s span moved %.1f %% of pixels (mean %.1f %%)" % (frac.min(), frac.mean()))

tmp = HERE / "det"
os.system("rm -rf %s && mkdir -p %s" % (tmp, tmp))
checks = [0, int(len(digests) * 0.42), len(digests) - 1]
ok, ddet = True, []
url = "http://127.0.0.1:8123/" + str(HERE.relative_to("/workspace")) + "/index.html"
for n in checks:
    subprocess.run(["node", "/workspace/vidkit/engine/shoot.mjs", url, str(tmp), "1",
                    str(FPS), str(n), str(W), str(H)], capture_output=True,
                   env={**os.environ, "IMG": "jpg"})
    f = tmp / ("f_%05d.jpg" % n)
    same = f.exists() and hashlib.md5(f.read_bytes()).hexdigest() == digests[n][1]
    ok = ok and same
    ddet.append("f%d %s" % (n, "same" if same else "DIFFERENT"))
gate("same spec + seed ⇒ identical frames", ok, ", ".join(ddet))

import wave


def wav(p):
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0


vo, bed = wav(HERE / "vo" / "all.wav"), wav(HERE / "vo" / "bed.wav")
n = min(len(vo), len(bed))
act = np.abs(vo[:n]) > 1e-4
ratio = 20 * np.log10(np.sqrt(np.mean(vo[:n][act] ** 2)) /
                      max(1e-9, np.sqrt(np.mean(bed[:n][act] ** 2))))
gate("VO : bed 8–14 dB", 8.0 <= ratio <= 14.0, "%.1f dB" % ratio)
gate("one VO clip per shot, real durations", len(TL["shots"]) == len(SC["shots"]) and all(
    abs(float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                   str(HERE / "vo" / (s["id"] + ".wav"))]).strip()) - float(s["dur"])) < 0.05
    for s in TL["shots"]), "%d clips, each within 50 ms of its slot" % len(TL["shots"]))

failed = [r for r in rows if not r[1]]
print("\n%d gates, %d failed" % (len(rows), len(failed)))
(HERE / "gates.json").write_text(json.dumps(
    {"pass": not failed, "mode": "full",
     "rows": [{"gate": n, "pass": p, "detail": d} for n, p, d in rows]}, indent=1))
sys.exit(1 if failed else 0)
