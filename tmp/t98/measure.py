#!/usr/bin/env python3
"""t98 compliance measurements: stems, mix zero runs, overlaps, artefact shas."""
import hashlib, json, sys, wave
from pathlib import Path
import numpy as np

P = Path(sys.argv[1] if len(sys.argv) > 1 else
         "shorts/projects/2026-12-01/008-blue-soldier-hunts")
SR = 48000


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 16), b""):
            h.update(c)
    return h.hexdigest()


def read(p: Path):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return sr, a


def speech_span(a, dbfs=-45.0):
    thr = 10 ** (dbfs / 20.0)
    live = np.where(np.abs(a) > thr)[0]
    if not len(live):
        return None
    return live[0] / SR, (live[-1] + 1) / SR


story = json.loads((P / "story.json").read_text())
clauses = {c["id"]: c for c in json.loads((P / "clauses.json").read_text())["clauses"]}
vo = json.loads((P / "vo" / "vo.json").read_text())

stems = []
for s in story["scenes"]:
    f = P / "vo" / (s["id"] + ".wav")
    sr, a = read(f)
    sp = speech_span(a)
    stems.append({
        "id": s["id"], "slot": round(s["dur"], 3), "file_s": round(len(a) / sr, 3),
        "speech_s": None if sp is None else round(sp[1] - sp[0], 3),
        "rms_dbfs": round(20 * np.log10(max(float(np.sqrt((a * a).mean())), 1e-9)), 1),
        "peak_dbfs": round(20 * np.log10(max(float(np.abs(a).max()), 1e-9)), 1),
        "zeros": int((a == 0).sum()), "bytes": f.stat().st_size, "sha256": sha(f),
        "action": ("drop" if clauses[s["id"]].get("mute") else
                   "trim" if s["id"] == "c13" else "regen"),
    })

mixp = P / "edit" / "mix.wav"
sr, m = read(mixp)
z = (m == 0).astype(np.int8)
d = np.diff(np.concatenate(([0], z, [0])))
starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
runs = (ends - starts) / float(sr)
i = int(runs.argmax()) if len(runs) else -1
mix = {
    "path": str(mixp), "bytes": mixp.stat().st_size, "sha256": sha(mixp),
    "dur_s": round(len(m) / sr, 3),
    "rms_dbfs": round(20 * np.log10(max(float(np.sqrt((m * m).mean())), 1e-9)), 2),
    "peak_dbfs": round(20 * np.log10(max(float(np.abs(m).max()), 1e-9)), 2),
    "zeros_s": round(float(z.sum()) / sr, 3), "zero_runs": int(len(runs)),
    "max_zero_run_s": round(float(runs[i]), 4) if i >= 0 else 0.0,
    "max_zero_run_at": round(float(starts[i]) / sr, 3) if i >= 0 else None,
    "runs_gt_0.2": int((runs > 0.2).sum()),
}

# overlap = concurrent audible speech of two clips placed on the mix timeline
spans = []
for s in story["scenes"]:
    sr2, a = read(P / "vo" / (s["id"] + ".wav"))
    sp = speech_span(a)
    if sp:
        spans.append((s["id"], s["start"] + sp[0], s["start"] + sp[1]))
ov = []
for i in range(len(spans)):
    for j in range(i + 1, len(spans)):
        a0, a1 = spans[i][1], spans[i][2]
        b0, b1 = spans[j][1], spans[j][2]
        c = max(0.0, min(a1, b1) - max(a0, b0))
        if c > 0:
            ov.append({"pair": spans[i][0] + "/" + spans[j][0], "concurrent_s": round(c, 3)})

mp4 = P / "out" / (story["id"] + ".mp4")
out = {"stems": stems, "mix": mix, "overlaps": ov,
       "mp4": {"path": str(mp4), "bytes": mp4.stat().st_size, "sha256": sha(mp4)}}
print(json.dumps(out, indent=1))
