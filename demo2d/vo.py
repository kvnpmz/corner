#!/usr/bin/env python3
"""demo2d: script.json -> one kokoro clip per scene + timeline.json + vo/all.wav"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def dur_of(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                 "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout.strip())


def main():
    sc = json.loads((HERE / "script.json").read_text())
    out = HERE / "vo"
    out.mkdir(exist_ok=True)
    k = Kokoro(str(REPO / "voices" / "kokoro-v1.0.int8.onnx"),
               str(REPO / "voices" / "voices-v1.0.bin"))
    tail = float(sc.get("tail", 0.55))
    scenes, t = [], 0.0
    for s in sc["scenes"]:
        samples, sr = k.create(s["text"], sc["voice"], speed=float(sc.get("speed", 1.0)),
                               lang=sc["lang"])
        raw = out / ("raw_" + s["id"] + ".wav")
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        dst = out / (s["id"] + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw),
                        "-af", "apad=pad_dur=%.2f,highpass=f=70" % tail,
                        "-ar", "48000", "-ac", "1", str(dst)], check=True)
        raw.unlink()
        d = round(dur_of(dst), 3)
        scenes.append({"id": s["id"], "start": round(t, 3), "dur": d,
                       "layout": s["layout"], "text": s["text"]})
        t = round(t + d, 3)
    total = round(t, 3)
    tl = {"width": sc["width"], "height": sc["height"], "fps": sc["fps"],
          "total": total, "scenes": scenes}
    (HERE / "timeline.json").write_text(json.dumps(tl, indent=1))

    lst = HERE / "vo" / "concat.txt"
    lst.write_text("".join("file '%s'\n" % (out / (s["id"] + ".wav")) for s in scenes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-ar", "48000", "-ac", "1",
                    str(out / "all.wav")], check=True)
    print("OK vo %d scenes %.2f s (%d frames)" % (len(scenes), total,
                                                  round(total * sc["fps"])))


if __name__ == "__main__":
    main()
