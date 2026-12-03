#!/usr/bin/env python3
"""second pass: derived stats, envelope NCC, ref profile, misc."""
import json, wave
from pathlib import Path
import numpy as np

PROJ = Path("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts")
BASE = Path("/root/.agentcraft/goose/worktrees/workspace/wren-t95/tmp/t95")


def load(p):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate(); ch = w.getnchannels()
        raw = w.readframes(w.getnframes())
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return x, sr


def db(v):
    return 20 * np.log10(max(v, 1e-12))


def env(x, sr, hop=0.01):
    n = int(hop * sr)
    m = len(x) // n
    return np.sqrt(np.mean(x[:m * n].reshape(m, n) ** 2, axis=1))


def env_ncc(a, b):
    ea, eb = env(a, sr), env(b, sr)
    return float(np.corrcoef(ea[:len(eb)], eb[:len(ea)])[0, 1])


mix, sr = load(PROJ / "edit/mix.wav")
ref, _ = load(BASE / "ref_48k.wav")
out, _ = load(BASE / "out_48k.wav")
vo = json.loads((PROJ / "vo" / "vo.json").read_text())
words = json.loads((PROJ / "vo" / "words.json").read_text())
clauses = json.loads((PROJ / "clauses.json").read_text())["clauses"]
story = json.loads((PROJ / "story.json").read_text())
scenes = {s["id"]: s for s in story["scenes"]}

# active speech total (from audit's per-file bounds recomputed)
def active(x):
    e = env(x, sr)
    th = 10 ** (-45 / 20)
    idx = np.where(e > th)[0]
    return (idx[0] * 0.01, (idx[-1] + 1) * 0.01) if len(idx) else (0, 0)

tot_active = 0.0
per = {}
for c in clauses:
    x, _ = load(PROJ / vo[c["id"]]["file"])
    a, b = active(x)
    per[c["id"]] = (a, b, b - a)
    tot_active += b - a

# ref profile
e = env(ref, sr)
print("ref frames", len(e), "mean dB", round(db(np.sqrt(np.mean(ref**2))), 2))
for th in (-60, -50, -40, -35, -30):
    frac = float(np.mean(e > 10 ** (th / 20)))
    print("ref active frac >%d dB: %.3f" % (th, frac))
# longest ref below -50
m = e <= 10 ** (-50 / 20)
best = 0; cur = 0
for v in m:
    cur = cur + 1 if v else 0
    best = max(best, cur)
print("ref longest <-50dB run (s):", round(best * 0.01, 3))

# out mp4 vs mix spans
for a, b in [(16.0, 22.0), (33.1, 36.6), (15.308, 22.005), (32.676, 36.605)]:
    s0, s1 = int(a * sr), int(b * sr)
    print("span", a, b, "mix RMS", round(db(np.sqrt(np.mean(mix[s0:s1]**2))), 2),
          "out MP4 RMS", round(db(np.sqrt(np.mean(out[s0:s1]**2))), 2),
          "out peak", round(db(np.max(np.abs(out[s0:s1]))), 2),
          "ref RMS", round(db(np.sqrt(np.mean(ref[s0:s1]**2))), 2))

print("\nper-clause active:")
for c in clauses:
    a, b, d = per[c["id"]]
    s = scenes[c["id"]]["start"]; sd = scenes[c["id"]]["dur"]
    print(f"{c['id']} file={vo[c['id']]['file']} dur={vo[c['id']]['dur']:.3f} "
          f"active={a:.3f}-{b:.3f} ({d:.3f}s) slot={s:.1f}-{s+sd:.1f} "
          f"abs_audible={s+a:.3f}-{s+b:.3f} cover={d/sd*100:.0f}% "
          f"stretch_to_slot(x)={sd/d:.3f} atempo={d/sd:.3f}")

print("\ntotal active speech in files: %.3f s (%.1f%% of 40.4); files sum %.3f"
      % (tot_active, 100 * tot_active / 40.4, sum(v["dur"] for v in vo.values())))

# env NCC duplicates
pairs = [("c02", "c03"), ("c09", "c10"), ("c13", "c14"), ("c12", "c14")]
print("\nenvelope NCC:")
for a, b in pairs:
    xa, _ = load(PROJ / vo[a]["file"]); xb, _ = load(PROJ / vo[b]["file"])
    print(a, b, "full-env(ncc over overlap of env)", round(env_ncc(xa, xb), 4))

# measured concurrent speech overlap (active∩active)
print("\nactive overlap:")
for a, b in pairs[:3]:
    sa, ea, _da = per[a]; sb, eb, _db = per[b]
    A0 = scenes[a]["start"] + sa; A1 = scenes[a]["start"] + ea
    B0 = scenes[b]["start"] + sb; B1 = scenes[b]["start"] + eb
    lo, hi = max(A0, B0), min(A1, B1)
    print(f"{a}/{b}: audible {A0:.3f}-{A1:.3f} & {B0:.3f}-{B1:.3f} -> concurrent {lo:.3f}-{hi:.3f} = {max(0,hi-lo):.3f}s")

# what the subtitles do
print("\nsubtitle spans per scene (from words json, clamped):")
for c in words["clauses"]:
    ws = c["words"]
    print(c["id"], "scene", scenes[c["id"]]["start"], scenes[c["id"]]["start"] + scenes[c["id"]]["dur"],
          "first word", ws[0], "last word", ws[-1])

# word lists per clause compact
print("\nper-clause word timings:")
for c in words["clauses"]:
    print(c["id"], " ".join("%s[%s-%s]" % (w["word"], w["start"], w["end"]) for w in c["words"]))

json.dump({"per_clause_active": per, "total_active_s": tot_active}, open(BASE / "derived.json", "w"), indent=1)
