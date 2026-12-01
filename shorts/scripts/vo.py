#!/usr/bin/env python3
"""clauses.json -> one voice clip per clause + words.json (kokoro)."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent


def die(r):
    print("STEP fail vo " + r)
    sys.exit(1)


def main(proj: Path) -> int:
    cp, sp = proj / "clauses.json", proj / "story.json"
    if not cp.exists():
        die("no clauses.json")
    if not sp.exists():
        die("no story.json")
    story = json.loads(sp.read_text())
    clauses = json.loads(cp.read_text()).get("clauses") or []
    if not clauses:
        die("no clauses")
    out = proj / "vo"
    out.mkdir(exist_ok=True)
    model = REPO / "voices" / "kokoro-v1.0.int8.onnx"
    vbin = REPO / "voices" / "voices-v1.0.bin"
    if not model.exists() or not vbin.exists():
        die("kokoro files missing")
    k = Kokoro(str(model), str(vbin))
    meta, timed, start = {}, [], 0.0
    for c in clauses:
        text = str(c.get("text", "")).strip()
        if not text:
            die("empty text in " + c["id"])
        samples, sr = k.create(text, story["voice"], speed=story["speed"],
                               lang=story["lang"])
        speech = len(samples) / float(sr) if sr else 0.0
        name = c["id"] + ".wav"
        raw = out / ("raw_" + name)
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        dst = out / name
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(raw),
               "-af", "apad=pad_dur=0.45", "-ar", "48000", "-ac", "1",
               str(dst)]
        try:
            converted = subprocess.run(cmd, check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            detail = (e.stderr or e.stdout or "no ffmpeg diagnostic output").strip()
            die("ffmpeg convert %s failed (exit %s); raw kept at %s; stderr: %s"
                % (name, e.returncode, raw, detail))
        try:
            probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                   "format=duration", "-of", "csv=p=0", str(dst)],
                                  capture_output=True, text=True, check=True)
            duration = probe.stdout.strip()
            if not duration:
                raise ValueError("empty duration output")
            d = float(duration)
            if not np.isfinite(d) or d <= 0:
                raise ValueError("invalid duration %r" % duration)
        except (subprocess.CalledProcessError, ValueError) as e:
            detail = getattr(e, "stderr", "") or str(e)
            die("ffprobe duration for %s failed; raw kept at %s; detail: %s"
                % (name, raw, detail.strip()))
        raw.unlink()
        d = round(d, 3)
        end = round(start + d, 3)
        file = "vo/" + name
        tokens = text.split()
        span = min(float(speech), max(d - 0.2, 0.1)) if tokens else 0.0
        weights = [max(1, len(t)) for t in tokens] or [1]
        total_w = float(sum(weights))
        wtimes, acc = [], 0
        for tok, wt in zip(tokens, weights):
            w0 = round(start + span * acc / total_w, 3)
            acc += wt
            w1 = round(start + span * acc / total_w, 3)
            wtimes.append({"word": tok, "start": w0, "end": w1})
        meta[c["id"]] = {"file": file, "dur": d, "words": wtimes}
        timed.append({"id": c["id"], "scene": c.get("scene", ""),
                      "text": text, "file": file, "start": start,
                      "dur": d, "end": end, "words": wtimes})
        start = end
    flat = [{"word": w["word"], "start": w["start"], "end": w["end"],
             "clause": c["id"]} for c in timed for w in c["words"]]
    words = {"voice": story["voice"], "speed": story["speed"],
             "lang": story["lang"], "clauses": timed, "words": flat,
             "total": start}
    (out / "words.json").write_text(json.dumps(words, indent=1))
    (out / "vo.json").write_text(json.dumps(meta, indent=1))
    print("STEP ok vo %d clauses %d words %.1f s"
          % (len(meta), len(flat), start))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
