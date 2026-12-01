#!/usr/bin/env python3
"""gps3d: script.json -> one kokoro wav per shot + timeline.json with caption chunks."""
import json, subprocess, wave
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent          # /workspace
OUT = HERE / "vo"


def dur_of(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip())


def split_chunks(text, maxw=3):
    words = text.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w.endswith((",", ".", "?", "!")):
            out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    return out


def main():
    sc = json.loads((HERE / "script.json").read_text())
    OUT.mkdir(exist_ok=True)
    k = Kokoro(str(REPO / "voices" / "kokoro-v1.0.int8.onnx"),
               str(REPO / "voices" / "voices-v1.0.bin"))
    tail = float(sc.get("tail", 0.35))
    shots, t = [], 0.0
    for s in sc["shots"]:
        samples, sr = k.create(s["text"], sc["voice"], speed=float(sc.get("speed", 1.0)), lang=sc["lang"])
        raw = OUT / ("raw_" + s["id"] + ".wav")
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        dst = OUT / (s["id"] + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw),
                        "-af", "apad=pad_dur=%.2f,highpass=f=70" % tail,
                        "-ar", "48000", "-ac", "1", str(dst)], check=True)
        raw.unlink()
        d = round(dur_of(dst), 3)
        if d < 1.35:                     # keep the short beats readable
            d = 1.35
        chunks = split_chunks(s["text"])
        weights = np.array([len(c) for c in chunks], dtype=float)
        weights /= weights.sum()
        t0, t1 = t + 0.12, t + d - 0.28
        span = max(0.4, t1 - t0)
        ch, acc = [], 0.0
        for c, wgt in zip(chunks, weights):
            a = t0 + span * acc
            acc += wgt
            b = t0 + span * acc
            ch.append({"w": c, "t0": round(a, 3), "t1": round(b, 3)})
        shots.append({"id": s["id"], "start": round(t, 3), "dur": round(d, 3), "set": s["set"],
                      "cam": s["cam"], "label": s.get("label", ""), "text": s["text"], "chunks": ch})
        t = round(t + d, 3)
    tl = {"width": sc["width"], "height": sc["height"], "fps": sc["fps"],
          "total": t, "shots": shots}
    (HERE / "timeline.json").write_text(json.dumps(tl, indent=1))

    lst = OUT / "concat.txt"
    lst.write_text("".join("file '%s'\n" % (OUT / (s["id"] + ".wav")) for s in shots))
    # re-pad any shot that got clamped up to 1.35 s
    parts = []
    for s in shots:
        w = OUT / (s["id"] + ".wav")
        d = dur_of(w)
        if d < s["dur"]:
            padded = OUT / ("pad_" + s["id"] + ".wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(w), "-af",
                            "apad=pad_dur=%.3f" % (s["dur"] - d), str(padded)], check=True)
            parts.append(padded)
        else:
            parts.append(w)
    lst.write_text("".join("file '%s'\n" % p for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-ar", "48000", "-ac", "1", str(OUT / "all.wav")], check=True)
    print("OK %d shots %.2fs (%d frames)" % (len(shots), t, round(t * sc["fps"])))


if __name__ == "__main__":
    main()
