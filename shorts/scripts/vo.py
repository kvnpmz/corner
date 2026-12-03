#!/usr/bin/env python3
"""clauses.json -> one voice clip per clause + words.json (kokoro).

A clause is fitted to its reference slot: the take is trimmed to speech, slowed
or sped up while it still sounds natural, then padded to the slot length, so a
clip never runs past the cut it belongs to.  A clause marked "mute" gets a
slot-length silence (a whip cut with no words on it) instead of speech.
"""
import json, os, subprocess, sys, wave
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VOICES = Path(os.environ.get("SHORTS_VOICES") or (REPO / "voices"))
SR = 48000
SLOWEST, FASTEST = 0.80, 1.30      # natural range for the speed search
SLOWEST_FIT = 0.85                 # never stretch a short take to fill a long slot (drawl)
HEAD, TAIL = 0.015, 0.020          # keep a breath of room tone at the edges
TAILGAP = 0.04                     # breath left between a clip and its cut


def die(r):
    print("STEP fail vo " + r)
    sys.exit(1)


def silence_run(x, thresh):
    """First/last sample above thresh, in samples."""
    live = np.where(np.abs(x) > thresh)[0]
    if not len(live):
        return None
    return int(live[0]), int(live[-1]) + 1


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
    model = VOICES / "kokoro-v1.0.int8.onnx"
    vbin = VOICES / "voices-v1.0.bin"
    if not model.exists() or not vbin.exists():
        die("kokoro files missing (set SHORTS_VOICES)")
    k = Kokoro(str(model), str(vbin))
    use_ref = str(story.get("runtime") or "") == "reference"
    meta, timed, start = {}, [], 0.0
    for c in clauses:
        text = str(c.get("text", "")).strip()
        slot = None
        if use_ref and c.get("ref_t0") is not None and c.get("ref_t1") is not None:
            slot = max(0.05, float(c["ref_t1"]) - float(c["ref_t0"]))
        name = c["id"] + ".wav"
        dst = out / name
        if not text or c.get("mute"):
            if slot is None:
                die("mute clause %s has no slot" % c["id"])
            n = int(round(slot * SR))
            with wave.open(str(dst), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
                w.writeframes(np.zeros(n, dtype="<i2").tobytes())
            audio_d = slot
        else:
            audio_d = synth(k, story, c, text, slot, out, dst)
        tokens = text.split()
        span = min(float(slot or max(audio_d - 0.2, 0.1)),
                   max(audio_d - 0.05, 0.05)) if tokens else 0.0
        weights = [max(1, len(t)) for t in tokens] or [1]
        total_w = float(sum(weights))
        wtimes, acc = [], 0
        for tok, wt in zip(tokens, weights):
            w0 = round(start + span * acc / total_w, 3)
            acc += wt
            w1 = round(start + span * acc / total_w, 3)
            wtimes.append({"word": tok, "start": w0, "end": w1})
        if slot is not None:
            r0, r1 = float(c["ref_t0"]), float(c["ref_t1"])
            a0, a1 = start, start + span
            width = max(a1 - a0, 0.001)

            def remap(value):
                return round(r0 + (float(value) - a0) * (r1 - r0) / width, 3)

            wtimes = [{"word": w["word"], "start": remap(w["start"]),
                       "end": remap(w["end"])} for w in wtimes]
            start, d = round(r0, 3), round(r1 - r0, 3)
        else:
            d = audio_d
        end = round(start + d, 3)
        meta[c["id"]] = {"file": "vo/" + name, "dur": round(float(audio_d), 3),
                         "words": wtimes}
        timed.append({"id": c["id"], "scene": c.get("scene", ""),
                      "text": text, "file": "vo/" + name, "start": start,
                      "dur": d, "end": end, "words": wtimes,
                      "ref_t0": c.get("ref_t0"), "ref_t1": c.get("ref_t1")})
        start = end
    total = float(timed[-1]["end"]) if timed else start
    flat = [{"word": w["word"], "start": w["start"], "end": w["end"],
             "clause": c["id"]} for c in timed for w in c["words"]]
    words = {"voice": story["voice"], "speed": story["speed"],
             "lang": story["lang"], "clauses": timed, "words": flat,
             "total": round(total, 3)}
    (out / "words.json").write_text(json.dumps(words, indent=1))
    (out / "vo.json").write_text(json.dumps(meta, indent=1))
    print("STEP ok vo %d clauses %d words %.1f s"
          % (len(meta), len(flat), start))
    return 0


def convert(raw: Path, dst: Path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ar", str(SR),
                    "-ac", "1", str(dst)], check=True)
    with wave.open(str(dst), "rb") as w:
        n = w.getnframes()
        return np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64) / 32768.0


def speech(k, story, c, text, speed, out: Path):
    """One take, trimmed to speech. Returns (samples, duration)."""
    raw = out / ("raw_" + c["id"] + ".wav")
    tmp = out / ("tmp_" + c["id"] + ".wav")
    samples, sr = k.create(text, story["voice"], speed=speed,
                           lang=story["lang"])
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
    x = convert(raw, tmp)
    for p in (raw, tmp):
        if p.exists():
            p.unlink()
    peak = float(np.abs(x).max()) or 1.0
    edges = silence_run(x, peak * 10 ** (-50 / 20.0))
    if edges is None:
        die("no speech in " + c["id"])
    a = max(0, edges[0] - int(HEAD * SR))
    b = min(len(x), edges[1] + int(TAIL * SR))
    return x[a:b]


def stretch(seg, factor: float, out: Path, tag: str):
    """Pitch-preserving time scale by `factor` (>1 shortens) with atempo."""
    src, dst = out / ("st_" + tag + "_in.wav"), out / ("st_" + tag + "_out.wav")
    write_wav(src, seg)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
                    "atempo=%.6f" % factor, "-ar", str(SR), "-ac", "1", str(dst)],
                   check=True)
    with wave.open(str(dst), "rb") as w:
        y = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    for p in (src, dst):
        if p.exists():
            p.unlink()
    return y


def write_wav(p: Path, samples):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())


def synth(k, story, c, text, slot, out: Path, dst: Path) -> float:
    """Synthesize one clause and fit it to its slot. Returns clip duration."""
    speed = float(c.get("speed") or story.get("speed") or 1.0)
    seg = speech(k, story, c, text, speed, out)
    if slot is None:
        clip = np.concatenate([seg, np.zeros(int(0.45 * SR))])
        write_wav(dst, clip)
        return round(len(clip) / float(SR), 3)
    want = max(slot - TAILGAP, slot * 0.5)
    factor = (len(seg) / float(SR)) / want
    if factor < 0.78 or factor > 1.30:
        speed = min(FASTEST, max(SLOWEST, speed * factor))
        seg = speech(k, story, c, text, speed, out)
        factor = (len(seg) / float(SR)) / want
    if factor < SLOWEST_FIT:
        factor = 1.0          # cannot fill the slot without a drawl: keep the take, pad the rest
    if abs(factor - 1.0) > 0.005:
        seg = stretch(seg, factor, out, c["id"])
    target = int(round(slot * SR))
    if len(seg) > target:
        clip = seg[:target].copy()
        fade = min(int(0.010 * SR), len(clip))
        clip[-fade:] *= np.linspace(1.0, 0.0, fade)
    else:
        clip = np.concatenate([seg, np.zeros(target - len(seg))])
    write_wav(dst, clip)
    return round(len(clip) / float(SR), 3)


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
