#!/usr/bin/env python3
"""vidkit: script.json -> one TTS clip per shot + timeline.json with caption cards.
argv: [project_dir] [target_seconds]  — speed is re-tuned until the total lands on target.
"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro

HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
REPO = Path("/workspace")
OUT = HERE / "vo"
SC = json.loads((HERE / "script.json").read_text())


def dur_of(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip())


def split_chunks(text, maxch=15):
    """2-3 word cards, never wider than maxch characters, so every card renders at
    full caption size instead of being shrunk to fit the safe width."""
    words = text.split()
    cards, cur = [], []

    def flush():
        if cur:
            cards.append(" ".join(cur)); cur.clear()

    for w in words:
        if cur and len(" ".join(cur + [w])) > maxch:
            flush()
        cur.append(w)
        if w.endswith((",", ".", "?", "!")):
            flush()
    flush()
    out = []
    for c in cards:
        if out and len(c.split()) == 1 and len(out[-1]) + 1 + len(c) <= 18:
            out[-1] += " " + c
        else:
            out.append(c)
    if len(out) > 1 and len(out[-1].split()) == 1 and len(out[-2]) + 1 + len(out[-1]) <= 18:
        out[-2] += " " + out.pop()
    return out


def build(speed):
    OUT.mkdir(exist_ok=True)
    k = Kokoro(str(REPO / "voices" / "kokoro-v1.0.int8.onnx"),
               str(REPO / "voices" / "voices-v1.0.bin"))
    tail = float(SC.get("tail", 0.30))
    mins = float(SC.get("min_shot", 1.55))
    shots, t = [], 0.0
    for s in SC["shots"]:
        samples, sr = k.create(s["text"], SC["voice"], speed=speed, lang=SC["lang"])
        raw = OUT / ("raw_" + s["id"] + ".wav")
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        dst = OUT / (s["id"] + ".wav")
        d = dur_of(raw)
        pad = max(tail, mins - d)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw),
                        "-af", "apad=pad_dur=%.3f,highpass=f=70" % pad,
                        "-ar", "48000", "-ac", "1", str(dst)], check=True)
        raw.unlink()
        d = round(dur_of(dst), 3)
        chunks = s.get("chunks") or split_chunks(s["text"])
        weights = np.array([len(c) for c in chunks], dtype=float)
        weights /= weights.sum()
        t0, t1 = t + 0.10, t + d - 0.22
        span = max(0.4, t1 - t0)
        ch, acc = [], 0.0
        for c, wgt in zip(chunks, weights):
            a = t0 + span * acc
            acc += wgt
            ch.append({"w": c, "t0": round(a, 3), "t1": round(t0 + span * acc, 3)})
        shots.append({"id": s["id"], "start": round(t, 3), "dur": round(d, 3), "set": s["set"],
                      "cam": s["cam"], "label": s.get("label", ""), "text": s["text"],
                      "ro": s.get("ro", []), "need": s.get("need", []), "chunks": ch})
        t = round(t + d, 3)
    return shots, t


def main():
    target = float(sys.argv[2]) if len(sys.argv) > 2 else float(SC.get("target", 30.0))
    speed = float(SC.get("speed", 1.0))
    for attempt in range(4):
        shots, total = build(speed)
        err = total - target
        print("try %d speed=%.3f total=%.2fs err=%+.2fs" % (attempt + 1, speed, total, err))
        if abs(err) <= 0.2:
            break
        speed = round(min(1.35, max(0.75, speed * total / target)), 3)

    fps = SC.get("fps", 30)
    (HERE / "timeline.json").write_text(json.dumps(
        {"width": SC.get("width", 1080), "height": SC.get("height", 1920), "fps": fps,
         "total": total, "speed": speed, "shots": shots}, indent=1))
    (OUT / "speed.txt").write_text("%.3f" % speed)

    lst = OUT / "concat.txt"
    lst.write_text("".join("file '%s'\n" % (OUT / (s["id"] + ".wav")) for s in shots))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-ar", "48000", "-ac", "1", str(OUT / "all.wav")], check=True)
    print("OK %d shots %.2fs (%d frames) speed=%.3f" % (len(shots), total,
                                                       round(total * fps), speed))


if __name__ == "__main__":
    main()
