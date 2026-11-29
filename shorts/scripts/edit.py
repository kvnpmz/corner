#!/usr/bin/env python3
"""frames + vo + subs -> edit/mix.wav + edit.jsonl (timeline, one line per element)"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def die(r):
    print("STEP fail edit " + r)
    sys.exit(1)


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
        parts.append("[%d:a]adelay=%d|%d[c%d]" % (i + 1, ms, ms, i))
    link = ("[0:a]" + "".join("[c%d]" % i for i in range(n))
            + "amix=inputs=%d:normalize=0,alimiter=limit=0.95[out]" % (n + 1))
    filt = ";".join(parts + [link])
    mixfile = out / "mix.wav"
    r = subprocess.run(cmd + ["-filter_complex", filt, "-map", "[out]",
                              "-ar", "48000", "-ac", "1", str(mixfile)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        die("audio mix failed: " + (r.stderr.strip().splitlines() or [""])[-1])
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
    print("STEP ok edit mix %.2f s, %d clips" % (d, n))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
