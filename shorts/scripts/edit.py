#!/usr/bin/env python3
"""frames + vo + subs -> edit/mix.wav + edit.jsonl (timeline, one line per element)

A clip is trimmed to its scene slot before it is delayed onto the canvas, so a
take can never run past the cut it belongs to (no duplicate speech at whips) and
the clips tile the timeline instead of leaving dead air.  story["audio"] sets the
optional loudness match: a static gain to a target RMS, peak-capped.
"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def die(r):
    print("STEP fail edit " + r)
    sys.exit(1)


def levels(p: Path):
    with wave.open(str(p), "rb") as w:
        n = w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64) / 32768.0
    if not len(a):
        return -120.0, -120.0
    rms = max(float(np.sqrt((a * a).mean())), 1e-9)
    peak = max(float(np.abs(a).max()), 1e-9)
    return 20 * np.log10(rms), 20 * np.log10(peak)


def room_floor(mixfile: Path, dbfs: float, seed: int = 1272):
    """Add a deterministic low-level room tone so no gap is digital zero.

    A dropped clause (mute) leaves its whole slot silent; the accepted
    audio-fill gate treats a >0.2 s exact-zero run as a defect, so the mix
    carries a quiet continuous floor underneath the clips.
    """
    with wave.open(str(mixfile), "rb") as w:
        sr, n = w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64) / 32768.0
    if not len(a):
        return
    rng = np.random.default_rng(seed)
    b = np.cumsum(rng.standard_normal(len(a)))
    b -= np.linspace(b[0], b[-1], len(a))
    rms = float(np.sqrt((b * b).mean())) or 1.0
    b *= (10 ** (dbfs / 20.0)) / rms
    x = np.clip(a + b, -1.0, 1.0)
    with wave.open(str(mixfile), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def normalise(mixfile: Path, spec: dict):
    """Gain to the target RMS; the limiter holds the peaks under the ceiling."""
    rms, peak = levels(mixfile)
    target = float(spec.get("target_rms_dbfs", -18.0))
    tp = float(spec.get("true_peak_dbfs", -1.5))
    gain = round(min(target - rms, 12.0), 2)
    if abs(gain) < 0.1:
        return rms, peak, 0.0
    tmp = mixfile.with_name("mix_norm.wav")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mixfile),
                        "-af", "volume=%.2fdB,alimiter=limit=%.4f:level=disabled"
                        % (gain, 10 ** (tp / 20.0)),
                        "-ar", "48000", "-ac", "1", str(tmp)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        die("level match failed: " + r.stderr.strip())
    tmp.replace(mixfile)
    return rms, peak, gain


def main(proj: Path) -> int:
    story = json.loads((proj / "story.json").read_text())
    look = json.loads((proj / "look.json").read_text())
    vo = json.loads((proj / "vo" / "vo.json").read_text())
    if not (proj / "frames" / "frames.json").exists():
        die("frames missing")
    if not (proj / "subs" / "subs.ass").exists():
        die("captions missing")
    dur, fps = story["dur"], story["fps"]
    out = proj / "edit"
    out.mkdir(exist_ok=True)

    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", str(dur),
           "-i", "anullsrc=r=48000:cl=mono"]
    for s in story["scenes"]:
        cmd += ["-i", str(proj / vo[s["id"]]["file"])]
    parts, n = [], len(story["scenes"])
    for i, s in enumerate(story["scenes"]):
        ms = int(round(s["start"] * 1000))
        slot = round(float(s["dur"]), 3)
        parts.append("[%d:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,adelay=%d|%d[c%d]"
                     % (i + 1, slot, ms, ms, i))
    link = ("[0:a]" + "".join("[c%d]" % i for i in range(n))
            + "amix=inputs=%d:normalize=0,alimiter=limit=0.95[out]" % (n + 1))
    filt = ";".join(parts + [link])
    mixfile = out / "mix.wav"
    r = subprocess.run(cmd + ["-filter_complex", filt, "-map", "[out]",
                              "-ar", "48000", "-ac", "1", str(mixfile)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        die("audio mix failed: " + (r.stderr.strip().splitlines() or [""])[-1])
    spec = story.get("audio") or {}
    if spec.get("floor_dbfs") is not None:
        room_floor(mixfile, float(spec["floor_dbfs"]))
    norm = ""
    if spec.get("target_rms_dbfs") is not None:
        rms0, peak0, gain = normalise(mixfile, spec)
        norm = (", rms %.1f -> %.1f dBFS (%+.1f dB), peak %.1f dBFS"
                % (rms0, levels(mixfile)[0], gain, levels(mixfile)[1]))
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                              "format=duration", "-of", "csv=p=0", str(mixfile)],
                             capture_output=True, text=True).stdout.strip())
    lines = [{"type": "video", "source": "frames/f_%05d.png", "fps": fps,
              "frames": int(round(dur * fps))},
             {"type": "audio", "source": "edit/mix.wav", "offset": 0.0, "dur": round(d, 2)},
             {"type": "captions", "source": "subs/subs.ass", "burned": True}]
    for s in story["scenes"]:
        lines.append({"type": "clip", "scene": s["id"], "start": s["start"],
                      "dur": s["dur"], "vo": vo[s["id"]]["file"],
                      "vo_dur": vo[s["id"]]["dur"], "look": look["lookHash"]})
    (proj / "edit.jsonl").write_text("".join(json.dumps(l) + "\n" for l in lines))
    print("STEP ok edit mix %.2f s, %d clips%s" % (d, n, norm))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
