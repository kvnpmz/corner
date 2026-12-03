#!/usr/bin/env python3
"""t105 audio-only measurements: stems, mix, zero-runs, overlaps, reference."""
import hashlib, json, subprocess, sys, wave
from pathlib import Path
import numpy as np

P = Path(sys.argv[1]).resolve()
SR = 48000


def sha(p):
    h = hashlib.sha256()
    h.update(Path(p).read_bytes())
    return h.hexdigest()


def wav(p):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    return a, sr


def levels(a, sr):
    x = a.astype(np.float64) / 32768.0
    rms = 20 * np.log10(max(float(np.sqrt((x * x).mean())), 1e-9))
    peak = 20 * np.log10(max(float(np.abs(x).max()), 1e-9))
    return round(rms, 2), round(peak, 2)


def span(a, sr, floor_dbfs=-45.0):
    """First/last sample above an absolute floor, in seconds."""
    live = np.where(np.abs(a.astype(np.float64) / 32768.0) > 10 ** (floor_dbfs / 20.0))[0]
    if not len(live):
        return None
    return float(live[0]) / sr, float(live[-1] + 1) / sr


story = json.loads((P / "story.json").read_text())
vo = json.loads((P / "vo" / "vo.json").read_text())
clauses = json.loads((P / "clauses.json").read_text())["clauses"]
orig = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None

# --- stems ---------------------------------------------------------------
rows = []
for c in clauses:
    cid = c["id"]
    p = P / "vo" / (cid + ".wav")
    a, sr = wav(p)
    sp = span(a, sr)
    rows.append({
        "id": cid, "mute": bool(c.get("mute")), "speed": c.get("speed"),
        "slot": round(float(c["ref_t1"]) - float(c["ref_t0"]), 3),
        "file_s": round(len(a) / float(sr), 3),
        "speech_s": round(sp[1] - sp[0], 3) if sp else 0.0,
        "bytes": p.stat().st_size, "sha256": sha(p),
    })
print("STEMS")
for r in rows:
    print("  %-3s mute=%-5s slot=%.3f file=%.3f speech=%.3f bytes=%d sha=%s"
          % (r["id"], r["mute"], r["slot"], r["file_s"], r["speech_s"],
             r["bytes"], r["sha256"]))

# --- zero runs on the mix ------------------------------------------------
mix = P / "edit" / "mix.wav"
a, sr = wav(mix)
dur = len(a) / float(sr)
z = (a == 0).astype(np.int8)
d = np.diff(np.concatenate(([0], z, [0])))
starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
runs = (ends - starts) / float(sr)
print("MIX  %s bytes=%d sha=%s dur=%.3f" % (mix, mix.stat().st_size, sha(mix), dur))
print("ZERO max=%.6f s runs=%d total=%.6f s over_0.2=%d"
      % (float(runs.max()) if len(runs) else 0.0, len(runs),
         float(runs.sum()), int((runs > 0.2).sum())))
print("LEVEL mix rms=%.2f peak=%.2f" % levels(a, sr))

# --- overlaps ------------------------------------------------------------
placed = []
for c in clauses:
    a2, sr2 = wav(P / "vo" / (c["id"] + ".wav"))
    sp = span(a2, sr2)
    t0 = float(c["ref_t0"])
    placed.append((c["id"], t0 + sp[0], t0 + sp[1]) if sp else (c["id"], None, None))
print("OVERLAP (audible > -45 dBFS, placed at ref slots)")
for i in range(len(placed)):
    for j in range(i + 1, len(placed)):
        a0, a1 = placed[i][1], placed[i][2]
        b0, b1 = placed[j][1], placed[j][2]
        if a1 is None or b1 is None:
            ov = 0.0
        else:
            ov = max(0.0, min(a1, b1) - max(a0, b0))
        if ov > 0:
            print("  %s/%s overlap %.6f s" % (placed[i][0], placed[j][0], ov))
pairs = [("c02", "c03"), ("c09", "c10"), ("c13", "c14")]
d = {pid: (t0, t1) for pid, t0, t1 in placed}
for x, y in pairs:
    a0, a1 = d[x]; b0, b1 = d[y]
    ov = 0.0 if a1 is None or b1 is None else max(0.0, min(a1, b1) - max(a0, b0))
    print("  boundary %s/%s overlap %.6f s" % (x, y, ov))
print("  concurrent-speech pairs=%d"
      % sum(1 for i in range(len(placed)) for j in range(i + 1, len(placed))
            if placed[i][1] is not None and placed[j][1] is not None
            and min(placed[i][2], placed[j][2]) - max(placed[i][1], placed[j][1]) > 0))

# --- reference audio -----------------------------------------------------
ref = Path("/workspace/shorts/ref/fs-ytP2dzZs/video.mp4")
if ref.exists():
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ref), "-map", "0:a:0",
                        "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True)
    ra = np.frombuffer(r.stdout, dtype="<i2")
    if len(ra):
        rr, rp = levels(ra, SR)
        print("REF  %s bytes=%d dur=%.3f rms=%.2f peak=%.2f"
              % (ref, ref.stat().st_size, len(ra) / float(SR), rr, rp))
    else:
        print("REF  no decoded audio rc=%d %s" % (r.returncode, r.stderr[:200]))
else:
    print("REF  missing %s" % ref)

# --- text / cue equality vs pre-t96 originals ----------------------------
if orig:
    oc = {c["id"]: c for c in json.loads((orig / "clauses.json").read_text())["clauses"]}
    cc = {c["id"]: c for c in clauses}
    print("TEXT clauses_equal=%s" % (set(oc) == set(cc) and all(
        oc[i].get("text") == cc[i].get("text") for i in oc)))
    os_ = json.loads((orig / "story.json").read_text())
    cs = {s["id"]: s for s in story["scenes"]}
    osd = {s["id"]: s for s in os_["scenes"]}
    print("TEXT story_equal=%s" % (set(osd) == set(cs) and all(
        osd[i].get("text") == cs[i].get("text") for i in osd)))
    ovw = json.loads((orig / "words.json").read_text())
    cw = json.loads((P / "vo" / "words.json").read_text())
    print("TEXT words_clauses_equal=%s total %.3f -> %.3f"
          % ([c.get("text") for c in ovw["clauses"]] == [c.get("text") for c in cw["clauses"]],
             float(ovw.get("total", 0)), float(cw.get("total", 0))))
    srt = (P / "subs" / "subs.srt").read_text()
    print("SUBS cues=%d srt_bytes=%d srt_sha=%s"
          % (srt.count(" --> "), len(srt.encode()), sha(P / "subs" / "subs.srt")))
